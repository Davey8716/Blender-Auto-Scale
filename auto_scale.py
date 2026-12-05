bl_info = {
    "name": "Multi - Tool",
    "author": "Davey8716",
    "version": (0, 1, 1),
    "blender": (4, 0, 0),
    "location": "View3D > Sidebar > Auto Scale",
    "description": "Apply object scale to selected mesh objects manually or automatically.",
    "category": "Object",
}

import bpy
import time
from bpy.app.handlers import persistent
from bpy.props import BoolProperty
from mathutils import Matrix


EPSILON = 0.000001
SCALE_SETTLE_SECONDS = 0.15
TIMER_INTERVAL_SECONDS = 0.1
AUTO_APPLY_BLOCKED_WORKSPACES = {"Animation"}
_is_applying_scale = False
_auto_timer_registered = False
_tracked_object_scales = {}


def _addon_preferences(context):
    addon = context.preferences.addons.get(__package__ or __name__)
    return addon.preferences if addon else None


def _save_auto_apply_preferences():
    bpy.ops.wm.save_userpref()
    return None


def _save_auto_apply_preference(_self, _context):
    # Save after Blender has finished handling the UI property update.
    if not bpy.app.timers.is_registered(_save_auto_apply_preferences):
        bpy.app.timers.register(_save_auto_apply_preferences, first_interval=0.1)


class AUTOSCALE_AddonPreferences(bpy.types.AddonPreferences):
    bl_idname = __package__ or __name__

    autoscale_auto_apply_enabled: BoolProperty(
        name="Auto Apply Scale",
        description="Automatically apply object scale to selected mesh objects in Object Mode",
        default=False,
        update=_save_auto_apply_preference,
    )

    def draw(self, _context):
        self.layout.prop(self, "autoscale_auto_apply_enabled")


def _is_identity_scale(obj):
    return all(abs(value - 1.0) <= EPSILON for value in obj.scale)


def _scale_values(obj):
    return tuple(float(value) for value in obj.scale)


def _scale_values_match(left, right):
    return all(abs(a - b) <= EPSILON for a, b in zip(left, right))


def _is_auto_apply_blocked_workspace(context):
    workspace = getattr(context, "workspace", None)
    return bool(workspace and workspace.name in AUTO_APPLY_BLOCKED_WORKSPACES)


def _selected_mesh_objects(context):
    if context.mode != "OBJECT":
        return []

    return [obj for obj in context.selected_objects if obj.type == "MESH"]


def _apply_scale_to_object(obj):
    if obj.type != "MESH" or _is_identity_scale(obj):
        return False

    scale = obj.scale.copy()

    if obj.data.users > 1:
        obj.data = obj.data.copy()

    scale_matrix = Matrix.Diagonal((scale.x, scale.y, scale.z, 1.0))
    obj.data.transform(scale_matrix, shape_keys=True)
    if scale_matrix.determinant() < 0:
        obj.data.flip_normals()
    obj.data.update()
    obj.scale = (1.0, 1.0, 1.0)

    return True


def apply_scale_to_meshes(objects):
    global _is_applying_scale

    if _is_applying_scale:
        return 0

    _is_applying_scale = True
    try:
        count = 0
        for obj in objects:
            if _apply_scale_to_object(obj):
                count += 1
        return count
    finally:
        _is_applying_scale = False


def apply_scale_to_selected_meshes(context):
    return apply_scale_to_meshes(_selected_mesh_objects(context))


class AUTOSCALE_OT_apply_selected_scale(bpy.types.Operator):
    bl_idname = "object.autoscale_apply_selected_scale"
    bl_label = "Auto Apply Scale"
    bl_description = "Apply scale to selected mesh objects while preserving their visible size"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return context.mode == "OBJECT" and any(
            obj.type == "MESH" for obj in context.selected_objects
        )

    def execute(self, context):
        count = apply_scale_to_selected_meshes(context)

        if count == 0:
            self.report({"INFO"}, "No selected mesh objects needed scale applied")
        elif count == 1:
            self.report({"INFO"}, "Applied scale to 1 selected mesh object")
        else:
            self.report({"INFO"}, f"Applied scale to {count} selected mesh objects")

        return {"FINISHED"}


