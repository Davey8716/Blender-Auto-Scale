# Multi - Tool

A Blender add-on for applying scale to mesh objects and connecting selected vertices.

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
- Connects at least three selected vertices into a closed loop with `Multi Knife` in Edit Mode.

## Installation

1. Download `auto_scale.py`.
2. Open Blender.
3. Go to `Edit > Preferences > Add-ons`.
4. Click `Install from Disk`.
5. Select `auto_scale.py`.
6. Enable the add-on named `Multi - Tool`.

## Usage

Open the 3D Viewport sidebar with `N`, then go to the `Multi Tool` tab.

Use:

- In Object Mode, click the `Auto Apply Scale` button to apply scale to the currently selected mesh objects.
- Enable the `Auto Apply Scale` toggle to automatically apply scale to selected mesh objects once their scale settles.
- In mesh Edit Mode, select at least three vertices and click `Multi Knife` to connect them into a closed loop. The tool orders vertices around their center and creates any missing edges; existing edges are left intact. It creates edges between existing vertices and does not cut through faces.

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
- Scale controls work in Object Mode; Multi Knife works in mesh Edit Mode on the active object.
- It does not apply location or rotation.
- Automatic applying is paused while the active workspace is named `Animation`.
- Changing the toggle saves Blender's preferences so the setting persists across files and restarts.

## Compatibility

Built for Blender 4.x and newer.
