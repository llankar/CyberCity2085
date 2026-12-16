# Longshot close-up

## Studio character (CINE-02, work in progress)

Run from the repository root with Godot 4.6.3. The GLB is self-contained.
Append `-- --clay` to inspect the geometry without materials.

```powershell
& 'E:/Godot/Godot_v4.6.3/Godot_v4.6.3-stable_win64_console.exe' --path godot/combat_missions_ui --resolution 1280x720 --fixed-fps 24 --quit-after 168 res://scenes/longshot_studio.tscn
python -m pytest -q tests/test_longshot_closeup.py tests/test_longshot_studio.py
```

The studio shot and the named tactical actor share longshot_studio.glb. A continuous MakeHuman
body blends chest, neck and head weights. The embedded longshot_face.png
comes from the Arcade portrait agent_male_49. Godot uses the second UV set
to fade the portrait at the temples. Skin shading continues to the arms.
The garment meshes follow the same skeleton. Eye joints control gaze.
Blink, Concern, Round and Speak are relative shape keys. Speech uses silent beats.
The sleeveless vest, mulberry jersey and front plates follow agent_male_49.png.
The full body also follows tactical movement through the native rig.

### Rebuild with Blender 4.5.9

Place [MakeHuman base.obj](https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/3dobjs/base.obj)
(CC0 per file header, SHA256 8e761e6624b8f54536409135d1636da63b32486a90d4897f84e121d144f6fb4c)
in the studio folder. Preserve any manual edits separately before rebuilding.
The command overwrites Longshot.blend there and the GLB in the project.

```powershell
$studio = 'E:/CyberCity2085-3d-runtime/longshot-studio'
& "$studio/blender-4.5.9-windows-x64/blender.exe" -b --factory-startup --python-exit-code 1 --python experiments/2d_to_3d/longshot_studio.py -- $studio
```

### Neon lighting and facial pass (CINE-02b)

The hair follows the asymmetric part in the Arcade reference. Independent eye
joints shift gaze during the line. Eight timed poses combine mouth opening
and lip rounding over a recessed oral surface. Rest UVs anchor the weave.
The city lights are a defocused shader on a plane behind the character.
The clay switch removes this backdrop and the material overrides.

For native 1080p recording use a separate project. Movie Maker took its
dimensions from the project viewport even with a resolution argument.
Run from the repository root in PowerShell with the Godot console on PATH.

```powershell
$dest = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
foreach ($folder in 'scenes','cinematics','scripts','shaders') {
    New-Item -ItemType Directory -Force "$dest/$folder" | Out-Null
    Copy-Item "godot/combat_missions_ui/$folder/*studio*.*" "$dest/$folder/"
}
Copy-Item -Recurse godot/combat_missions_ui/cinematics/materials "$dest/cinematics/"
@'
config_version=5
[display]
window/size/viewport_width=1920
window/size/viewport_height=1080
[rendering]
renderer/rendering_method="gl_compatibility"
'@ | Set-Content "$dest/project.godot" -Encoding ascii
godot --path $dest --resolution 1920x1080 --fixed-fps 24 --quit-after 168 --write-movie "$dest/shot.avi" res://scenes/longshot_studio.tscn
ffmpeg -i "$dest/shot.avi" -an -crf 15 -c:v libx264 -pix_fmt yuv420p -movflags +faststart "$dest/shot.mp4"
ffprobe -v error -count_frames -show_entries stream=width,height,duration,nb_read_frames "$dest/shot.mp4"
```

This seven-second study remains silent and separate from the campaign.
The locks still read as sculpted groups, and the mouth uses an approximate
rhythm. Review the close-up against the Arcade portrait before approval.

### Artistic review (CINE-02c)

The four panels in longshot-validation-arcade.png show the enlarged Arcade
portrait, embedded facial texture, CINE-02b and CINE-02c at six seconds.
The original portrait is 248 pixels square. Use it for identity and silhouette.

* The same rig in colour and clay at frames 0, 40, 89 and 167 shows a
  continuous neck below the jaw. The high collar differs from the Arcade outfit.