class AUTOSCALE_PT_object_mode_panel(bpy.types.Panel):
    bl_label = "Multi - Tool"
    bl_idname = "AUTOSCALE_PT_object_mode_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Auto Scale"
    bl_context = "objectmode"

    def draw(self, context):
        layout = self.layout
        preferences = _addon_preferences(context)
        if preferences:
            layout.prop(preferences, "autoscale_auto_apply_enabled", text="Auto Apply Scale")
        layout.operator(
            AUTOSCALE_OT_apply_selected_scale.bl_idname,
            text="Auto Apply Scale",
            icon="CHECKMARK",
        )


@persistent
def _auto_apply_scale_handler(_scene, _depsgraph):
    global _tracked_object_scales

    if _is_applying_scale:
        return

    context = bpy.context
    preferences = _addon_preferences(context)

    if not preferences or not preferences.autoscale_auto_apply_enabled:
        return

    if context.mode != "OBJECT" or _is_auto_apply_blocked_workspace(context):
        _tracked_object_scales.clear()
        return

    selected_ids = {obj.as_pointer() for obj in _selected_mesh_objects(context)}
    _tracked_object_scales = {
        object_id: state
        for object_id, state in _tracked_object_scales.items()
        if object_id in selected_ids
    }


def _auto_apply_scale_timer():
    global _tracked_object_scales

    context = bpy.context
    preferences = _addon_preferences(context)

    if (
        _is_applying_scale
        or not preferences
        or not preferences.autoscale_auto_apply_enabled
        or context.mode != "OBJECT"
        or _is_auto_apply_blocked_workspace(context)
    ):
        _tracked_object_scales.clear()
        return TIMER_INTERVAL_SECONDS

    now = time.monotonic()
    selected_meshes = _selected_mesh_objects(context)
    selected_ids = {obj.as_pointer() for obj in selected_meshes}
    _tracked_object_scales = {
        object_id: state
        for object_id, state in _tracked_object_scales.items()
        if object_id in selected_ids
    }

    stable_objects = []

    for obj in selected_meshes:
        object_id = obj.as_pointer()

        if _is_identity_scale(obj):
            _tracked_object_scales.pop(object_id, None)
            continue

        scale = _scale_values(obj)
        previous = _tracked_object_scales.get(object_id)

        if previous is None or not _scale_values_match(previous["scale"], scale):
            _tracked_object_scales[object_id] = {
                "scale": scale,
                "changed_at": now,
            }
            continue

        if now - previous["changed_at"] >= SCALE_SETTLE_SECONDS:
            stable_objects.append(obj)

    if stable_objects:
        apply_scale_to_meshes(stable_objects)
        for obj in stable_objects:
            _tracked_object_scales.pop(obj.as_pointer(), None)

    return TIMER_INTERVAL_SECONDS


classes = (
    AUTOSCALE_AddonPreferences,
    AUTOSCALE_OT_apply_selected_scale,
    AUTOSCALE_PT_object_mode_panel,
)


def register():
    global _auto_timer_registered

    for cls in classes:
        bpy.utils.register_class(cls)

    if _auto_apply_scale_handler not in bpy.app.handlers.depsgraph_update_post:
        bpy.app.handlers.depsgraph_update_post.append(_auto_apply_scale_handler)

    if not _auto_timer_registered:
        bpy.app.timers.register(_auto_apply_scale_timer, persistent=True)
        _auto_timer_registered = True


def unregister():
    global _auto_timer_registered, _tracked_object_scales

    if _auto_apply_scale_handler in bpy.app.handlers.depsgraph_update_post:
        bpy.app.handlers.depsgraph_update_post.remove(_auto_apply_scale_handler)

    if _auto_timer_registered and bpy.app.timers.is_registered(_auto_apply_scale_timer):
        bpy.app.timers.unregister(_auto_apply_scale_timer)
    _auto_timer_registered = False
    _tracked_object_scales.clear()

    if bpy.app.timers.is_registered(_save_auto_apply_preferences):
        bpy.app.timers.unregister(_save_auto_apply_preferences)

    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
