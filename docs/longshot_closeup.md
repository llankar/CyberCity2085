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

The current pass projects a dedicated 1254 by 1254 facial albedo onto the
rest mesh. The projection is calibrated against an orthographic render and
stored in the cinematic mesh's second UV channel, so it follows skinning.
The shader blends the cheeks and forehead back into the tactical atlas. The current pass adjusts front-face vertices toward the texture's proportions,
reduces the depth exaggeration and uses a frontal framing during the head lift.
The facial blend also limits the extra shading over the image. Compare
`longshot-aligned.mp4` and `longshot-aligned.png` with the earlier
`longshot-arcade` preview.
The geometry still limits the head silhouette and the painted eyes and lips
cannot blink or articulate independently. The next asset step is a dedicated high-resolution head with
independent eyes and eyelids, a fitted facial rig, and a short animation of the
line before matching dialogue audio and lip sync. Campaign integration and
artistic acceptance remain open.

## Facial albedo source

The identity reference is the Arcade portrait used for Longshot, a male sniper,
`assets/ui/portraits/agent_male_49.png`. The built-in ImageGen edit used the
previous frontal albedo as a projection template. The updated asset is
`godot/combat_missions_ui/cinematics/longshot_face.png`. The shader also tints
the existing hair geometry copper. Its silhouette remains the tactical mesh's.

> Edit the FIRST image, a calibrated front-on facial albedo texture for a game mesh. The SECOND image is the authoritative arcade portrait of the same original game character Longshot, and must determine likeness. Replace the first image's generic man with the second image's exact recognizable identity: vibrant burnt copper-red swept/undercut hair, copper brows, light pale cool skin, narrow intense pale blue-grey eyes, long narrow angular jaw, high cheekbones, sharp straight nose, narrow lips, and short close-cropped copper stubble at jaw and under lip exactly like arcade reference. Remove the dark full beard, remove the invented long cheek scar. Match the arcade character facial proportions as closely as usable within the same landmark alignment. Preserve the first image's exact square composition and positions of landmarks (eyes centers x37/63% y44%, nose tip x50% y60%, lips x50% y72%, chin y93%), vertical centered directly frontal neutral head, ears, diffuse flat skin-color texture, no neon lighting, no accessories, no context. Keep the hair swept high toward screen left as arcade identity allows and turn most of the first image's swept hair region copper-red. Only one face. This is purely an albedo texture to project onto the existing 3D head.