* Frames 29 through 34 and 116 through 121 show both blinks closing and
  reopening. The gaze is still more rigid than in the source.
* Inspect every third frame from 57 through 111 in validation-lips.png.
  Six individual teeth replace the straight strip. The last material pass
  ties the inner lip shadow to mouth opening. The red corner highlight is
  absent in these samples. Vowels still share similar silhouettes.

The eye and collar sheets precede the final lip-only shader adjustment.
The clay movie uses identical geometry. No audio synchronisation was tested.
Next vary the crown bundles and gaze, then compare rounded and open vowels
at frames 74 and 89. Full artistic approval remains open.

## Earlier tactical prototype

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

### Sleeveless close-up and shoulder art

The latest Godot films in the longshot-closeup preview folder are
longshot-arcade.mp4 and longshot-arcade-clay.mp4. For the colour pass
include cinematics/materials/longshot_ink.svg as a raw file in the project.
The GLB contains the shoulder coordinates. Godot applies the original ink
drawing to the right arm using the second UV layer. The full design is
an interpretation of the part visible in the small Arcade portrait.
The Blender preview alone does not reproduce the runtime skin shader.

### Copper sweep v26

The Longshot generator owns the copper palette. The scalp supplies the
root positions, with bridges across the crown and a longer loose lock at
the temple. Preserve the Depth vertex colour on the five joined meshes.
It controls the exposure of the sheltered strands. Inspect the result in
Godot using longshot-dialogue-v26.mp4 and longshot-dialogue-v26-clay.mp4.
The silhouette still reads as individual thick locks at very close range.

## Revue du débardeur en mouvement, version 206

Le portrait Arcade `agent_male_49.png` présente une maille violette
discrète sous un harnais sombre. Dans la prise 183, les côtes de la
bordure continuaient sur tout le torse. Le matériau des pièces
`Neck knit` et `Undersuit` de Longshot utilise désormais une maille
plus fine avec un second grain en biais. La bordure et ses coutures
gardent leur relief. La scène de dialogue et l'acteur tactique appellent
tous deux `Human.dress` ou sa méthode héritée. Le maillage reste inchangé.

Dans la pose à 1/24 s, le contraste moyen entre les pixels distants
de trois colonnes au centre du torse passe de 13,46 à 2,73 sur 255.
Il reste à 8,94 sur le col. Le test GPU
`test_longshot_jersey_is_finer_than_neck_binding` contrôle également
le détail résiduel à un pixel. Ces mesures décrivent la maille,
sans valider la silhouette ni les mouvements de parole.

Dans `E:/CyberCity2085-3d-runtime/previews/longshot-closeup`,
`jersey206.png` montre les captures avant et après. Les vidéos
`longshot206hd-color.mp4` et `longshot206hd-clay.mp4` utilisent la même
scène à 1920 × 1080 et 24 images/s. Le contrôle natif du hall est dans
`../arrival-jersey-206/results.csv`. Revoir le volume du harnais sur
les côtés, la forme des cheveux et la transition des lèvres sur les voyelles.

Le montage `cast206.mp4` reprend l'ordre de la revue 205 et remplace les
deux sources de Longshot. Les 840 images décodées de `cast-dialogue206.mp4`
correspondent aux sources selon `dialogue206-frames.csv`. Les deux montages
précèdent la correction anatomique des épaules.

## Transition entre épaule et bras, version 207

Le générateur Blender prolonge les fibres centrales du deltoïde des deux
côtés. L'écart entre les rayons mesurés à 55 et 85 mm passe de 4,896 mm
à 4,126 mm au premier essai, puis à 3,794 mm après le second export.
Le seuil de 4 mm reste inchangé. Le test vérifie aussi la décroissance
sur sept sections jusqu'à 130 mm. Les rayons en mm sur chaque bras sont
85,947, 84,387, 82,153, 78,980, 76,320, 73,714 et 68,628.

