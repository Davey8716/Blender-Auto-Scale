# Blender Auto Scale

A small Blender add-on that automatically applies object scale for selected mesh objects in Object Mode.

If you often scale objects in Object Mode and then have to press `Ctrl + A > Scale`, this add-on removes that repeated step. The object keeps its visible size, but its scale values are baked back to `1, 1, 1`.

## Features

- Apply scale to selected mesh objects with one button.
- Optional `Auto Apply Scale` toggle.
- Automatically applies scale after Object Mode scaling settles.
- Pauses automatic applying in Blender's `Animation` workspace so transform keyframes can be created normally.
- Keeps the object's visible size unchanged.
- Ignores Edit Mode scaling.
- Ignores cameras, lights, curves, and other non-mesh objects.
- Stores the toggle state in Blender's add-on preferences across files and restarts.

## Installation

1. Download `auto_scale.py`.
2. Open Blender.
3. Go to `Edit > Preferences > Add-ons`.
4. Click `Install from Disk`.
5. Select `auto_scale.py`.
6. Enable the add-on named `Auto Scale`.

## Usage

Open the 3D Viewport sidebar with `N`, then go to the `Auto Scale` tab.

Use:

- `Apply Scale Now` to apply scale to the currently selected mesh objects.
- `Auto Apply Scale` to automatically apply scale whenever selected mesh objects are scaled in Object Mode.

## What It Does

Blender normally treats Object Mode scaling as an object transform. That means the mesh can look the right size, but the object scale might read something like:

```text
Scale X: 2.0
Scale Y: 0.5
Scale Z: 1.0
```

This add-on bakes that scale into the mesh data and resets the object scale back to:

```text
Scale X: 1.0
Scale Y: 1.0
Scale Z: 1.0
```

The object does not visually shrink or grow when the scale is applied.

## Notes

- This add-on is meant for mesh objects.
- It only works in Object Mode.
- It does not apply location or rotation.
- Automatic applying is paused while the active workspace is named `Animation`.
- Changing the toggle saves Blender's preferences so the setting persists across files and restarts.

## Compatibility

Built for Blender 4.x and newer.
