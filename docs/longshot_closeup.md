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

The dedicated cinematic mesh follows the Head bone. Its continuous jaw and
neck use a gradual shoulder anchor. The eye-aligned reference and capture
are in comparison.png, with the texture on the left. The longshot-lower.mp4 preview
and longshot-lower-poses.png show the head lift. Eyelids and lips are still painted.
The owner preferred this version on 2026-12-15.

## Facial albedo source

The identity reference is the Arcade portrait used for Longshot, a male sniper,
`assets/ui/portraits/agent_male_49.png`. The built-in ImageGen edit used the
previous frontal albedo as a projection template. The updated asset is
`godot/combat_missions_ui/cinematics/longshot_face.png`. The shader also tints
the existing hair geometry copper. Its silhouette remains the tactical mesh's.

> Edit the FIRST image, a calibrated front-on facial albedo texture for a game mesh. The SECOND image is the authoritative arcade portrait of the same original game character Longshot, and must determine likeness. Replace the first image's generic man with the second image's exact recognizable identity: vibrant burnt copper-red swept/undercut hair, copper brows, light pale cool skin, narrow intense pale blue-grey eyes, long narrow angular jaw, high cheekbones, sharp straight nose, narrow lips, and short close-cropped copper stubble at jaw and under lip exactly like arcade reference. Remove the dark full beard, remove the invented long cheek scar. Match the arcade character facial proportions as closely as usable within the same landmark alignment. Preserve the first image's exact square composition and positions of landmarks (eyes centers x37/63% y44%, nose tip x50% y60%, lips x50% y72%, chin y93%), vertical centered directly frontal neutral head, ears, diffuse flat skin-color texture, no neon lighting, no accessories, no context. Keep the hair swept high toward screen left as arcade identity allows and turn most of the first image's swept hair region copper-red. Only one face. This is purely an albedo texture to project onto the existing 3D head.

## Costume study

The opening pose supplies the costume UVs. Skin weights and bone transforms
are evaluated once and the UV2 coordinates stay attached during animation.
The frontal reference limits detail on newly revealed surfaces. Use `--clay`
after the catalogue argument to inspect the underlying geometry. The synchronized
`longshot-comparison.mp4` shows that pass on the left and the shaded take on the right. The built-in ImageGen tool produced
`godot/combat_missions_ui/cinematics/longshot_coat.png` from costume-source.png.

> Retexture this exact Godot 3D game frame. Return one identical 16:9 composition. Pixel registration is vital for reprojection. Keep every contour and position, head size and placement, arms, shoulders, garment silhouette, coat collar, pose, hand positions and diagonal alignment of the fictional prop. Preserve the existing face and plain dark background exactly. Only repaint below neck. Upgrade the clothing to beautifully detailed cinematic cyberpunk fashion: a dark graphite technical trench coat with muted plum weathered leather shoulder cap, black sewn panels, substantial folded collar with fine muted copper piping, panel stitching, dark rib knit inner turtleneck, zip tape, matte black graphite breast armor, black gauntlets, restrained turquoise geometric wing insignia stitched on the existing right of image shoulder patch. The blurry diagonal object across his waist should read as a sleek stylized sci-fi rifle prop with a chunky dark angular silhouette, brushed gunmetal finish, subtle worn edges and two thin turquoise lit accents. Correct visual glitches in the gloves and fabric. Detailed yet understated tactile materials, blue and peach rim lighting as in source. No text. Do not zoom, pan, or change any silhouette or proportions.

## Collar regression

The lining reuses the visible lapel where the opening portrait obscured cloth.
For the 1280 by 720 render, decode the last 12 frames with FFmpeg using
`crop=62:44:440:350,format=gray`. The median on the left lining rose from
0 to 42 on an 8-bit scale. Pixels below 8 fell from 89.3% to 0% in this crop.
The side-by-side still shows the old and revised shots at 6.5 seconds.

## Neck and shoulders

The lower rings widen into the upper chest and follow spine_03. The top
follows the head bone. The lower neckline exposes skin sampled from the portrait.
The transition overlaps the tactical jacket and still has an angular side seam.
For the 6.5 second comparison add `--time=6.5 --angle=38` to a capture,
then repeat at 0 and -38 degrees. Use `--clay` to inspect the geometry.
The three views are in volume-neck.png and review-neck.png.

## Moving neckline

Both shaders sample longshot_knit.gdshaderinc in the animated chest frame.
The base yaw and setback keep the lower rings behind the chest panel.
The synchronized neck-before-after.mp4 places the previous version on
the left. Eight frames at 21-frame intervals were inspected in the final shot.
The geometry overlaps beneath the lapels and has only been reviewed for this shot.

## Head placement

The cinematic rest origin is 35 mm lower with the shoulder anchors held in place.
The side neckline rises toward the lapels. Compare the old shot on the left
and the revised shot on the right in head-height-comparison.mp4. The pose
strip shows frames 0, 78 and 167 of the new shot.