Blender 4.5.9 a rouvert `Longshot.blend` dans le dossier `longshot-studio`
du runtime. Le corps éditable contient 53 514 sommets et la texture du
visage est intégrée. Le GLB de la copie de rendu et celui du dépôt ont
la même empreinte SHA-256, `a90154c749f0b923537a60bde3fc2125c12b808d3b087a6c9bf336c48d273708`.
Le changement de contour reste subtil sur `arm207.png`. Les échantillons
couleur et sans textures conservent le relief de l'épaule. Le tatouage
reste lisible dans le rendu couleur.

La revue synchronisée `cast207.mp4` et le dialogue `cast-dialogue207.mp4`
reprennent les sources de la version 205 avec `longshot207hd-color.mp4`
et `longshot207hd-clay.mp4`. Les 840 images du dialogue correspondent
aux cinq prises couleur. Voir `dialogue207-frames.csv` et les réserves
de la [revue 205](reports/cinematic_cast_205.md) pour les autres agents.
Le hall a été rejoué avec le nouveau corps dans `../arrival-shoulder-207`.

## Dialogue et sangles, version 208

La réplique muette « J’ai encore son canal ouvert » suit une courbe
continue d'ouverture et d'arrondi. La forme Blender `Labial` fait
remonter et reculer la lèvre inférieure pendant le « v ». Le maximum
est à l'image 105 sur 168. Les six incisives reçoivent une ombre
graduelle qui dépend de l'ouverture. Une première déformation trop
localisée pinçait la lèvre sur « son ». La compression est désormais
répartie sur toute sa largeur. Le geste reste à comparer à une voix
enregistrée et l'arrondi du « ou » paraît encore discret.

Les quatre rangées de surpiqûres sous les boucles du harnais forment
un seul maillage de 1 440 sommets dans `Longshot.blend`. La forme
`Labial` et le portrait intégré sont présents à la réouverture.
L'empreinte SHA-256 du GLB de travail et de sa copie de rendu est
`2c0b12a14fe1b8abe95925f8302f474002967da4fc88eb3b46fe4c5aa06b589e`.

Dans le dossier des prises, `longshot208chd-color.mp4` et
`longshot208chd-clay.mp4` sont les versions retenues en 1080p.
`longshot208-compare.mp4` juxtapose la version 207 à gauche et la
nouvelle prise à droite. Les planches `mouth208c.png` et `detail208c.png`
montrent l'articulation, dont les images 81, 82, 100, 101, 104 et 105.
Le retour tactique est consigné dans `../arrival-voice-208/results.csv`.

### v266 - Group review first

From E:/CyberCity2085-3d-runtime/previews/longshot-closeup use cast266.mp4 as input.
Run from the repo: python -m tools.cut_studio_dialogue --review-sheet
<path/to/cast266.mp4> <new.png> (one line). group266.png took 0.88 s
from the existing reel. Each row shows Arcade, poses 24/81/131 and clay.
Review the five rows together, then canal266.mp4 for motion. Render only
changed agents. This check cannot approve motion or detect stale sources.

Longshot.blend reopened with 307 meshes and 14 keys. New temple lock,
hair lighting and rounded vowels limited to lips to avoid beard creases.
longshot266.mp4 and longshot266clay.mp4 are silent 1080p24, 168 frames
each. See arcade266.png, changes266.png, study266-1.mp4 and cuts266.png.
All 840 source frames checked in cast-dialogue266.mp4. Shoulders still
square. Group inspection leaves 2/5 accepted looks, 0/9 tasks complete.
GPU pytest test_studio_cast and test_studio_native_cast with -k
'longshot or reviewed_studio_closeup or native_studio_cast' gave 59 passes,
2 failures, 310 deselected. Inspected bridge-266.png and lobby-266.png.
Repositioned crops for equipped camera without changing quality thresholds.
Both passed on targeted rerun. test_studio_dialogue_edit 6 passed plus
test_review_sheet passed separately with CYBERCITY_STUDIO_REEL_DIR set.
No skips in selected tests. Full suite and live campaign not run.
Arrival-gpu-48/overview.jpg (lowercase arrival) shows the eight prior
REWORK maps with starter gear. Background smears, flat props and trainyard
hair contrast still need review. 0/122 intros approved. Next check shared
arm animation across the team before individual lighting refinements.
