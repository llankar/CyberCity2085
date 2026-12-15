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

The second pass projects a dedicated 1254 by 1254 facial albedo onto the
rest mesh. The projection is calibrated against an orthographic render and
stored in the cinematic mesh's second UV channel, so it follows skinning.
The shader blends the cheeks and forehead back into the tactical atlas. The
new video and still are named `longshot-face.mp4` and `longshot-face.png`.
The geometry still limits the head silhouette and the painted eyes and lips
cannot blink or articulate independently. The next asset step is a dedicated high-resolution head with
independent eyes and eyelids, a fitted facial rig, and a short animation of the
line before matching dialogue audio and lip sync. Campaign integration and
artistic acceptance remain open.

## Facial albedo source

Generated with the built-in ImageGen tool using the initial Longshot close-up
as the identity reference. The asset is
`godot/combat_missions_ui/cinematics/longshot_face.png`.

> Produce a production game facial base-color projection texture for the original cyberpunk character in the supplied reference. Square single face, straight-on orthographic from directly in front of face, looking straight at viewer, neutral expression, closed relaxed lips, aligned level eyes, no perspective distortion. Preserve identity: light warm olive skin, stern male mid thirties, short dark brown swept undercut, dark eyebrows, short full dark brown beard trimmed at cheek edges and connected moustache. Brown eyes with clean iris edges, subtle pores. Even diffuse illumination, minimal shadows, absolutely no rim lighting, no neon, no specular reflections, no ambient occlusion. Tight crop geometrically precise: face centered, hairline around y=20%, eye centers around x=37% and 63%, y=41%; nose tip around y=55%; mouth corners around x=40% and 60%, y=67%; chin at y=85%. Reveal ears, neutral flat muted background, no clothes, no captions. This is facial albedo for projecting on separately modeled geometry.
