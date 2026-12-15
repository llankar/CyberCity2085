# Longshot close-up

This seven-second Godot study uses Longshot's tactical rig and texture atlas. The
scene smooths normals across split vertices while retaining steep creases, gives
the shared atlas a less metallic material, and combines a camera push with
existing idle motion and a timed head lift. The subtitle is original and silent.

Open the scene in the existing combat Godot project with the active catalogue:

```powershell
$godot = 'E:/Godot/Godot_v4.6.3/Godot_v4.6.3-stable_win64_console.exe'
& $godot --path godot/combat_missions_ui --resolution 1280x720 res://scenes/longshot_closeup.tscn -- --catalogue=E:/CyberCity2085-3d-runtime/current-catalogue
```

Esc closes the preview. Add `--capture=<absolute PNG path>` after the catalogue
argument to capture a still and exit. The prototype is standalone and leaves the
combat GLB and campaign flow intact.

The native scene rendered 168 frames at 24 FPS and the 1280 by 720 still was
reviewed. The preview MP4, PNG and Godot log are under
`E:/CyberCity2085-3d-runtime/previews/longshot-closeup`.

The tactical atlas and geometry still limit the eyes, lips, hair and silhouette
at this distance. The next asset step is a dedicated high-resolution head with
independent eyes and eyelids, a fitted facial rig, and a short animation of the
line before matching dialogue audio and lip sync. Campaign integration and
artistic acceptance remain open.
