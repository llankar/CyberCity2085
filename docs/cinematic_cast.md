# Arcade cast close-ups

**Costume direction from v226.** Cover the torso and arms of every human
up to the neckline and down to the cuffs in dialogue, map arrivals and
tactical combat. Keep the original Arcade portraits as identity references.
Carry Longshot's arm motif onto the sleeve as embroidery.

**Mandatory art direction.** Aim for BG3-level finish across the whole
body, including clothing textures and armour for all five original agents.
Review anatomy, hand poses, weight and drape, contact shadows, hardware,
seams and material response in motion at both camera distances. Require a
rendered comparison before signing off each agent.

**Recruit goal v423.** Local checkpoints only. Keep saves, lab files and licensed sources outside Git. Earlier publication history follows.
The first twenty groups ended at 75a5fe1a0, dabc50d72, f718c2853, 94f6c1ae8, 718afb682, 54446199d, 820a602ef, 3e9082a79, 2cf6c612a, 156f89d48, b16006c24, acec31d8a, 58d9ffb9c, 662f13d52, 3bd0e56a8, 869f45629, 50adcff10, 6a5450e21, ef1499543 and 6c9416a9b.

The five named tactical appearances in game/combat/godot_bridge.py match the
five characters in the current roster. tests/test_studio_cast.py calls
portrait_path_for_character with the same name, role and sex fields. Saved
games remain independent of the standalone scenes. Source portraits are under
assets/ui/portraits. The reference quality is expressive RPG dialogue.

| Agent | Arcade reference | Study | Artistic review |
| --- | --- | --- | --- |
| Longshot | agent_male_49.png | IN_PROGRESS | See [portrait review](longshot_closeup.md). Hair, gaze and vowel shapes remain open. |
| Wraith-7 | robot_66.png | IN_PROGRESS | Segmented helmet, alternating violet and steel, hot pink optics, amber reactor. Check optical bloom, wear and the chest silhouette against the reference. |
| Rook | agent_male_14.png | IN_PROGRESS | Red swept hair, close shave, cheek and neck markings, green jacket. |
| Oracle | agent_male_16.png | IN_PROGRESS | Dark cropped hair, beard, facial scar and high olive collar with yellow accents. |
| Null | agent_female_06.png | IN_PROGRESS | Asymmetric silver hair, gold hoops, cheek markings and black jacket with yellow webbing. |

## Reproduce

The shared Godot stage handles lighting, subtitles, camera setup and captures.
Each character controls its own animation. Wraith-7 uses a helmet pivot above
the neck rings and separate mandible travel. The pulse follows a silent reply
to Longshot. The editable file is Wraith-7.blend in the output directory.
Use a fresh output directory to keep manual Blender edits.

```powershell
$blender = 'E:/CyberCity2085-3d-runtime/longshot-studio/blender-4.5.9-windows-x64/blender.exe'
& $blender -b --factory-startup --python-exit-code 1 --python experiments/2d_to_3d/wraith_studio.py -- E:/CyberCity2085-3d-runtime/studio-cast
& 'E:/Godot/Godot_v4.6.3/Godot_v4.6.3-stable_win64_console.exe' --path godot/combat_missions_ui --fixed-fps 24 --quit-after 168 res://scenes/wraith_studio.tscn
python -m pytest -q tests/test_studio_cast.py tests/test_longshot_studio.py tests/test_longshot_closeup.py
```

Append `-- --clay` for the neutral material pass. For 1080p follow the
[isolated recording setup](longshot_closeup.md) with wraith_studio.tscn.
Keep the shared studio_stage.gd in the scripts folder. Compare the first
frame, scan, transmission and settling pose against the colour and clay
recordings. Inspect the neck through the turn and verify subtitle contrast
against the reactor. Static checks do not establish artistic approval.

## Rook

The derived face texture uses the Arcade portrait as a frontal projection reference. The armature, skin masks and facial controls live in studio_human.py. Use the same Blender command as Longshot with rook_studio.py and the directory containing base.obj. The output is Rook.blend. Render rook_studio.tscn and check the cheek marking, chest opening and chain during the turn. The hair bundles and jacket fit remain under review.

## Oracle and Null

Use the Longshot rebuild procedure with oracle_studio.py or null_studio.py.
Each generator needs studio_human.py and studio_outerwear.py on disk beside it.
Oracle.blend and Null.blend are written alongside base.obj. The matching
Godot scenes are oracle_studio.tscn and null_studio.tscn. The two portrait
textures were derived from the corresponding Arcade references in neutral
light. Their eye lines, mouth positions and jaw shapes are fitted separately.

## Clothing and armour

Run `python experiments/2d_to_3d/studio_materials.py` from the repository root
with NumPy, SciPy and Pillow to rebuild the four 1024 square material maps.
The PNG channels store brightness, roughness, height and wear in linear space.
The alpha channel drives scuffs. It never controls transparency. The Godot
loader reads the PNG data directly and generates mipmaps. Include the whole
cinematics/materials directory in isolated captures and runtime packaging.

The knit, twill and hide are sampled on the original garment UVs. Oracle's
olive oilskin uses twill, while the other human jackets use hide. Null and
Longshot also have painted alloy panels. Wraith uses a three-axis projection
in each rigid part's local coordinates. The shared shader derives surface
relief from the height channel. These finishes are applied at Godot runtime.
Blender files retain editable geometry, base colours and portrait textures.
Inspect the shoulder seams and surface highlights in movement for each model.

## Active goal extension requested on 2026-12-15

The scope below is part of the active cinematic goal. It remains mandatory
after the five close-ups. The historical Combat Visual audit remains archived.

1. CINE-TACTICAL. Use the finished detailed models for the five agents in
   every tactical combat where they appear. Preserve the deployed character,
   animation, facing, visibility, selection, movement and combat events.
   Validate the regular campaign and other supported battle entry points.
   Record the actual models instantiated on the battlefield. A studio bust
   alone cannot substitute for a complete animated combat character.
2. CINE-INTRO. After tactical integration, play an in-engine introduction
   for every map showing a deployed agent arriving with their existing
   equipment already drawn and ready on screen. Use the map's own terrain,
   entrance and lighting. Keep the opening separate from player actions.
   Verify the shot, animation, camera transition and return to the same
   playable state for every map identity, including shared sets.

The [map inventory](cinematic_maps.csv) comes from the same resolver as
the campaign. Refresh with `python -m tools.cinematic_map_inventory`.
The current catalogue has 122 logical maps (77 city, 45 wasteland) backed
by 92 distinct resolved GLB paths. Resolution only verifies presence.
Runtime loading, tactical character selection and artistic review of intros
must be tracked independently for each map. No intro has been approved yet.

## CINE-TACTICAL | First full-body review

Run Godot with the combat project and scene
`res://scenes/studio_tactical_review.tscn`, then pass
`-- --catalogue=E:/CyberCity2085-3d-runtime/current-catalogue --clip=Walk --quarter --capture=E:/CyberCity2085-3d-runtime/previews/longshot-closeup/quarter-Walk.png`.
Omit `--quarter` for the front view. Without capture the test samples nine
poses from each of 37 catalogue clips, checks rigid bone frames, preserved
joint lengths, knee motion and bound garment textures.

The review instantiates native battlefield actors in an isolated viewport.
The adapter reuses portrait materials, keeps the head connected, transfers
joint directions and derives a forward stride from the scanned actors'
walk clock. Blender now includes gloves, boot uppers, straps and soles.
Inspected rig-Idle.png, rig-Walk.png and quarter-Walk.png in the same folder.
Rook's green jacket breaks at the waist and the prop misses the hand.
Hip seams and foot contact still need work. Longshot's old gear was baked
into the hidden mesh. No live replacement until these issues are corrected.
Wraith-7 needs a separate mechanical rig. No battle, intro, packaged build
or final artistic acceptance is inferred from this review.

### Ground contact and first arrival pose

All four editable humans now have 17 joints. Independent ankles articulate
inside the boots. A two-segment leg solve uses the existing distance clock.
The headless check samples both feet at 33 instants on each walk, including
the loop boundary. It checks virtual sole and heel points in rig space
against the ground and a stationary support phase (tolerance 0.002).
The other 33 clips still receive nine samples each. These checks cover
429 poses. Actual map contact and transitions remain unverified.

Reproduce the quarter view with the preceding command, adding
`--sample=0.1 --arrival` and changing the output to `entry-Walk.png`.
Rook alone switches to the entrance pose. The rigid props now follow a
studio palm anchor. The legacy skinned duplicate is hidden. The original
visibility is restored after the shot. Compare `step0-Walk.png` and
`step0.75-Walk.png` (omit arrival and set the corresponding sample).
The green coat now continues to the hips. Its lower panel still separates
slightly and the fingers need work. These are studio captures, with no
live map or battle changes. Existing MP4 closeups predate the ankles.

### Wraith-7 full chassis

The same editable Blender scene now includes a segmented waist, four
limbs, articulated feet, and brushed alloy on the armour. The cinematic
and tactical versions share the optical and alloy materials. The review
loads all five bodies. Mechanical motion follows 13 catalogue joints.
The five actors share the stance solver. The robot contributes eight
clips and 96 samples including the 33 walk phases. Across all agents
the checks cover 45 clips and 525 poses. They do not grade performance
or artistic continuity. The isolated review has no terrain or fog.

Inspected five-Idle.png, five-Walk.png and wraith-full-rig.png in the
preview directory. The waist now connects to the chest. The head and
shoulders remain framed in the dialogue shot. Reproduce the group walk
with --quarter --arrival --clip=Walk --sample=0.1. In that early study only Rook used the
provisional arrival pose. Next verify native selection and visibility,
retain equipment on scanned actors and inspect the other actions.

### Native tactical integration

The shared Godot battlefield now installs studio bodies on named player
units with the matching role and catalogue model. The catalogue retains
its animation player. Studio materials use a separate depth prepass
variant with colour priority above the map fog. Picking uses the new
meshes. Token visibility remains authoritative.

Run `python -m pytest -q tests/test_studio_native_cast.py`. This builds
temporary handoffs from a fresh squad. Police Records and Ruined Downtown
loaded the five agents. Each passed texture, fog priority, centre hit,
hide/show, quarter-cell movement, facing and idle return checks.
For a rendered capture use Godot with the combat project and
`--script res://tests/studio_native_cast.gd -- <handoff.json> <capture.png>`.
Reviewed native.png and waste.png in the preview directory at increased
zoom. Map visibility and health bars were visible. A control handoff with
renamed recruits kept the catalogue bodies.

Open issues include missing integrated props on scanned bodies (especially
Longshot), remaining actions and camera angles, 120 more maps, the packaged
build and all intros. The dummy renderer logged a null material at teardown
also with legacy models only. GPU tests reported a controller warning and
an ObjectDB shutdown warning. No script or shader errors in the two runs.

### Arrival camera study

Use the native mission test handoffs and run Godot with the combat
project and `--script res://tests/studio_arrival_review.gd -- <handoff.json> <prefix>`.
The separate camera shares the battlefield world. Rook moves along a
reachable straight approach, stopping before a boundary wall. The test
samples 0.54, 2.1 and 3.7 seconds then checks squad data, actor transform
and mission processing on return. Police Records needed a lateral view
to clear the wall. Ruined Downtown needed the opposite angle to keep the
map edge out of the centre. Both studies remain provisional. The rigid
prop looks incomplete, fingers are open and some background edges remain
visible. Standard missions do not launch the study yet.

### Full-body tailoring pass

Rebuilt all four human Blender files and GLBs. The rest-pose cloth bake
casts twelve short rays per vertex. Godot uses the exported colour channel
to shade contacts. Body colour channels carry skin detail coordinates and
local neck shading. Rook has an entirely new jacket wrap, collar underlap,
pockets, zipper, badges and shoulder panels. Reviewed the closeup and the
Police Records walk. Compare rook-tailoring-comparison.png (before on the
left), rook-tailored.png and tailored-Walk.png in the preview directory.
Shoulder seams still show overlap. Fingers, the handheld prop, the hair
boundary, other agents' coats and armour and refreshed movies remain open.
The 64 tests verify specific features, including actual colour attributes
on the GLB meshes. They cannot establish artistic parity.

### Rook deployment playback

New interactive native missions launched via --handoff or a campaign
session play the 4.2 second arrival when a deployed studio agent has a path.
The resume branch returns first. Reduced motion bypasses the opening.
Escape or accept skips the shot. The scene uses a dedicated viewport,
shares terrain and lights, suspends mission processing and restores hidden
visuals, equipment, actor transform and animation. The skin and the
outer glove now both receive the same Curl morph during arrival.

Run the tests in tests/test_studio_native_cast.py. The playback script uses
--review-arrival to exercise the interactive branch headlessly. It checks
the squad, enemies, framing, processing, actor transform and visibility.
Police Records completed in 101 frames at 24 fps. Ruined Downtown returned
in 11 frames after Escape. The reduced motion case bypassed the shot.
The GPU preview rook-police-records.mp4 includes the tactical return.
Six samples reviewed in rook-insertion-review.png. This recording predates
the background viewport optimisation. Ruined Downtown was sampled again
after that change. Real snapshot recovery and the packaged game remain
untested here. Hair boundary, shoulder overlap, hand contact, occasional
map edges and the remaining map and deployment combinations stay open.

### Arrival coverage at 718afb682

Run `python -m tools.verify_studio_arrivals E:/CyberCity2085-3d-runtime/previews/arrival-matrix-02 --workers 3`
with the native catalogue and Godot 4.6.3. The audit creates fresh test
handoffs. Only map selection is forced. The review flag activates playback
in headless mode. Compare results.csv to [the inventory](cinematic_maps.csv).

[All 122 logical maps](cinematic_arrival_checks.csv) loaded their expected
92 distinct GLBs. Each reported all five named studio models with their
flat bodies disabled, a deployed lead moving and returning to play after 101 frames
at 24 fps. This samples one initial squad per map. Camera clearance,
lighting, continued combat, alternative deployments and packaged operation
need separate tests. Artistic acceptance remains open on every map.

### Rook close-up and shoulder revision

In the longshot-closeup preview folder compare rook-saddle.mp4 and
rook-saddle-clay.mp4 at frames 7, 68 and 151 in rook-saddle-review.png.
The initial profile showed an overhanging rear fringe and stretched
shoulder grain. The new hair follows a projected scalp. Measured distances
on the jacket panels carry the texture over the shoulder and collar.
The press studs, trim and necklace links are geometry. Both films are
seven seconds at 24 fps. The angular hairline, skin below the jaw and
sleeve overlap still need refinement against agent_male_14.png.
The separate three-frame Neon Market Alley GPU trial revealed a black
map edge behind the actor. The technical matrix predates this model.
Godot reported a gamepad calibration warning during GPU capture.

### Inward arrival camera and moving cutaway

The initial Neon Market Alley shot showed the outside of the level.
The camera now tracks on the outer side of the route, looking inward.
Nine samples check visibility at leg and head height before playback.
Any intervening cutaway group stays hidden until the return to play.
The native playback test checks the camera side throughout the shot.

GPU review at 0.54, 2.1 and 3.7 seconds covered Neon Market Alley,
Police Records and Ruined Downtown. In the first map the exact background
colour (1,3,6) occupied 28.312%, 35.201% and 49.260% of the original
PNG frames. The revised samples measured 0.069%, 0% and 0.102%.
Compare saddle- and edge- PNG files in the longshot-closeup folder.
The revised Police Records framing also clears the front desk.
The final six-sample neon-review.png includes the restored UI.
Gamepad initialization reported an SDL device error on GPU runs.
The actor still holds the last step, small edge slivers remain and
floor textures look soft in close-up. No final art approvals.
Repeat the full matrix with this camera after the next model changes.

### Longshot sleeveless vest

Compared agent_male_49 with the initial longshot-materials shot.
The updated model has a mulberry jersey, continuous shoulder straps,
six front plates, side bands, bound armholes and reworked deltoids.
See longshot-vest-review.png at frames 7, 68 and 151 in colour and clay.
The earlier jagged armhole is gone. The new cut is also visible in
vest-final-Walk.png. A single tactical pose does not establish full
motion coverage. The side view shows hair ends standing away from
the back of the head. Skin, arm markings and harness contact remain open.

### Longshot hair and skin review

The surface projection shared with Rook removes the projecting rear hair
ends. A separate Rook rebuild matched both GLB chunks. Longshot's ink
is a new interpretation of the small right shoulder motif. The portrait,
earlier shot and new shot at 0.6 seconds appear left to right in
longshot-arcade-comparison.png. Frames 7, 68 and 151 were inspected in
colour and clay. arcade-Walk.png shows the right arm in tactical motion.
The brows and gaze remain stiff, the crest is too regular, the original
back detail is missing and the ink needs finer lines. GPU capture still
reports an SDL gamepad initialization issue. No packaged test yet.

### Oracle and Null coat fitting

The previous two spherical shoulder caps and separate floating insignia
used the same cut. The new coat panels meet at the back and the lapel
starts on the zipper. Oracle has an olive weather flap and sewn rank.
Null has a quilted front and two stepped shoulder guards. See the
weather-Walk.png group and null-weather.png and oracle-weather.png
in the longshot-closeup folder. The three-quarter view shows that the
necklace still disappears into the shoulder and the hair roots remain
conspicuous. Review the collar and straps through the entire turn.

### Weather coat dialogue review

For Null and Oracle the -weather-identity.png sheets compare the Arcade
portrait with 0.6 s and 5.5 s. Review frames 7, 68 and 151 against clay in
-weather-review.png. The hair now wraps around the skull and the necklace
continues over the shoulder. The inner brow still collapses into the lid
during the blink in null-weather-eyes.png (17,18,19,21) and
oracle-weather-eyes.png (30,31,32,34). The roots and fringe still look
too regular. The SDL gamepad message persists during GPU captures.
No packaged verification or final approvals.

### Human eye motion and portrait comparison

The original blink lowered the inner brow and stretched the brow hairs
over the eyelid. Narrowing the affected band near the tear duct preserves
the brow. The eye meshes share coordinates centred on the iris. The skin
shader blends nearby skin from each low-brow portrait over the moving lid.

Review cast-dialogue-v2.png in the longshot-closeup folder. Each row has
the Arcade portrait, the full shot at 1.65 seconds and the neutral geometry
at the same point. The 28 second silent review reel cast-dialogue-v2.mp4
joins Null, Oracle, Longshot and Rook in that order. Each has a separate
-dialogue-v2.mp4. For clay use -gaze-clay.mp4 for Oracle and Null and
-dialogue-v2-clay.mp4 for Longshot and Rook. The -dialogue-v2-blinks.png
sheets show two frames before, the closest frame and three frames after
each scheduled blink. Reviewed all ten at 24 fps. The new regression
checks sparse GLB blink deltas and both iris and pupil UV ranges.
The first test implementation assumed dense morphs and was corrected.
Old Rook and Longshot GLBs failed the brow check during regeneration.

The crease on Oracle remains dark. The glints are stylised, a slight
lid line persists on Rook and hair still reads as bundles. Wraith-7,
packaged operation and the full tactical matrix on the new models remain
outside this check. There are no final artistic approvals.

### Wraith-7 articulated armour

The shoulder guards belong to ArmL and ArmR, leaving the collar cable bundles on the chassis. The neck inner column bridges the ring stack. The first GPU frame exposed the visor backing through both cheeks. Recessing it removed the two triangular patches at 5.5 s. The Walk still in wraith2-Walk.png records the shoulder pass before the final visor and cable adjustment. Mechanical proportions and finish remain in review.

### Five-agent comparison, second pass

Wraith uses five shared finishes per instance. The tactical test checks one shader substitution and the metallic and roughness values from Blender for each panel. Two native missions passed. The studio adds amber spill around the core and pink light at the visor. The three paired frames in wraith-dialogue-v2-review.png show the chin, cables and pauldrons during the turn. The optics still appear flatter than robot_66. The silent 35-second cast-five-v2.mp4 reel contains Null, Oracle, Longshot, Wraith-7 and Rook. The matching PNG compares each actor at 1.65 s with Arcade and untextured geometry. Human hair still reads as sculpted sections. No final art approvals.

### Entry stop in double support

The remaining distance determines the phase, ending at half a cycle. The test checks the actual FootL and FootR joint heights within 5 mm in rig space after 3.35 s and the final actor position. Neon Market and Police Records passed playback, Ruined Downtown passed skip. Six GPU frames of Neon Market in rook-landing-v2.png show torso and framing during the stop. Feet leave the frame during the push-in. The 122-row historical matrix predates this check. Remote batch seven verified at 820a602ef.

### Solo entries

The shot considers deployed studio agents with a usable path. Longshot, Oracle and Null now have the same continuous hand and glove deformation as Rook. Wraith uses a rigid arm and taller camera rig. Their catalogue bodies do not export separate hand props. The shot temporarily instances the shared visual from the samurai catalogue and frees it on return, including skip. This is a cinematic stand-in and does not reflect individual loadouts. Inventory and campaign data stay unchanged. Solo Neon Market Alley frames at 0.54, 2.1 and 3.7 seconds are in solo-arrivals.png. The corrected robot camera keeps the helmet in frame but reveals the set edge at lower left. The four-target Longshot export assertion failed after adding Curl. The updated exact five-target assertion and all four paired glove checks passed.

### Map-specific lead selection

Use the map key hash to start cycling through deployed slots. Skip hidden, unavailable or blocked performers. No campaign randomness is consumed. For the standard five-agent handoff the second matrix selected Rook 32 times, Oracle 28, Null 23, Longshot 20 and Wraith-7 19. All 122 logs matched the 92 expected GLBs with cast, playback and return. The CSV records each lead. Wraith uses a tighter starting frame before the camera moves back relative to his height. Compare reframe-solo-wraith-7.png against the earlier solo-arrivals.png. This matrix predates the next facial revision and has no visual signoffs.

### Speaking poses, third pass

The Speak deformation now carries the chin down and slightly back with the lower lip. The upper teeth stay on the skull. The first cavity surface crossed the skin on Null and Rook. The final curvature varies with facial width and the recess uses a vertex colour gradient. Oral surfaces no longer receive fabric lighting. The four body meshes pass the chin movement and upper face checks. Compare dialogue-v2-lips.png and dialogue-v3-lips.png at rest and during two syllables. Each character has paired seven-second 1080p renderings with and without textures. The four updated Blender projects contain their portrait image. Timing remains authored against subtitles, without recorded dialogue.

### Longshot eye contact and fourth reel

Lift the gaze against the head dip and converge both eyes near 1.48 m. The first study hid the catchlights. The second keeps them visible at 1.65 and 5.5 seconds. The regression samples convergence and the angular step in every frame. The 35 s silent cast-five-v4.mp4 compiles Null and Oracle v3, Longshot v4, Wraith-7 v2 and Rook v3. Its comparison sheet uses the corresponding clay clips and actual portrait files. Longshot still has a broad shoulder silhouette, and the human hair silhouettes need breakup. No final art signoff.

### Ground coverage at the outer row

At 3e9082a79 the complete suite passed 100 tests and 13 subtests. The eighth batch was published and its remote tip verified. In three GPU samples per map, Apartment Block showed an empty wedge along the near edge. The revised camera turns further into the stage, lifts its target and tightens the field of view near a parallel boundary. The regression intersects both lower corner rays with the floor throughout the 101-frame Apartment Block arrival. The new GPU samples in apartment-comparison.png remove the wedge at all three times. In five-locations.png the other rows show Holo Square, Riot Square, Billboard Avenue and Data Vault. Holo Square reveals a distant horizon gap. Riot Square shows a stretched foreground surface and one ObjectDB warning on renderer exit. Gamepad setup warnings also appeared during GPU capture. No scene is artistically signed off.

### Tactical cutaways and horizon

The Riot Square floor contains a radial smear where the west north building stands. The tactical camera hid the building before the shot. The intro now starts from the complete set, applies its own cutaway sweep and restores prior visibility at the end. No environment file changes. The taller closing camera keeps the top corners over ground on Holo Square. The border test caught an intermediate regression on Apartment Block. After restoring the separate outer-row adjustment, all three cases pass. The four rows of district-comparison.png show before and after frames of Holo Square and Riot Square. The revised scenes keep the facades visible, though the walls are still plain at close range.

### GPU arrival gallery

Run `python -m tools.capture_studio_arrivals E:/CyberCity2085-3d-runtime/previews/arrival-matrix-02 E:/CyberCity2085-3d-runtime/previews/arrival-gpu-03 --workers 3` to sample poses at 0.54, 2.10 and 3.70 seconds. Each strip is a downsample of three 1080p GPU frames. The offline index filters by lead or map. The original run at c02091ce rendered 122 strips with matching leads and restored state. A subsequent one-map run verified temporary output replacement. The 366 frames were inspected in groups. The worst visible voids occurred on Tech Market and Emergency Medbay. Street 02 looks dark, the clinic and shelter show dark floor trim and multiple maps have stretched patches beneath props. SDL gamepad initialization failed in each run, no shader or script failures. These are samples, not continuous playback approvals.

### Revue des angles en bord de carte

`E:/CyberCity2085-3d-runtime/previews/arrival-gallery/index.html` regroupe 116 bandes de la passe 03 et six de la passe 04. Les six cartes reprises couvrent les deux angles critiques, deux sols sombres, Apartment Block et Neon Market Alley. Emergency Medbay choisit Longshot sur trois cases au lieu de Rook sur une. Les vues montrent encore des raccords de sol et des surfaces uniformes. Les alertes SDL concernent la manette. Les 122 parcours passent le controle du plan de sol avec `--headless --path godot/combat_missions_ui --script res://tests/studio_camera_routes.gd -- E:/CyberCity2085-3d-runtime/previews/arrival-gallery`. Ce test ignore les occultations par les objets. Aucune validation artistique finale.

### Rook v6, storm collar

The raised stand and its separate turned binding use measured UV distances and the existing hide texture. The 68 stitches share one skinned mesh. The paired 1080p renders under E:/CyberCity2085-3d-runtime/previews/longshot-closeup are rook-dialogue-v6.mp4 and rook-dialogue-v6-clay.mp4. Compare frame 68 with Arcade in rook-v6-arcade.png and with v3 in rook-collar-comparison.png. Frames 7, 68 and 151 show the volume during the turn. The shoulder cap still reads as a rigid dome and the lining near the clavicle needs more coverage. The arrival gallery predates this model.

### Rook v7, sleeve roots

The collar lining stays bound to Chest while both sleeve caps and their trim follow the corresponding upper arm. The new test reads actual glTF skin influences. Under E:/CyberCity2085-3d-runtime/previews/longshot-closeup, rook-v7-arcade.png compares Arcade with v6, v7 and v7 clay. The v7 videos have 168 frames each. The walking samples in rook-v7-walk.png at phases 0.05, 0.31, 0.55 and 0.81 show dark pinches at the elbows. The shoulder folds look too even. Final art review remains open.

### Rook v8, articulated sleeves

The new sleeve follows a curved section through the elbow. Both cuffs remain attached to their own forearm. The first prototype exposed a sharp edge at the shoulder. The revised sleeve tapers under the cap. Under E:/CyberCity2085-3d-runtime/previews/longshot-closeup, rook-sleeves-comparison.png shows v7 above v8, rook-v8-walk.png samples four walking phases, and rook-v8-arcade.png shows Arcade, v6, v8 and untextured v8. The two v8 videos are seven seconds each. The prior elbow pinches disappeared in the sampled views. No full motion approval. SDL reported a controller calibration error during capture.

Reproduce the sleeve view with the project Godot executable and the following arguments.

```text
--path godot/combat_missions_ui --quit-after 100 res://scenes/studio_tactical_review.tscn -- --catalogue=E:/CyberCity2085-3d-runtime/current-catalogue --capture=E:/CyberCity2085-3d-runtime/previews/longshot-closeup/rook-sleeves.png --clip=Walk --sample=0.05 --tailoring=rook
```

### Rook v9, copper sweep

The fringe grows directly from the scalp in 19 families of curls. Blender samples the surrounding locks around each strand ring and stores a visibility factor in the mesh. The shader softens this factor to preserve the copper highlights. The head binding and visibility range are checked in the exported GLB. Under E:/CyberCity2085-3d-runtime/previews/longshot-closeup compare Arcade, v8, v9 and clay in rook-v9-arcade.png. Sampled views at frames 7, 68 and 151 in rook-dialogue-v9-review.png still show stiff tips near the temple. Full motion approval remains open.

### Follow-through at arrival

A human head and neck ease toward the camera side as the feet stop. The helmet pivots later, with a shorter mechanical correction. The playback test now measures head motion between double support and the fade. Under E:/CyberCity2085-3d-runtime/previews/longshot-closeup, rook-v9-arrival.mp4 and wraith-scan.mp4 cover Data Vault and Control Center. Frames 70, 81 and 92 show the turn in the corresponding scan images. The robot prop remains close to the left edge, the ground is blurry and the human temple shows a change in skin detail. SDL reported a controller setup error. Neither shot is approved as final.

### Gaze and expression during approach

The four human leads blink at 2.64 seconds, shift both eyes from 2.74 to 2.88 seconds and turn their heads after 2.94 seconds. The expression helper restores both eye bones, eyelids, brow and shader override, including an initially unset parameter. The playback probe checks normal completion, early Escape and Rook interrupted at frame 72. Wraith uses the helmet pivot alone. The 720p movie writer preview was superseded by E:/CyberCity2085-3d-runtime/previews/longshot-closeup/rook-glance-hd.mp4 recorded via the 1080p viewport. See rook-eyes.png for frames 60, 62, 63, 65, 69 and 78. The temple still looks too flat compared with the textured face. The 122-map gallery predates these changes.

### Human profiles and skin v10

Run Godot with `--path godot/combat_missions_ui --resolution 1280x720 --script res://tests/studio_profiles.gd -- OUTPUT_DIRECTORY` using an existing directory. Both sides use a fixed lens, light positions, head angle and eyelid opening. UV2.y now carries rest depth on the head, keeping grain on the temple as the actor turns. The shoulder tattoo retains its own UVs. Short Blender visibility rays shade the ear cavities. Three jaw strips use low-frequency colour from each individual portrait. Null keeps the unmodified hairless jaw.

Under E:/CyberCity2085-3d-runtime/previews/longshot-closeup, detail-final2.png compares Rook and Longshot with the earlier projection. profiles-final2/faces.jpg includes both sides of all four heads. The Data Vault capture rook-skin-hd.mp4 completed 101 frames and restored gameplay. The v10 reel cast-five-v10.mp4 combines four new seven-second 1080p renders with the existing Wraith v2 clip. The contact sheet samples frames 12, 76 and 153 of each. Wraith and all underlying body shapes are unchanged. Existing untextured references remain applicable. The hairline on the temples and stiff framing locks on Null need more work. GPU runs reported SDL controller initialization errors. The review was sampled and no artistic sign-off is claimed.

### Null v12, moving fringe

The side part now follows the head surface and the lower strands use an editable Sway shape key. The 17-bone rig remains unchanged. Godot animates the weight after the head turn and with the walking cycle. The test checks exported root displacements and verifies a changing weight over 33 walk samples. A lighter silver palette and extra fine strands above the part followed the first render.

Under E:/CyberCity2085-3d-runtime/previews/longshot-closeup, null-v12-arcade.png compares Arcade with v10, v12 and clay at frame 132. null-turn-v12.png samples frames 11, 20, 27, 35, 42 and 54. Both v12 clips contain 168 frames. cast-five-v12.mp4 replaces Null in the v10 selection and retains the other four clips. The short side still has a distinct hairline. No final art approval.

### Oracle and Null v15

The sleeves now follow the elbow with distinct cuffs and forearm panels. Hip vertices previously followed an arm on the backs of the jackets. Reviewed four views at eight Walk phases per agent with `--tailoring=null --cycle` or `--tailoring=oracle --cycle` on studio_tactical_review. The visible breakthrough is gone in these samples. See tailoring-comparison.png (baseline left), tailoring-14-15.png and the v15 dialogue and clay contact sheets. The shoulder line remains rigid and Oracle's weave is too regular.

### Oracle v16

The new canvas stores brightness, roughness, height and wear. Oracle's cotton lining and straps retain their original materials. The first crease mask looked cracked, so the final mask interrupts the lines in oiled regions. Compare identical Walk poses in oilskin-v16.png (v15 above v16). Dialogue v16 uses the same geometry as the v15 clay film.

### Human hands v17

RelaxL and RelaxR are independent controls on skin and gloves. Arrival displaces the right rest pose and restores it afterwards. Tight crops previously dropped cuffs but retained buttons. Compare hand-margin.png using --tailoring=oracle --hands --clip=Walk --sample=0.20. The adjusted swing separates the rear hand from the coat in the sampled three-quarter views at 0.69 (hand-four.png and hand-swing.png). Longshot still has a stepped glove edge. The 35 second cast-five-v17.mp4 includes four new human renders and Wraith v2. Reviewed three frames per dialogue.

### Wrist fitting and cast review v18

The Longshot glove opening had a visible step. Each new cuff follows 48 radial samples of the underlying forearm along 21 sections with independent binding, piping and trim. Check wrists-guard.png and longshot-hands-v18.png using --tailoring=longshot --hands --cycle with Walk. The wrist edge stays covered in the sampled views. Neon Market Alley ran with five agents and returned control after 101 frames. See longshot-market-v18.mp4. The bright rectangular scenery and pavement still distract from the actor.

The 35 second cast-five-v18.mp4 uses Rook, Oracle and Null v17, Longshot v18 and Wraith v2. Each has a matching seven second clay render. In arcade-five-v18.png compare Arcade, shaded and clay at frame 132. Rook needs a less rigid lapel, Oracle needs compressed collar folds, Null needs asymmetric shoulder hardware, Longshot needs shaped harness straps and Wraith needs layered chest and face panels. No artistic sign-off yet. The earlier 122-map run predates these exports. Other deployments and the packaged campaign remain unverified. Eleven five-commit pushes verified through b16006c24.

### Longshot v21

Compare harness-18-21.png at the same Walk phase. Each frame has a planar bevelled metal rim, bridge and rolled webbing fixed to the chest. Shoulder padding follows the sculpt. An asymmetric clasp and dark mounts sit under the front plates. Review of longshot20Walk.png revealed exposed skin below the rear collar and the front crop showed a strap crossing the lining. The new lining spans collar to back and turns inside the shoulder strap. See nape-20-21.png and longshot21Walk.png (eight phases from four angles). Reviewed longshot-dialogue-v21-review.png and longshot-v21-arcade.png. The two 1080p films each contain 168 frames. Side bands still look stiff.

### Oracle v26 and paired review

The inside of the collar is now padded along the actual surface normals. The binding connects both shells, the knit sits higher and the end of the zip tucks underneath. The back view exposed skin beside the collar. The final storm flap narrows underneath the straps. Compare napes.png, left to right, and oracle26Walk.png (eight phases from four angles). The separate 168-frame dialogue and clay movies were sampled at frames 7, 68 and 151. See tailoring-arcade-v26.png for Arcade, previous render, current render and clay. The collar now covers the shoulder opening. The silhouette and chest straps still lack the asymmetry in the portrait. The 35 second cast-five-v26.mp4 combines Rook v17, Oracle v26, Null v17, Longshot v21 and Wraith v2. No final art approvals. The six-file suite ran during the rear panel changes, followed by 33 focused tests with the final exports.

### Null v29

The left side now has a graphite collar guard in three sections and a four-chevron crest fixed to the shoulder shell. Moved the left buckle below the guard and stopped the zipper before its teeth emerge through the leather. Compare null-coat-v29.png at frame 8, earlier export above the new one. Reviewed null29Walk.png, the shaded and clay dialogue sheet and the Arcade comparison. The chain still bends sharply as it crosses the clavicle. No final art approval.

### Rook v37

The lapels follow the same cut as the zipper, with lower vertices following the torso. Shoulder gussets and a rear yoke close gaps seen in the first close-up and rear Walk pass. Moved the lining beneath the leather and separated fabric end caps from metal studs to restore batching. See rook-coat-v37.png at frame 140, rook-back-v37.png, rook37Walk.png and rook-v37-arcade.png. The necklace still appears discontinuous at the left shoulder. Reviewed three poses per character in cast-five-v37.mp4, containing Rook v37, Oracle v26, Null v29, Longshot v21 and Wraith v2. Further character and map review remains open.

### Wraith-7 v7

The helmet carries the orbital rims and the lower cheek tiles follow the jaw. Added a layered chest with a twelve-piece bezel. The optical slit and reactor use separate UV projections for luminous gradients. Frames 30, 34, 37, 46, 49 and 52 in wraith-transitions-v7.png show the dimming and jaw movement. Compare wraith-v7-arcade.png and the shaded and clay films. Command Deck returned to combat with all five actors after 101 frames. Arm and abdomen shapes are still blocky. Cast v38 replaces the robot in v37. Twelfth five-commit push verified through acec31d8a.

### Wraith-7 v8

The new shells taper to the original pivots. Four overlapping wraps support the split abdominal plates. Compare wraith-arms-before-after.png at the same Walk pose with --tailoring=wraith-7 --clip=Walk --sample=0.05 --quarter in studio_tactical_review.tscn. Omit --quarter for the front. At v39 the motion cycle review camera still required a human rig. Reviewed the front, side, six Command Deck frames and three shaded and clay close-up pairs. Command Deck returned after 101 frames with five actors present. Shoulder and pelvis silhouettes remain angular and the purple finish looks mottled. Cast v39 runs 840 frames at 24 fps. No artistic sign-off.

### Rook v38

The knit now extends to the waist with side tension folds, a turned binding and batched stitching. The chain rests on the sculpt with even link spacing. Compare frames 7 and 19 in rook-knit-v38.png, previous version on the left. The curved cut across the chest is gone. Reviewed 32 Walk samples and three dialogue pairs in colour and clay. Both videos contain 168 frames at 1080p. The shoulders remain high and the collar stiff in profile compared with agent_male_14. The necklace still bends tightly over the clavicle. Cast v40 contains 840 frames. No final art approval.

### Null v31

The shared necklace solver follows the sculpt and holds the bail at the sternum. Rook exported byte-identically after extraction. Null uses finer gold links. Compare frames 7 and 34 in null-knit-v31.png with v29 on the left. The sharp angle on the clavicle has softened. The knit extends to the waist. The quilting thread follows the valleys between padded diamonds and uses one skinned draw surface. See null-quilt-v31.png before and after the padding change. Reviewed 32 Walk samples and three dialogue and clay pairs. Small dark marks near the upper sleeve and stiff fringe remain. Each dialogue is 168 frames at 1080p. Cast v41 is 840 frames. No final art approval.

### Null v32

The yellow diagnostic overlay in null-seam-v32.png identifies the dark spots as the leather welt crossing the sleeve. The right view shows the correction with --tailoring=null --quarter --clip=Walk --sample=0.05. The turned edge bends with the sleeve and uses hide instead of the armour finish. Reviewed 32 Walk samples and six frames of the head turn. The fringe still moves as a group and the hairline looks too regular. Billboard Avenue returned to combat after 101 frames with Null leading all five actors. Cast v42 is 840 frames at 1080p. No final art approval.

### Null v39

Fine hair at the temples and a curved fringe follow the Arcade side part. Grouping by motion and material keeps static hair free of blend shapes. The outer strands peak at frame 30 after the main fringe at 27 in the 24 fps scene. Run Godot headless with --script res://tests/studio_fringe.gd to check. The tactical walk uses a separate phase offset. The GLB shrank from 58,393,852 to 51,702,584 bytes. Reviewed both profiles, six turning poses, the portrait and three colour and clay pairs. The part still has visible parallel bands, and the rear chain needs a closer look in profile. Both movies are 168 frames at 1080p. Cast v43 is 840 frames. Thirteenth push verified at 58d9ffb9c. No final art approval.

### Null v41

Question lifts one brow, Focus contracts the brow and cheek, and Spread widens the corners of the mouth for the last vowel. The glance interrupts the line during the pause. The first spread test exposed motion across the lip centre. The correction pins the middle and tapers the commissures. Reviewed nine poses, three clay comparisons and matched crops 46, 76 and 111. null-compare-v41.mp4 pairs v39 on the left with v41 on the right. Run Godot headless with --script res://tests/studio_question.gd to sample all 168 poses. The timing follows the written line, without recorded speech. Both films are 1080p and the cast v44 montage runs 35 s. No final art approval.

### Elevated Freeway and Null's glance

Null uses Focus during the approach and restores its starting value on return and skip. The two grey bands were building trim with rooftop atlas caps. Only the original two-material dividers on city_exterior_elevated_freeway receive the jointed metal shader. The test checks two instances and zero on Billboard Avenue. The v42 intro returned after 101 frames and reported all five actors. The expression is subtle at this distance. Crops at 62, 69, 76 and 85 expose an orange patch in the hair at steep angles. No art approval yet.

### Null v42 and undercut shading

The GLB stores the crown at V=0, so the former fade put warm stubble on top. Corrected the shared fade and added 116 strands to cover the exposed part on Null. Compare freeway-focus.png with freeway-focus-v43.png at frames 62, 69, 76 and 85. Elevated Freeway v43 reported all five actors and returned after frame 101. Hair highlights remain strong. The Null GLB is 52,313,168 bytes. Re-rendered Rook v39 and Oracle v27 in colour and retained their unchanged clay footage. Null v42 is newly rendered in both modes. Cast v45 is 840 frames at 1080p. No final art approval.

### Tactical highlights and silver hair

Compared Elevated Freeway, Riot Square, Data Vault and Holo Square at 3.7s. The tactical shader controls the combined highlights of sun and fill. With 4x MSAA, Null's crown sample at (821,233) covering 100 by 60 pixels went from 19.32% to 0.30% luminance at least 240. The opt-in GPU test checks this shot and the silver hue. Inspected frames 62, 69, 76 and 85 of null-freeway-v44.mp4. Oracle still has an opening between raised locks. Longshot needs more surface detail on his shoulders.

### Longshot v22 upper body

Shaped both deltoids in the diagonal rest pose before fitting the vest. The exported mesh test measures taper and the change in depth along both arms. Skin now uses a second grain scale in rest space below the neck. Discarded the first noisy pass after checking Riot Square. Compared the tattoo and armholes in longshot-arms-v22.png, then frames 7, 68 and 151 in colour and clay and the male_49 portrait. The collar still sits low against the reference and the bent elbow needs further work. Fourteenth group pushed and verified at 662f13d52.

### Longshot v23 collar

Rejected a tall trial with loose ends. The lapels now turn under the harness with a continuous binding and twin inset seams. Tested the throat opening and shared rear seam in the exported GLB. Reviewed 8 walk poses from four angles, the comparison to male_49 and paired colour and clay frames at 7, 68 and 151. No visible detachment on those samples. The torso is still more frontal and broader than the Arcade portrait. Check elbow flexion in the map introduction. Cast v46 runs 35 s at 24 fps.

### Oracle v28 crown

Added a sweep across the central part. The Holo Square shot at 3.7 seconds showed 56 blue pixels inside the crown, 54 after a first trial and zero after raising the curve. The GPU test samples the same area with the mission camera and checks return to combat. Reviewed frames 7, 68 and 151 in colour and clay and compared to male_16. The hood and front fastening are still simpler than the portrait. The sample does not rule out smaller gaps from other angles.

### Longshot v24 forearm deformation

Weighted the elbow across the bent arm, then rebuilt the proximal forearm and cut the glove opening inside each wrist guard. The first trial exposed two glove fragments. Verified the new cut on frames 70, 77, 85 and 92 of Riot Square and checked the walk from four angles. The mesh checks measure both elbow blends and both glove ends. Playback returned after 101 frames with all five agents present. The elbow crease remains pronounced, and other combat animations need review.

### Oracle v29 rain collar

Raised the nape, brought the throat edges in and joined the two front shells with stitched tape. Reduced the sharpness of the first folds after comparing two turns at 1080p. Reviewed collar movement at 1.3 and 5.5 seconds, eight walk poses from four angles, Holo Square and paired colour and clay frames. The fastenings and wear pattern on the front are still simpler than male_16. The GPU-enabled selection covered all studio cast tests, native loading, both closing-frame samples and Holo Square playback. Eighteen other playback cases were not rerun. No final art approvals.

### Oracle v30 harness

Rebuilt the asymmetric sleeve and badge tab from male_16. The seal uses an original pair of chevrons. Wear in the canvas texture now lightens exposed areas and modulates roughness. Reviewed the upper chest at 1.3 seconds, colour and clay frames, Holo Square and 32 walking views. The new test checks both sides and the seal footprint against the exported tab. The arcade coat has more surface wear and a darker collar. Fifteenth push verified at 3bd0e56a8.

### Wraith-7 v9 chassis rails

Shortened the old mantle and fitted inclined housings over the cable looms. The Godot collar test projects the animated head vertices and eight groups of collar parts onto two separating axes. The smallest measured gap was 22.18 mm across all 168 poses. This is a conservative lower bound for these parts in the dialogue only. Reviewed Apartment Block, colour and clay frames and robot_66. The helmet crown still looks flat in elevated views. Cast v51 includes Oracle v30 and Wraith v9.

### Wraith-7 v10 helmet

The crown continues over the skull with two arched shells, dorsal vents and a grille on either side. Blender mesh overlap checks verified contact between the new pieces and their supports. Rechecked 22.18 mm separation in dialogue, colour and clay views, and 101 frames on Apartment Block. The robot's borrowed scene prop is almost buried in the gauntlet, most evident in the side view at frame 24. This blocks artistic acceptance.

### Wraith-7 arrival pose

The human-sized accessory was almost entirely obscured by the robot palm in profile. Reframed the attachment in the robot pose and carried the gait through the wrist. The playback probe measures bounds relative to the moving palm and rejects a buried or detached prop. Bounds alone do not prove finger contact. Inspected both camera angles, including close crops. The fingers still look like four rods. This is the shared cinematic prop, not equipment-specific art.

### Wraith-7 v11 hands

Replaced the four straight rods with staggered fingers, folded tips, opposed thumb and a shield with three raised ridges. Both hands follow the forearm with fixed finger poses. Blender overlap checks confirmed mesh contact on eight groups per hand. Reviewed Command Deck and Apartment Block at three times and a 101-frame Apartment Block recording. The new fingers are outside the framing of the dialogue. Use wraith-hands-v11.png for the two detailed camera angles. The cinematic accessory is still shared, and clips on other maps require verification. The 1080p montage v53 runs 35 seconds. No final art approvals.

### Wraith-7 v12 mechanical hands

Each digit bends at two pivots. The thumb has a separate hinge. Both hands follow the Walk and Idle time, with the right hand held still during the arrival. The review scene now accepts --cycle --tailoring=wraith-7 --clip=Walk --capture=PATH.png for eight samples from four angles. Row three shows the left hand. Blender contact checks covered both extremes, and 33 Godot samples checked restoration after the arrival flag was cleared. Command Deck returned to combat after 101 frames. Six other clips still use a fixed fist. Sixteenth publication verified at 869f45629.

### Post-arrival selection on 122 maps

Run `python -m tools.verify_studio_arrivals E:/CyberCity2085-3d-runtime/previews/arrival-matrix-05 --workers 4` with Godot 4.6.3 and the native catalogue. The [updated inventory](cinematic_arrival_checks.csv) matches all 122 map keys and 92 expected GLBs. Leads were Rook 31, Oracle 28, Null 23, Longshot 21 and Wraith-7 19. After playback in the same scene the probe reframed the squad, checked picking at each body centre, verified hiding and material priority, simulated a quarter-cell stride and restored Idle. The 610 checks use one five-agent deployment per map. This headless run preceded the boot and knee finish revision. No campaign save was opened. Full turns and artistic approval remain open.

### Lower garment materials

Run the tactical review with --cycle --legs --tailoring=rook --clip=Walk --capture=PATH.png and the native catalogue. The left column of legs-rook-compare.png shows the previous twill knee patches and glossy straps. The right shows waxed pleats and a moulded rubber material shared by the straps and soles. The new packed map comes from studio_materials.py. Rook, Longshot, Oracle and Null each passed 18 material assignments. Checked 8 poses at four angles per human. The SDL controller calibration warning persisted. A dark patch remains below the lowest strap on the lifted boot. Trousers and boot shapes still look too similar between agents. No finished art approvals.

### Cuff fit on four humans

The trouser shell previously covered the entire foot. A dark triangle appeared on the instep at the first Walk sample. Cutting the cloth inside the shaft resolved it in matched GPU captures on all four humans. The undersuit now stops inside the waistband. The GLB checks measure the lowest vertex separately on each leg and the undersuit waist. Compare boot-rook-lining.png, boot-null-lining.png, boot-oracle-lining.png and boot-longshot-hem.png in longshot-closeup. Walk was sampled at eight phases from four angles. The controller warning persisted. Other actions remain unreviewed.

### Rook riding guards

Matched the lapel leather and sleeve braid on two shin-bound guards. Removed the original buckle after spotting overlap with the outer stud. Blender BVH verified that each guard touches two straps, both bindings and both orange braids at rest. Compare boot-rook-spat.png and 32 phases and angles in legs-rook-spat.png. The frontal group frame cast-v54-Walk.png shows white clipping on the robot thigh and feet. The SDL controller calibration warning persists. No campaign or artistic sign-off.

### Wraith-7 battlefield reflections

Front Walk at phase 0.1 exposed flat white footprints and a lost violet thigh panel. Adjusted the tactical robot finish only. The first trial still produced 3077 pixels with luma >= 240 in the foot crop. The second brought both crops to zero from 4746 on the thigh and 3080 on the feet. See wraith-satin.png for the paired views. Run test_wraith_walking_armour_exposure with CYBERCITY_TEST_STUDIO_GPU=1 for the 2000 x 800 frame. The native cast test checks the override on all seven coatings. Checked three GPU frames from Apartment Block and return. SDL reported a controller calibration issue. The shoulder hardware is still bright. Review darker scenes separately. The seventeenth push reached 50adcff10.

### Cover pose and return to idle

CoverStudy folded three agents' arms behind the torso and barely lowered Wraith-7. The detailed models now solve the leg angles with planted feet, lower the pelvis and turn the shoulders. The robot bends at both articulated knees. Compared the same 55% clip phase in cover-five-comparison.png and checked the front view. Two mirrored human poses share the same movement timing.

In a Police Records handoff Longshot stayed at pelvis height 0.406 after returning to Idle. Resetting the catalogue skeleton when leaving cover restored 0.817. Recovery from the studio pose runs over 0.3 seconds. Studio checks sample 33 times per agent. Two native missions exercised the token action, held end frame and seven recovery steps per agent. The existing 122-map results precede this cover test.

Run Godot with --script res://tests/studio_native_cast.gd -- HANDOFF.json OUTPUT.png --show-cover to capture the same five agents standing and crouched after movement. Reviewed Police Records in 1080p. The headless dummy renderer reported a null material after NATIVE_CAST_PASS. The GPU run produced no such error but SDL failed controller calibration. Other actions and full-turn gameplay remain open.

### Impact from cover and standing recovery

A hit previously released the crouch. Preserve the current bend, react through the torso, neck and arms, and resume the held stance when defend is active. Standing impact keeps both human soles planted. Rook's original translation track lowered his whole rig by around 10 cm despite local foot contact. The native test now checks the world position of both feet against the actor origin, as well as blinking or hinge closure, head travel and the restored clip. It samples 32 times per agent per posture on Police Records and Ruined Downtown. The two maps use test handoffs. This does not verify a campaign turn.

Render studio_tactical_review.tscn at fixed 24 fps with --catalogue=PATH --quarter --impact-reel --capture=PREFIX to produce 84 PNGs. The 1080p review impact-five-04.mp4 synchronizes the five hit clips over 20 frames. Compared the standing and lowered quarter views and checked frames 11/12, 35/36, 55/56 and recovery. No abrupt translation remained on Rook. The robot still shifts slightly when settling into cover. The review was silent. SDL reported a controller error, and the standalone dummy renderer still reported a null material on teardown. Four MP4s retained after decode verification, 187757427 bytes of intermediate PNGs removed.

### Wraith-7 cover entry

At quarter and three-quarter idle phases, starting cover displaced the helmet and chassis by 10.08 and 10.11 mm respectively. Preserve six local transforms from the breathing pose and blend into the crouch. The review now samples all 13 pivots at four entry phases with 1 mm and .002 rad tolerances. Between frames 11 and 12 of impact-five-05.mp4 the count of robot pixels changing by over 30 levels in the source PNGs dropped from 8196 to zero. Verified all 84 encoded frames before removing 46881322 bytes of intermediate PNGs. SDL still reported controller calibration failure.

### Contact during falls

Rebuilt Longshot and Rook after restricting hip influences to the pelvis and spine. Blend the donor fall into a resting pose, with the ground determined from shoe and coat samples. Wraith uses his own heel and chassis. Run the tactical review with --clip=Death --sample=1 --floor-review --sweep --capture=PATH.png and --catalogue=PATH. The GPU check samples the bottom of the visible silhouette 41 times at 400 px/m per actor. Peak error reached 8 px in motion and 1 px at rest. This measures the lowest visible point only. In floor-comparison5.png the reference on the left has a cropped robot, the right uses horizontal recentering at the same scale. Reviewed front and quarter frames at 40 and 50 percent. Smooth outsole needs work. SDL reported a controller calibration issue.

### Boot contact surfaces

The sole used the garment projection, which collapses a horizontal surface to a line in UV space. Project the underside across both axes. Eighteen bevelled rubber lugs per foot share the previous ground plane, with the outsole recessed by 5 mm. The runtime verifies 20 lower garment parts per human. The export tests check attachment, ground and texture extent. Compare boot-pair5.png at phase 0.4 with the same frontal camera. The two --legs --tailoring views also show all four actors. The new GPU sweep measured at most 8 pixels of contact error in motion and 1 pixel at rest across 205 samples. Controller calibration still logged an SDL error. The trousers share a conspicuous repeated weave and need another close review. The previous five commits were published up to 6a5450e21.

### Leg grain and field pocket

Unrolled each leg in Blender with an inside seam. The grain follows the leg and a filtered dye layer removes the former magnified zigzag. The new flap, tab and seams share the outer thigh bone. Inspected the same Rook Walk pose at 0.28 with --quarter --legs --tailoring=rook and the wider cast. Capture 32 samples per person with --legs --cycle --tailoring=NAME --capture=PATH.png and --clip=Walk for Rook and Oracle or --clip=CoverStudy for Longshot and Null. Later cover samples hold the same pose. Reviewed three frames and verified return on Data Vault, Holo Square, Billboard Avenue and Riot Square. SDL logged gamepad errors. There is a black area on the ground behind Rook in Data Vault. The controls were synthetic handoffs, not campaign saves.

### Arrival shadow and return to the tactical camera

On Data Vault at 0.54 s, a 53 by 50 pixel patch of pavement averaged 0 under Rook and 33 without him. Capping the directional shadow opacity at 0.4 during the shot raised the first value to 24. Restore the authored setting before the tactical render resumes. Use studio_arrival_review.gd with HANDOFF PREFIX --clean-plate --return-frame to capture the identical frame without the agent and the restored combat UI. Inspected both and checked the camera, directional light values, actor and squad. The new GPU test samples the ground and compares the intro and combat frames. Verified Rook, Oracle and Null GPU tests and all 19 selected headless return cases. The SDL controller warning remains. The Data Vault recording is a silent H.264 proof from a synthetic handoff at 24 fps. Inspected frames 0, 3, 7, 12, 43, 69, 73, 80, 92, 95, 98 and 100 including the return. Verified all 101 frames decode before removing 255473237 bytes of source PNGs. The other maps still need a full artistic review.

### Wraith-7 shoulder contour

Taper the fixed thorax towards the waist and keep the overlapping side plates and looms on the chassis. The articulated shoulder guards, hatches and cap vents follow the arm. Apartment Block at 3.7 seconds exposed a crescent of axle through the upper shoulder face. Shortened the two axles and verified the glTF vertices against the chamfer in arm space. Compare wraith-cap-pair.png at the same camera pose. Checked the three map frames and return. The flat coating on top of the shoulders remains conspicuous. SDL reported a controller warning.

### Wraith-7 v14 and cast v54

Generate Wraith-7.blend with wraith_studio.py as before. Save the editable bevel stacks before evaluating the glTF meshes. Group the contact bake by rigid parent. Red stores short-range visibility and green marks bevel faces on 561 non-emissive meshes. Three emitters remain unmodified. The new metal response is enabled on Wraith in the cinematic and tactical shaders. Apartment Block views show the top guard and stepped collar under the map light. SDL reported a controller issue.

The first offset on the new camera arc missed the backdrop by 8.88 mm. After repositioning it, the four rays over 168 poses clear the backdrop edges by at least 67.06 mm. Helmet clearance to the collar planes is 22.18 mm. Checked color and clay renders at frames 7, 68 and 151. The reference sheet compares robot_66, v11, v14 and clay at frame 18. Both silent 1080p videos decode to 168 frames at 24 fps. Cast v54 reuses the four existing human closeups and replaces the final clip. Verified 840 decoded frames, 35 seconds, and inspected the adjacent frames at all four cuts. No full campaign or package run in this batch.

### Wraith-7 v15 listening gesture

Editable palm pivots and telescoping sleeves let Wraith raise a hand to the receiver and lower it while following a signal. The first pose missed by 20 mm. Godot samples all 168 frames. On frames 45 through 75 the fingertip stays 0.753 to 0.756 mm from the receiver envelope. Minimum sleeve and shoulder clearances were 1.42 and 5.60 mm. These envelope checks do not prove full mesh clearance. Inspected the approach and release, Arcade comparison, four cuts in montage v55 and three Apartment Block stills. The core crowds the subtitle. Human bodies and clothing still require separate review.

### Lower-body tailoring v56

Arcade portraits end at the torso. The four lower outfits extend the visible palette by interpretation. Longshot has a crossed lace tongue, Rook retains his green spats, Oracle has a high alloy plate and Null a narrow zipped gaiter. Thigh insets follow the outer cloth via ray casts. Godot checks the material maps and shader flags on both sides. Four editable Blender projects and their tactical GLBs were rebuilt. Compare the earlier outfits above the new ones in tailoring-v56-comparison.png. Inspect leg-cycle56-<agent>.png for eight phases of Walk at four angles per person. No obvious detachment in these samples. Toe boxes, knees and rear silhouettes remain similar. The shared stance also limits character differentiation. No new map-wide or packaged validation in this pass.

### Wraith-7 v16 subtitle contrast

The chest light passed directly under the first word in frame 50. A soft gradient behind the label fades in and out over 160 ms on each side of the line. The Godot gesture test also checks the cue for all 168 samples. Reviewed encoded frames 50, 72 and 100 side by side with v15, plus all four cuts of cast-five-v56. The montage retains the existing four human close-ups. The films are silent.

### Knee and boot tailoring v58

Four pad cuts and individual toe profiles extend the existing wardrobe. Reversed the winding on the mirrored knee grid and softened the front compression folds after checking v57 at close range. The cap returns into the leather at the rim. Blender detected no skin intersections with boots or toe caps at rest on all eight feet. The mean front normals of the pads point toward the camera on both sides. Inspected Idle and the end of CoverStudy in Godot. This does not certify every intermediate pose. Compare tailoring-v58.png and cover58-legs.png. The three studio suites passed all 152 tests with GPU checks enabled, including the 19 handoff cases. Full campaign and packaged review remain open.

### Individual tactical resting poses v61

Longshot and Null lean on opposite legs. Rook lowers his centre of gravity and raises his gaze. Oracle keeps one hand up. The shoulder position sets the reach of the relaxed elbow. A previous attempt put the hand too close to the coat at cover entry. Preserve the last hip offset into the crouch and solve both feet at their original targets. Arrival staging retains the catalogue pose. The review scene samples 33 phases per human, checking loop closure, hip motion, ankle position and orientation, and continuity at cover entry. Maximum measured ankle error was under 0.001 mm in rig space. Reviewed front and quarter views and sampled the 84-frame transition reel. Walk departure still needs separate review. The standalone display reported a controller calibration warning during capture.

### Tactical first step v62

The regular cycle began with a quarter-cell lead and trailing offset. Start studio actors at mid-stance, use a short first swing and narrow the stance only when each foot is airborne. Blend the upper body from the previous pose. Wraith now rests with both feet level. Arrival playback retains its own distance sampling. The cast review uses 49 distance samples across one cycle. The mission test measures the supporting foot in world space at eight increments over the first quarter cell. Police Records and Ruined Downtown each passed with five agents under both renderers. Maximum measured drift was 0.017 mm. One dummy-renderer material error did not reproduce on GPU. Review the two angles at half speed in first-step-62.mp4. The rear view still shows flat, uniform panels on Wraith. Stopping and turning require separate work.

### Wraith-7 v17 rear armour and floor contact

Editable rear shell panels follow the helmet, chassis, moving shoulders, forearms and pelvis. Reviewed the rear, three-quarter Walk and CoverStudy, the 49-frame rear departure and the dialogue. The initial shoulder and lumbar additions penetrated the floor by up to 26 pixels. Project the rigid support vertices onto the vertical axis during the fall and adjust the shin angle. At 400 pixels per metre the largest residual was two pixels, with zero at the end in both the heel and dorsal regions. The camera checks do not certify every internal intersection. Reviewed colour and clay exports at 168 frames each and four cuts in the silent 840-frame montage v57. SDL reported a controller setup warning during capture.

### End of movement and corners v65

Each route step exposes its neighbours and endpoint for studio actors. Ease the heading across adjoining cells and shorten the right swing before the last stop. Widen the left track while airborne. A separate landing pose avoids restoring a crouch on arrival. Clear unkeyed donor channels when leaving Walk. Movement timing and costs are unchanged. The review clip compares a standing start above a crouched start at 49 samples per cell, slowed to 24 fps. On Police Records and Ruined Downtown, five actors each followed a two-cell right angle with 32 samples per cell. Largest final-quarter support drift was below 0.014 mm at game scale. Maximum heading change was 0.105 radians per sample. These measurements do not certify mid-turn contact or real-time cadence. The standalone Null test used a separate handoff with its required action and stress. SDL reported a controller warning during capture.

### Foot contact through corners v66

On Police Records the previous left support moved up to 0.2714 tile. Resolve that foot relative to the corner bisector, the opposite foot relative to each straight track, and compensate for the offset of the rig pivot. Sample phase from each single-cell leg so that a frame crossing a junction cannot shorten the stride. Tests follow ankle projections and forward reference points 0.18 units away across three support intervals. Peak drift below 0.000034 tile on both GPU missions. The fixed camera sheet shows Rook above Wraith-7 at five samples with map and other units excluded. The support remains aligned. Rook fabric still reads dark. The simulated 30 and 60 Hz steps do not measure display throughput. SDL emitted a controller warning.

### Tactical garment lighting v67

One cool directional light restricted to the actor layer brings out the shoulder volume. Hide it during the introduction and restore on return. On Police Records at the review zoom the sleeve patch went from 37.89 to 57.64 mean luma with standard deviation up from 14.06 to 17.49. The wall sample held at 110.90. Top row of squad67.png is the baseline. Rear and cover review on Ruined Downtown. The Data Vault close-up disclosed a separate overlap confirmed in the material ID pass. SDL reported a controller warning.

### Rook sleeve crown and leather tabs v68

At all three Data Vault samples the sleeve cap (red) broke through the epaulette (blue). Compress the crown by up to 17.5 mm without moving the lower welt. Run individual stitches along both edges and around the end of each tab. The regenerated ID views clear the top of the tabs. Small cap sections remain visible at the lower sleeve junction. The geometry test checks rest heights, not all skinned poses. Reopened the editable file and reviewed colour, clay, Arcade comparison and both sides of the four cuts in the silent montage. Global art approval remains open.

### Coloured flecks at board scale v69

Clamp the input to the cubic rim term before exponentiation. In a frozen Police Records camera, removing the rim and turning off MSAA separately suppressed the speckles. Keep antialiasing and preserve the original highlight at valid angles. Across 16 Idle phases the number of pixel samples with green or blue above red by more than 15 fell from 166 to 5 inside Longshot's crown and from 1 to 0 inside Rook's. The review sheet shows four phases before and after. The test checks the interior only. SDL logged a controller warning.

### Longshot copper sweep v26

Added crown bridges, relaxed the projected arcs and introduced measured strand occlusion. The first shaded pass looked too dark. Adjusted the copper palette in the editable asset and reviewed the new colour and geometry passes alongside Arcade male_49. For 16 identical tactical poses, applying the corrected rim to the new hair reduced green or blue outliers from 265 to zero on Longshot and one to zero on Rook. Exclude the top two rows of the earlier Longshot sample as they catch the wall during the idle motion. The revised test requires zero outliers. The montage is silent and contains 840 frames. Edge locks remain stylised. SDL logged a controller warning.

### Longshot performance v29

Question, Focus, Spread and Press are editable controls. The listening tilt precedes speech and the final corner tension follows it. The lower lip meets the upper lip at rest while retaining the original open pose. On the centre section the measured 0.846 mm opening became 0.204 mm of overlap and the full opening stayed at 8.567 mm. Compare29 shows v26 above v29. Reviewed samples in colour and clay, Arcade male_49 and four cuts. Silent footage cannot establish audio sync. The first Gaze run caught a conflict in frame 56. The corrected curves passed across 168 poses. SDL logged a controller warning.

### Rest pose and speech v72

All four human exports share the same rest seam and opening at the centre. Reopened the editable scenes. Inspected lips72.png with v70 above v72 at frame 130 and release72.png during speech. The thin line across the centre has gone. A green glint remains near the corner of Rook's mouth. The silent 35 second compilation uses Rook v41, Oracle v31, Null v43, Longshot v29 and Wraith v17. Separate colour and clay MP4 files and portrait comparisons remain available. Longshot-side-by-side72.mp4 compares v26 and v29. The two test selections jointly cover the three studio modules, including the 20 mission returns. GPU captures reported the SDL gamepad warning.

### Dialogue v73 and wardrobe review

Rook gives a short order and softens his gaze. Oracle pauses and looks aside before the last phrase. Both editable meshes now include local brow and lip controls and six shaded incisors. The inner lip caught green light on Rook. The two measured crops fell from 27 and 28 green pixels to zero. The corners still look dark in some poses. Four human colour and clay pairs each measured 168 frames at 1920x1080. The silent 35 second edit retains Wraith v17. Reviewed all four Arcade comparisons, the cuts and the standing cast. Lower body panels and Wraith legs still need work. No new artistic approvals.

### Wraith-7 lower armour v74

Rebuilt the leg shells with tapered sections, a central break, raised metal ribs and distinct patella and toe guards. Preserved the sole plane at -64 mm relative to the foot pivot. Compared the standing model before and after, then inspected the front walk pose at 10 percent. The thigh and foot exposure windows now contain 1214 and 2448 mid-bright pixels. The thigh passes by a narrow margin. No adjustment to the test threshold. The v73 dialogue edit predates this leg pass. The pelvis remains angular. Continue the BG3 quality target for whole bodies and wardrobe across all five agents.

### Human tailoring v75

Rebuilt the four editable human actors and GLBs. Slanted openings blend from pelvis to thigh, with waxed canvas welts, hide binding and thread in the costume palette. Shortened the first Rook dart where it crossed the thigh inset and adapted the cut to each panel width. Generated four views at eight walk phases per actor, sampled the front views and inspected Oracle from both sides. In cast-tailoring75.png each adjacent pair shows before and after at the same stride. Rook and Oracle above, Null and Longshot below. At phase 7/8 in each CoverStudy sheet, the rising thigh obscures the front hem from the side. Review jacket deformation at the hip before approval. The outer field pocket remains visible on the right. No new approval of cinematic or map coverage.

### Coat compression v77

An editable CoverFold on each human coat follows the stance blend. It gathers the shell and trim over the thighs and leaves the back down. The first Oracle pass exposed too much lining. Reduced lift and excluded sleeve vertices after detecting shared mesh names. Compared profile, front and reverse angles at 7/8 of CoverStudy. The hem is visible above the thigh on all four profiles, with a strip of shirt visible below. Hip contour still angular. Each pair in cast-fold77.png shows old then new, Rook and Oracle above Null and Longshot. No map approval implied.

### Release from cover v79

Run studio_tactical_review.tscn with --catalogue=<catalogue> --tailoring=oracle --legs --cycle --clip=CoverStudy --release --capture=<output.png>. The 4 by 8 sheet samples the 300 ms rise after a hit in cover, with automatic driver updates disabled while sampling. The rig test also measures 13 fold weights per human. Compared the first 480 by 480 front tile at rest in v75 and v77, mean absolute error below 0.00002 per channel on the 0-255 scale. Fully crouched and release start tiles matched exactly. The last idle pose advances by 300 ms and differs slightly from the initial standing pose. Viewed the side progression for all four. This does not cover every map.

### Hip bend v82

The rear of each trouser leg now shares motion with the pelvis over a longer arc. In a rear sample between 67 and 72 cm the mean influence of the thigh dropped from 99 percent to 81-82 percent. Kept the narrow front crease after the v81 experiment exposed bright specks beside the undershirt. Reviewed profiles, rear view and front of Oracle. In cast-hips82.png each pair is old then new, Rook and Oracle above Null and Longshot. Small sharp folds persist at the top of the thigh and behind the knee. The 23rd five-commit publication was verified at 4010798bc.

### Native cast and distribution checks after v82

Run python -m tools.verify_studio_arrivals E:/CyberCity2085-3d-runtime/previews/arrival-matrix-06 --workers 3. All 122 keys and 92 distinct models matched the resolver. Every log recorded 101 playback frames and a return to the same scene. Counted 610 movement returns, 3660 turn and stop cases, 610 cover returns, 1220 impacts and 488 human coat recoveries. Maximum measured planted foot drift was 0.000029 world units rounded up. The CSV matches the existing inventory byte for byte. All art entries remain NOT VERIFIED. One standard five-agent deployment per map.

Set CYBERCITY_PACKAGE_GODOT to the standalone Windows 4.6.3 executable and run python -m pytest -q tests/test_release_packaging.py. The new test stages Police Records, the release actors, portraits, Godot runtime files and two QA probes in a temporary directory on E. The bridge generates its own relative map path with frozen resolution enabled. The initial assertion incorrectly expected an absolute path in the renderer log. Fixed the test to check the relative path and the installed base directory. Audio disabled. This did not build a Windows installer or open a player save.

### Current cast review v83

All five Godot scene renders used byte-identical copies of the game GLBs. SHA256 prefixes in edit order are 1F6E3312F095, D1F7CD591FB9, 20D276447E0E, A1C417672A6B and 51D6498CA633. Rook v44, Oracle v34, Null v45, Longshot v31 and Wraith v18 each have a 168 frame colour and clay movie at 1920x1080 and 24 fps. The silent subtitled edit cast-five-v83.mp4 decodes to 840 frames in 35 seconds. Reviewed three sample frames in both passes per actor and adjacent cut frames. The Arcade, shaded and clay sheet arcade-five-v83.png uses frame 132 for humans and 18 for Wraith. Human hip edits are outside the closeup. Mouth corner shadows persist in lips83.png. Oracle needs a more folded collar, Longshot needs shaped shoulder hardware and Wraith needs a more layered upper silhouette. Gamepad initialization warnings during offline capture did not prevent video output. No artistic sign-off. Three studio suites covered 184 passing tests with GPU enabled across two complementary selections, plus 19 passing packaging tests.

### Longshot shoulder hardware v32

Replaced the two flat strips per shoulder with crowned scales and rolled corners. Inset pads, violet details and fasteners follow the existing shoulder arc. Checked frames 7, 57 and 146 against v31 and sampled the clay pass. The bright inserts are deliberately legible in a medium shot and should be checked in brighter maps. New lower body and pose changes are unaffected. The previous map sweep predates these plates.

### Oracle oilskin v36 and current edit v84

Built a bias-cut outer roll, turned seam and stitching over the existing collar. The first v35 render looked inflated, so v36 narrows the roll and breaks its surface with short diagonal creases. The lining at the rear still has a hard edge near the base of the neck. Compare oracle-finish-v36.png and longshot-finish-v32.png at frames 7, 57 and 146. The 7-second wardrobe-v84.mp4 compares both earlier takes on the left with the new ones on the right. Reviewed the four cuts, speech crops, material-free renders and arcade-five-v84.png. The silent subtitled 35-second cast-five-v84.mp4 includes Rook v44, Oracle v36, Null v45, Longshot v32 and Wraith v18. SHA256 prefixes match the game files for Oracle C71386D2EBF3, Longshot B08C7FFB77CE and studio_materials.gd B9348CA859AE.

Viewed Holo Square and Riot Square at 0.54, 2.1 and 3.7 seconds. Both handoffs returned. See arrival84.png for the two final crops. The violet accents read strongly at close range. The ground and garden edges remain distracting in the wide shots. GPU captures reported gamepad initialization warnings. The full 122-map check predates these two clothing revisions and the installed campaign remains unverified.

### Oracle back flap and cast v85

Mesh identification and a hide-only diagnostic isolated the triangle under the jaw to Rain flap back. A first scoop exposed two points behind the collar. The final cut lowers the centre and shifts the top rearwards. Reviewed the front with and without textures and three rear angles. The GPU probe verifies a white marker on the two rear panels from behind before checking for fully white pixels within the 960 by 590 dialogue crop. Reproduction on v36 found 128 affected frames. V37 has zero. This measures visibility from that camera, not arbitrary 3D intersections. Oracle.blend and the game GLB were rebuilt. SHA256 prefix 848036AC1924 matches the rendered GLB. Both 1080p takes decode to 168 frames. Reviewed sample frames and cuts of the silent subtitled v85 edit (840 frames at 24 fps). All other takes remain from v84. Gamepad calibration warnings did not prevent capture. Confirmed the previous 24th push at 5e0a1df27.

### Wraith chest returns and cast edit v86

Built paired violet and palladium plates over dark seals with folded lower edges. Moved the side ribs clear of the rivets after checking an opening frame at native resolution. Rebuilt the editable Blender file and GLB. The geometry test checks chassis attachment, finishes, bezel clearance and depth. The final targeted GPU run passed 13 tests. Reviewed opening, gesture and closing samples in colour and clay and inspected both sides of the four edit points. The silent 35 second edit contains 840 frames at 1080p. The chest still looks cleaner than robot_66. Review paint wear and light in a mission before approving. No final art signoff.
Apartment Block v86 returned to tactical play. The shoulder obscures most of the new chest in three side views. Try a three-quarter view where the corridor permits and check floor glare. See prop-wraith86-strip.png.

### Wraith arrival framing v87

The forward tracking shot arcs around the shoulder as the robot settles. Its final angle depends on lateral clearance. The rear and short corner routes retain their follow shots. A low camera failed the floor projection at frame 77 and the high alternative crossed the side boundary at frame 48. The final height and 25 degree lens passed all four floor rays on every frame of the 19 default Wraith leads. For each handoff in arrival-wraith-87 run studio_arrival_playback.gd headless at fixed 24 FPS with --review-arrival --check-cast --check-border --verify-tactical. The final evidence is in the border logs, not the earlier mixed iteration CSV. All 19 report PLAYBACK_RETURN 101 and NATIVE_CAST_PASS. The Apartment Block GPU test checks both the core and the lower right floor. Compared frame 89 with the previous closing shot and sampled six moments of the 1080p video. The amber core is visible. The floor is bright, and the prop approaches the left edge. Remaining maps have no new artistic signoff.

### Arrival background v88

The temporary travelling camera now samples the opaque scene at mip 1.65 and rolls off highlights before the cast draws. The board camera and map materials are unchanged. Compared Apartment Block at 0.54, 2.1 and 3.7 seconds. At 3.7 s mean RGB intensity in the paving crop (1490,600 to 1750,870) fell from 99.4 to 74.4. The central reactor crop mean stayed 85.0 and the helmet sample stayed 72.6. Individual edge pixels vary. Checked three views each of Maintenance Tunnel, Service Tunnel, Holo Square and Elevated Freeway. Human figures remain readable but the Holo Square walls take too much room. GPU tests including Data Vault shadow and tactical return passed. The staged mission test is headless and covers one map. No new global art approval.

### Human arrival framing v89

Maintain the opening lens through 1.35 s, then raise the aim by 12 cm and settle at 26 degrees by 3.8 s for forward-facing human shots. Camera positions and reverse coverage are preserved. Compared all four human leads on Holo Square, Service Tunnel, Elevated Freeway and Maintenance Tunnel. The closing framing now shows jacket seams, shoulder details and expressions more clearly. The bottom crop cuts through some props after the approach. Reviewed the Oracle arrival at six playback samples including the wall passage. The video has 101 frames at 1080p, with native playback return. A new GPU assertion checks the gold shoulder alongside the existing hair test. Other layouts and complete campaign coverage remain open.

### Rook collar and continuous zipper v90

Built two padded inner panels and braid under the leather roll. Use canvas for the lining, twill for the tape and alloy for the teeth. A crop from v45 revealed the old lower row emerging through the lapels. Removed it and sampled a single track by distance from the hem through the turned edge. Both tapes share the coat fold deformation. Inspected the replacement at frame 7, compared frames 7, 57 and 146 with v44, reviewed the clay samples, Service Tunnel walk, crouch and four cast edit points. The silent v90 reel has 840 frames at 1080p. Rook still needs softer shoulder folds and a check of the short inner facing edge during larger rotations. The 39 passing tests include skin, UV, trim bounds and fold checks. No global art approval.

### Rook articulated leather shoulders v91

ReachL and ReachR move both layers of each shoulder panel while preserving the borders. Elbow direction in chest space drives the folds in dialogue and after tactical pose blending. The first v47 pass produced regular ribbing on the Service Tunnel walk. Shortened two creases and redirected the main fold in v48. Rechecked the approach, crouch, three colour and clay samples and all four edit points of the silent 840 frame reel. The geometry test reads sparse blend shapes and measures signed relief including vertical motion. Godot checks the independent responses through 168 dialogue frames and variation on the first quarter cell of the walk. 42 selected tests and one isolated staged mission passed. The inside shoulder edge still needs review in extreme poses. No global art approval.

### Oilskin and quilted sleeve motion v92

Oracle and Null share the chest-relative elbow driver with Rook. The skinned upper sleeves use different folds for waxed canvas and quilted padding. Keep patches, trim and rigid guards outside the morph. The first quarter views revealed skin under the Oracle flap. Extended the gusset, rolled the sleeve and moved the binding to the outer flap. Enlarging the sleeve alone broke through that flap. Adjusted its clearance and checked both sides of the binding in the GPU regression. Warm pixels in the two test windows dropped from 68 and 191 to zero. This is a local check. Inspected eight Walk phases at four angles per actor. The effect is most visible during the stride and subtle in dialogue. Reviewed colour and clay at three times and the four edit points of the silent 840 frame 1080p reel. The final targeted suite passed 22 tests plus a staged mission. The earlier 97 tests predate the final flap correction. No full campaign or final artistic approval.

### Campaign handoff and camera evidence v93

Run `python -m tools.verify_studio_arrivals <empty-directory> --workers 3`. All 122 logs in arrival-matrix-07 match cinematic_arrival_checks.csv including NOT VERIFIED for art. Each requires ARRIVAL_FLOOR_RAYS 404 for four ground intersections over 101 samples. The 92 distinct native GLBs passed 610 movement and cover returns, 488 coat returns, 1220 impacts and 3660 turn/stop checks. This does not evaluate composition.

With CYBERCITY_PACKAGE_GODOT set and CYBERCITY_TEST_STUDIO_GPU=1, run pytest on tests/test_release_packaging.py -k staged_studio_handoff. Both checks passed. Inspected Police Records frames 16, 82 and 112 on the isolated production project without probes. Bridge Access with five named agents and one support from a read-only save ran in a temporary mission. Reviewed bridge93.mp4 (main scene, 720p, 138 frames including tactical UI) and bridge93hd.mp4 (probe, 1080p, 101 frames). A controller calibration warning was present. Full packaged Arcade launch remains untested.

### Longshot tactical skin v94

The side view stretched the frontal skin grain, and outdoor light amplified the warm tint. Two oblique rest projections now supply the arm detail in the tactical variant. The dialogue shader keeps the original response. On Bridge Access the lit temple and shoulder measured RGB (185,97,61) and (169,102,70). Run test_longshot_bridge_arm_matches_lit_temple with CYBERCITY_TEST_STUDIO_GPU=1. The frame comparison in bridge94-comparison.png shows v93 left, v94 right. The arm is still rounded and the hairline too sharp. The v93 matrix predates this shader adjustment. Rechecked Bridge Access alone in the 1080p playback harness, including 404 corner probes. The controller warning persists.

### Longshot shoulder study v95

The previous spherical cap pinched across the entire upper arm. Tapered the front and back sooner and continued the middle fibres farther down the side in the shared Blender source, scoped to Longshot. The rest-pose test measures the exported profile on both sides. Run pytest on tests/test_longshot_studio.py and tests/test_studio_native_cast.py -k longshot with CYBERCITY_TEST_STUDIO_GPU=1. Inspected 32 samples (Walk at eight phases from four angles), the Bridge Access crop at 3.7 seconds, three dialogue and clay samples and four reel cuts. The vest border stays continuous in these views. The undercut still ends abruptly above the ear. The new reel is 840 frames at 24 fps. No full matrix rerun for this sculpt.

### Longshot undercut and vest v97

Shortened and narrowed the side locks in Blender. Kept the crown and replaced the hard temple border with a filtered scalp gradient. Added a second scale of leather grain and a ribbed nylon finish following panel UVs. Rejected the first dithered preview because the roots formed streaks. The broader suite found a previous profile regression. Moved the deltoid ridge upward until both independent profile checks passed unchanged. Lateral radii at 4.5, 7 and 12 cm now measure 8.18, 8.12 and 6.97 cm.

Run pytest on tests/test_longshot_studio.py tests/test_studio_cast.py tests/test_studio_native_cast.py with CYBERCITY_TEST_STUDIO_GPU=1 and -k 'longshot or material or garment or crown'. The Bridge Access test now checks the temple gradient and lapel in addition to the arm colour. Inspected both sides of fade97.png and vest97.png (old left), 32 walking poses, three colour and clay dialogue pairs, Arcade references and four cuts. Use v35 and reel v97, which supersede the intermediate v34. The top locks remain too regular. Only Bridge Access was re-recorded from the current save with support. The controller warning persists.

### Longshot fringe v98

Changed the crown paths and bound the loose tips to a UV-weighted Blender shape key. Root vertices remain pinned. Dialogue uses a damped response after the head turn and nod. Compared frame 132 against v35. A light strip between layers and then a triangular spot appeared at the wrapped coordinate. Computing distance to the part before interpolation removed the spot in v38. Checked three colour and clay frames, root pinning, Godot motion and the Bridge Access fade. Hair still reads as thick bundles under strong rim light.

### Rook and Oracle short hair motion v99

Loose locks now follow each head turn with a timed response. Each temple uses the complexion and bounce of its actor. The walk check requires movement in all four human rigs over 33 poses each. A preliminary shader default failed compilation and four GPU tests failed. Replaced the expression with literal defaults and regenerated the affected videos. Final test command with CYBERCITY_TEST_STUDIO_GPU=1 was python -m pytest -q tests/test_studio_cast.py tests/test_longshot_studio.py (148 passed). The native handoff suite and matrix were not rerun here.

Reviewed v51 Rook, v42 Oracle, v38 Longshot colour and clay at three points and compared the temple crops, Arcade references and four cuts. Null v46 and Wraith v19 remain in the 35 second compilation. The controller warning persists. Oracle still has overly regular front locks and a warmer temple than the portrait. Final artistic acceptance is open.

### Null lining and Wraith plate finish v100

Null v48 adds inward-facing quilted relief to the actual collar mesh. The hem, cord and guard remain in place. The chain originally stood off the clavicles by a median 4.84 mm. A tapered clearance brought this to 1.62 mm in rest geometry. Inspected frames 7, 30, 65, 100, 135 and 164 and the Elevated Freeway approach. Wraith v20 bakes a stable per-piece seed into blue alongside contact and bevel masks, so secondary scratches and patina remain attached to moving armour. Compared frame 68 and the Apartment Block approach. Both original editable sources rebuilt. Tests sample the lining geometry, chain tangent clearance and grain separation. Run pytest with CYBERCITY_TEST_STUDIO_GPU=1 on test_studio_cast, test_longshot_studio and test_studio_native_cast. All 202 passed across complementary selections. The controller warning persists. Reviewed the five reference rows and all four cuts of the 840-frame reel. Earlier full inventory evidence predates this pass.

### Oracle crown v101-102

Added offset bends, 52 fine tufts and baked strand occlusion to the editable Oracle model. All four human hair exports now require variable exposure in the vertex colour channel. Reviewed Holo Square at three points and compared frame 132 with v42. The first shaded pass looked dense. A short-range cool light in the dialogue scene lifted mean blue by 6.59 levels on a crown patch at 5.5 seconds versus v43. The cheek and jacket sample means changed by less than 0.1 per channel. Inspected colour, clay, the five Arcade comparisons and four cuts. Oracle still has a uniform frontal hairline. The 41 and 27 test selections overlap. The full suite and the 122 map matrix have not been repeated since this groom.

### Persistent GPU host v103

Run CYBERCITY_TEST_STUDIO_GPU=1 python -m pytest -q tests/test_studio_native_cast.py -k persistent_studio. One pass, 52 deselected. First run read a locked status file. Poll for both decoded acknowledgements now. Synthetic isolated sessions in one production host, real native maps. Wraith-7 apartment and Null freeway played for 4.20 s, Holo Square skipped with reduced motion. Freeway restored turn, side and unit records without replay. Evidence in previews/longshot-closeup/persistent103.log. SDL gamepad warning. Dummy audio and no Arcade owner window. No packaged or artistic sign-off.

### Wraith-7 v21 / v104

Blender Wraith-7.blend and exported model use folded oblique scales, chamfered ends, inlays, hip guards and layered clasp parented to the pelvis. Reviewed body103-waist.png against body104b-waist.png and side104-waist.png. First pass had pointed edges, now trimmed. Dark left flank and broad mask remain. GPU test_studio_cast -k wraith 13 passed, 129 deselected. No full map sweep this revision. Both dialogue v21 captures 1080p 168 frames, cast-five-v104.mp4 840 frames. Checked sample cuts and Arcade sheet, no global approval.

### Rook v52 / v105

Blender Rook.blend exported with bias folds around both pockets and padded, skinned forearm panels. Leather pores and wear break up the highlights. Double stitching uses measured UV distances. First preview showed only one sleeve stitched because Godot changed the imported suffix. Normalized both names and verified both shader assignments in the tactical rig test. GPU test_studio_cast -k 'rook or tactical_studio_rigs or sleeve_roots' 31 passed, 111 deselected. Reviewed leather-comparison105.png (before above, after below, Walk .36), rook105-CoverStudy.png (.98), shoulder close-up and sampled cuts. Both v52 videos 168 frames at 1080p, v105 reel 840 frames. The collar is still rounder than Arcade. No full map sweep or artistic acceptance this revision.

### Oracle v45 / v106

Oracle.blend and GLB now include sloped pocket bags, covered openings and fasteners. Initial export merged snaps with static studs. Two tests failed. Kept snaps separate in Blender and tested both centres within 5 mm of flap vertices at 0, 50 and 100 percent CoverFold in mesh space. GPU test_studio_cast filtered on oracle or tactical_studio_rigs or cover_fold or null passed 60, deselected 83. Reviewed oil-comparison106.png, Walk .36 before above and after below, plus oracle-final106-CoverStudy.png. Strong crease shadow above the flap needs another lighting check. Both v45 dialogue renders at 1080p 168 frames. Reviewed sample cuts in v106 reel (840 frames) and Arcade comparison. No new map sweep or final art approval.

### Wraith-7 v23 / v107

Narrowed the temples and tapered the jaw in Blender. Shorter, thicker emitters and split brow. Recessed the backing after the v22 close-up exposed an overlap. The old listening check used fixed lateral limits. Now derive the two lateral bounds from the imported receiver and fins. Adjusted shoulder rotation after a 9.24 mm gap. Measured 2.20 mm against the receiver envelope during the hold, not an exact mesh collision test. GPU test_studio_cast -k wraith 14 passed, 130 deselected. Checked v21 versus v23 frame 18, both v23 renders (168 frames each), sampled edits and Arcade sheet for v107 (840 frames). Apartment Block review returned to play, three frames inspected. The hand silhouette still reads open and the painted metal is less reflective than Arcade. No full map sweep or artistic sign-off.

### Mission playback audit v108

Run python -m tools.verify_studio_arrivals E:/CyberCity2085-3d-runtime/previews/arrival-matrix-08 --workers 3 in a new directory to retain the original. Require a single ordered start, matching actor and map, finish within one 24 Hz tick of 4.2 s, and return. First run exited 1. Native loading 122/122 across 92 GLBs. Full pass 121/122. Research Lab playback returned then p0 selection or identity failed. Added diagnostic details and reran --only city-interior-cybercity-inner-03-research-lab seven times on byte-identical handoffs, all passed. Root cause unknown. Original logs retained. Counting the last replay for this one map gives the same rows as docs/cinematic_arrival_checks.csv, 610 move and cover returns each, 488 coat returns, 1220 impacts, 3660 turn stops. Art NOT VERIFIED 122/122. GPU strips 25 and 117 show readable Oracle pockets under both lights. Inspected 5 Null, 9 Longshot, 13 Rook and 21 Wraith as well. Ground contact and the open hand silhouette still merit review. GPU pytest studio_cast, longshot_studio and studio_native_cast 215 passed. Staged studio packaging 2 passed 18 deselected. No installed campaign run.

### Foot contact v109

Repeated the original Research Lab handoff in 12 directories with three simultaneous Godot workers before editing. All passed, original issue remains unexplained. The travelling viewport now owns two depth-tested soft contact shadows anchored to the actual sole transforms. They fade and widen with foot height. Compared Oracle in Medical Clinic and Null in Billboard Avenue at .54 s, left before and right after in contact109.png. Apartment Block framing cropped the robot boots. Seven maps across all five leads passed the updated playback and tactical checks in arrival-matrix-09-contact. Two staged studio tests passed and 18 unrelated tests deselected. No new complete sweep.

### Mechanical opening v110

The Wraith-7 front shot starts higher and wider with tilt compensation, fading out the adjustment near edges. Command Deck regression checks helmet and both foot assembly bounds inside a 24 pixel margin for the first visible step. 19 Wraith-led default squad maps passed technical return, tactical tests and 404 floor rays each. Native cast pytest footfall, skip and bypass selection passed 8 with 9 GPU skips, reran the latter with GPU enabled and all 9 passed. Compared framing110.png, inspected both Research Lab variants, and sampled every fifth frame of command-deck110.mp4 including the tactical return. Verified 101 frames at 1080p and removed 227800904 bytes of PNG intermediates. Tight edge compositions remain, not all shots are full figure. Other formations and global art not signed off.

### Human opening v111

Compare frame111.png, left before and right after at .54 s. Fixed foot cropping in the four reference shots. A fixed zoom overshot the floor on Emergency Medbay. Sample all four ground corners before shooting and choose a single strength for the approach. Confirmed the more constrained Longshot profile, Rook in Data Vault and Longshot in Neon Market Alley after fitting. Native cast pytest footfall or border 9 passed, 58 deselected. The test projects the transformed sole and hair bounds at .4 to .8 seconds on four maps and keeps the original robot check. Not a guarantee of full body framing on tight maps.

### Tactical reveal v112

Reuse the black curtain for a 280 ms reveal without intercepting input. Only natural endings create the temporary layer. Check alpha progression, cleanup, process state and skip. A test-only recording gap dropped one brightening frame. Removed the extra wait for --record-reveal, assert consecutive draws and recaptured Command Deck and Data Vault. The final silent arrivals112.mp4 concatenates rook-take112, oracle-entry112, null-entry112, longshot-entry112 and wraith-7-take112, each 111 frames. Verified 555 frames, 1920x1080 and 23.125 s. Inspected opening, close-up and tactical transition samples. 27 pytest cases for persistent host and mission returns passed plus 2 staged studio tests. Run python -m tools.verify_studio_arrivals with a fresh directory and --workers 3. Matrix 11 passed 122 of 122 handoffs on 92 GLBs first try. Checked logs for BOARD_REVEALED before NATIVE_CAST_PASS. 610 movements and cover returns each, 488 coat checks, 1220 impacts, 3660 turn stops. No reproduction of the earlier intermittent failure. Art NOT VERIFIED across the inventory. No complete campaign validation.

### First steps on the outer row (v113)

Emergency Medbay cut the left boot at y=1099 on a 1080 line picture. Apartment Block also cut the left foot. The profile camera now aims the bottom ray 0.405 m towards the camera from the actor and blends into the portrait after 0.85 s. The first attempt also narrowed Data Vault. Restricting the change to the outer row restored the previous framing there. Run python -m pytest -q tests/test_studio_native_cast.py -k 'footfall or border' for the nine passing cases (58 deselected, zero failed or skipped on rerun). Two combine the 24 px silhouette margin with 404 floor intersections.

arrival-matrix-13-edge verified 12 handoffs across nine sets, 60 moves, 60 cover returns and 48 garment resets. No new full inventory run. GPU strips show both steps, and medbay113.mp4 has 111 frames at 1920x1080 including the return. Unrelated gamepad calibration warning on capture. Art remains open.

### Null shoulder tape v114

Rebuilt Null.blend and null_studio.glb with folded edges, shallow channels, twin seams and two short transverse bars on each side. The first shader pass doubled the visible chevrons. The lower frequency wear sample now excludes the second weave. Compare frame 132 in null-detail50.png, v48 left and v50 right. The strip stays readable beneath the cold light. The collar still appears lower than the Arcade portrait. Check its shape during turns and arm lifts next.

Run python -m pytest -q tests/test_studio_cast.py -k 'null or studio_clothing or surface_data' (38 passed), then tests/test_studio_native_cast.py -k 'freeway_silver or billboard' with CYBERCITY_TEST_STUDIO_GPU=1 (3 passed after enabling the initially skipped GPU case). Zero failures or skips on final runs. The new test samples thread clearance and joint influences in the exported mesh, not a dynamic collision proof. Captures had an unrelated gamepad warning. Reviewed the colour and clay strips, five Arcade comparisons, and both sides of four edits in the silent 35 second reel. No full mission matrix rerun or final artistic approval.

### Null collar silhouette v115

Raised and flared the padded stand around the ear and joined both cut edges with a rounded leather return. Frame 132 in null-detail51.png shows the v50 and v51 differences. Billboard Avenue returned to the board and the three frames in set-115-5-edge.png show the coat on approach. A visible gap remains under the outer guard.

Run python -m pytest -q tests/test_studio_cast.py -k 'dialogue_motion or null or studio_clothing or surface_data'. 42 passed, zero failed or skipped, 105 deselected. An initial assertion identified the flexible lapel below 1.2464 m. The revised check verifies rigid weights above 1.26 m, with all hoop samples above 1.30 m. Head and chest transforms over 168 poses keep sampled hoop and upper collar vertices at least 8 mm apart. This does not measure continuous surface distance. Colour and clay captures both decoded to 168 frames at 1080p. Unrelated gamepad warning during capture.

### Null collar supports v116

Three individually fitted leather pads close the separation between the metal plates and their facing. The tips now sit below the rolled top. The new proximity check samples each third of each pad against the matching plate and facing, plus the 168 pose check now includes pads and rebates. 43 passed with the v115 command. CYBERCITY_TEST_STUDIO_GPU=1 and python -m pytest -q tests/test_studio_native_cast.py -k 'freeway_silver or billboard' added three passes. Zero failures or skips, 169 deselected across both selections.

Reviewed profiles116/paired.png, null-detail52.png, null-dialogue-v52-review.png, cuts116.png and arcade-five-v116.png. The crown and fringe still read as parallel strands, particularly in profile. The 35 second compilation is silent. The latest full tactical inventory is still v112, not a validation of these changes on all maps. GPU reported an unrelated gamepad warning.

### Silver fringe in profile v117

Staggered the short crop, separated the outer turn from the inner fringe, and followed the strand direction with a broad highlight in portrait lighting. The first shorter cut reduced one inner group to 13.45 mm of travel. Increasing the inner swing restored 16.14 to 20.67 mm of peak movement across the four inner groups. The outer groups reach 24.65 to 24.81 mm. The group peaks are shape key displacements, not a physical simulation. The new exported-mesh check compares the lower bend of both layers.

Run python -m pytest -q tests/test_studio_cast.py -k 'hair or fringe or dialogue_motion or null or studio_clothing or surface_data' for 50 passes plus the v116 GPU selection for 3 passes. No failures or skips in final runs, 163 deselected. Compare profile-117d.png at fixed head rotation, null-hair53.png at frame 132 and the colour and clay strips. Reviewed all four cuts and the five Arcade comparisons. The forehead line remains stark and the ends still read as individual wires when enlarged. No full map rerun. Unrelated gamepad calibration warning on capture.

### Null forehead transition v118

252 short hairs emerge across the front of the scalp with varying angle and depth. The material blends the roots into the skin. Reworked the first spiky pass, fixed a shader naming collision, then added --capture-1080p to set the window size after startup because Windows had shortened stills to 1061 lines. The final GPU check measures four strips from crown to skin at 5.5 seconds. The steepest red channel step between four pixel bands was 25.3 out of 255. No final failures or skips in the v117 selection plus null_hairline. GPU calibration warning unrelated to rendering.

Reviewed the freeway approach and return, frame 132 before and after, three colour and clay frames, four cuts and all five Arcade comparisons. Some tips still look wiry. The full inventory has not been rerun. Frontal walk samples cast118-0.25-review.png and cast118-0.5-review.png warrant checking hand placement alongside the coats.

### Walking past the coat hem v119

At quarter stride the hands of Null and Oracle became occluded by the hem. The projected envelopes also overlapped for Rook and Longshot. Delay the inward swing until the glove passes the hip. Preserve the upper arm motion and ease the forearm outward on the original Rook track. The arrival changes affect the free arm only.

The review scene projects relaxed gloves and skinned lower jacket vertices onto the horizontal plane. The minimum separating distances in model coordinates over 33 poses are 12.7 mm for Longshot, 8.4 mm for Rook, 7.1 mm for Oracle and 8.9 mm for Null. Negative projection alone would not prove triangle intersection. The test covers the main jacket panels and relaxed walk only, excluding pocket trim and other stances. Reviewed front and quarter views as well as two 32 frame garment sheets before and after.

Run python -m pytest -q tests/test_studio_cast.py -k 'tactical_studio_rigs or relaxed_fingers or arrival_hand or sleeve_roots' and tests/test_studio_native_cast.py -k 'footfall or border'. 13 and 9 passes, zero failures or skips, 195 deselected. Null on Elevated Freeway returned to the board. The 1080p clip decoded to 111 frames, freeing 254576876 bytes of intermediate PNG files. Gamepad setup warning during GPU capture. No full map rerun.

### Raised glove during Oracle's idle breath v120

Extend the hem check to 33 idle poses on each human. The raised hand projected about one millimetre inside the lower coat envelope before adjustment. Move the elbow forward as Oracle breathes, fading that correction on impact. The minimum model-space separating distances across the idle samples were 42.6 mm for Longshot, 47.7 mm for Rook, 7.6 mm for Oracle and 8.0 mm for Null. Reviewed four angles of Oracle over eight phases. This measurement excludes trim and pockets.

python -m pytest -q tests/test_studio_cast.py passed 145 with four GPU skips. With CYBERCITY_TEST_STUDIO_GPU=1, the selection 'oracle_sleeve_covers_deltoid or wraith_walking_armour_exposure or studio_fall_contacts' passed all four remaining tests. No failures or unexecuted tests in this file. No full map or release rerun. Unrelated gamepad warning during capture.

### Restored mission evidence v121

Rechecked all 122 native logs after tightening the assessor. Identical handoffs to matrix 11. One board reveal between playback and tactical checks per map, 610 planted movements and cover returns, 3660 stops, 1220 reactions, 488 coat returns. All 48 evidence tests passed, 38 deselected. Native logs and GPU strips under E:/CyberCity2085-3d-runtime/previews/arrival-matrix-14 and arrival-gpu-05/index.html. Reviewed three frames from each of 24 entries. Medical Clinic and Penthouse Atrium crop boots, Civic Plaza has little margin. Inspect Holo Square green patch, soft floor transitions in Power Substation and Command Deck, grey tables in Corporate Lobby. No campaign or package retest. Art 0/122 approved.

### Border framing v122

The three-quarter opening lost a robot foot at frame 9 near the boundary. Start in profile with a narrower lens and a second row of clearance for the chassis. Rechecked 15 native missions, 12 focused tests passed with 77 deselected. Inspected six GPU strips, including boots on Medical Clinic and Penthouse Atrium and the lower margin on Civic Plaza. Combined six new and 18 earlier strips in arrival-gallery-122/index.html. Reviewed the transition to the board in longshot-closeup/clinic122.mp4 (1920x1080, 111 frames). Godot reported a USB gamepad setup error during capture. Controller input untested. Rook has an abrupt sleeve junction below the shoulder tab. No full campaign or package retest. Art remains open.

### Rook armhole v123

Rebuilt Rook.blend and the native GLB. The sleeve rolls back underneath the shoulder and deforms together with the existing shoulder folds. Both dialogue and mission probes check that paired panels follow the same arm. All 153 selected tests passed with GPU enabled. Compared frame 70 of the Medical Clinic entry before and after in sleeve123.png. A dark crease remains beneath the tab. Review the leather texture next. Captured clinic123.mp4 (111 frames) and rook-dialogue-v53 with and without textures (168 frames each), all 1080p. Gamepad initialization warning persists. No campaign or package retest. Art open.

### Rook leather and sleeve seams v124

Retained the granular reflections and reduced marbling in the green dye. Double stitching across both upper sleeves follows the reach shapes and fades at distance. The rig check restricts this finish to the two upper sleeves. 42 focused tests passed, 108 deselected. Compared frame 70 of clinic122.mp4 and clinic124.mp4 in sleeve124.png, and dialogue frame 10 in leather-dialogue54.png. Cleaner highlights, but the armhole still reads as a deep crease. Reviewed Rook v54 in colour and clay, the 35 second cast-five-v124.mp4 edit and arcade-five-v124.png in E:/CyberCity2085-3d-runtime/previews/longshot-closeup. The other four dialogue clips are unchanged. Godot reported a gamepad calibration warning. No packaged campaign run or artistic signoff.

### Rook shoulder overlap v125

The sleeve projected up to 26 mm through the yoke in the previous bind pose. Tapered the sleeve, extended the padding and relocated piping above the return. Fresh GLB has 25 to 42 mm of projected overlap in 24 samples across both sides. This is a local envelope test, not a proof of collision freedom. Inspected four views over eight Walk and CoverStudy samples each. Cover holds the same crouch for much of the clip. Compared frame 70 of clinic124 and clinic125 and frame 10 of Rook dialogue v54 and v55. The old protrusion is gone in those views. Fine thread silhouette needs another grazing angle check. 154 tests passed with GPU, zero skips or failures. 1080p clinic125 (111 frames) and rook-dialogue-v55 colour and clay (168 each). Gamepad warning in Godot captures. No full campaign or package rerun.

### Wraith studio reflections v126

Added a reflection environment for Wraith dialogue only, with cool strips and warm signage. Balanced the key against the brushed crown. Measured the same 640 x 330 region at x660 y0 in all 168 frames of each colour clip using FFmpeg grayscale. Mean pixels above 249 fell from 2110 (v23) to 379 (v25), peak from 5375 to 3171. Discarded the v24 settings because the peak rose to 5595. Inspected frames 34 and 132 together in metal126.png. Highlight remains bright around frame 36. New GPU check samples the uncompressed 5.5 second shot. 19 selected studio tests and two staged handoff checks on Police Records passed with zero failures and skips. These checks do not cover the whole campaign. Godot reported controller calibration errors during rendering. Reviewed 840 frames by duration and sampled transitions in cast-five-v126.mp4 with Rook v55 and Wraith v25. Compared all five against Arcade and clay in arcade-five-v126.png. Oracle hair still reads as a block at the front. No artistic signoff.

### Oracle hairline v127

Feathered the charcoal roots independently of silver hair shading. Rebuilt Oracle.blend and GLB with a swept front, a return at the temple and relaxed scalp paths. Preserved the two endpoints of each projected path. Compared forehead46.png with the previous cut, reviewed three poses with and without textures. The largest measured red step between adjacent four pixel strips is 34 across six forehead columns in the new 1080p still. 42 focused tests passed, zero failures or skips, 200 deselected. Both dialogue renders are 168 frames. Controller calibration warning during capture. No global art approval.

### Stitch contact and cast review v128

Anchored the outer topstitch to the solidified leather on both shoulders. Compared four grazing frames in stitch128.png, earlier cut above current. The floating loop no longer appears. Rebuilt Rook.blend, GLB and dialogue v56. Reviewed cast-five-v128.mp4 (1080p, 840 frames, silent), four cuts and arcade-five-v128.png. The five colour and five clay clips each report 168 frames at 1080p. Rook v56, Oracle v46, Null v54, Longshot v38, Wraith v25. 156 studio and native tests plus 12 Longshot tests passed, zero failures or skips. Five native mission probes with five different leads (25 movement returns) and 15 rendered samples in arrival-gpu-07/index.html. Holo Square planter still flat. Other 117 missions not replayed with this revision. Gamepad calibration warning persists. Approval remains open for all agents and maps.

### Longshot jersey v129

The upper panel ended at chest level and the dialogue push cropped the neckline. Extended the fitted knit to the belt with directional compression folds and a turned rib tape. The opening now shows both metal sliders and the clasp before the close-up. Reviewed frames 7 and 132 against v38 in jersey129.png and Walk and CoverStudy from four angles in knit129.png and knit-cover129.png. The cover cycle holds its crouch for much of the clip. Generated updated Longshot.blend and 168-frame 1080p v39 colour and clay videos. 46 tests passed, zero skips or failures, 209 deselected. Gamepad calibration warning during render. Rear harness ends and rib density still need review.

### Null quilt pockets v130

Compressed the quilting beside each pocket, modelled two turned leather lips, stitching, metal sliders and leather pulls. Added the pieces to the same cover movement as the coat and checked material assignments on the Godot rigs. Compared matching poses in pocket130.png. Reviewed the four angles of the walk and the release from cover in null-walk130.png and null-fold130.png. Rebuilt Null.blend, GLB and 168-frame 1080p v55 dialogue in colour and clay. 41 tests passed, zero failures or skips, 214 deselected. Controller calibration warning during rendering. Art review remains open.

### Longshot rear harness v131

Both straps now follow the transverse hip curve with an edge binding and seam. Previously the vest swallowed the lower ends. Checked 30 rest samples (6-12 mm projected clearance) and walking and cover views from four angles. Waist straps remain visible but the rear leather still looks flat in some lighting. GPU Longshot and motion selection 47 passed, 209 deselected. Godot reported stick calibration trouble, no gamepad check. Colour and clay v40, 168 frames each at 24 fps. Reviewed stills at the four cuts of cast-five-v131.mp4 (840 frames 1080p, silent, includes Null v55) and Arcade comparison arcade-five-v131.png. No final art approval.

### Arrival frame review v132

Open arrival-gpu-08/index.html in the previews folder. Filter by map, lead or observation. The gallery reads docs/cinematic_arrival_review.csv and shows a note only on matching map, actor and SHA-256 of a successful strip. Regenerate with python -c 'from tools.capture_studio_arrivals import gallery, Path; gallery(Path(...))' using the captures folder. First 14 maps inspected at 0.54, 2.10 and 3.70 seconds, eight framing or scenery concerns including the rear angle at Tech Market. MOTION_PENDING is only a still review. Neither that nor REWORK changes the art verdict. 11 capture tests passed. Remaining 108 strips and all full motion reviews outstanding.

### Native reference for the wardrobe revisions

Before changing Oracle, python -m tools.verify_studio_arrivals E:/CyberCity2085-3d-runtime/previews/arrival-matrix-17 --workers 3 produced 122 rows matching cinematic_arrival_checks.csv. Audited map names, cast selection, native playback and board return in each log. 92 distinct native models, 610 moves, 610 cover returns, 3660 route stops, 1220 hit responses and 488 coat returns. No ERROR lines. Synthetic team only. The first 67 strips of arrival-gpu-08 were read at three instants, with 29 concerns, including two wall alignments on Civic Plaza. 11 capture tests passed. Remaining 55 strips and full playback pending. All art remains NOT VERIFIED.

### Oracle back waist v134

The coat had an almost rectangular back. Shaped the oilskin on the waist, with opposed tension folds from two sewn adjustment tabs. The front ends and stitch lines follow CoverFold. Inspected eight phases of walking and cover recovery from four views. cinch133.png compares the old and new back. The lower body still needs a more individual stance. Oracle.blend has the face packed. Both v47 dialogue passes have 168 frames at 1080p. Reviewed the four cuts and portrait comparisons for cast-five-v134.mp4 (840 frames at 24 fps, silent). GPU Oracle selection in the isolated scene passed 29 tests, 125 deselected. The same GLB was promoted by SHA-256 match. Matrix 18 checked 32 native entries, including the 28 Oracle leads. No final art signoff.

### Tech Market camera and cast turntable v135

The long inward route now arcs from the back to a front three-quarter portrait after the first steps. Keep the corner and robot alternatives. Eight route fixtures exercise four inward directions, side profiles and corner following. The framing probe covers 102 instants per route. Checked Tech Market at 1080p through the board reveal (tech-market133.mp4, 111 frames, silent). The face is now visible. A grey strip remains at the right edge early on.

For studio_tactical_review.tscn supply --catalogue=<catalogue> --turntable --capture=<absolute prefix> after the Godot argument separator. Four stills use a shared orthographic scale. Add --spin for 192 PNGs at 24 fps. Inspected cast-turntable135.mp4 (2560x1080) from front, back and both sides. Human stance is still repetitive and Rook has strong vertical highlights. Godot reported controller calibration or USB errors. Controller input untested. The initial test expected a flat floor colour and failed on the light gradient (4-6 levels). Corrected to bound per-channel variation. All 12 GPU capture suite tests passed on rerun. Two staged package tests passed, 18 deselected.

### Arrival gallery v136

The reviewed set is arrival-gpu-10/index.html. It combines 94 GPU strips from arrival-gpu-08 with 28 Oracle replacements from arrival-gpu-09. Reviewed each three-frame strip and checked all keys, leads and file hashes. The recorded camera paths passed the 102-sample grid probe on all 122 maps. The 12 capture tests passed including exact catalogue coverage. Godot controller warnings only in these capture logs (95 calibration and 27 USB). Filter the gallery by the French retake label to find 44 framing and background concerns. Other 78 still require motion review. No artistic signoff. The full five-agent synthetic set was used. Saved campaign and alternative formations are outside this evidence.

### Rook leather shaping v137

Replaced the regular vertical waves across the back with tapered gathers and two darts. Extended the seam ends under the yoke after reviewing the first export. Checked eight walk and cover recovery steps from four views. See darts137.png and cast-turntable137.mp4 (192 frames). Some sleeve highlights remain uniform. Reviewed the four cuts in cast-five-v137.mp4 and arcade-five-v137.png. Verified all five editable models, GLBs and Godot scenes exist. Ten colour and clay passes report 168 frames at 1080p (Rook 57, Oracle 47, Null 55, Longshot 40, Wraith 25). No voice tracks.

Combined GPU suite started before final asset promotion: 264 passed, one initial uniform floor assertion failed, none skipped. After allowing a small lighting gradient, 12 capture tests passed, then 39 targeted tests with final Rook passed (127 deselected). Full combined rerun outstanding. Matrix 19 replayed Data Vault, Factory Floor, Security Checkpoint, Service Tunnel and Blacksite Lab with Rook. The v136 gallery predates the new back. Refresh the Rook views and individualise lower body silhouettes. 0/9 cinematic tasks signed off, 0/5 agents and 0/122 maps artistically final. No real campaign save tested. Published batch 36 verified at 32bbb19ef.

### Individual foot placement v138

Added a mirrored support offset per human at idle, under impact and during cover. The stride restores that offset during swing. Robot and continuous walking tracks retain their own widths. Independent ankle span checks at the rig verify both width and lead. Before/after in feet138.png, final 192-frame spin in cast-turntable138.mp4. The profiles separate better, although boot shafts still look alike. Reviewed the four sides and two oblique views across the two renders. GPU stance selection 19 passed, 147 deselected. First-step support drift under 0.005 mm on the sampled one-cell route from idle and cover. Matrix 20, ten native maps with all five actors, 50 moves and returns from cover, 300 route stops, 100 impacts and 40 coat returns. Max logged planted drift 0.023 mm. Remaining 112 maps not rerun with these offsets. No controller test (USB or calibration warnings). 0/9 cinematic tasks signed off. Inspect boot shape and leg fabric in profile, then refresh native coverage.

### Four lower-leg silhouettes v139

Replaced the three common straps per boot with calf-specific leather or canvas shafts, rolled rubber rims, side straps, stitched edges and heel counters. The colours extend each jacket palette. Existing sole and foot contacts retained. Checked side views at rest, walking prototype, and current full-cast spin (2560x1080, 192 frames). See boots139.png for before/after, in order Longshot, Rook, Oracle and Null. The toe-to-counter seam is fine and can shimmer at distance. Wraith uses a separate mechanical foot. GPU and geometry selection 38 passed, 132 deselected. Godot controller calibration warning. Native matrix 21 running. No art signoff.

### Arrival furnishings v140

Native baseline across 92 GLBs and 122 missions logged 610 moves, 610 cover returns, 3660 stops, 1220 hits, 488 coat returns and 122 playback returns. The new leather and metal overrides are temporary and restricted to nearby untextured single surfaces. Seven routes reran successfully. Two GPU cases check material identity after return. Three of seven sampled sets had no applicable pieces. Gamepad initialization errors remain separate from image inspection.

### Arrival gallery v141

Seven new three-frame sheets join 115 earlier ones. This mixed gallery does not certify the latest cast across the entire campaign. Inspected every sixth frame and the fade boundary in both new 1920x1080 24 fps captures. Rook and Longshot remain visible through the approach, with the board restored at frame 101. Gloves look smooth. Safehouse cushions have sharp corners and the lobby floor blurs below the tables. The controller warning persists. No artistic sign-off.

### Glove leather v142

The four human rigs retain their rest-space UVs under Curl and Relax. The glove shader uses two scales of leather and a softer specular response than the adjacent guard. The first relief setting looked deeply cracked, so the final height scale is 0.000038. Compare Longshot before (left) and after (right) in gloves142.png at the same lobby pose. Both v141 videos predate the change. The 37th batch was confirmed at 4f1e72e27. GitHub accepted the 54.90 MB Null asset with a size warning.

### Hand tailoring v143

Each glove has a raised back insert cut on a separate UV layer and stitching matched to the coat. A 33 mm thumb displacement over a 20 mm transition inverted the web. Widening the transition preserved both inner and outer edges of skin and glove. The temporary skin mask was removed. Original thumb crops on three visible hands had 79-184 warm pixels per phase. Corrected crops have zero across eight phases on all four humans, with props hidden only for inspection of Rook. The review camera now follows the forearm for --cycle --hands. See thumb143.png (before and after), cuffs143.png and lobby143motion.mp4. The lobby returned at frame 101. Controller calibration warning persists. Shadows remain strong at the wrist and the upper arm shows directional streaks.

### Longshot tactical skin v144

Local projection weights now follow visible skin area. This reduces streaks around the outside of the shoulder while the arm swings. The same lobby crops showed mean luminance changes below 0.1 on a 255 scale. Mean absolute fine contrast rose from 0.35 to 1.30 and 0.02 to 0.71. Checked six motion samples, the fade, the tactical return and the street 15 bridge in Godot. Hair clumps still look stiff, and the cheek texture fades abruptly near the ear. Gamepad calibration was unavailable. The new rehearsal is lobby144.mp4. The full mission gallery predates the new gloves and skin.

### Longshot cheek v145

Matched the uncovered side of the head and undercut to the projected cheek. Rest depth carries fine grain around the ear. In the street 15 bridge shot, the largest channel gap between the sampled portrait and temple fell from 59 to 23. The first darker trial exposed a bright strip at the roots and was rejected. The studio frame retains the original central portrait. See tintcompare145.png, before on the left. Godot controller initialization warning persists.

### Auburn fibres v146

Longshot has a finer layer over the crest and shorter loose ends returning to the brow. The first free tips looped too far out. The final set uses a smoother bend and four-sided secondary fibres. GLB size fell from 54884832 to 51349440 bytes versus the dense prototype. Rebuilt Longshot.blend. Reviewed the bridge, the native Arcade portrait and six dialogue phases in colour and clay. First movie writer previews were 720p. Re-recorded both in an isolated 1080p project. Each silent HD MP4 contains 168 frames at 24 fps. Controller warning persists. The head reads darker than Arcade and the collar still flares. No art signoff.

### Longshot collar v147

Reduced the upper half width from 131 to 113 mm and added mauve saddle stitches on both faces. The tighter trial gave 4.49 mm of lateral clearance at frame 67. The final rig measured 7.05 mm on that side and 17.86 mm on the other. The headless check samples posed skin vertices against the side panels in chest space over 168 frames. It does not test all triangle intersections or the open front. Inspected 32 walk views, bridge 15, Arcade and six colour and clay dialogue samples. The matching silent HD renders contain 168 frames each. The old bridge patch included the new binding, so the amended test keeps the original contrast limits on the inner leather and checks the thread separately. Controller warning persists. No art signoff.

### Native formations v148

Rechecked the v147 collar build against all 122 handoffs (92 environments). The five agents returned from 610 moves, 610 cover changes, 3660 stops and 1220 hits with 488 garment recoveries. All 30 proper nonempty subsets also passed on one map each with 75 further picks and 60 garment recoveries. Selected agents were placed first in reverse roster order with the rest in reserve. Reproduce a duo using `python -m tools.verify_studio_arrivals OUTPUT --squad null oracle --only city-interior-cybercity-inner-08-police-records`. Native logs and CSV under arrival-matrix-23 and arrival-formations-01. No artistic signoff inferred from headless checks.

### Shaped leather hem v149

Cut the side of the vest higher over the hips, eased the rolled edge into the webbing and rounded the two strap ends. Inspected 32 walk views and the matched side and rear crops in hem149.png (new version at right). Tested the exported curves and strap clearance. The rear remains fairly stiff and the hardware and seams still need review in motion. Gamepad calibration warning persists.

### Longshot chest v150

Restored shallow clavicle relief after subdivision, limited to the upper torso of Longshot. Tested the ridge and recess on each side in the exported geometry. Inspected six colour and six clay phases, the matched neck crop and the Arcade comparison. Both 1920x1080 silent clips have 168 frames at 24 fps. The change reads more clearly in clay. Review the studio light on the chest and hair. Controller USB initialization warning persists. The latest trio checks cover two maps only. The 122-map run used v147.

### Longshot portrait light v151

Added a short warm overhead light, a pink spotlight on the far temple and a cool fill. Discarded the broad pink wash and a shadowed variant with a stray patch on the sternum. Lowered the temple light again after reviewing the first movie. Reduced light levels for reflective clay. Reviewed six frames per final clip and the Arcade comparison. The v151f files are the selected silent 24 fps renders. Reclaimed 76958252 bytes of AVI intermediates after decoding the retained MP4s. Controller initialization warning persists. No art signoff.

### Longshot shoulder art v152

Redrew the shoulder motif as an engraved spiral with fine swept pinions and a translucent wash from the small Arcade reference. This is an interpretation. Verified separate edges on the GPU at 5.5 seconds, compared the opening frames and inspected 32 walk views. Lobby and bridge favour the opposite arm. At Police Records board distance the fine detail is unresolved. The v152 colour clip pairs with the v151f clay clip because only the ink changed. Six colour samples inspected. Removed the verified AVI intermediate (21336914 bytes). Controller initialization warning persists. No art signoff.

### Exposed pavement v153

The source floors have grey cutouts under two hidden buildings. Apply a temporary overlay sampling the same map texture with local tile seams and a curb. Only select the Tech Market and Corporate Plaza handoffs. The catalogue has 41 GLBs with the avenue material and one market match. Tested the final map restriction with Civic Center and Holo Square as negative controls. Confirmed overlay removal at return. Recorded the two affected clips before the selection restriction and retested both in GPU stills after it. Each silent 1080p clip decoded to 111 frames at 24 fps. Inspected every sixth frame and the fade boundary. Both recorded BOARD_REVEALED. Removed 487625349 bytes of verified frame intermediates. Audited all 122 hashes in the mixed gallery, including two new strips. The pavement now reads as tiles. Market tables and plaza benches still look flat. Controller initialization warnings persist. No full campaign or package run.

### Civic Center seating v154

The untextured bench now uses enamel and alloy with pressed channels and exposed fasteners during the arrival. Selecting pieces independently left a flat support on the far side. Select by assembly pivot and check six panels plus five supports on the west bench. The GPU test also checks channel contrast and restoration. Compared three stills and the before and after sheet. The paving below the bench is soft and the foliage is flat. Gallery 14 has 41 rework and 81 motion pending. The controller warning persists. No art signoff.

### District planting v155

Distribute instanced curved leaves on top triangles only, with seeded rotation, tint and height. Hide original leaf cards for the shot and restore their visibility and the original surface materials on return. Reviewed three GPU samples per map and every sixth frame plus the transition in the two silent 1080p clips. Each decoded to 111 frames at 24 fps. Removed 533324171 bytes of intermediate PNGs. The gallery and Holo Square clip predate the next Oracle hair revision. The wall at right and blur below the bench remain visible. Controller warning persists. No campaign or package run.

### Oracle forelock v156

22 tapered strands trace the Arcade curl with 146 crest and 174 temple strands. Relaxed scalp paths reduce sharp highlights. Reviewed six samples each of oracle-v156i-hd.mp4 and oracle-v156i-hd-clay.mp4 (168 frames each at 24 fps), plus temple detail. Some metallic reflections and extra volume remain. 51 selected tests passed.

### Oracle outerwear v157

Filtered wax bloom, woven straps and bound rank patches follow the measured panel UVs. Compare armor157.png before and after, walk157oracle.png across four views, and oracle-v157-hd.mp4 (1920x1080, 168 frames at 24 fps, silent). Six dialogue samples and the walk sheet retain the markings. Neck relief still reads too softly. 44 passed, 239 deselected for Oracle and Holo Square.

### Oracle clavicles v158

After subdivision restore the S-curve of the clavicles and limit upper chest projection at the ribbed neckline. Both sides measured at three points. Six selected tests passed. Compared six frames each of the 168-frame 1080p clay and shaded renders, neckline158.png and arcade158.png. Relief reads in clay but remains subdued under the portrait light. The collar opens wider and hair is fuller than the Arcade portrait. No sign-off.

### Oracle storm collar v159

Shaped a dart in both front facings. The edges approach to 34 mm per side at the throat before turning out. Checked six samples per 1080p film and compared against agent_male_16 in arcade159i.png. The initial height mask also picked up neck skin behind the collar. The final paired pass uses rest depth to isolate the forward lower face and detects zero covered pixels there across 168 dialogue frames. This is a camera visibility test, not a physical collision check. 11 targeted tests passed. Use the v159i MP4s for 1080p, v159 without i is 720p.

### Oracle sweep and throat v160

The v159 collar held in 32 tactical walk views. In v160 the hair rises 15 mm over the fade instead of 23. Added 84 temple strands with roots on the scalp. Baked short-range skin occlusion from 96 rays per affected point on the throat. Compared compare160b.png and arcade160.png and six samples per film in 1080p (168 frames each at 24 fps). 56 tests passed. Thin highlights on the larger locks still read as wires in places. Godot reported gamepad calibration issues. Controller input untested.

### Holo Square v161

The west building was occupying nearly half of the portrait. After testing four alternative camera arcs the local cutaway gave the clearest path. It preserves the board visibility, including pre-hidden groups. Softened tactical-only blue highlights on Oracle. Recorded 111 silent frames at 1080p24 including the board return and reviewed 20 samples. Five selected tests passed, including visibility and neon coverage. Gallery 17 verified against 122 mixed-version strips. Paving and the distant bench remain soft. Controller calibration warning persists.

### Apartment Block panels v162

Retained the residential concrete, normal and roughness textures on their own batched surfaces. Added panel joints, recessed sockets, aggregate and a low amber light during the arrival only. Verified texture binding, removal, grain and rail pixels. Five selected tests passed. Checked 20 samples of apt162c.mp4 (1080p24, 111 silent frames) including board return. The 25 mm difference between the northwest extension and the street still needs contact shading. Gallery 18 contains 122 verified mixed-version strips. Controller calibration warning persists.

### Apartment Block street contact v163

Extended the lower wall vertices by 28 mm during the shot. Built soft shadows from bottom edges of vertical triangles. Comparing paired frames yielded 7.53 mean luminance difference around the corner and zero in a clear street patch. Verified cleanup, 5 selected tests and 20 samples of apt163.mp4 (1080p24, 111 silent frames) including board return. Gallery 19 verified against 122 mixed-version strips. Street artwork remains soft and the controller warning persists. Published batch 42 through c90161b7d.

### Apartment Block walkway v164

Mapped the west walkway pitch and painted lines to the original 7680x4320 artwork. Added antialiased joints, diamond tread, caps and chipped paint. Compared the same view with and without detail, retaining contact shadows. Five selected tests passed. Reviewed 20 samples of apt164.mp4 (1080p24, 111 silent frames) including board return. Service markings remain soft. Gallery 20 covers 122 mixed-version strips. Controller calibration warning persists.

### Neon Market Alley bench v165

Traced the white background block to the north bench. Isolated the vertical concrete surface in its batch. Kept the upper artwork and added vented panels and a magenta strip beside Longshot. The contact plane follows the local street at -30 mm. Three selected tests passed. Reviewed 20 samples of neon165.mp4 (1080p24, 111 silent frames) including board return. The top still reads flat. Gallery 21 covers 122 mixed-version strips. Controller calibration warning persists.

### Neon Market Alley top surface v166

Built 28 raised folded strips on seven source cells, preserving the top projection and the L-shaped notch. The normal check caught unwanted smoothing across the bevel. Flat groups fixed it. Three selected tests passed. Reviewed 20 samples of neon166b.mp4 (1080p24, 111 silent frames) including board return. The street needs more detail. Gallery 23 covers 122 mixed-version strips. Controller calibration warning persists.

### Parking Garage dividers v167

Adapted the freeway finish for the long Z rails and curved guards while keeping original top artwork. Added contact shadows on the street. Six selected tests passed including freeway, amber marker placement and board restoration. Reviewed 20 samples of garage167.mp4 (1080p24, 111 silent frames) including board return. The street remains soft. Gallery 24 covers 122 mixed-version strips. Controller calibration warning persists.

### Industrial service case and dock v168

Reviewed 20 samples per 111-frame 1080p film through board reveal. Lit vents behind Rook are legible, wheels behind Oracle have distinct contact and hubs. Lid remains flat and yellow ground markings are soft. 122 mixed gallery hashes verified, no artistic signoff. Controller calibration unavailable.

### Rook leather and camera v169

Rebuilt both saddle panels in Blender and retained their skinned reach folds. The wider opening keeps both orange markings in frame. Rejected exaggerated ridges and noisy wear after comparison. Reviewed 12 frames per final 168-frame 1080p24 silent film including clay, plus the 1.55s comparison against agent_male_14. Rook still has a more padded silhouette and straighter jacket opening than Arcade. Controller unavailable. Both final films use the separate 1080p project documented in longshot_closeup.md. The first 720p drafts are excluded. GPU tests with -k rook passed after remeasuring lip positions, unchanged colour threshold. Full map replay pending.

### Rook jacket fit v170

Shortened the stand 23 mm, widened its turned ends, reduced front padding and tucked the sleeve crowns. The first sleeve gap reached -0.21 mm, now 19.29 to 35.9 mm across 24 samples. Test fasteners relative to their own tape on both sides. Walking at phase .1 exposed skin despite passing geometry tests. Reshaped the deltoid and rechecked the same crop, from 2369 warm pixels to zero. Also inspected frontal .6 and 12 samples per 1080p24 film, 168 frames each. Neckline follows the reference better. Upper chest remains flat. No map replay or controller validation.

### Rook clavicle contact v171

Rebuilt chest, necklace and shirt on the same underlying surface. Mean pectoral relief above the sternum grew from 2.7 to 11.1 mm. Reduced the chain stand-off at the shoulders while preserving the pendant anchor. Approximate cord clearance in the bind pose is 0.78 to 2.96 mm across 594 points. Reviewed 12 frames each in colour and clay (168 frames each at 1080p24), the 1.55 s Arcade comparison and 5.52 s detail before and after. The neck shadow is stronger, chain follows the turn. No claim of full link collision coverage. Silent renders. Controller calibration unavailable. No full map replay.

### Rook copper sweep and listening beat v172

Rebuilt the swept forelock and faded temples. Fixed temple ends now turn back at 80 mm from the centre instead of 107 mm. Review of four head angles, six speech samples, six listening samples and 12 samples per 168-frame 1080p24 silent colour and clay film. No rigid spikes at the left temple. Some loose fibres still read separately on the silhouette. Glance after the last word measured in local eye rotation. Data Vault, Blacksite Lab, Safehouse and Metro Interchange each returned to the board. The lamp on the lab cylinder still reads as a solid flat wall, the safehouse couch is angular and the metro apron is blurred. No overall signoff. Controller calibration unavailable.

### Blacksite Lab v173

Replaced the cyan flats during the shot with curved highlights and etched depth scales over frosted liners. The GLB is unchanged. Tested chamber and collar count, texture binding, visible marks and restoration. Inspected 20 samples of the 111-frame 1080p24 silent clip through the board reveal at frame 101. Grey platform sides remain flat. Mixed gallery contains 122 verified hashes, no artistic signoff. Controller not tested.

### Safehouse v174

Split the rectangular proxies into rounded individual pads during arrival. Preserved original meshes for the board. First crop showed sparkling white seams. Blending three grain projections removed them. Reviewed 20 samples of the 111-frame 1080p24 silent film including return at frame 101. Checked both north sofa panels, curved normals, extents and restored mesh identity. Table shadow still blurred. No overall approval or controller validation.

### Metro Interchange v175

Traced the blur to the north edge of the west track bed. Limited a worn platform overlay to the affected footprint. Checked the painted edge and studs in the entry frame and the overlay removal on return. Reviewed 20 samples of the 111-frame 1080p24 silent film including reveal after frame 101. Adjacent paving still soft. Gallery hashes verified across 122 entries, no full campaign run or artistic signoff. Controller calibration unavailable.

### Power Substation v176

Ray at 90 percent width and 77 percent height hit the blurred west wall footprint. Installed a local grating and console trim. Lit the two casing surfaces and left the original top artwork untouched. Reviewed 20 samples of the 111-frame 1080p24 silent film including return and checked removal of overrides. Ground artwork still soft. Gallery hashes verified across 122 entries, no full campaign run or artistic signoff. Controller calibration unavailable.

### Command Deck and Corporate Lobby v177

Added shot-local bases beneath three tables. Enlarged the Command Deck plate after the initial crop exposed a brown blur. Checked twelve contacts, threshold removal and base disposal. Removed a near partition from the opening view of Wraith-7. Reviewed 20 samples per 111-frame silent 1080p24 clip through board reveal. The illustrated top and Longshot arm grain still merit a close look. Mixed gallery contains 122 verified hashes. No controller validation or full campaign replay.

### Longshot tactical skin v178

Rest-space volume noise replaces two oblique body projections. Compensated stretch along the upper arm. Lowering bump alone did not help. Directional imbalance of the fine detail fell from .317 to .205 in the lit lobby crop and .089 to .043 in shadow. Corrected red cast and checked the bridge with the original colour tolerance. Reviewed frames 68 to 88 at four-frame intervals and return at 101 in a 111-frame silent 1080p24 clip. Underarm shadow remains pronounced. No controller validation. Standalone lighting is unchanged.

### Abandoned Safehouse v179

Reviewed 20 samples of 111 silent 1080p frames and the enlarged sofa. The threshold covers the west blur. Rounded pads preserve the six illustrated tops but their source remains soft. Table and sofa revert on handoff. Check the lead accessory in framing. SDL gamepad calibration unavailable. No artistic signoff.

### Longshot vest v180

Rebuilt Longshot.blend and the skinned GLB. Three folds per flank, paired seam lines and worn raised grain. Inspected matched frame 40 and six motion crops of the 111 frame silent 1080p shelter intro. The purple undersuit edge is visible below the arm. Check that join next. The stitched panels add 1465616 bytes to the model. GPU cast plus three native cases passed 188, 116 deselected. No campaign, gamepad or full map rerun. No artistic signoff.

### Longshot lining v181

Lowered the sides of the undersuit without moving the centre. Rebuilt Blender and GLB. Compared frames 40, 48, 56, 64 of vest180 and lining181 in Godot. No purple corner remains in the first two views. The shoulder still reads angular in the side light. Checked the reveal in the 111 frame silent 1080p intro. Initial GPU selection 53 passed, one test failed, 251 deselected. At 141 mm the probe sampled the hip flare. At 130 mm both sides reach 1.160 m versus 1.213 m in the centre. Corrected test passed separately. 0/9 tasks, 0/5 agents and 0/122 intros signed off. Last full native matrix 122/122 predates these changes. Recheck full campaign, map coverage, controller and animation sets before acceptance.

### Longshot shoulder v182

Raised the lateral shoulder crest by about 4 mm. Reviewed paired 168 frame 1080p films at six poses and frame 132 against agent_male_49. Used an isolated 1920x1080 project after the first recording was clamped to 720p. cap182.mp4 shows 111 tactical frames before the final indirect light change. Initial lobby mean 104.67 below 105. After shoulder bounce, same tests 11 passed, 294 deselected. The hard sun transition remains visible in lobby182b. SDL calibration unavailable. The chin hair looks lighter than Arcade.

### Longshot beard v183

Reviewed the 168 frame 1080p silent colour film at eleven speech samples plus the frame 132 comparison to Arcade and the unchanged v182 clay geometry. Added directional stubble to the portrait shader. No lip tint in sampled frames. Twelve targeted GPU and geometry checks passed, 293 deselected. The studio hair still has a wider crown than Arcade. Controller unavailable. 0/9 tasks signed off, 0/5 approved characters and 0/122 approved intros. Historical 122/122 native loads predate the change. Full gameplay and animation coverage not verified.

### Wraith-7 framing v184

The reactor crossed the subtitle in v25. Held the wider lens through the listening gesture and moved in for the reaction. Enlarged the backdrop vertically after a 32 mm shortfall. 47.84 mm minimum backdrop margin over 168 poses, 28.54 mm helmet clearance. Shifted the shoulder light sample with the insert at unchanged size and thresholds. Checked six poses in each 168 frame 1080p film and compared frame 99 against Arcade. The chest has less ochre wear than the portrait. SDL calibration unavailable.

### Wraith-7 chest v185

Rebuilt Wraith-7.blend and GLB. Both inserts now carry ochre enamel with primer and steel wear. Reduced dark scratching after the close inspection. Reviewed six motion samples, frame 99 against Arcade and the apartment approach. Colour and unchanged clay at 168 frames each, silent 1080p24. Sampled paint coverage 85 and 88 percent on the two inserts. No full map sweep or controller check.

### Null part v186

Rebuilt Null.blend and GLB with 94 additional guide locks. Rejected the first attempt because the temple was angular and two gradient limits failed. Curved guides removed the pinhole, now zero pixels above 164 in the sampled part. All four root gradients passed unchanged. Reviewed six poses per 168-frame film and frame 99 against Arcade. The fringe still groups at the tip. No full map sweep or controller check.

### Null graphite hide v187

Changed the dye, relief and roughness of the quilted hide and used woven nylon for the shoulder straps. Compared frame 7 on the coat before and after and reviewed six 1080p dialogue poses. Clay geometry unchanged from v186. Reviewed 20 samples of 111 in the freeway arrival including the board reveal. The opening upper right platform is still grey and the hand is partly cropped later. Controller unavailable. 0/9 tasks, 0/5 characters and 0/122 intros signed off. Historical native loads 122/122. Complete animation coverage and real campaign replay remain unverified.

### Null on Elevated Freeway v188

A ray from the opening view hit sw_ramp_island. Reused the seven actual base edges on each of four islands for the curb and contact at pavement height. Restored overrides at handoff. Widened the end of the Null approach on this map. Checked the left palm and prop pivot during playback, ten opening poses, 404 floor rays, 20 samples of 111 frames including board reveal. Reviewed opening and end crops. SDL calibration unavailable. Gallery 32 has 94 motion pending, 28 rework and no final approval.

### Street 08 v189

Matched the outside lane from nine samples of the original texture. First render only covered the lower road because the feeder has two materials. Now a continuous gutter follows both surfaces. Reviewed frame 44 at full pixel scale and 20 samples of 111 including board return. A light mark outside the drain and dark window sill remain. Gallery 33 has 95 motion pending and 27 rework. No controller check.

### Civic Plaza v190

West glazing sat behind the concrete, exposing only a floating black sill. Shifted both windows outward 102 mm and lowered them 180 mm in these shots only. Checked glazing in front of wall, contact, restoration and board return. Reviewed two 111 frame clips at 20 samples each and two native crops. Bright orange hair on Rook still needs review. Gallery 34 has 97 motion pending and 25 rework. SDL calibration unavailable.

### Two shelter routes v191

Extended west threshold behind Null and rounded the sofa cushions behind Oracle. Reviewed detail stills, three strips and 20 samples of each silent 1080p24 clip through the board transition. Both decode to 111 frames. The rug remains soft beside the sofa. Five GPU tests passed, 305 deselected. Mixed gallery arrival-gpu-35 has 122 verified strip hashes, 23 REWORK and 99 MOTION_PENDING. SDL device errors prevent controller validation. The 122/122 native matrix predates these edits. No complete animation inventory, 0/9 tasks signed off, 0/5 characters and 0/122 intros artistically approved.

### Lounge seating v192

Measured a 45 mm gap from floor to frame in the Oracle refuge. Inset the base 32 mm and shaded its footprint. Keep both sofas and the separate armchair dressed together in the wide shot. Checked the chair before and after in safe192beast.png and safe192cchair.png. Rook has two sofas. The five GPU tests include counting the bases and cushions, checking their elevation and removal, and restoring tactical meshes. 305 deselected. Reviewed 20 samples of safe192c.mp4 through board reveal, 111 frames at 1080p24 silent. 404 floor rays checked. The rug still looks soft and the neck lacks relief behind the jaw in oracle192coat.png. Mixed gallery arrival-gpu-36 has 122 verified strip hashes, 23 REWORK and 99 MOTION_PENDING. Controller unavailable due to SDL calibration errors. Previous 122/122 native matrix predates these edits. Animation set coverage unverified. 0/9 tasks signed off, 0/5 characters and 0/122 intros artistically approved.

### Oracle neck v193

Resculpted the sides of the neck after subdivision in Oracle.blend and exported the shared studio GLB. Across two sections on each side, the crest projects 4.86 and 6.09 mm above the mean of the flanks. Inspected six colour and six clay frames, three profile pairs with and without the collar, and compared frame 90 of the refuge intro. The change is subtle under the high collar. Profile shows detached hoops and stretched grain behind the jaw. Reviewed the board reveal. 48 passed, 263 deselected. SDL controller unavailable. No new full matrix or artistic approval.

### Oracle earrings v194

The profile camera revealed floating hoops. Moved both forward 12 mm, up 2 mm and inward 3.1 mm. The previous nearest sampled lobe gap was 7.10 mm. The new contact test passes on both sides within 1.5 mm and verifies lower clearance above 5 mm. Reviewed colour and clay at 0, 3.2 and 5.5 seconds from each side. Both hoops track the lobes clear of the collar. Both dialogue movies decode to 168 frames at 1080p24. No artistic signoff yet.

### Oracle neck material v195

Used 3D noise in rest space below the ear. The horizontal to vertical two-pixel luminance difference ratio at 3.2 seconds changed from 0.47 to 1.16. GPU test studio_oracle_neck.gd isolates the same area. Reviewed six dialogue frames, the clay and Arcade comparison, tactical frame 90 and the board reveal. Oracle still has a more compact crest and wider collar opening than male_16. The v194 clay film uses the same geometry. Colour 168 frames and arrival 111 frames, silent 1080p24. GPU selection 50 passed, 263 deselected. Controller USB setup failed. Previous full 122/122 native matrix predates this model, 0/122 intros and 0/5 characters signed off, 0/9 tasks complete. Full animation coverage unverified.

### Oracle lapels and forelock v196

Narrowed the clear opening at 1.20 m from 116 to 53 mm. The first trial flattened the dart. A tighter upper lip hid up to 59 jaw pixels. Restored clearance at chin level and shaped the chest separately. Final GPU selection 51 passed, 263 deselected including zero jaw pixels lost and no back-flap leaks across 168 frames. Added forward volume and 56 short locks under the outer sweep. Compared Arcade male_16, six paired colour and clay samples at 1080p24, front and quarter walk shots and the Holo Square return (111 frames, all five present). Loose outlined hairs remain, coarse zipper spacing and a horizontal knit transition are visible in zip196.png. Controller not verified. No cast or map signoff.

### Oracle shirt and zipper v197

The shirt stopped across the open jacket. Extended the ribbed panel below the zip and added small folds. The two rows now use alloy with 84 shorter teeth per side, staggered by about 2.35 mm. Compared the same 10 percent walk phase before and after in tailoring197.png, plus 60 percent in zip197b.png. The horizontal line is gone. Check the upper ends against the facing again under side lighting. Reviewed 12 paired dialogue samples and the Arcade comparison. Both silent 1080p24 films decode to 168 frames. GPU selection 52 passed, 263 deselected. SDL controller not verified. The Holo Square clip predates this shirt. Full native matrix last passed on an earlier revision. No artistic approvals, 0/9 tasks, 0/5 characters, 0/122 intros. Complete animation coverage unverified.

### Oracle swept locks v198

The upper locks were rigid. Five colour groups now flex between anchored ends. The 24 fps dialogue peaks at frame 35 for the arch and 37 for the loose curl. The walk uses the existing stride response. Inspected nine paired samples across the two gestures, male_16 comparison and both 168-frame 1080p24 silent outputs. Some loose hairs still stand out in silhouette. 57 passed, 259 deselected. Controller calibration unavailable. The matrix is underway with an outdated expected Wraith material list found on the first eight runs. No signoff.

### Wraith-7 enamel and editable sources v199

The tactical probe rejected the eighth finish on the first eight runs of arrival-matrix-24. The exported GLB has two ochre chest inserts. Checked the material assignment and metallic and roughness factors in the GLB and the enamel flag on each tactical material. All eight reruns passed in arrival-matrix-24-recheck. The broader run is still in progress. Wraith and native selection 23 passed, 294 deselected. Opened all five .blend sources in Blender 4.5.9 with autoexec disabled. No missing file images or linked libraries, four packed face images and 17 bones per human. Wraith uses a rigid pivot hierarchy. Evidence in check_blends199.json. This does not certify external Godot shader textures or artistic quality.

### Five-agent review v200

[Reel inventory and remaining visual differences](reports/cinematic_cast_200.md). The silent dialogue uses the open channel to link Longshot, Oracle, Null, Wraith-7 and Rook. Independently decoded and compared all 840 frames against their source films. Reviewed each cut, midpoint subtitle and comparison samples. The separate comparison places the Arcade reference beside the colour and clay takes. It crops the sides and labels the actual takes used, including earlier clay for Longshot and Null. This is a local review export, not an in-game sequence. No artistic approval inferred.

### Full native run v201

Ran `python -m tools.verify_studio_arrivals OUTPUT --workers 2` with the full five-agent squad and the Oracle v198 mesh. Original arrival-matrix-24 exited 1 with eight early failures from the obsolete Wraith material check. The corrected probe loaded on subsequent launches. Reran those eight keys via --only into arrival-matrix-24-recheck with exit 0. Retained all initial failures. [Per-map evidence](reports/cinematic_native_201.csv) records the source directory and SHA256 of each accepted log. Rechecked the actual logs using assess against all catalogue keys and resolved model names and rejected errors or warnings.

122/122 native loads across 92 GLBs. 122 board reveals, 610 picks, moves and cover returns, 3660 route stops, 1220 hits and 488 human coat recoveries. Leads Rook 31, Oracle 28, Null 23, Longshot 21 and Wraith-7 19. Headless checks do not establish visual quality, equipment fidelity, all combat animation sets, alternate squads on every map, controller operation or packaged campaign behaviour. 0/122 intros, 0/5 characters and 0/9 tasks signed off. Next inspect the Corporate Lobby counter behind Longshot.

### Longshot corporate lobby v202

The flat blue counter was actually north_west_sofas back. Replaced its two-surface proxy and seat with rounded blue upholstery during the intro. Restored both original mesh surfaces and removed the plinth, contact shadow and floor overlay before the board returned. Measured the cutaway with floor rays and covered the blurred wall imprint with a mitred threshold. 8 GPU checks passed, 118 deselected. Five affected routes passed native playback and movement. Inspected 20 samples of lobby202.mp4 (1080p24 silent, 111 frames), three stills and the wide shot. Middle tiles still soft. Gallery arrival-gpu-37 verifies 122 hashes, 22 REWORK, 100 MOTION_PENDING. No signoff. Controller calibration unavailable.

### West laboratory v203

Reviewed 20 samples of 111 frames including the tactical return and 404 floor rays. Temporary materials on four surfaces. Corrected misplaced test code after a NameError. Final targeted GPU run 3 passed, 0 failed or skipped, 124 deselected. Native laboratory check passed. The 122/122 native matrix predates this pass. Mixed gallery 38 has 101 pending and 21 rework. 0/9 tasks, 0/5 approved characters and 0/122 intros approved. Full animation inventory unknown. Controller not tested after SDL calibration errors. Check the breastplate against robot_66 next.

### Wraith-7 mantle v204

The mantle has separate finishes from the helmet. At 5.5 seconds the 60 by 46 patch shows 213 ochre pixels and 71 dark pits, previously zero each. Removed a continuous orange rim after visual comparison. No geometry change. CYBERCITY_TEST_STUDIO_GPU=1 with pytest on test_studio_cast.py and test_studio_native_cast.py filtered by wraith or west_lab_benches gave 21 passes, 0 failures, 0 skips and 298 deselected. The default 720p movie was superseded by two isolated 1920x1080 viewport renders at 24 fps. Inspected six paired samples and compared against robot_66 in the 168-frame trio. A bright shoulder reflection at about one second and weak reactor spill remain. The gallery and native matrix predate this change. 0/9 tasks, 0/5 characters and 0/122 intros signed off. Full animation count unknown. SDL controller and packaged campaign not verified.

### Wraith-7 guard and reactor v205

Reduced flash while retaining scratched metal. Tested both colour and clay, six paired poses in 1080p and a ten-frame shoulder sample. See docs/reports/cinematic_cast_205.md for the failed duplicate check and verified fix. GPU selection wraith or partial_studio_formation or west_lab_benches on both studio test files passed 26 with no failures or skips and 294 deselected. One lab recheck, prior 122/122 matrix predates these materials. 0/9 tasks, 0/5 characters and 0/122 intros approved. Animation coverage unknown. SDL controller and packaged campaign not verified.

### Longshot fine jersey v206

Compared opening pose and six paired colour and clay frames, main 840-frame edit verified. See docs/longshot_closeup.md. 52 targeted passes with 269 deselected and no skips. Separate tests/test_longshot_studio.py gave 7 passes and 2 failures in the existing shoulder shape. Native lobby return passed. No new approval, 0/9 tasks, 0/5 characters and 0/122 intros, previous native matrix predates these materials. Full animation count unknown. SDL controller and packaged campaign not verified.

### Longshot shoulder profile v207

See docs/longshot_closeup.md for the two exports and seven measured sections. Final GPU-enabled selection covers the Longshot suite, studio cast Longshot and deltoid cases, native lobby arm and portrait light. 50 passed, 0 failed or skipped, 280 deselected. Inspected six colour and clay samples and opening shoulder comparison. Native hall replay passed. Earlier 122/122 native matrix predates this body. 0/9 tasks, 0/5 characters and 0/122 intros approved. Full animation count unknown. SDL controller and packaged campaign not verified.

### Longshot lip roll and harness v208

See docs/longshot_closeup.md. Fixed a visible lower lip pinch and discontinuity at frame 104. Targeted tests on studio cast, Longshot and native cast with GPU enabled gave 55 passes, 0 failed or skipped, 276 deselected. Lobby recheck passed. Timed silent line only. 0/9 tasks, 0/5 characters and 0/122 intros approved. Previous matrix predates this model. Full animation count unknown. SDL controller and packaged campaign not verified.

### Null lining and gaze v209

See docs/reports/cinematic_cast_209.md. Tested Longshot and Null, dialogue motion and garage with GPU enabled. 88 passed, 0 failed or skipped, 244 deselected. Garage rechecked after final sheen in arrival-null-209c/results.csv. Earlier 122-map matrix predates these materials. 0/9 tasks, 0/5 characters and 0/122 intros signed off. Animation coverage unknown. SDL and packaged campaign not verified.

### Oracle collar v210

Reduced the front-side roll from 150 mm to 138 mm lateral reach and lowered its peak on each side by 12 and 19 mm in the 40 to 120 mm forward band. The nape remains at 1511 mm. Added twill on the stand and lining. Checked six colour and six clay poses, compared with agent_male_16 and reopened Oracle.blend with packed face. Project and review GLB SHA-256 082339d4cec244894cd3118f4e31cfa66c63de4ab5722c5d8116898fbec1f032. Both Godot jaw and back flap masks passed 168 frames, with 54 passes, 0 failures or skips and 269 deselected in the GPU selection. Holo Square native check passed. The amber cast inside the collar and high hairline remain for review. 0/9 tasks, 0/5 characters and 0/122 intros approved. Prior 122-map matrix predates these materials. Full animation count unknown. SDL and packaged campaign not verified.

### Rook stand v211

See docs/reports/cinematic_cast_211.md for the collar masks, packed Blender check and two 840-frame reels. GPU selection across studio cast, Longshot and native lip and collar checks passed 208 tests with 0 failures or skips and 124 deselected. Data Vault passed with Rook. The 122/122 native matrix predates these edits. 0/9 tasks, 0/5 characters and 0/122 intros approved. Full animation count unknown. SDL controller and packaged campaign not verified.

### Rook silhouette v212

Lifted the quilt channels clear of the clavicle and added 2.8 mm of ease over the shoulder. Rejected the first pass with protruding quilt ribs and high stray hairs. Compared rookmask212 and rookmask212b at frames 24, 61 and 132. Checked six poses in colour and clay plus agent_male_14 at 2.5 seconds. The 5th and 95th percentiles of front hair x above 1.63 m changed from -40/+42 to -53/+37 mm. The part opens up, but the swept locks are still more uniform and the shoulder stiffer than in Arcade. Reopened Rook.blend with packed face. Project and review GLB SHA-256 BDA0D9547CA9D9ABAD8EC2F47703A032BA20BD5D20AE2FDFD67396221D84F4EF. Two 1080p24 reels of 840 frames. All decoded dialogue frames match their sources. Checked the changed cut at 28 seconds. GPU tests 53 passed, 0 failed or skipped, 271 deselected. Data Vault passed with Rook. The older 122/122 native matrix predates these changes. 0/9 tasks, 0/5 characters and 0/122 intros approved. Animation coverage unknown. SDL controller and packaged campaign not verified.

### Rook arm return v213

New BackswingL and BackswingR morphs compress the rear shoulder by up to 7.3 mm while reducing the front crease by 49 percent of its forward displacement at full weight. The shared Godot driver reads the elbow in chest space. Over 168 dialogue frames the right weight ranged from .013 to .431 and the left stayed at zero as its elbow remained forward. Reviewed rear walk phases 0 and .5 before and after, plus two samples from each quarter and front. The fold changes sides while the rear panel edges still look square. Checked six clay poses, colour vs agent_male_14 at 2.5 seconds and the changed cut at 28 seconds. Rook.blend reopened with packed face. Project and review GLB SHA-256 61E748EC3B32E6418C946DFBF488CA96A72B7D0B086CF4875A53F353EAD3CF44. Both 1080p24 reels have 840 frames. All decoded dialogue frames match their sources. GPU selection 54 passed, 0 failed or skipped, 271 deselected. Data Vault passed with Rook. The older 122/122 native matrix predates these changes. 0/9 tasks, 0/5 characters and 0/122 intros approved. Animation coverage unknown. SDL controller and packaged campaign not verified.

### Rook rear panels v214

Curved the inner corners into the armhole with offset binding and stitching. Reduced broad dye variations and matched the back and sleeve cap leather to the saddle. Compared front and rear at phases 0 and .5 in rook214back.png and two early walk samples at four angles. The square tabs are gone. A broad highlight persists near the waist. Checked colour vs agent_male_14 at 2.5 seconds and the changed cut at 28 seconds. Rook.blend reopened with packed face. Project and review GLB SHA-256 BDFE08C5D62C0F344D3D878B3F4B328E6B2632F0E1FC0906DDF6399BC825474D. Both 1080p24 reels have 840 frames. All decoded dialogue frames match their sources. GPU selection 55 passed, 0 failed or skipped, 271 deselected. Data Vault passed with Rook. The older 122/122 native matrix predates these changes. 0/9 tasks, 0/5 characters and 0/122 intros approved. Animation coverage unknown. SDL controller and packaged campaign not verified.

### Oracle medical clinic v215

The catalogue floor contains blurred footprints below the beds and removed west wall. Traced the opening at 0.54, 2.1 and 3.7 seconds. Added two 25 mm steel bases with contact shadows at the eight measured leg positions and an inset service channel on the intro floor only. Checked restoration, native handoff and movement on both clinic routes. GPU selection 5 passed, 0 failed or skipped, 123 deselected. Reviewed 20 samples of clinic215c.mp4 (1080p24 silent, 111 frames) including the board reveal. 404 floor rays passed. Bedding still looks flat. Gallery arrival-gpu-39 verifies 122 hashes including 121 previously retained strips. 20 REWORK, 102 MOTION_PENDING. Prior 122/122 native matrix predates these edits. 0/9 tasks, 0/5 characters and 0/122 intros approved. Animation coverage unknown. SDL controller and packaged campaign not verified.

### Two server rooms and control centre v216

Traced both server room floors at 0.54, 2.1 and 3.7 seconds. Replaced the first intersecting vent runs with a bolted hatch over the corner for Oracle. Null uses a straight grille beside the racks. The GPU checks compare the foreground against the bare floor and verify an unchanged aisle. Longshot now has a steel plate in contact with all four desk legs. Verified restoration and native handoff with movement on all three maps. GPU selection 6 passed, 0 failed or skipped, 125 deselected. Reviewed 20 samples each of oracle216.mp4, null216.mp4 and control216.mp4 including board reveals, 111 frames per silent 1080p24 clip and 404 floor rays each. The console artwork and blue floor motif are soft. Check fine grille edges at playback speed. Gallery arrival-gpu-40 verifies 122 hashes, including 119 retained strips. 17 REWORK, 105 MOTION_PENDING. Older 122/122 native matrix predates these edits. 0/9 tasks, 0/5 characters and 0/122 intros approved. Animation coverage unknown. SDL controller and packaged campaign not verified.

### Research airlock and west containment bank v217

Mapped the offset airlock sill and containment floor at 0.54, 2.1 and 3.7 seconds. Cleared the west partition and rack for the camera, dressed the north worktop and aligned the steel base with its four feet. The first GPU run found two of three glass cylinders. Increased west bank reach to 9 m and reran all six checks. Verified both hidden meshes, surfaces and floor restoration. GPU selection 6 passed, 0 failed or skipped, 127 deselected. All four native lab routes passed selection, movement and return. Reviewed 20 samples each of wraith217.mp4 and rook217d.mp4 including board reveals, 111 frames per silent 1080p24 clip and 404 floor rays each. Check the floor reflections and edge of the service plate in motion. Gallery arrival-gpu-42 verifies 122 hashes, including 120 retained strips. 15 REWORK, 107 MOTION_PENDING. Older 122/122 native matrix predates these edits. 0/9 tasks, 0/5 characters and 0/122 intros approved. Animation coverage unknown. SDL controller and packaged campaign not verified.

### Cyber cafe terminals v218

Mapped the four rear panels on the shared steel surface with the imported 0.55 scale. Added recessed vent shading, recessed seams and station lights, then raised blue spill after the first capture. Verified desk contacts against batched leg vertices, rear light contrast and restoration. Both native cafe routes passed. GPU selection 4 passed, 0 failed or skipped, 130 deselected. Reviewed 20 samples of cafe218.mp4 including board reveal, 111 frames silent 1080p24 and 404 floor rays. Housings still dark. Gallery arrival-gpu-43 verifies 122 hashes, including 121 retained strips. 14 REWORK, 108 MOTION_PENDING. Prior 122/122 native matrix predates these edits. 0/9 tasks, 0/5 characters and 0/122 intros approved. Animation coverage unknown. SDL controller and packaged campaign not verified.

### Null warehouse rack v219

Shaded recessed grips, straps, closure hardware and tape on nine nearby cases. Reduced heavy outlines after the first capture. Kept all three top artwork surfaces, grounded the shelving and dressed the west cutaway. Both warehouse routes passed native playback, selection, movement and return. GPU selection 5 passed, 0 failed or skipped, 130 deselected. Reviewed 20 samples of warehouse219.mp4, 111 frames silent 1080p24 with board reveal and 404 floor rays. The wall edge and shelving still look angular. Gallery arrival-gpu-44 verifies 122 hashes, including 121 retained strips. 13 REWORK, 109 MOTION_PENDING. Prior 122/122 native matrix predates these edits. 0/9 tasks, 0/5 characters and 0/122 intros approved. Animation coverage unknown. SDL controller and packaged campaign not verified.

### Market and transit platform v220

Reviewed seven concrete parts at the market and two platform surfaces at the station. Reduced directional staining after the first capture. Verified roof preservation, foundation and material return, 4 GPU passes, no failures or skips and 133 deselected. Both market routes and the station passed native checks. Reviewed 20 samples per silent 1080p24 clip including board reveal, 111 frames and 404 rays each. The roof remains soft and the station background has plain blocks. Gallery 45 verifies 122 hashes with 120 retained strips, 111 motion pending and 11 rework. Earlier 122/122 native matrix predates these changes. 0/9 tasks, 0/5 characters and 0/122 intros approved. Animation coverage unknown. SDL controller and packaged campaign not verified.

### Longshot dyed yarn v221

Compared three native 1080p captures in the opening pose. The mean absolute luminance difference six rows apart on the sternum went from 2.12 to 4.37 and settled at 2.93 after reducing the bands. The comparison shows baseline above and retained version below. Preserved the separate rib binding and existing geometry. The first movie was clamped to 720p. Set the Godot viewport before loading the scene and verified the second silent subtitled MP4 at 1920x1080, 24 fps and 168 decoded frames. Reviewed eight samples. Dark wedges remain at both armholes. GPU selection 47 passed, 0 failed or skipped, 161 deselected. Prior reels and 122/122 native matrix predate this change. 0/9 tasks, 0/5 characters and 0/122 intros approved. Animation coverage unknown. SDL controller and packaged campaign not verified.

### Longshot axillary fold v222

The green backdrop identified the dark opening above the binding. Sculpted the underside of the shoulder and eased both elbows inward with a slight release during speech. The two upper regions went from 492 and 563 green pixels to 49 and 76. The lower gaps retain 1588 and 1781. Reviewed front and quarter walk phases 0 and .5. The walk review uses studio materials and does not verify the tactical shader. GPU selection 60 passed, 1 failed, 0 skipped and 285 deselected. Lobby lit mean 104.995 was too low. Increased tactical arm bounce. Lobby and bridge rerun 2 passed, 135 deselected, no failures or skips. Lobby means 105.93 and 74.02. Market native playback and movement passed before the lighting change. Reopened Longshot.blend with 53514 body vertices and packed face. Project GLB SHA-256 FBE69C074DF0C5A6B6B4E27844057ACDDDC4FDAE0B6D00E0765C826E1349C1F5. Reviewed six colour and clay samples and the cut to Oracle. Two 1080p24 reels of 840 frames. All decoded dialogue frames match. Hair and collar darker than agent_male_49. Previous 122/122 native matrix predates these changes. 0/9 tasks, 0/5 characters and 0/122 intros approved. Animation coverage unknown. SDL controller and packaged campaign not verified.

### Walking review with battle materials v223

Use res://scenes/studio_tactical_review.tscn with --catalogue=E:/CyberCity2085-3d-runtime/current-catalogue --capture=E:/CyberCity2085-3d-runtime/previews/longshot-closeup/turn223 --clip=Walk --sample=0.1 --battle-materials --turntable after the Godot argument separator. The optional switch invokes the live battle installation for all five. The lighting stays fixed for comparison. Inspected four views and both arm swing extremes for Longshot. The inside of the upper arm remains dark. The rear vest has a broad reflection and the Rook sleeve caps look stiff. GPU selection 5 passed, 0 failed or skipped, 196 deselected. The 122/122 native matrix predates v222. 0/9 tasks, 0/5 characters and 0/122 intros approved. Animation coverage unknown. SDL controller and packaged campaign not verified.

### Longshot rear padding v224

Godot renamed duplicate pieces with underscores. Only three of six hide parts and three of ten woven straps had the intended finish. Checked all sixteen after fixing the suffix match. The rear highlight persisted. Added three oblique compression seams and reduced reflected intensity on the rear pad. Under the fixed turntable light the right sample dropped from 87.75 to 55.13 mean grey and retained 13.48 standard deviation. Left mean 47.83. Check the bright spine and underarm shadows in other locations. GPU selection 12 passed, 0 failed or skipped, 336 deselected. Native cast at Police Records and ruined downtown. Market playback 404 rays and board reveal, 20 samples of 111 frames reviewed. Six colour samples and cut to Oracle reviewed. Both silent 1080p24 reels 840 frames, decoded dialogue matches sources. Reused v222 clay as geometry is unchanged. Earlier 122/122 native matrix predates these changes. 0/9 tasks, 0/5 characters and 0/122 intros approved. Animation coverage unknown. SDL controller and packaged campaign not verified.

### Covered torsos and sleeves v225-226

Rook's sleeve cap intersected the saddle on the backswing. Lowered the cap,
rolled the edge inward and added bilateral corrective folds. At phase 0.5
the marked overlap fell from 5035 to 1225 to zero pixels in the diagnostic
crop. Reviewed 32 walk samples before fitting the new crew necks.

The four human models now use fitted geometry bound to their own skeletons.
Longshot has charcoal and plum sleeves folded at the elbows. The other three
retain their long jackets over a fitted insert. Reopened Longshot, Rook,
Null and Oracle in Blender 4.5.9 under E:/CyberCity2085-3d-runtime/longshot-studio.
Their layers have 7173, 4241, 4375 and 4157 vertices respectively, two UV
sets and armature weights. Wraith-7 retains the existing plated body.

Run Godot with --path godot/combat_missions_ui --audio-driver Dummy
--fixed-fps 24 --script res://tests/studio_coverage.gd on a GPU.
At 960x540 the marker detected 48126, 6298, 8147 and 135 pixels with the
layers hidden in the same order. No marked pixels were visible across
168 frames per actor with clothing. This checks selected body regions in
dialogue. The sleeve now uses three projections to remove rings under lobby
lighting. Local high-pass contrast fell from 4.93 to 2.85.

Evidence under E:/CyberCity2085-3d-runtime/previews/longshot-closeup.
Reviewed humans226.png, turn226.png, cast226.mp4 samples and the transitions
in cast-dialogue226.mp4. Both silent 1080p24 reels decode to 840 frames.
All five dialogue segments match the individual decoded clips
(dialogue226-frames.csv). Use rook226.mp4 for Rook. The superseded v225
preview is damaged. Reviewed market226.mp4 with Longshot and overpass226.mp4
with Rook. The ground patch at the start of the overpass remains blurred.

Initial pytest run of test_studio_cast, test_longshot_studio and
test_studio_native_cast collected before adding the last checks had 287
passes and 62 skips. Separate GPU selection with CYBERCITY_TEST_STUDIO_GPU=1
had 21 passes and 329 deselections. Final fitted_layer or backswing_folds_stop
selection had 5 passes and 203 deselections. No failures. Runs overlap.
See checks226.txt and gpu226.txt. Full GPU suite and packaged campaign
not verified. SDL controller calibration warning persists.

The previous 122/122 native load matrix predates these costumes.
0/9 tasks, 0/5 characters and 0/122 intros artistically approved.
Full animation coverage unknown. Next review the overpass framing,
sleeve shadows and remaining map arrivals with the new wardrobe.

### Collapsed Overpass v227

The approach now holds the first step through 0.82 s, then arcs from
profile towards Rook's eyes. Earlier trials clipped the foot at 0.74 s,
crossed the board edge at frame zero or cropped the head at 0.62 s.
Final native playback kept the figure inside the 24 px margin at frames
9-18 and all 404 corner rays on the board. The five agents were present.
The board returned at frame 101. Reviewed 20 samples of 111 frames
in overpass227.png and compared the closing frames in vs227.png.
See E:/CyberCity2085-3d-runtime/previews/longshot-closeup/overpass227.mp4.

At 0.54 s, local high-pass contrast in the lower left dust patch rose
from 0.05 to 3.54 with the same camera. The painted pavement is preserved.
The temporary ramp and street finishes were removed on return. The ramp
edge remains dark and the background is still softer than the character.
Run tests/test_studio_native_cast.py with CYBERCITY_TEST_STUDIO_GPU=1 and
-k "overpass or apartment_block or residential". 5 passed, 0 failed or skipped, 134 deselected.
The 122/122 historical native load matrix predates this pass. Artistic
approval remains 0/122 intros, 0/5 characters and 0/9 tasks. Animation
coverage unknown. Full suite and packaged campaign not run. SDL gamepad
warning persists. Next inspect Flooded Civic Square in motion.

### Oracle at Flooded Civic Square v228

The first step was tight at the right toe (1074.71 px at 0.408 s).
Held the camera wide before rotating towards the final three-quarter view.
The bus now has a worn stripe, corroded seams, dark rubber and circular
hub faces cut in the shader. The square source meshes remain unchanged.
The car stood on a blurred rectangle crossing the water and street meshes.
Both now share world-space ripples, fading into the original pavement.
The first regular wave pattern was too conspicuous. Broke up the highlights
using filtered surface noise. Ripples are static and the distant paving
remains soft.

Review files under E:/CyberCity2085-3d-runtime/previews/longshot-closeup.
vs228.png compares both cameras at 0.54 and 3.7 s. Reviewed 20 samples
from square228final.mp4 in square228final.png. Five agents present, frames
9-18 in the first-step margin, 404 floor rays, board reveal after frame 101.
The clip decodes to 111 frames at 1080p24. The GPU check tracks the water
and 33 bus surfaces including four hubs through the return.

Run tests/test_studio_native_cast.py with CYBERCITY_TEST_STUDIO_GPU=1 and
-k "flooded_civic_square or overpass or residential". 4 passed (137 deselected), then 3 passed with -k apartment_block (138 deselected). No failures or skips.
The 122/122 historical native load matrix predates this pass. Artistic
approval remains 0/122 intros, 0/5 characters and 0/9 tasks. Animation
coverage unknown. Full suite and packaged campaign not run. SDL gamepad
warning persists. Reviewed plaza229.png at 0.54, 2.1 and 3.7 s. Next inspect Longshot in motion and the plain stall panels and feet behind him at Scavenger Plaza.

### Longshot at Scavenger Plaza v229

Tracked the first step towards the face using the overpass camera arc.
Three western stalls received 46 temporary finishes including 9 trays,
worn counters, vented salvage and 22 supports extended to meet the paving.
The first shadow planes were below the floor because the measured height
was rounded to -0.03 m. At the exact -0.025 m floor height, toggling
the shadows at 0.54 s darkened the trestle and canopy post samples by
21.97 and 23.01 green levels on average, from zero before. Tray unchanged.
The tactical return check inspects all dressed parts and contact planes.

See E:/CyberCity2085-3d-runtime/previews/longshot-closeup/vs229.png
for 0.54 and 3.7 s comparisons, plaza229d-frames/shot-bare.png for the
shadow control and plaza229final.mp4 for 111 frames at 1080p24.
Reviewed 20 samples in plaza229final.png. Five agents present, frames
9-18 in the first-step margin, 404 floor rays, board reveal after frame 101.

Run tests/test_studio_native_cast.py with CYBERCITY_TEST_STUDIO_GPU=1 and
-k "scavenger_plaza or flooded_civic_square or overpass". 6 passed, 0 failed or skipped, 137 deselected.
The earlier 122/122 native matrix predates this pass. Artistic approval
remains 0/122 intros, 0/5 characters and 0/9 tasks. Animation coverage
unknown. Full suite and packaged campaign not run. SDL gamepad warning
persists. Ground art remains soft. Reviewed eight blink samples in blink229.png. Next review the vehicle behind Oracle in downtown230.png. Ruined Downtown 06 uses the 01 GLB and the source PNG hashes are identical.

### Ruined Downtown 01 and 06 v230

The two missions share a GLB but Rook starts closer to the boundary
than Oracle. The original north-west wreck projected street artwork on
its deck behind Oracle's head. For the intro, reuse the north car mesh
from the same scene within the stripped car footprint. Ground its lowest
point at -0.025 m and darken the street under the wheels. The shadow
toggle changed the mean level under the car by 12.71 and the opposite
wall by zero. Continue the concrete finish across the six wall tops.
The street illustration is still soft and the car roof clips the upper
frame in the opening. The closing portrait now clears the wreck.

The first camera trial cut into the right foot margin in both missions.
Adjusted the arc and opening separately for the two clearances. Reviewed
vs230.png, downtown230oracle.png and downtown230rook.png under
E:/CyberCity2085-3d-runtime/previews/longshot-closeup. Both matching MP4s
include the board reveal, 111 frames at 1080p24. Five agents present,
frames 9-18 in margin, 404 floor rays each. The playback probe checks
all sixteen original parts restored and the temporary car freed.

Run tests/test_studio_native_cast.py with CYBERCITY_TEST_STUDIO_GPU=1 and
-k "ruined_downtown or concrete_returns or overpass_dust". 9 passed, 0 failed or skipped, 137 deselected.
The earlier 122/122 native matrix predates this pass. Artistic approval
remains 0/122 intros, 0/5 characters and 0/9 tasks. Animation coverage
unknown. Full suite and packaged campaign not run. SDL gamepad warning
persists. The three Wraith-7 samples in market231.png show street artwork on the west_mid_ruin surfaces. Review Burned Market Block 07 next.

### Wraith-7 in Burned Market Block 07 v231

This variant uses the same base mesh as 02 but approaches a different
ruin. Replaced the street projection over ten concrete parts and the
roof remnant during the intro. Applied rust to the steel and corrugation
to the shutter. The 19 west ruin meshes and ground contact are checked
on return. Reduced the final angle to clear the edge of the wall behind
the helmet. The closing eye crops contained 617 and 440 bright magenta
pixels. Check the right harness reflection and reactor highlights again.

Evidence under E:/CyberCity2085-3d-runtime/previews/longshot-closeup.
Reviewed vs231final.png and 20 samples in market231final.png.
market231final.mp4 includes 111 frames at 1080p24, five agents present,
frames 9-18 in margin, 404 floor rays and board reveal after frame 101.
Run tests/test_studio_native_cast.py with CYBERCITY_TEST_STUDIO_GPU=1 and
-k "west_market_robot or burned_market_block or flooded_civic_square or downtown_oracle".
6 passed, 0 failed or skipped, 142 deselected. Full suite and packaged campaign not run. SDL gamepad warning
persists. The earlier 122/122 native matrix predates this pass. Artistic
approval remains 0/122 intros, 0/5 characters and 0/9 tasks. Animation
coverage unknown. Next review Longshot at Collapsed Overpass 08.

### Longshot at Collapsed Overpass 08 v232

Both overpass missions use the same ramp. Applied the concrete finish
to 08 and chose a wider approach for the added clearance along this route.
The former x+z projection nearly cancelled across the diagonal edge.
Projecting onto the dominant horizontal extent restored the grain.
Added a height-dependent approximation of sky bounce and a worn ochre
band to the kerb. At 0.54 s the mean greys in the two diagonal samples
rose from 6.44 and 7.10 to 31.55 and 36.81. The ground remains soft.

Evidence under E:/CyberCity2085-3d-runtime/previews/longshot-closeup.
Reviewed vs232.png, rook232.png for the other approach and 20 samples
in bridge232final.png. The 111-frame bridge232final.mp4 shows five agents
present in the mission, frames 9-18 in margin, 404 floor rays and board
reveal after frame 101 at 1080p24.
Run tests/test_studio_native_cast.py with CYBERCITY_TEST_STUDIO_GPU=1 and
-k "overpass or west_market_robot or downtown_oracle".
6 passed, 0 failed or skipped, 144 deselected. Full suite and packaged campaign not run. SDL gamepad warning
persists. The earlier 122/122 native matrix predates this pass. Artistic
approval remains 0/122 intros, 0/5 characters and 0/9 tasks. Animation
coverage unknown. The silent arrivals232.mp4 reel concatenates the four v230-232 clips including tactical returns. Verified 444 decoded frames in 18.5 s and reviewed joins232.png. The next Rook shot in flood233.png shows the 09 variant still needs the water treatment.

### Animated water at Flooded Civic Square 04 and 09 v233

Reused the shared bus and street finishes in 09. Rook now takes a profile
approach to keep the car away from his face. An earlier trial missed the
board by 97 mm. The final shot rises higher and narrows the opening lens.
Oracle retains the wider angle. Both shaders sample the same shot time
so seeking restores the wave phase. The moving ripples and glints are
procedural. The silhouettes of the wreck and its shadow stay stationary.

At 0.54 s, freeze the pose and camera and advance the water by 0.5 s using
--check-flood. Mean absolute grey changes were 4.71 in water, 0.0002 on
the actor and 0.004 on dry paving. Filtering the wet area and blending
normals separately reduced high-pass outliers from 2573 to 2 out of
54000 pixels. See flood233e-frames and flood233f-frames for both passes.

Evidence under E:/CyberCity2085-3d-runtime/previews/longshot-closeup.
Reviewed vs233.png and samples from flood233rook.mp4 and flood233oracle.mp4.
The combined silent arrivals233.mp4 decodes to 222 frames. Both individual 1080p24 clips have 111 frames, full first step in frames 9-18,
404 corner rays and board reveal after frame 101. The paving is still
soft in the foreground. Run tests/test_studio_native_cast.py with
CYBERCITY_TEST_STUDIO_GPU=1 and
-k "flooded_civic_square or overpass_longshot or downtown_oracle".
6 passed, 0 failed or skipped, 146 deselected. Full suite and packaged campaign not run. SDL gamepad warning
persists. The earlier 122/122 native matrix predates this pass. Artistic
approval remains 0/122 intros, 0/5 characters and 0/9 tasks. Animation
coverage unknown. The plaza234.png preview shows Rook between unfinished counters on Scavenger Plaza 10. Review the collar and market contacts next.

### Rigid cinematic accessory v234

The borrowed catalogue assembly showed separated surfaces above Rook's
glove. All five arrivals and the studio arrival review now share one
original rigid prop with chamfered panels, worn alloy and amber accents.
Rook's catalogue group stays hidden in the shot and recovers its prior
visibility afterwards. Combat equipment and dialogue assets are unchanged.

Evidence under E:/CyberCity2085-3d-runtime/previews/longshot-closeup.
Compare vs234.png at 3.7 s, same camera. Reviewed line234.png, robot234b.png,
longshot234.png, oracle234.png, null234.png and samples from plaza234final.mp4
(1920x1080, 24 fps, 111 frames, board reveal after frame 101, five present).
The final portrait crops the prop on Wraith-7, Oracle and Null. Revisit
these frames and the stalls on Plaza 10. Retained the MP4 and removed
240183382 bytes of regenerable frame files.

Run pytest tests/test_studio_native_cast.py -k "returns_to_same and
(neon_market_alley or 07_burned_market_block or expect-bypass)" and
pytest tests/test_studio_cast.py::test_tactical_studio_rigs.
14 passed, 0 failed, 0 skipped, 139 deselected in the first module.
Checks include a single visible mesh, rigid transform throughout playback,
skip and return. Full suite and packaged campaign not run. SDL gamepad
warning persists. Earlier 122/122 native loads predate the change.
Artistic approval remains 0/122 intros, 0/5 characters and 0/9 tasks.
Animation coverage unknown.

### Arrival framing v235

The earlier portrait push cropped the rigid prop by 165 px on Wraith-7
at Burned Market Block 07, 285 px on Oracle at Flooded Civic Square 04
and 206 px on Null at Billboard Avenue. Extend the lower edge gradually
between 1.35 and 3.8 seconds and preserve the top ray. This avoids
per-frame corrections that would track the hand oscillation.

At 1920x1080, the lowest projected vertex across 101 frames per agent was
at y=1030.8, 1035.6 and 1027.3 respectively. All vertices remain inside
a 24 px margin. Checked 404 board rays per take and the first footfall.
Reviewed portraits235.png at 3.7 s, robot235final.mp4 and its contact
sheet under E:/CyberCity2085-3d-runtime/previews/longshot-closeup.
The clip has 111 frames at 1080p24 including the return to play.
Oracle's eye and cheek sample moved up after reframing. The previous
crop included his collar and failed the skin colour test. Kept its
thresholds and moved the sample using oface235.png.

Run tests/test_studio_native_cast.py with CYBERCITY_TEST_STUDIO_GPU=1
-k "west_market_robot or burned_market_block and returns_to_same or flooded_civic_square or billboard_avenue".
8 passed after one targeted rerun, 0 skipped, 144 deselected. Full suite and packaged campaign not run. SDL gamepad warning
persists. Earlier 122/122 native loads predate the change. Artistic
approval remains 0/122 intros, 0/5 characters and 0/9 tasks. Animation
coverage unknown. Next review Longshot's vowel transitions.

### Longshot vowel timing v236

The lip rounding for son and ouvert now begins ahead of the jaw.
A symmetric time filter softens changes of direction without making
the result depend on playback order. At 24 fps the largest absolute
second difference of the Speak morph fell from 0.15215 to 0.10632.
The labial contact at frame 105 and peak stress are still tested.

Reviewed longshot236.png, longshot236clay.png, lips236.png (nine
before/after pairs), arcade236.png under the external preview root.
The corresponding colour, clay and Arcade comparison MP4s each decode
to 168 frames at 1920x1080, 24 fps. The left panel is the unmodified
agent_male_49 portrait. The updated model keeps the embroidered sleeve.
The reply remains silent with subtitles. The timing change is subtle.
The high crest and bright collar still differ from the reference.

Run pytest tests/test_longshot_studio.py
tests/test_studio_cast.py::test_longshot_speech_rolls_lower_lip_and_preserves_centre_width.
10 passed, 0 failed or skipped, including reverse seek over 168 poses.
Full suite and packaged campaign not run. Earlier native matrix 122/122.
Artistic approvals 0/5 characters, 0/122 intros, 0/9 tasks. Animation
coverage unknown. Next compare the crest and collar in the same light.

### Longshot swept crest and collar v237

Remodelled the crown and short fringe in the Blender generator. The
highest lock fell from 1.66941 to 1.65853 m. The loose ends on the
short side now sit above 1.54 m, retaining the brow strand opposite.
Reopened the delivery in Blender 4.5.9, verified packed longshot_face.png
and promoted it to E:/CyberCity2085-3d-runtime/longshot-studio/Longshot.blend.
The GLB serves the dialogue and tactical rig. Projecting the view onto
the strand normal plane softens individual highlights. Matte leather
on the turned lapel preserves the separately modelled piping. A first
pass left a pale seam at the part. Expose skin only at the sides in
the dialogue shader. Tactical shading retains its filtered temple fade.

Reviewed vs237.png, bridge237.png, arcade237.png, longshot237.png and
longshot237clay.png in E:/CyberCity2085-3d-runtime/previews/longshot-closeup.
The three MP4s decode to 168 frames each at 1920x1080 and 24 fps.
The comparison retains Arcade's original sleeveless reference on the
left. Both 3D views use the covered costume. The dialogue is silent.
Strands still read individually in strong rim light. Compare jawline
and beard density next. Removed 288773636 bytes of duplicate inputs
and intermediate frames after checking the videos and Blender copy.

```powershell
$env:CYBERCITY_TEST_STUDIO_GPU="1";python -m pytest -q tests/test_studio_native_cast.py::test_longshot_portrait_light tests/test_studio_native_cast.py::test_longshot_bridge_arm_and_temple_fade tests/test_studio_cast.py::test_studio_crown_has_hair_above_the_zero_v_pole tests/test_studio_cast.py::test_short_curls_pin_roots_and_move_tips tests/test_longshot_studio.py tests/test_studio_cast.py::test_longshot_swept_crown_and_tucked_temple tests/test_studio_cast.py::test_longshot_collar_returns_under_harness_and_closes_at_nape tests/test_studio_cast.py::test_tactical_studio_rigs --tb=short
```

21 passed, 0 failed or skipped. Full suite and packaged campaign not
run. SDL gamepad warning persists. Earlier 122/122 native loads predate
this pass. Artistic approvals 0/5 characters, 0/122 intros, 0/9 tasks.
Animation coverage unknown.

### Longshot jaw and copper stubble v238

The first sculpt left a small cleft. The final 238b pass has a softer
centre and broader masseter falloff. At height 1.433 m the lateral
extent of the jaw sample increased from 56.4 to 59.9 mm per side.
The chin now rises 1.26 mm from the centre to the lateral pad instead
of 2.88 mm. Compared 53514 body vertices to v237. 1426 changed by over
one micrometre, none in the sampled central lip or lower neck regions.
Checked sculpted pads at neutral, half and full speech deformation.
The shader turns the grain from chin to cheek and filters high frequencies
on the moving face. The initial heavy black flecks failed visual review.
The revised shader retains skin detail under the stubble. Blender 4.5.9
reopened the final packed Longshot.blend and confirmed jaw width before
promotion in E:/CyberCity2085-3d-runtime/longshot-studio.

Under E:/CyberCity2085-3d-runtime/previews/longshot-closeup, compare
vs238b.png (v237 left, 238b right, clay below), arcade238b.png and
longshot238b.png. The colour, clay and Arcade comparison MP4s with
suffix 238b each decode to 168 frames at 1080p24. Dialogue remains
silent. Retained both MP4 iterations and reclaimed 577573375 bytes of
intermediate data. Profile angles still need inspection. Next check
the cut into Wraith-7's mechanical reply and optical highlights.

```powershell
$env:CYBERCITY_TEST_STUDIO_GPU="1";python -m pytest -q tests/test_studio_native_cast.py::test_longshot_portrait_light tests/test_studio_native_cast.py::test_longshot_bridge_arm_and_temple_fade tests/test_studio_cast.py::test_studio_crown_has_hair_above_the_zero_v_pole tests/test_studio_cast.py::test_short_curls_pin_roots_and_move_tips tests/test_longshot_studio.py tests/test_studio_cast.py::test_longshot_swept_crown_and_tucked_temple tests/test_studio_cast.py::test_longshot_collar_returns_under_harness_and_closes_at_nape tests/test_studio_cast.py::test_tactical_studio_rigs tests/test_studio_cast.py::test_speech_moves_chin_below_lower_lip_and_preserves_upper_face tests/test_studio_cast.py::test_longshot_jaw_angle_and_chin_pads tests/test_studio_cast.py::test_longshot_speech_rolls_lower_lip_and_preserves_centre_width --tb=short
```

27 passed, 0 failed or skipped. Full suite and packaged campaign not
run. SDL gamepad warning persists. Earlier 122/122 native loads predate
this pass. Artistic approvals 0/5 characters, 0/122 intros, 0/9 tasks.
Animation coverage unknown.

### Wraith-7 response and Longshot profiles v239

Keep Rook's copper wave, facial markings, green backdrop and covered
costume. See rook239.png for the earlier and current costume at frame 66.
The six off-axis Longshot views in profile239.png show a continuous
chin and collar during the reply. The lateral views fall outside the
dialogue backdrop and are for geometry review only.

Two lights now follow the optical meshes. The mandible follows eight
uneven accents by one or two frames with a rest between the clauses.
A nod begins after the contact with the receiver. Blender 4.5.9 reopened
E:/CyberCity2085-3d-runtime/studio-cast/Wraith-7.blend and confirmed
the helmet parents both optics and the mandible. The timing lives in
Godot. Checked 28.54 mm minimum rail clearance, 2.20 mm fingertip gap
and 68.75 px minimum caption clearance at 1080p.

Under E:/CyberCity2085-3d-runtime/previews/longshot-closeup, reviewed
wraith239.png, arcade239.png and cut239.png. Colour, clay and comparison
clips each decode to 168 frames at 1080p24. reply239.mp4 is a separate
336-frame cut with Longshot. Removed 235749330 bytes of interim frames.
Run pytest tests/test_studio_cast.py -k wraith with CYBERCITY_TEST_STUDIO_GPU=1.
18 passed, 0 failed or skipped, 192 deselected. Earlier 122/122 native
loads predate current art. Full suite and packaged campaign not run.
Controller warning persists. No global approval, 0/5 characters, 0/122
intros, 0/9 tasks. Animation coverage unknown. Next review the five cuts
of dialogue together, then revisit the more uniform reactor surface.

### Radio exchange v240

The 35 second review master uses the following silent 1080p24 takes.
The 24 second dialogue edit shortens the holds while preserving every
subtitle and the end of Rook's reaction. Frame numbers are zero based.

| Agent | Review source | Local frames kept | Edit start |
| --- | --- | --- | --- |
| Longshot | longshot238b.mp4 | 0-128 | 0 |
| Oracle | oracle226.mp4 | 38-128 | 129 |
| Null | null226.mp4 | 30-131 | 220 |
| Wraith-7 | wraith239.mp4 | 8-119 | 322 |
| Rook | rook226.mp4 | 26-167 | 434 |

In E:/CyberCity2085-3d-runtime/previews/longshot-closeup, concatenate
the five clips in this order with ffmpeg -f concat -safe 1 -i
cast-dialogue240.txt -c copy -movflags +faststart cast-dialogue240.mp4.
Run python tools/cut_studio_dialogue.py MASTER OUTPUT from the repository
with this master and a fresh output filename. The tool assumes this
ordering. It checks dimensions, rate, count and absence of an audio track.

Reviewed cuts240.png at the four edits and cast240.png from the matching
840-frame comparison with Arcade and clay. Rook retains the green light,
facial markings and covered torso. Null's fringe still looks very even.
The master matches 840/840 decoded source images in dialogue240-frames.csv.
For canal240.mp4, compared all 576 frames after encoding against selected
master frames at 240x136. Maximum per-frame mean absolute RGB error was
0.31/255 (radio240.csv). Run pytest tests/test_studio_dialogue_edit.py.
4 passed, 0 failed or skipped. Full suite and packaged campaign not run.
No new native sweep. Earlier loads 122/122. Artistic sign-off still open
for all five characters and 122 intros. 0/9 tasks complete. Animation
coverage unknown. Next compare the silver fringe and collar on Null.

### Null and Rook close-up review v241

The owner approves the look of Null and Rook. Preserve null226.mp4 and
rook226.mp4 from the v240 montage in E:/CyberCity2085-3d-runtime/previews/longshot-closeup.
Keep the covered torsos, hair, lighting and facial markings. The alternate
Null groom is isolated under null241work and was reverted before acceptance.
Its GPU selection had 49 passes, one failed Null hairline gradient (32.89
against a limit of 28), zero skipped and 313 deselected.

For the approved pair, extract frame 131 from each clip with ffmpeg
-vf "select=eq(n\,131),crop=1080:1080,scale=144:144:flags=area,format=rgb24"
-frames:v 1 into tests/studio_references/<agent>.png. The GPU test compares
three regions against Godot at 5.5 seconds. This detects shifts in the
composition and palette, not motion or subtle changes in expression.
Set CYBERCITY_TEST_STUDIO_GPU=1 and run python -m pytest -q
tests/test_studio_native_cast.py tests/test_studio_cast.py -k
"reviewed_studio_closeup or cinematic_identity or hairline_gradient or null_fringe_moves".
Retained version 10 passed, 0 failed or skipped, 354 deselected.
No full suite or packaged campaign run. Prior native loads 122/122,
not repeated. Close-up appearance approved 2/5, full tasks 0/9, intros
approved 0/122. Complete animation coverage unknown. Next review Oracle's
collar and coat folds against agent_male_16 (oref241.png).

### Oracle oilskin v242

Keep the existing sculpt. The exposed facing between the roll and zip was
flat under the yellow key. Measured UVs on the rendered mesh with
oracle242work/probe.gd. The shader adds shallow tension folds and stitching
using the two visible snaps as anchors. Only Oracle uses this facing.
A spot in oracle_studio.gd picks out the roll and leaves the clay and
battle lighting unchanged. The shoulder is still broader and the hair
more even than agent_male_16. Appearance review remains open.

Evidence in E:/CyberCity2085-3d-runtime/previews/longshot-closeup.
Reviewed vs242.png, oracle242.png, oracle242clay.png and arcade242.png.
Each corresponding Oracle colour, clay and comparison MP4 decoded to
168 frames at 1920x1080, 24 fps. Removed 183488090 bytes of duplicate
JPEG sequences after decoding. Server room arrival with Oracle reached
ARRIVAL_RETURN (server242.png). SDL reported controller calibration/USB
errors. Controller input, packaged campaign and full suite not verified.

Run with CYBERCITY_TEST_STUDIO_GPU=1 and python -m pytest -q
tests/test_studio_native_cast.py tests/test_studio_cast.py -k
"oracle_collar_visibility or oracle_waxed or oracle_neck or reviewed_studio_closeup or hairline_gradient or oracle_zip or oracle_shadow or oracle_hoops".
12 passed, 0 failed or skipped, 353 deselected. Includes 168 jaw poses,
168 lining poses and the reviewed Rook and Null looks. Prior native
loads 122/122, one repeated here. Appearance approvals 2/5, full tasks
0/9, approved intros 0/122. Complete animation coverage unknown.
Next inspect Wraith-7's reactor and rebuild the radio exchange.

### Wraith-7 reactor v243

The radial gradient clipped to white during transmission. Bake an amber
emission map with a mottled centre and twelve interrupted rim slots in
wraith_studio.gd. Share it between instances with mipmaps for distant
tactical cameras. The earlier optical pulse and delayed jaw are unchanged.
The raised arm still occupies a large portion of the listening shot.

Reviewed wraith243work/bstrip.png, review243.png and arcade243.png in
E:/CyberCity2085-3d-runtime/previews/longshot-closeup. Decoded wraith243.mp4,
wraith243clay.mp4 and arcade243.mp4 at 1920x1080, 24 fps, 168 frames each.
Removed 235786868 bytes of intermediate JPEGs. SDL calibration warning.
CYBERCITY_TEST_STUDIO_GPU=1 python -m pytest -q tests/test_studio_cast.py
-k wraith passed 18, failed 0, skipped 0, deselected 192. Includes colour
and texture-free scene loading and the centre and rim during the push-in.
Full suite, packaged campaign and fresh map matrix not run. Earlier loads
122/122. Close-up approvals 2/5, full tasks 0/9, intros approved 0/122.
Full animation coverage unknown. Next review the five cuts together.

### Radio exchange v244

Updated the v240 edit with oracle242 and wraith243. Kept longshot238b,
null226 and rook226. Same windows and subtitles. Silent 1080p24 reels
in E:/CyberCity2085-3d-runtime/previews/longshot-closeup.
Reviewed cuts244.png on both sides of all four cuts. No partial captions.
The change from Wraith to Rook widens the shot. Longshot's sleeve still
reads as smooth across the shoulder. Reviewed cast244.png from cast244.mp4
(840 frames of Arcade, colour and clay). The 35 second cast-dialogue244.mp4
matched 840/840 decoded frames (dialogue244-frames.csv). The 24 second
canal244.mp4 had maximum per-frame mean absolute RGB error 0.314/255 at
240x136 (radio244.csv). Set CYBERCITY_STUDIO_REEL_DIR to this directory
and run python -m pytest -q tests/test_studio_dialogue_edit.py to compare
all 576 frames directly with the individual takes. 5 passed, 0 failed
or skipped. No full suite, packaged campaign or fresh native matrix.
Prior map loads 122/122. Approved looks 2/5, approved intros 0/122,
full tasks 0/9. Full animation coverage unknown. Next review Longshot's
sleeve cap and collar against Arcade while preserving torso coverage.

### Longshot crew neck and sleeve v245

New bind-space normal and dye detail on the existing fitted layer.
Keep the printed sleeve uninterrupted. Only the plain side gets a curved
double seam. Checked long245work/vs.png, review245.png, arcade245.png and
tactical245b.png under E:/CyberCity2085-3d-runtime/previews/longshot-closeup.
The three 1080p24 clips longshot245, longshot245clay and arcade245 each
decoded to 168 frames. Removed 163440229 bytes of duplicate JPEGs.
The previous five-agent montage still uses longshot238b.

With CYBERCITY_TEST_STUDIO_GPU=1 run python -m pytest -q
tests/test_studio_native_cast.py tests/test_studio_cast.py -k
"longshot_portrait_light or longshot_lobby_arm or longshot_bridge_arm or studio_clothing_covers or fitted_layer_keeps or longshot_collar or reviewed_studio_closeup or oracle_waxed".
First 11 passed, 1 failed. Lowered tactical seam contrast by footprint,
lobby detail 5.45 to 3.92. Rerun 12 passed, 0 failed or skipped,
353 deselected. Coverage checked 168 poses per human. SDL controller
error. Full suite and packaged campaign not run. Prior loads 122/122,
fresh run pending. Approved looks 2/5, full tasks 0/9, approved intros
0/122. Complete animation coverage unknown. Next review tactical close-ups.

### Tactical zoom v246

E:/CyberCity2085-3d-runtime/previews/longshot-closeup/tactical-zoom contains
comparaison.png and CyberCity-zoom-tactique.zip. Verified all ten PNGs at
1600x1200 and checked ZIP integrity. The first row uses the normal board
angle and the second uses a lower inspection camera. Both use the live
orthographic SubViewport without HUD. No model, animation, light or
gameplay zoom changes. Selected after reviewing map occlusion.

| Actor | Board | Lower |
|---|---|---|
| Rook | serverrook | facerook |
| Null | topnull | avenuenull |
| Longshot | toplongshot | facelongshot |
| Oracle | toporacle | detailoracle |
| Wraith-7 | topwraith-7 | bridgewraith-7 |

Server and face use Server Room, top and detail Corporate Lobby 07,
avenue Billboard Avenue and bridge Bridge Access 15. The initial wider
Rook and Oracle studies and reverse angle Null are retained. The final
test script standardises framing on the closer top and face cameras.
Run Godot with --path godot/combat_missions_ui --fixed-fps 24 --script
res://tests/studio_tactical_zoom.gd -- <mission.json> <output-prefix>
and optionally --lower. Use a fresh prefix in an existing directory.
Scene neighbours and signs can obscure other agents at the lower angle.
CYBERCITY_TEST_STUDIO_GPU=1 python -m pytest -q tests/test_studio_native_cast.py
-k tactical_zoom passed 2, failed 0, skipped 0, deselected 155. Tests check
distinct non-flat frames on Server Room, not artistic acceptance. SDL
controller warning. Prior native loads 122/122. New arrival-matrix-25 in
progress. Approved looks 2/5, full tasks 0/9, approved intros 0/122.
Full animation coverage unknown. Full suite and packaged campaign not run.

### Radio exchange and editable sources v247

In E:/CyberCity2085-3d-runtime/previews/longshot-closeup, the current silent
1080p24 reels are canal247.mp4 (24 seconds), cast-dialogue247.mp4 and
cast247.mp4 (35 seconds each). Longshot now uses longshot245. The other
four retain the v244 takes. Inspected cuts247.png and cast247.png.
All four cuts fall between captions. Wraith's forearm fills much of the
listening shot. Oracle still has an even arc of hair above the forehead.
The crew neck and sleeve seam are visible on Longshot.

Set CYBERCITY_STUDIO_REEL_DIR to this directory. Run python -m pytest -q
tests/test_studio_dialogue_edit.py. 6 passed, 0 failed or skipped.
Compared 576 frames against the selected takes at 240x136. Maximum
per-frame mean absolute error 0.314/255 (radio247.csv). Also compared
all 840 frames of the three-column reel at reduced resolution with the
Arcade portraits and individual colour and clay takes. The uncut dialogue
master matches 840/840 decoded frames (dialogue247-frames.csv).

Reopened all five sources using Blender 4.5.9 and inspect247.py. See
blends247.json for file paths, mesh counts and packed images. Longshot,
Rook, Oracle and Null each have a named rig, fitted base layer, packed
face and 13/11/11/11 keys on their most expressive mesh. Wraith uses
separate helmet, mandible and optics. No missing file images detected.
The timing and runtime materials are in Godot. This does not establish
artistic approval. Looks 2/5, full tasks 0/9, intros 0/122. Prior native
loads 122/122. Full animation coverage unknown. Full suite and packaged
campaign not run. Next verify the fresh native matrix.

### Native mission returns v248

Ran python -m tools.verify_studio_arrivals E:/CyberCity2085-3d-runtime/previews/arrival-matrix-25 --workers 3.
All 122 native loads, arrivals and returns passed, including 404 floor
probes per map. Rook led 31, Oracle 28, Null 23, Longshot 21 and Wraith-7
19. Reconciled results.csv with the current catalogue and individual logs.
610 selections, 3660 route stops and 1220 impact responses. These are
headless checks. Every art field remains NOT VERIFIED.
Set CYBERCITY_STUDIO_MATRIX_DIR to the run directory and use python -m
pytest -q tests/test_studio_native_cast.py -k "complete_arrival_matrix or post_arrival_evidence".
42 passed, 0 failed or skipped, 116 deselected.

The independent python -m tools.check_combat_visual_acceptance report
remains incomplete. Its projection and zoom gate requires matching
catalogue evidence for the current renderer and credits 0/122. Keep that
separate from the 122/122 headless loads. Registry 110/126 DONE, cinema
0/9, looks 2/5, approved intros 0/122, artistically verified maps 0/122.
The global animation inventory counts 233/233. Complete cinematic motion
and art resource expectations remain unknown. Full suite and packaged
campaign not run. Next inspect the opening of Collapsed Overpass 03.

### Rook on Collapsed Overpass 03 v249

Restricted the aggregate pass to entry 03. The first attempt produced
regular dots. Rotating and varying the grains in world space left 111
high contrast pixels in the boot-side sample, against 20 before and 384
in the discarded attempt. The original slab edge is still soft.
Reviewed dust249.png (six consecutive crops) and 20 samples of rook249.mp4
including the board reveal in E:/CyberCity2085-3d-runtime/previews/longshot-closeup.
111 frames, silent 1080p24, 404 floor rays. Removed 324838300 bytes of
intermediate PNGs after decoding. Both 03 and 08 returned to play in
arrival-matrix-25-recheck. The previous full matrix loaded 122/122.

CYBERCITY_TEST_STUDIO_GPU=1 python -m pytest -q tests/test_studio_native_cast.py
tests/test_studio_captures.py -k "overpass or frame_review or gallery"
passed 6, failed 0, skipped 0, deselected 166. Rechecked the review
table test after updating the note. Verified all 122 hashes in
arrival-gpu-46, including 121 retained strips. 10 REWORK, 112 MOTION_PENDING.
No motion approvals inferred. Full suite, packaged campaign, controller
and fresh projection gate not verified. Looks 2/5, approved intros 0/122,
full tasks 0/9, cinematic animation coverage unknown. Next review the
red-lit floor at Bunker Command Post 04.

### Null in the bunker and Wraith-7 in the vault v253

Service panels cover the soft strip revealed by the temporary partition
cutaway. The red floor lamp on 04 is still visible. Reviewed the 20-frame
sheets for bunker250 and vault253 through the return to tactical view.
The vault's first capture ended at 1.37 s. The test now ignores physical
skip input during normal recording only. The cause was not confirmed.
Both retained 1080p24 clips decode to 111 frames. No change to live skip.

Under E:/CyberCity2085-3d-runtime/previews see longshot-closeup/bunker250.mp4,
longshot-closeup/vault253.mp4, arrival-matrix-25-deck-b/results.csv (04, 05,
09 and 10) and arrival-gpu-47/index.html. Checked all 122 strip hashes.
Run pytest tests/test_studio_native_cast.py -k service_deck_under with
CYBERCITY_TEST_STUDIO_GPU=1 and pytest tests/test_studio_captures.py
-k frame_reviews_belong. 3 passed. No full campaign or controller check.
114 motion reviews pending, eight reworks, zero introductions approved.
Next inspect the maintenance depot. Dialogue approvals remain 2/5.

### Oracle camera and five dialogue cuts v254

Compared three angles in views254.png. Moved the camera towards the
scar. The first low orbit clipped the jaw against the raincoat. The
higher angle keeps both eye pivots framed with no masked jaw loss at
rest and over the 168 recorded poses. Reviewed oracle254.png,
oracle254clay.png, arcade254.png and all four cuts in cuts254.png.
The scar reads better. The hair crest is still too even and the
shoulder broad compared with agent_male_16. No new artistic approval.

Under E:/CyberCity2085-3d-runtime/previews/longshot-closeup use
oracle254.mp4, oracle254clay.mp4 and study254-2.mp4 (7 seconds each),
canal254.mp4 (24 seconds) and cast254.mp4 (35 seconds). Silent 1080p24.
dialogue254-frames.csv verifies 840 decoded frames of cast-dialogue254.mp4.
With CYBERCITY_TEST_STUDIO_GPU=1 run pytest tests/test_studio_native_cast.py
-k oracle_collar_visibility (2 passed, 158 deselected). Set
CYBERCITY_STUDIO_REEL_DIR to this directory for pytest
tests/test_studio_dialogue_edit.py (6 passed). No full campaign test.
Next review tactical equipment at close zoom across the five actors.

### Deployed equipment in tactical scenes v261

The five studio actors receive primary and secondary catalogue IDs from
the deployed character, including a separate label for the secondary
selection. A missing primary falls back to the secondary. Empty or unknown
catalogue IDs do not invent a carried model. The arrival copies the
displayed mesh. The board hides that copy during the shot, then displays
the corresponding tactical model again. Selection, animation, cover and
return share the visual state. No changes to combat rules or save files.
Older missions can recover missing IDs from the original equipment record
without changing the deployment fingerprint. Without a record the visual
stays absent. Standalone QA characters now start with real starter kits.

Evidence under E:/CyberCity2085-3d-runtime/previews/longshot-closeup.
Read only the equipment from the current roster for the server room fixture.
Rook and Wraith-7 shared plasma_carbine, Longshot had sniper_rifle, Oracle
and Null shared katana. Inspected intro259.png at three times for all five
solo intros and switch260.png for primary, secondary and restored primary.
Secondary IDs in row order were mono_knife, shock_pistol, plasma_pistol,
shock_pistol and plasma_pistol. pose257.mp4 shows 360 sampled tactical poses
at 720x720, 24 fps. See pose257.png. These are isolated samples of idle,
walk and cover clips. They do not prove the quality of every transition.
Shared icon families have distinct finishes. The longest profiles and left
arm motion still need review. Removed 289987096 bytes of duplicate frames
after verifying the retained videos. SDL controller warnings and occasional
ObjectDB exit warnings occurred during standalone capture.

Run pytest tests/test_unified_tactical_recovery.py with Godot on PATH
(57 passed). With CYBERCITY_TEST_STUDIO_GPU=1 run pytest
tests/test_godot_combat_bridge.py tests/test_studio_native_cast.py -k
'test_godot_combat_bridge or test_native_studio_cast or all_equipped_visuals
or (arrival_returns_to_same_mission and (check-shell or skip-glance or check-footfall))'
on one line. 56 passed, 135 deselected, 13 subtests passed. The same three
native cast cases passed again after adding clip checks, 158 deselected.
The catalogue test builds all 15 appearances. It does not approve their art.
No full campaign or packaged executable test. Prior 122-map gallery and
matrix predate this change. Refresh with equipped actors before sign-off.
No additional artistic approvals. Dialogue 2/5, arrivals 0/122, tasks 0/9.

### Equipped entry validation v262

Run python -m tools.verify_studio_arrivals with an output directory and
--workers 3. E:/CyberCity2085-3d-runtime/previews/arrival-matrix-262/results.csv
and the 122 fixtures/logs record the v261 build. Set CYBERCITY_STUDIO_MATRIX_DIR
to that directory and run pytest tests/test_studio_native_cast.py
-k complete_arrival_matrix. Confirmed 610 starter kit records including
secondary action labels, native 122/122, playback and tactical return 122/122.
All five agents were picked and checked on each map. No GPU image or motion
approval follows from this headless test. 0/122 artistically signed off.
The existing arrival-gpu-47 gallery shows earlier props. Next refresh captures.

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

### v269 - Shared two-hand animation

Seven long silhouettes on the four human rigs now use the same two-bone
arm solve after stance blending. Shoulder line drives the pose, the elbows
bend within the rest lengths and the cloth follows the final pose. Keep
the original short item, action and mechanical animation paths.

Evidence in E:/CyberCity2085-3d-runtime/previews/longshot-closeup. compare269.mp4 pairs v257 and v269 at 24 fps, 144 frames,
Rook then Longshot. Sampled idle, walk and cover separately, not continuous
gameplay. See intro269.png at 0.54, 2.1 and 3.7 seconds. Both hands now
read together. The long silhouette still exits the bridge frame at the end.
Finger contact, switching and shoulder motion need further review.

With CYBERCITY_TEST_STUDIO_GPU=1 run pytest tests/test_studio_native_cast.py
-k 'test_native_studio_cast or longshot_bridge_arm or longshot_lobby_arm'.
First pass 3 passed and 2 failed. Moved lobby patches to the bent sleeve
without changing thresholds and restored Oracle sleeve variation by
measuring final elbow reach over the extended range. Rerun 5 passed,
156 deselected. Partial formations and all_equipped_visuals passed (5 tests, 156 deselected).
The server room native cast test needs gear260.json with action labels.
Older gear256.json lacks them and failed in the harness. Same primary IDs.
gear269b.log confirms all five returns and exit 0 with gear260. Dummy
renderer logged a null material on shutdown and GPU reported controller
calibration errors. No campaign, packaged build or full suite run.
Prior 122/122 native result predates these poses. Artistic approvals remain
2/5 looks, 0/122 intros, 0/9 tasks. Next check switch transitions.

### v273 - Interrupted changes and bridge approach

Human changes between shared and single-hand poses take 0.20 seconds.
Use local joint rotations from the displayed pose and interpolate the
cloth response and accessory orientation too. The selected object updates
immediately. A new selection starts at the displayed pose. Dedicated
action clips take over immediately. Mechanical poses stay independent.

E:/CyberCity2085-3d-runtime/previews/longshot-closeup/swap273.mp4 shows Rook
then Longshot at half speed with the saved roster fixture gear260.json.
The rig transition does not animate storage of the previous prop.
bridgepair272.jpg shows the earlier bridge crop above the new view.
Longshot with a long profile now gets a gradual 0.26 radian camera arc
on bridge 15. The initial angle failed at frame 93. The revised shot
keeps the full accessory inside 24 px margins across 101 frames and
all 404 corner rays on the floor. GPU temple, seam and sleeve tests
were moved with the camera, retaining their tolerances.

With CYBERCITY_TEST_STUDIO_GPU=1 and Godot on PATH, run pytest
tests/test_studio_native_cast.py -k 'test_native_studio_cast or
longshot_bridge_arm or (arrival_returns_to_same_mission and check-shell)'
as one line. The native harness initially sought the walking pose before
the return transition elapsed. Now it asserts continuity, midpoint,
reversal and completion before checking walking. Explicit bridge lead is
Longshot. Reruns in bridgecast272.log
and lens273.log passed 4 and 4 cases. Final sleeve interpolation checked
by 3 repeated native cases in cast273.log and gear273.log on server room.
Eight distinct cases passed, no skips. Controller calibration and dummy
renderer material warnings remain. No live campaign or packaged test.
Prior 122-map check predates these poses. 0/122 intros signed off,
2/5 looks accepted, 0/9 tasks complete. Review other maps and the
five dialogue shoulder silhouettes together.

### v277 - Dialogue shoulders and articulation

In E:/CyberCity2085-3d-runtime/previews/longshot-closeup, group277.png compares the Arcade
portraits with three colour poses and clay. Watch canal277.mp4 (24 s)
or cast277.mp4 (35 s). Inspected four edits in cuts276.png, prior to
Longshot's final lip timing change within the line. dialogue277-frames.csv
confirms 840/840 matching decoded frames in cast-dialogue277.mp4.
All individual studies are silent 1080p24, 168 frames, with matching
clay clips named by adding clay before the extension.

* Longshot277 (lowercase file prefix) leads with the embroidered shoulder,
  then settles into the line. Previous clearance 3.6 mm, failed lean trial
  -1.8 mm. Final sampled side gaps 10.3 and 7.37 mm. Back still untested.
  Moved the round release earlier to avoid a step at frame 104. See
  release277.png. More loose hair at the temple remains an option.
* oracle276 opens his coat as he listens. Rejected oracle275 for 277
  missing lower-face pixels and an inadequate coverage control. New
  jaw mask lost zero pixels through the shot and rest pose. Check the
  even silhouette of the hair. Repositioned cloth samples for the
  scar-side camera after inspecting oracle-finish276.png, same tolerances.
* null226 and rook226 retain the accepted likenesses. wraith243 keeps
  the receiver gesture. Inspect the mechanical shoulder finish in motion.
* Blender 4.5.9 reopened all five editable files. inspect275.json records
  paths and hashes. All 1920 exported mesh names matched source meshes,
  four 17-bone rigs with packed facial art and nine checked robot parts.
  This comparison does not establish vertex equality or animation quality.

With Godot on PATH and CYBERCITY_TEST_STUDIO_GPU=1 run pytest on
tests/test_longshot_studio.py tests/test_studio_cast.py and
tests/test_studio_native_cast.py with -k 'test_longshot_studio or
test_dialogue_motion or test_oracle_collar_visibility or
reviewed_studio_closeup or longshot_portrait_light or oracle_neck_grain
or oracle_waxed or wraith_listening or studio_clothing_covers' on one line.
22 passed, 1 stale control list failed, 359 deselected. Added RoundedOpen
to the exact list, targeted blended_neck rerun passed. Seven tests passed
in test_studio_dialogue_edit.py with CYBERCITY_STUDIO_REEL_DIR set.
No skips in final selection. No full suite or campaign run. SDL controller
warnings remain. Removed 946584029 bytes of duplicate JPEG frames after
checking retained MP4s. 2/5 accepted looks, 0/9 tasks, 0/122 intros
approved. The 122 native map checks predate the latest tactical poses.

### v282 - Native batch capture

Create an empty absolute output directory. With Godot on PATH, run from
the repository root (one line per command). Omit --proof for all frames.
Use a fresh destination for another run. Actor folders are never reused.

```powershell
godot --path godot/combat_missions_ui --audio-driver Dummy --fixed-fps 24 --resolution 1920x1080 --script res://tests/studio_takes.gd -- "$out" longshot oracle null wraith rook --proof
godot --path godot/combat_missions_ui --audio-driver Dummy --fixed-fps 24 --resolution 1920x1080 --script res://tests/studio_takes.gd -- "$out" longshot oracle null wraith rook --proof --clay
ffmpeg -n -framerate 24 -i "$out/wraith/%03d.jpg" -c:v libx264 -pix_fmt yuv420p -crf 15 -movflags +faststart "$out/wraith.mp4"
```

The FFmpeg example needs the full sequence. In E:/CyberCity2085-3d-runtime/previews/longshot-closeup,
set CYBERCITY_STUDIO_REEL_DIR to this directory and CYBERCITY_STUDIO_PROOF_DIR
to its proof280 subdirectory. pytest tests/test_studio_dialogue_edit.py
-k batch_samples verified 30 fresh 1080p samples against the 10 encoded
takes at reduced size (1 pass, 7 deselected). Both modes use frames 24,
81 and 131 for each agent. Repeated with proof281. Full example in wraith282
produced a byte-identical copy of wraith243.mp4, 168 frames and SSIM 1.0.
Reviewed wraith282/wraith.png. The wrist looks dark beside the receiver.
Casting all five freed the six cached textures after explicit cleanup,
though Godot reported studio_materials.gd still referenced at process exit
and controller initialization warnings. Single Wraith capture had only
the controller warning. No changes to the game or saves in this batch.
Approvals unchanged, 2/5 looks, 0/9 tasks, 0/122 intros.

### v284 - Wraith-7 wrist and hand pass

Current reel in E:/CyberCity2085-3d-runtime/previews/longshot-closeup: cast284.mp4,
cast-dialogue284.mp4 and canal284.mp4. Only Wraith changed since v277.
See handpair284.png at frame 64 (new right), wraith284.png and cuts284.png.
Inspected the hand beside the helmet, the lift and return samples and
four edits. The cuff now has twelve chamfered scales and a brass reveal.
Both hands have inlays parented to the actual finger segments and the
reverse forearm carries the three brass marks seen during the gesture.
The inner wrist remains dark. The receiver contact envelope measured
2.20 mm and the upper sleeve clearance 3.45 mm in studio_listen.gd.
These are sampled clearance checks, not a full collision simulation.

Blender 4.5.9 reopened Wraith-7.blend with 818 named meshes matching
818 exported mesh names, plus nine checked pivots (inspect284.json).
The Godot study and tactical actor share the replacement GLB.
wraith284.mp4 and wraith284clay.mp4 each have 168 silent 1080p24 frames.
Reviewed colour and neutral samples in proof284. All 840 dialogue
frames matched the five source clips (dialogue284-frames.csv).

With Godot on PATH, set CYBERCITY_TEST_STUDIO_GPU=1 and run pytest on
tests/test_studio_cast.py and tests/test_studio_native_cast.py -k
'wraith or reviewed_studio_closeup or test_native_studio_cast'. 29 passed,
344 deselected. With CYBERCITY_STUDIO_REEL_DIR set to the preview directory
and CYBERCITY_STUDIO_PROOF_DIR to proof284, tests/test_studio_dialogue_edit.py
passed 8 cases. No skips. SDL gamepad and grouped material shutdown warnings
persist. No full campaign or packaged test. 0/9 tasks, 2/5 looks, 0/122
intros approved. Previous 122-map headless check predates current poses.

### v290 - Nape and shared checks

Longshot now has aligned ends on the raised lapel and piping. See
rear285/collar290.png (before on left). The original GLB fails at frame
6, x321 y216. A tracking camera hid this defect, so the low view stays
fixed for Longshot with a central 25-pixel strip clear of the moving
outer silhouette. The other three use a higher chest-relative view over
49 columns. This checks only the central seam without hair. The isolated
initial detail render lacked shoulder ink, restored before mask testing.

Set CYBERCITY_TEST_STUDIO_GPU=1 with Godot on PATH. Run pytest
tests/test_studio_cast.py -k studio_clothing_covers for both views.
672 rear poses passed. The wider selection in final290.log had 24 passes,
358 deselections and one failed armhole crop. The newer shoulder motion
displaced the daylight gap (trial290/jersey.png). Restored the original
chest angle for that measurement only. Retest -k 'longshot_armhole or
longshot_collar_returns' passed 2 with unchanged thresholds. No skips.
Blender and GLB names agree for 1978 meshes (inspect290.json). Both
168-frame 1080p Longshot renders match v277 by SHA256, so keep v284 edits.
The grouped capture wrapper returned 1 after writing all 30 samples.
Separate edit suite with proof290 and v284 reels passed 8/8. SDL and
shutdown resource warnings persist. No packaged or live campaign run.
0/9 tasks, 2/5 looks approved, 5/5 technical studies and editable models,
0/122 intros approved. Earlier 122/122 headless map run predates pose
changes. Next review hair in turns, then outstanding expression and
intro reviews. No change to Rook or Null.

### v295 - Oracle sweep and eyelid shading

Godot offsets Oracle's swept locks by rest height (up to 55 ms). The
first peak precedes the curl by two frames. Seeking back to 1.38 s
reproduces all five weights exactly (fringe291.log). The head turn in
turn291.png exposed a bright stripe during blinks. The globe mask and
flat face in eyes292.png and skin292.png located it on the lid. Occlude
grazing surfaces locally in Oracle's dialogue skin only. blink295.png
compares before and after. The iris catchlight remains at frames 28/35.
The v291 clay take is unchanged by skin shading and linked as v295.

With Godot on PATH and CYBERCITY_TEST_STUDIO_GPU=1, pytest on
tests/test_longshot_studio.py tests/test_studio_cast.py and
tests/test_studio_native_cast.py -k 'test_dialogue_motion or oracle or
reviewed_studio_closeup or studio_clothing_covers' gave 64 passes and
4 failures (315 deselected). Inspected arm2950.png and arm2951.png:
the canvas is greener than red and blue under tactical light. Kept the
skin check and replaced the old olive sample with a green canvas check.
Moved the gold tab and curl samples onto the visible details in
holo295.png and curl295.png. Focused rerun 6 passed, 1 failed at the
right temple. Extended the strip 12 px down to reach forehead, keeping
the contrast and step limits. Last hairline retest passed. No skips.
No full rerun after these changes. SDL gamepad warnings persist.

Set CYBERCITY_STUDIO_REEL_DIR to the preview directory and
CYBERCITY_STUDIO_PROOF_DIR to proof295. All 9 tests in
tests/test_studio_dialogue_edit.py passed. Reviewed group295.png and
cuts295.png, 840/840 frames matched cast-dialogue295.mp4. Five editable
models and five animated studies with clay and portrait comparisons.
2/5 looks approved, 0/9 tasks complete. Previous 122/122 headless map
loads predate pose changes. 0/122 intros approved. No packaged or live
campaign run. Next inspect mouth closures and reactions across cuts.

### v298 - Speech transitions across the cast

In Godot, sample adjacent vowels at +/-50 ms with a stronger filter
on the jaw than on rounding. Retain the original beats and silent
listening intervals. Rook releases the final consonant after closing
on the b in ensemble. No change to physical appearance or equipment.
Largest absolute second difference of Speak at 24 fps before and after:
Oracle .433 to .119, Null .370 to .112, Rook .440 to .160. Longshot
uses his own curve (.107) and Wraith his mechanical signal (.308).
The five-actor probe logs shutdown resource warnings. Actual shots
are silent. Timing follows subtitles, no recorded voice alignment.

Reviewed speech298.png, rook-seal298.png, cuts298.png and group298.png.
Oracle, Null and Rook have fresh 168-frame 1080p24 colour and clay takes
with suffix 298. Longshot277 and Wraith284 retained. All 840 frames of
cast-dialogue298.mp4 match the sources. The open vowel mask checks for
both teeth and cavity. Paused samples must expose under 10 percent of
the corresponding open area. This is not a watertight seal. Rook still
shows 87 marked pixels at frame 126 versus 1235 open. Inspect lateral
contact on the shared Blender mesh next, keeping the approved faces.

With Godot on PATH, CYBERCITY_TEST_STUDIO_GPU=1, run pytest on
tests/test_longshot_studio.py tests/test_studio_cast.py and
tests/test_studio_native_cast.py -k 'test_dialogue_motion or test_speech_moves
or reviewed_studio_closeup or test_longshot_speech or test_wraith_mask_articulation'
(13 passed), then -k 'studio_lips_close or studio_clothing_covers or
centre_lips_touch' (7 passed). tests/test_studio_dialogue_edit.py with
CYBERCITY_STUDIO_REEL_DIR set to the preview directory and
CYBERCITY_STUDIO_PROOF_DIR to proof298 passed 9. No failures or skips.
No full campaign, packaged build or map rerun. Earlier 122/122 headless
loads predate current poses, 0/122 intros approved. Five editable models
and five animation studies with clay and portrait comparisons, 2/5
looks approved, 0/9 global tasks complete.

### v300 - Lateral lip contact

Rebuilt four packed Blender sources in parallel and exported their skinned
GLBs. Rest contact follows the curved lip margin back towards the cheeks.
Full opening still subtracts the lift. The correction stays within 27 mm
either side of centre. Oracle has wider portrait UVs. Adjusted his lip
shadow span to remove the blue highlight at the outer edge. Compare each
adjacent pair in contact300.png (before, after) and inspect final-lip300.png.
Source and runtime mesh names matched for all 1978 meshes in inspect300.json.

Godot studio_lips.gd now inspects every pause (Speak <= .005) in frames
1 to 168. Red teeth and green cavity are counted against black skin at
1080p. Peak fully saturated pixels before and after, same mask and poses:
Longshot 9 to 0 (105), Oracle 55 to 4 (102), Null 76 to 0 (108), Rook 111
to 1 (92). Partial edge coverage is excluded. Four open vowel controls
show both surfaces. This measures camera visibility, not watertightness.

Godot on PATH, CYBERCITY_TEST_STUDIO_GPU=1. Pytest on tests/test_longshot_studio.py,
tests/test_studio_cast.py and tests/test_studio_native_cast.py -k
'test_dialogue_motion or test_speech_moves or reviewed_studio_closeup or
test_longshot_speech or test_wraith_mask_articulation or studio_lips_close or
centre_lips_touch or studio_clothing_covers or test_longshot_studio or
hairline_gradient or test_oracle_waxed' passed 32 (352 deselected).
With CYBERCITY_STUDIO_REEL_DIR pointing to the preview directory and
CYBERCITY_STUDIO_PROOF_DIR to proof300, tests/test_studio_dialogue_edit.py
passed 9, then the added -k mouth_corner passed separately. No failures
or skips. Controller calibration and grouped capture shutdown warnings persist.

All four human takes and clay versions are now suffix 300, 168 frames
each at 1080p24. Wraith284 retained. Reviewed group300.png and cuts300.png.
840/840 frames matched cast-dialogue300.mp4. The 24 s cut is silent.
Five editable models and five animated studies with clay and portrait
references. 2/5 looks approved, 0/9 tasks complete. Earlier 122/122
headless map loads predate current poses, 0/122 intros approved. No
packaged build, full campaign or map rerun. Next review eye direction
at cuts and mechanical reactions under the new dialogue timing.

### v303 - Radio eyelines

Longshot picks up Oracle during his blink. Null faces Oracle and turns
to Wraith during her pause. Wraith holds the incoming direction before
lifting the hand. Initial Null convergence reached 12 mm. Shifted 65
milliradians from eyes to head, restoring the 8 mm limit. Measured signed
angles relative to camera using both eyes or the helmet across all 576
edited frames. Opposing directions held for five frames on each side
of four cuts. Reviewed raccord303.png (old left, new right), group303.png.
All 840 master frames matched the sources. New colour and clay takes:
longshot302, null303 and wraith302. Retain rook300 and oracle300.

Godot on PATH, CYBERCITY_TEST_STUDIO_GPU=1. Initial focused suite
24 passed, 1 failed. After correction pytest tests/test_studio_cast.py
tests/test_studio_native_cast.py tests/test_longshot_studio.py -k
'opposing_eyelines or test_dialogue_motion or studio_lips_close or
studio_clothing_covers or (null and reviewed_studio_closeup)' passed 10.
With CYBERCITY_STUDIO_REEL_DIR set to the preview directory and
CYBERCITY_STUDIO_PROOF_DIR to proof303, tests/test_studio_dialogue_edit.py
passed 10. No skips. Shutdown resource warnings persist. No full campaign
or packaged test. 0/9 tasks, five studies, 2/5 looks approved. 0/122 intros
approved, previous 122/122 headless map run predates pose changes.
Owner requests moving on to other agents. Check Arcade roster next.

### v308 - All possible recruits

Owner expanded coverage beyond the five original studies. Rebuild the
inventory from the repository root with python -m tools.studio_portrait_coverage
followed by an output folder. portraits.html references local Arcade art.
profiles.csv covers 378 combinations: all 56 named variants of the four
recruitment roles, plus examples of generated callsigns for remaining
role and portrait pairs. The 100 human and 75 robotic portraits include
46 distinct portraits reachable from named pools. Reuse an appearance
only when the Arcade portrait matches. Names alone are ambiguous.

The handoff now carries studio_profile into the Godot unit. An empty
profile preserves the usual catalogue actor. Old handoffs without this
field retain name and role selection. Five studio assets currently cover
13 example combinations. Agent 4 from slot 3 shares Oracle's face and
retains the samurai role. The native test recreates this character in
memory and exercises arrival, return, picking and equipment. No live
campaign read by the test. The opposite-sex Rook no longer inherits an
unrelated studio face. Medics keep their three specialist catalogues.

Initial probes exposed missing field propagation, duplicate installation
and a medical model regression. With Godot on PATH, python -m pytest -q
tests/test_godot_combat_bridge.py tests/test_studio_native_cast.py -k
'renamed_recruit or test_godot_combat_bridge or partial_studio_formation'
passed 36 tests plus 13 subtests, 158 deselected, no failures or skips.
No packaged or full map rerun. Earlier headless 122/122 map loads predate
the changes, 0/122 new introductions approved. Five editable models and
animation studies, 2/5 original looks approved. 0/10 scope tasks complete.
No new sculpt in this batch. Next build agent_male_47 shared by the male
Vanta, Iris, Null and Siren variants. Then cover the other shared portraits
and the rest of the 170 outstanding designs. Keep the original five
artistic approvals, individual dialogue studies and map review open.

### v311 - Arcade agent_male_47

Male Vanta, Iris, Null and Siren share one actual Arcade image. Their
combat roles, distinct role sprites and equipment remain independent of
the new 17-bone sculpt. The male47 profile selects an animation source
only for the native actor. Jacket tabs distinguish the named variants.
No changes to the original female Null. The shared raincoat pattern has
a taller collar, petrol fabric, graphite lining and slate insignia. The
new short groom, jaw, brow, plugs and face projection are portrait-specific.
The reference has a more crumpled hood and stronger cyan reflections.
The short hair still needs a more irregular silhouette. Not approved.

Rebuild from the repository root with Blender 4.5 in background mode,
--python experiments/2d_to_3d/male47_studio.py -- E:/CyberCity2085-3d-runtime/longshot-studio
(base.obj required). Male47.blend reopened with all 282 exported mesh
names and packed face. Run res://scenes/male47_studio.tscn or capture
with studio_takes.gd and an absolute output folder followed by male47
and optionally --clay. Both silent 1080p24 videos have 168 frames.
Reviewed compare310.png, colour and clay sheets, and Vanta's native
arrival on Police Records. SDL and shutdown resource warnings persist.

Godot on PATH, CYBERCITY_TEST_STUDIO_GPU=1. Initial bridge run 39 passed
and one shared sprite failure. Separate animation source from sprites.
pytest tests/test_godot_combat_bridge.py tests/test_studio_native_cast.py
-k 'renamed_recruit or test_godot_combat_bridge or partial_studio_formation'
passed 40 plus 13 subtests. The 4 male47 arrivals include native picking,
equipment and return. Pose, lip and eye checks passed 7. Both clothing
masks exceeded the old 800-frame limit. Raised to 950 for 840 poses.
Nape passed. The taller collar obscured the exposed-skin positive control
in the first frame. Sampling further poses with the base layer hidden
restored the control. Coverage passed with the original zero visible
pixel threshold. The male47 geometry test passed. No skips in these runs.
No packaged or campaign run. Earlier 122/122 map loads predate profile
routing. 0/122 new intros approved. 6/175 studies, 2/5 original looks
approved, 0/10 scope tasks complete. Next agent_female_08.

Face texture source assets/ui/portraits/agent_male_47.png. Built-in
image_gen edit saved to godot/combat_missions_ui/cinematics/male47_face.png.
Final prompt

Game asset, 1:1 square facial albedo reference for a 3D RPG character. Reconstruct the exact fictional adult man's identity in this uploaded Arcade portrait as a perfectly frontal orthographic neutral expression face, nose dead center, eyes level looking straight at viewer, relaxed closed lips. Preserve his angular narrow cheekbones, strong jaw, warm medium tan complexion, short dark stubble and small pointed dark goatee, dark brown eyes, the thin forked cybernetic seam running down his right cheek (viewer LEFT) just like the reference, shaved temples and very short black swept back hair. Realistic fine skin pores and beard hairs, high fidelity. Flat neutral diffuse studio lighting without shadows or colored lights. Tight crop to the face, tips of both ears almost touching left and right edges, top hair cropped off, pupils at 34% and 66% width and 36% height, lips line at 73% height, bottom of chin near bottom edge. Plain warm gray background. No shoulders, no clothes, no graphic design, no lettering. No other scars.

### v313 - Arcade agent_female_08

Ash (samurai), Lumen (sniper) and generated Psi-30 share one face, while
their combat equipment and sprite remain role-specific. Lumen has amber
shoulder tape. The magenta ponytail and veil respond separately to the
turn. The ponytail uses the curl deformation because the short fringe
mask left its ends static behind the ear. The new mesh test measures
tip travel and root pinning on the exported GLB.

Use Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female08_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio (requires base.obj).
Reopened Female08.blend, packed face, 17 bones and 300/300 meshes.
Play res://scenes/female08_studio.tscn or use tests/studio_takes.gd
with an empty output folder and female08, then repeat with --clay.
Both silent takes verified at 168 frames, 24 fps and 1920x1080.
Reviewed six frames per take and compared against the Arcade portrait.
Police Records arrival and tactical return inspected on GPU for Lumen.
The collar is higher than the illustration, ponytail strands remain
too regular and the carried prop is angular. No artistic sign-off.
Godot reported controller warnings. No campaign save used.

Built-in ImageGen prompt with assets/ui/portraits/agent_female_08.png
as reference for godot/combat_missions_ui/cinematics/female08_face.png

Game asset, 1:1 square facial albedo reference for a 3D RPG character. Reconstruct the exact fictional adult woman's identity in this uploaded Arcade portrait as a perfectly frontal orthographic neutral expression face, nose dead center, eyes level looking straight at viewer, relaxed closed lips. Preserve her narrow tapered chin, high cheekbones, almond-shaped olive green eyes, dark winged eyeliner, arched chestnut eyebrows, warm fair skin, small beauty mark under viewer-right eye, sculpted deep rose lips. Keep all her fuchsia hair pulled tightly back off the face, no fringe over skin, the 3D groom is separate. Realistic fine skin pores. Flat neutral diffuse studio lighting without shadows or colored lights. Tight crop to the face, tips of both ears almost touching left and right edges, top hair cropped off, pupils at 34% and 66% width and 36% height, lips line at 73% height, bottom of chin near bottom edge. Plain warm gray background. No shoulders, no clothes, no graphic design, no lettering. No other scars.

### v314 - Arcade agent_male_07

Katana, Wisp and Sniper-22 share the male Arcade 07 portrait. The actor
uses a square jaw, two loose forehead curls, faded temples, slate patches
and a dark storm jacket with a fitted knit. The original cheeks and the
fit through the neck are visible in compare314.png. The quiff is more
upright than on the painting and the jacket silhouette is bulkier.
Inspected the GPU arrival for Wisp in Police Records. Artistic sign-off pending.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/male07_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Male07.blend reopened with packed face, 17 bones and 288 matching meshes.
Play res://scenes/male07_studio.tscn or capture via tests/studio_takes.gd
with the male07 profile. Both takes are 1920x1080, 24 fps and 168 frames.

Built-in ImageGen used the original Arcade art for male07_face.png.

Create a square neutral frontal facial albedo of the exact adult fictional man in this Arcade game art. Face fills image, ears almost at edges, centers of pale blue eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve lean angular cheeks, rugged square jaw, warm olive complexion, dark uneven stubble, angular cuts on cheeks, short dark cropped sides. Pull hair away from forehead as the game has separate hair geometry. Photorealistic skin, flat diffuse light, gray background, no clothing.

### v317 - Arcade agent_male_20

Kestrel, Echo and Psi-197 use the same face with separate equipment.
The rain jacket and asymmetrical fringe follow the Arcade reference.
The hair remains more upright and the jacket less glossy than the
illustration. No artistic sign-off. Reviewed the GPU arrival for Echo
and the 24 fps dialogue with and without textures. Each 1080p take
has 168 frames. The lips check initially failed on the closing push.
The final camera now sits a little higher and farther back and passes.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/male20_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Male20.blend reopened with 288 matching meshes and 17 bones.
Run res://scenes/male20_studio.tscn. Capture with tests/studio_takes.gd
and the male20 profile, with --clay for untextured evidence.

Built-in ImageGen used the original Arcade art for male20_face.png.

Create a square neutral frontal facial albedo of the exact adult fictional man in this Arcade game art. Face fills image, ears almost at edges, centers of dark brown eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve lean angular cheekbones, defined jaw, warm medium tan skin, subtly uneven dark stubble, straight dark brows and his distinctive narrow eyes. Pull his wet-looking black hair entirely away from forehead as the game has separate hair geometry. Photorealistic skin, flat diffuse light, gray background, no clothing.

### v319 - Arcade agent_male_25

Static, Morrow and Samurai-9 share the Arcade face, with their own
equipment. Added red emissive strips on the jacket and a split fringe.
The shoulders are more structured than the painted coat, and the fringe
is still straighter. Artistic sign-off pending. Reviewed the GPU arrival
for Static in Police Records, and both 168-frame 1080p takes at 24 fps.
Final camera framing passes the closed-lip mask after a small pullback.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/male25_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Male25.blend reopened with 290 matching meshes, packed face and 17 bones.
Run res://scenes/male25_studio.tscn or capture via tests/studio_takes.gd
with the male25 profile, with --clay for untextured evidence.

Built-in ImageGen used the original Arcade art for male25_face.png.

Create a square neutral frontal facial albedo of this exact adult fictional man. Face fills image, ears almost at edges, centers of dark brown eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve wide pronounced jaw, strong broad nose, medium warm brown skin, full lips, slight chin crease, sparse short dark stubble, dark strong brows. Pull hair away from forehead as the game has separate hair geometry. Photorealistic skin, flat diffuse light, gray background, no clothing.

### v320 - Arcade agent_female_29

Female Katana, Pulse and Psi-16 share the Arcade 29 facial reference
and use their role-specific equipment. The high ponytail and asymmetric
fringe use separate sway shapes. The graphite quilted jacket covers the
arms and torso and adds cyan plates. The collar is taller than the
illustration, and the violet cords are much subtler. Artistic sign-off
pending. Reviewed the GPU arrival for Pulse in Police Records and six
frames of the final 1080p cut. Both color and clay captures contain
168 frames at 24 fps.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female29_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female29.blend reopened with 306 matching meshes, packed face and 17
bones. Run res://scenes/female29_studio.tscn or capture via
tests/studio_takes.gd with the female29 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female29_face.png.

Square neutral frontal facial albedo of the exact adult fictional woman in this original Arcade game art. Face fills image, ears almost at edges, centers of dark amber eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve light olive complexion, angular strong cheekbones, small pointed chin, dark arched eyebrows, smoky black eyeliner and subdued plum lips. Pull all dark hair tightly away from forehead as the game has separate hair geometry. Photorealistic skin, flat diffuse light, gray background, no clothing.

### v322 - Arcade agent_female_44

Female Kestrel, Wisp and Sniper-13 share one facial reference and retain
role-specific equipment. Three intertwined bundles wrap around the hair
tie and cross over a filled center. Face framing strands use green fibres
and a sway shape. The graphite jacket covers the torso and arms and has
lime shoulder tape. The bun sits higher than the portrait, the fringe is
stiffer, and the cheek markings and collar differ. Artistic sign-off
pending. Reviewed the GPU arrival for Wisp in Police Records and six
frames of the final 1080p cut. Both color and clay captures contain
168 frames at 24 fps.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female44_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female44.blend reopened with 458 matching meshes, packed face and 17
bones. Run res://scenes/female44_studio.tscn or capture via
tests/studio_takes.gd with the female44 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female44_face.png.

Square neutral frontal facial albedo of the exact adult fictional woman in this original Arcade game art. Face fills image, ears almost at edges, centers of moss green eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve warm medium tan skin, soft oval face, tapered lower jaw, broad cheekbones, small freckles across nose and upper cheeks, delicate dark cybernetic marks under outer eye, dark strong gently angled eyebrows, neutral muted brown rose lips. Pull all dark hair tightly away from forehead as the game has separate hair geometry. Photorealistic skin, flat diffuse light without green casts, gray background, no clothing.

### v323 - Arcade agent_female_39

Hex, Nova, Samurai-71 and Sniper-49 use this Arcade face with their
equipped items. Nova has violet shoulder tape. The armored jacket
covers the torso and arms. The ponytail remains straighter and the
shoulder armor bulkier than the illustrated reference. Artistic
sign-off pending. Reviewed Nova's GPU arrival on Police Records
and six frames of the final 1080p cut. Both color and clay captures
contain 168 frames at 24 fps.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female39_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female39.blend reopened with 306 matching meshes, packed face and 17
bones. Run res://scenes/female39_studio.tscn or capture via
tests/studio_takes.gd with the female39 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female39_face.png.

Square neutral frontal facial albedo of the exact adult fictional woman in this original Arcade game art. Face fills image, ears almost at edges, centers of muted hazel eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve warm medium bronze skin, oval face with broad upper cheeks, pronounced jaw corners and small rounded chin, dark slightly furrowed straight eyebrows, softly matte brick lips and subtle freckles. Pull all dark hair tightly away from forehead as the game has separate hair geometry. Photorealistic skin, flat diffuse light without colored casts, gray background, no clothing.

### v325 - Arcade agent_female_02

Warden, Sniper-19 and Psi-60 use this Arcade face with their equipped
items. Warden's receiver and microphone are head-bound geometry
with a cyan inset. The teal jacket covers torso and arms. The haircut
still has more volume at the exposed temple, the headset has fewer
details and the separate luminous collar module remains outstanding.
Artistic sign-off pending. Reviewed Warden's GPU arrival on Police
Records. Both color and clay captures contain 168 frames at 24 fps.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female02_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female02.blend reopened with 300 matching meshes, packed face and 17
bones. Run res://scenes/female02_studio.tscn or capture via
tests/studio_takes.gd with the female02 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female02_face.png.

Square neutral frontal facial albedo of the exact adult fictional woman in this original Arcade game art. Face fills image, ears almost at edges, centers of pale teal eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve cool olive fair skin, narrow chin, angular cheekbones, small freckles over cheeks and nose, slanted brows, softly muted lips. Pull all dark mauve hair tightly away from forehead as the game has separate hair geometry. Photorealistic skin, flat diffuse light without colored casts, gray background, no clothing, no headset.

### v327 - Arcade agent_female_04

Female Static, Samurai-25 and Psi-17 use this Arcade face with their
equipped items. The bright chest tag is fitted over the knitted base
layer. The ponytail and face framing strands sway across the turn.
The paneling around the collar is bulkier than the drawing and the
hair ends still need softer shapes. Artistic sign-off pending.
Reviewed the GPU arrival for Static in Police Records. Both captures
contain 168 frames at 24 fps and 1920x1080. The subtitles sit below the
pendant in the final capture.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female04_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female04.blend reopened with 302 matching meshes, packed face and 17
bones. Run res://scenes/female04_studio.tscn or capture via
tests/studio_takes.gd with the female04 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female04_face.png.

Square neutral frontal facial albedo of the exact adult fictional woman in this original Arcade game art. Face fills image, ears almost at edges, centers of pine green eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve light olive complexion, oval silhouette, gently broad cheekbones, small rounded chin, defined nose, dark subtle eyebrows and neutral brick pink lips. Pull all dark hair tightly away from forehead as the game has separate hair geometry. Photorealistic skin, flat diffuse light without colored casts, gray background, no clothing.

### v330 - Arcade agent_female_07

Female Echo, Samurai-92 and Psi-62 use this Arcade face with their
equipped items. The hood is a solid shell with sewn binding and a top
seam. It follows the head. The strands use two merged hair batches with
sway shapes. The hood stands more upright than the portrait and has
fewer folds. Artistic sign-off pending. Reviewed the GPU arrival for
Echo in Police Records. Both captures contain 168 frames at 24 fps and
1920x1080. The rear nape test excludes the hood to expose the underlying
transition, with separate geometry and published visual evidence of the
hood itself.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female07_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female07.blend reopened with 275 matching meshes, packed face and 17
bones. Run res://scenes/female07_studio.tscn or capture via
tests/studio_takes.gd with the female07 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female07_face.png.

Square neutral frontal facial albedo of the exact adult fictional woman in this original Arcade game art. Face fills image, ears almost at edges, centers of storm gray eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve fair warm olive complexion, angular cheeks, softly tapered chin, dark smoky eye makeup, defined straight bridge and neutral dusty rose lips. Pull all dark ash brown hair tightly away from forehead as the game has separate hair geometry. Photorealistic skin, flat diffuse light without colored casts, gray background, no clothing, no hood.

### v331 - Arcade agent_female_10

Viper, Sniper-9 and Psi-15 use the Arcade 10 face and their own equipped
items. The headset has separate pads, cups, cyan rings and a crown band.
The sweeps are less layered than the portrait, the cups sit low, and the
raised collar differs from the original folded collar. Artistic sign-off
pending. Reviewed the GPU arrival for Viper in Police Records and six
frames of the final 1080p cut. Both color and clay captures contain
168 frames at 24 fps.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female10_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female10.blend reopened with 303 matching meshes, packed face and 17
bones. Run res://scenes/female10_studio.tscn or capture via
tests/studio_takes.gd with the female10 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female10_face.png.

Square neutral frontal facial albedo of the exact adult fictional woman in this original Arcade game art. Face fills image, ears almost at edges, centers of deep teal eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve pale olive skin, oval face, tapered lower jaw with small round chin, blue-green eyes with faint dark eyeliner, straight brows, muted peach lips, and thin angular mark on cheek. Pull all dark hair tightly away from forehead as the game has separate hair geometry. Photorealistic skin, flat diffuse light without colored casts, gray background, no clothing, no headset.

### v332 - Arcade agent_female_01

Samurai-33, Sniper-119 and Psi-20 use this Arcade face and their own
equipped items. The mono headset and collar marker have cyan insets,
and the covered jacket uses gold shoulder stripes and armor stitching.
The headset is smaller than the illustration, the cheek device remains
missing and the fringe is more regular. Artistic sign-off pending.
Reviewed the GPU arrival for Samurai-33 in Police Records and six
frames of the final 1080p cut. Both color and clay captures contain
168 frames at 24 fps.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female01_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female01.blend reopened with 302 matching meshes, packed face and 17
bones. Run res://scenes/female01_studio.tscn or capture via
tests/studio_takes.gd with the female01 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female01_face.png.

Square neutral frontal facial albedo of the exact adult fictional woman in this original Arcade game art. Face fills image, ears almost at edges, centers of storm gray eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve light warm skin, angular broad cheekbones, small rounded jaw, brown defined brows, muted peach lips and fine freckles. Pull pale platinum hair tightly away from forehead as the game has separate hair geometry. Photorealistic skin, flat diffuse light without colored casts, gray background, no clothing, no headset or metallic face parts.

### v333 - Arcade agent_female_03

Samurai-76, Sniper-102 and Psi-18 use the Arcade 03 face with their
equipped items. The right-facing magenta veil sways, the amber irises
match the illustration and the dark jacket has fuchsia webbing and
silver hoops. The base layer is darker than the reference and the
long veil remains stiff at the tips. Artistic sign-off pending.
Reviewed the GPU arrival for Sniper-102 in Police Records and six
frames of the final 1080p cut. Both color and clay captures contain
168 frames at 24 fps.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female03_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female03.blend reopened with 305 matching meshes, packed face and 17
bones. Run res://scenes/female03_studio.tscn or capture via
tests/studio_takes.gd with the female03 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female03_face.png.

Square neutral frontal facial albedo of the exact adult fictional woman in this original Arcade game art. Face fills image, ears almost at edges, centers of hazel amber eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve warm fair skin, defined jaw and chin, high angular cheekbones, strong brown sculpted brows, slight dark eyeliner, rose lips, and the short diagonal cybernetic seam under her left cheekbone (viewer right). Pull pink hair tightly away from forehead and cheek as the game has separate hair geometry. Photorealistic skin, flat diffuse light without colored casts, gray background, no clothing or jewelry.

### v334 - Arcade agent_female_05

Samurai-46, Sniper-88 and Psi-14 use the Arcade 05 face with their
equipped items. The ash-silver fringe moves during the turn, the cheek
stripe tracks the face and the covered jacket has oxblood lining and
red topstitching. The fringe is more regular than the illustration,
with bulkier armor and brighter red straps. Artistic sign-off pending.
Reviewed the GPU arrival for Sniper-88 in Police Records and six
frames of the final 1080p cut. Both color and clay captures contain
168 frames at 24 fps.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female05_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female05.blend reopened with 308 matching meshes, packed face and 17
bones. Run res://scenes/female05_studio.tscn or capture via
tests/studio_takes.gd with the female05 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female05_face.png.

Square neutral frontal facial albedo of the exact adult fictional woman in this original Arcade game art. Face fills image, ears almost at edges, centers of storm gray eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve fair warm skin, narrow chin, shaped red lips, angular cheekbones, dark brows, gray eyeliner and single fine RED diagonal cosmetic mark under her left cheekbone (viewer right). Pull silver hair tightly away from forehead and cheek as the game has separate hair geometry. Photorealistic skin, flat diffuse light without colored casts, gray background, no clothing or jewelry.

### v336 - Arcade agent_female_09

Samurai-96, Sniper-65 and Psi-10 use the Arcade 09 face with their
equipped items. Three interleaving bundles form each of the violet
braids. The lower sections have a curl shape to follow the head turn.
The jacket and undershirt cover arms and torso. Root braid detail is
simpler than in Arcade and the cyan inserts are largely occluded in
the final camera angles. Artistic sign-off pending. Reviewed the GPU
arrival for Sniper-65 in Police Records and six frames of the final
1080p cut. Both color and clay captures contain 168 frames at 24 fps.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female09_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female09.blend reopened with 306 matching meshes, packed face and 17
bones. Run res://scenes/female09_studio.tscn or capture via
tests/studio_takes.gd with the female09 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female09_face.png.

Square neutral frontal facial albedo of the exact adult fictional woman in this original Arcade game art. Face fills image, ears almost at edges, centers of cool blue eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve fair warm skin, a triangular face with full high cheeks, narrow chin, gently arched dark brows, subtly dark eyeliner and desaturated mauve lips. Pull dark purple hair tightly away from forehead and cheek as the game has separate hair geometry. Photorealistic skin, flat diffuse light without colored casts, gray background, no clothing or jewelry.

### v337 - Arcade agent_female_11

Samurai-23, Sniper-51 and Psi-37 use the Arcade 11 face with their
equipped items. The covered jacket uses yellow shoulder markings
and metal catches. The long fringe blends into the short blond bob.
The headset is smaller and lower than the reference. The fringe is
straighter and the lips need texture refinement in the opening angle.
Artistic sign-off pending. Reviewed the GPU arrival for Psi-37 in
Police Records and six frames of the final 1080p cut. Both color and
clay captures contain 168 frames at 24 fps.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female11_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female11.blend reopened with 309 matching meshes, packed face and 17
bones. Run res://scenes/female11_studio.tscn or capture via
tests/studio_takes.gd with the female11 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female11_face.png.

Square neutral frontal facial albedo of the exact adult fictional woman in this original Arcade game art. Face fills image, ears almost at edges, centers of storm blue eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve fair warm olive skin, full upper cheeks, soft angular jaw, defined dark eyebrows, smoky eyeliner and thin pink lips. Pull pale ash blonde hair tightly away from forehead and cheek as the game has separate hair geometry. Photorealistic skin, flat diffuse light without colored casts, gray background, no clothing, no headset.

### v339 - Arcade agent_female_12

Samurai-131, Sniper-85 and Psi-26 use the Arcade 12 face with their
equipped items. The mono ear cup has two cyan rings. The copper braids
use a filled center and an animated curl shape over the back of the
jacket. The collar is taller, the ear cup smaller and the yellow
insignia uses simple stripes compared with the Arcade illustration.
Artistic sign-off pending. Reviewed the GPU arrival for Sniper-85 in
Police Records and six frames of the final 1080p cut. Both color and
clay captures contain 168 frames at 24 fps.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female12_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female12.blend reopened with 309 matching meshes, packed face and 17
bones. Run res://scenes/female12_studio.tscn or capture via
tests/studio_takes.gd with the female12 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female12_face.png.

Square neutral frontal facial albedo of the exact adult fictional woman in this original Arcade game art. Face fills image, ears almost at edges, centers of jade teal eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve warm tan skin, lean face with high cheekbones and pointed chin, dark dramatic eyeliner, brows angled above the nose and neutral warm muted lips. Pull all dark auburn hair tightly away from forehead and cheek as the game has separate hair geometry. Photorealistic skin, flat diffuse light without colored casts, gray background, no clothing, no headset or metallic face parts.

### v340 - Arcade agent_female_13

Samurai-56, Sniper-69 and Psi-46 use the Arcade 13 face with their
equipped items. The long magenta wave moves independently of the
headset and the dark jacket has rose lining. Amber iris pigment is
selected independently of the headset material. The headset is a
simple cup, the fringe is straighter and the shoulder insignia differs
from the illustration. Artistic sign-off pending. Reviewed the GPU
arrival for Psi-46 in Police Records and six frames of the final 1080p
cut. Both color and clay captures contain 168 frames at 24 fps.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female13_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female13.blend reopened with 302 matching meshes, packed face and 17
bones. Run res://scenes/female13_studio.tscn or capture via
tests/studio_takes.gd with the female13 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female13_face.png.

Square neutral frontal facial albedo of the exact adult fictional woman in this original Arcade game art. Face fills image, ears almost at edges, centers of hazel amber eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve fair peach skin, long oval face, small tapered chin, high cheeks, thin sharply arched eyebrows, smoky wine colored eyeshadow, dark rose lips and the subtle dark diagonal cheek mark on the viewer right. Pull all vivid pink hair tightly away from forehead and cheek as the game has separate hair geometry. Photorealistic skin, flat diffuse light without colored casts, gray background, no clothing, no headset.

### v342 - Arcade agent_female_14

Female Iris, Samurai-22 and Psi-54 use the Arcade 14 face with their
equipped items. The long braid has a filled center and a curl shape.
The luminous neck and ear pieces and cheek stripes echo the portrait.
The collar uses simple segments, the ear piece is smaller and the
face-framing strands remain stiffer than the illustration. Artistic
sign-off pending. Reviewed the GPU arrival for Iris in Police Records
and six frames of the final 1080p cut. Both color and clay captures
contain 168 frames at 24 fps.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female14_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female14.blend reopened with 311 matching meshes, packed face and 17
bones. Run res://scenes/female14_studio.tscn or capture via
tests/studio_takes.gd with the female14 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female14_face.png.

Square neutral frontal facial albedo of the exact adult fictional woman in this original Arcade game art. Face fills image, ears almost at edges, centers of pine green eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve light olive complexion, oval silhouette, gently broad cheekbones, small rounded chin, defined nose, dark subtle eyebrows and neutral brick pink lips. Include the two fine geometric green stripes on each upper cheek, as in the actual portrait. Pull all dark hair tightly away from forehead as the game has separate hair geometry. Photorealistic skin, flat diffuse light, gray background, no clothing.

### v343 - Arcade agent_female_15

Female Oracle, Samurai-31 and Sniper-156 use the Arcade 15 face with
their equipped items. The burgundy fringe, black studs and red harness
lead distinguish the portrait. The exposed temple has more volume
than the image, the harness lead is more vertical and the jacket collar
is taller. Artistic sign-off pending. Reviewed the GPU arrival for the
female Oracle in Police Records and six frames of the final 1080p cut.
Both color and clay captures contain 168 frames at 24 fps.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female15_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female15.blend reopened with 301 matching meshes, packed face and 17
bones. Run res://scenes/female15_studio.tscn or capture via
tests/studio_takes.gd with the female15 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female15_face.png.

Square neutral frontal facial albedo of the exact adult fictional woman in this original Arcade game art. Face fills image, ears almost at edges, centers of hazel brown eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve light tan warm skin, angular short jaw, defined broad cheekbones, strong dark straight eyebrows, smoky wine colored eyeshadow, warm rose lips. Pull all dark burgundy hair away from forehead and cheek as the game has separate hair geometry. Photorealistic skin, flat diffuse light without colored casts, gray background, no clothing or jewelry.

### v344 - Arcade agent_female_16

Samurai-168, Sniper-24 and Psi-57 use the Arcade 16 face with their
equipped items. The platinum fringe has a separate rose accent above
the raised ear cup, with gray irises and colored cheek traces. The
jacket preserves covered arms and torso. The fringe is more regular
than the illustration, the harness catches do not project as far and
the ear cup has a simplified shell. Artistic sign-off pending. Reviewed
the GPU arrival for Sniper-24 in Police Records and six frames of the
final 1080p cut. Both color and clay captures contain 168 frames at 24 fps.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female16_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female16.blend reopened with 313 matching meshes, packed face and 17
bones. Run res://scenes/female16_studio.tscn or capture via
tests/studio_takes.gd with the female16 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female16_face.png.

Square neutral frontal facial albedo of the exact adult fictional woman in this original Arcade game art. Face fills image, ears almost at edges, centers of storm gray eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve light olive complexion, angular cheeks, softly pointed chin, dark shaped eyebrows, smoky eyeliner and subdued pink lips with the thin angular black cheek traces on her left (viewer right). Pull all platinum hair tightly away from forehead as the game has separate hair geometry. Photorealistic skin, flat diffuse light without colored casts, gray background, no clothing, no headset.

### v345 - Arcade agent_female_17

Samurai-42, Sniper-116 and Psi-48 use the Arcade 17 face with their
equipped items. Two slim braid guides and loose strands frame the face.
The blue necklace rests over a fitted undershirt and a separate fabric
band circles the throat. The iris shader carries the portrait's blue.
The loose hair is still straighter and the jacket less glossy than the
illustration. Artistic sign-off pending. Reviewed the GPU arrival for
Sniper-116 in Police Records and six frames of the final 1080p cut.
Both color and clay captures contain 168 frames at 24 fps.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female17_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female17.blend reopened with 305 matching meshes, packed face and 17
bones. Run res://scenes/female17_studio.tscn or capture via
tests/studio_takes.gd with the female17 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female17_face.png.

Square neutral frontal facial albedo of the exact adult fictional woman in this original Arcade game art. Face fills image, ears almost at edges, centers of storm blue eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve light tan complexion, long angular oval, pronounced cheekbones, small pointed chin, dark shaped eyebrows, blue-gray eyeliner and neutral brick lips. Pull all dark ash blonde hair tightly away from forehead as the game has separate hair geometry. Photorealistic skin, flat diffuse light without colored casts, gray background, no clothing or jewelry.

### v346 - Arcade agent_female_18

Samurai-12, Sniper-46 and Psi-25 use the Arcade 18 face with their
equipped items. The brushed metal ear cup is attached to the head,
with a separate pivot and a crimson ponytail that sways during turns.
The covered jacket retains the warm brown straps. The ponytail remains
less irregular than the illustration and the collar is high. Artistic
sign-off pending. Reviewed the GPU arrival for Sniper-46 in Police
Records and six frames of the final 1080p cut. Both color and clay
captures contain 168 frames at 24 fps.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female18_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female18.blend reopened with 306 matching meshes, packed face and 17
bones. Run res://scenes/female18_studio.tscn or capture via
tests/studio_takes.gd with the female18 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female18_face.png.

Square neutral frontal facial albedo of the exact adult fictional woman in this original Arcade game art. Face fills image, ears almost at edges, centers of storm blue eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve fair warm complexion, angular oval, pronounced cheekbones, small pointed chin, dark shaped eyebrows, blue-gray eyeliner and neutral brick lips. Pull all vivid crimson hair tightly away from forehead as the game has separate hair geometry. Photorealistic skin, flat diffuse light without colored casts, gray background, no clothing, no headset or jewelry.

### v348 - Arcade agent_female_19

Samurai-24, Sniper-114 and Psi-169 use the Arcade 19 face with their
equipped items. The violet braid has a curl deformation and the neck
band sits over a covered base layer with olive straps. The camera moves
around the braid side to keep it visible through the turn. The collar
still partly hides the braid and the fringe remains stiffer than the
illustration. Artistic sign-off pending. Reviewed the GPU arrival for
Sniper-114 in Police Records and six frames of the final 1080p cut.
Both color and clay captures contain 168 frames at 24 fps.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female19_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female19.blend reopened with 306 matching meshes, packed face and 17
bones. Run res://scenes/female19_studio.tscn or capture via
tests/studio_takes.gd with the female19 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female19_face.png.

Square neutral frontal facial albedo of the exact adult fictional woman in this original Arcade game art. Face fills image, ears almost at edges, centers of hazel amber eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve warm medium tan skin, lean face with high cheekbones and softly pointed chin, dark raised brows, dramatic eyeliner and soft muted lips. Pull violet hair tightly away from forehead and cheek as the game has separate hair geometry. Photorealistic skin, flat diffuse light without colored casts, gray background, no clothing, no headset or metallic face parts.

### v349 - Arcade agent_female_20

Samurai-17, Sniper-94 and Psi-55 use the Arcade 20 face with their
equipped items. The petrol blue fringe sways and the teal jacket
retains the yellow shoulder tape and turquoise pendant. The fringe
is less full than the painted reference and the armored collar is
stiffer. Artistic sign-off pending. Reviewed the GPU arrival for
Sniper-94 in Police Records and six frames of the final 1080p cut.
Both color and clay captures contain 168 frames at 24 fps.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female20_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female20.blend reopened with 299 matching meshes, packed face and 17
bones. Run res://scenes/female20_studio.tscn or capture via
tests/studio_takes.gd with the female20 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female20_face.png.

Square neutral frontal facial albedo of the exact adult fictional woman in this original Arcade game art. Face fills image, ears almost at edges, centers of storm teal eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve light warm olive skin, broad upper cheeks narrowing to a soft chin, dark shaped eyebrows, smoky eyeliner and neutral brick rose lips. Pull all dark petrol hair away from forehead and cheek as the game has separate hair geometry. Photorealistic skin, flat diffuse light without colored casts, gray background, no clothing or jewelry.

### v350 - Arcade agent_female_21

Samurai-19, Sniper-192 and Psi-129 use the Arcade 21 face with their
equipped items. The blonde ponytail and fringe move separately from
the stereo headset, and the high collar frames a covered jacket with
gold shoulder straps. The ear cups are lighter and smaller than the
illustration, while the yellow trim and hair silhouette need refinement.
Artistic sign-off pending. Reviewed the GPU arrival for Sniper-192 in
Police Records and six frames of the final 1080p cut. Both color and
clay captures contain 168 frames at 24 fps.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female21_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female21.blend reopened with 310 matching meshes, packed face and 17
bones. Run res://scenes/female21_studio.tscn or capture via
tests/studio_takes.gd with the female21 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female21_face.png.

Create a square face-only texture for this adult videogame character. Use neutral frontal orthographic diffuse lighting, level gray-blue eyes, relaxed closed mouth, dark blonde hair slicked off forehead. Preserve bronze complexion and strong cheekbones. Crop strictly from hairline to chin, no neck or shoulders visible. Matte gray background at the sides. Skin pores and realistic facial shading.

### v354 - Arcade agent_female_22

Samurai-258, Sniper-56 and Psi-97 use the Arcade 22 face with their
equipped items. A separately dyed pink tail animates behind a dark
ear cup. The cyan bar assembly sits over the covered neck and remains
visible in the game. The collar segment is smaller than the Arcade
reference and the ponytail needs a softer curve. Artistic sign-off
pending. Reviewed the GPU arrival for Sniper-56 in Police Records
and six frames of the final 1080p cut. Both color and clay captures
contain 168 frames at 24 fps. The nape mask hides the cropped hair mesh as well as the strands to inspect the seam beneath the hair. The original mask failed at frame 42 with seven visible skin rows, one fewer than its valid sample requires.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female22_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female22.blend reopened with 308 matching meshes, packed face and 17
bones. Run res://scenes/female22_studio.tscn or capture via
tests/studio_takes.gd with the female22 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female22_face.png.

Square face-only texture of the exact adult fictional woman in this original Arcade game art. Perfect frontal orthographic neutral pose. Preserve cool olive fair complexion, defined cheekbones, angular narrow jaw, dark angled eyebrows, smoky eyeliner and muted neutral lips. Gray teal eyes, very small dark geometric mark beneath viewer-right eye. Pull light platinum hair off the face. Crop from hairline to chin, no neck, no shoulders, no headset. Flat diffuse neutral lighting and gray background, photorealistic skin.

### v359 - Arcade agent_female_23

Female Morrow, Samurai-74 and Sniper-20 use the Arcade 23 face with
their equipped items. The long magenta wave moves independently of
the brushed earpiece. A profile-specific color mask removes the
gray background of the facial projection at the jaw. The fringe
remains less loose and the ear cup and armor collar differ from the
reference. Artistic sign-off pending. Reviewed the GPU arrival for
Morrow in Police Records and six frames of the final 1080p cut.
Both color and clay captures contain 168 frames at 24 fps.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female23_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female23.blend reopened with 302 matching meshes, packed face and 17
bones. Run res://scenes/female23_studio.tscn or capture via
tests/studio_takes.gd with the female23 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female23_face.png.

Square face-only texture of the exact adult fictional woman in this original Arcade game art. Perfect frontal orthographic neutral pose. Preserve warm fair complexion, defined cheekbones, narrower lower jaw, green hazel eyes, dark angled eyebrows, smoky eyeliner and muted rose lips. Keep thin dark copper geometric trace on the viewer-right cheek. Pull magenta hair off the face. Crop from hairline to chin, no neck, no shoulders, no headset. Flat diffuse neutral lighting and gray background, photorealistic skin.

### v360 - Arcade agent_female_24

Samurai-59, Sniper-100 and Psi-21 use the Arcade 24 face with their
equipped items. The green strands and twin braids animate with the
head and the graphite jacket has lime shoulder webbing. The braids
are darker than the illustrated tips, and the collar and pendant
differ from the original. Artistic sign-off pending. Reviewed the GPU
arrival for Sniper-100 in Police Records and six frames of the final
1080p cut. Both color and clay captures contain 168 frames at 24 fps.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female24_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female24.blend reopened with 308 matching meshes, packed face and 17
bones. Run res://scenes/female24_studio.tscn or capture via
tests/studio_takes.gd with the female24 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female24_face.png.

Square neutral frontal facial albedo of the exact adult fictional woman in this original Arcade game art. Face fills image, ears almost at edges, centers of pine green eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve light olive complexion, oval silhouette, gently broad cheekbones, small rounded chin, defined nose, dark subtle eyebrows and neutral coral lips. Tiny understated cybernetic trace on each cheek. Restore naturally colored skin free of green illumination. Pull all dark hair tightly away from forehead as the game has separate hair geometry. Photorealistic skin, flat diffuse light without colored casts, gray background, tightly framed above fabric collar.

### v361 - Arcade agent_female_25

Samurai-13, Sniper-60 and Psi-39 use the Arcade 25 face with their
equipped items. The anthracite fringe moves over the viewer-right
cheek. Oxide red shoulder straps and a separate narrow throat band
retain the color cues over a covered jacket. The fringe remains too
uniform and the collar stiffer than in the illustration. Artistic
sign-off pending. Reviewed the GPU arrival for Sniper-60 in Police
Records and six frames of the final 1080p cut. Both color and clay
captures contain 168 frames at 24 fps.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female25_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female25.blend reopened with 300 matching meshes, packed face and 17
bones. Run res://scenes/female25_studio.tscn or capture via
tests/studio_takes.gd with the female25 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female25_face.png.

Square neutral frontal facial albedo of the exact adult fictional woman in this original Arcade game art. Face fills image, ears almost at edges, centers of muted hazel eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve light warm skin, softly angular jaw, high cheekbones, thick dark gently arched brows, soft orange-brown eyeliner and muted coral lips. Pull all dark ash-gray hair tightly away from forehead and cheek as the game has separate hair geometry. Photorealistic skin, flat diffuse light without colored casts, matte gray background, tightly framed above fabric collar, remove jewelry.

### v362 - Arcade agent_female_26

Mantis, Sniper-163 and Psi-9 use the Arcade 26 face with their equipped
items. The blond ponytail and warm hoops sit above the graphite armor
with amber trim and covered arms and torso. The ponytail remains more
regular, the shoulder plates simpler, and the amber piping is less
visible than in the illustration. Artistic sign-off pending. Reviewed
the GPU arrival for Mantis in Police Records and six frames of the
final 1080p cut. Both color and clay captures contain 168 frames at 24 fps.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female26_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female26.blend reopened with 305 matching meshes, packed face and 17
bones. Run res://scenes/female26_studio.tscn or capture via
tests/studio_takes.gd with the female26 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female26_face.png.

Square neutral frontal facial albedo of the exact adult fictional woman in this original Arcade game art. Face fills image, ears almost at edges, centers of storm-gray eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve warm fair skin, defined chin, high cheeks, thick dark gently arched brows, soft orange-brown eyeliner and muted peach lips. Pull all dark blonde hair tightly away from forehead and cheek as the game has separate hair geometry. Photorealistic skin, flat diffuse light without colored casts, matte gray background, tightly framed above fabric collar, remove jewelry.

### v363 - Arcade agent_female_27

Female Vanta, Samurai-43 and Psi-40 use the Arcade 27 face with their
equipped items. The long blue strands sway around the face. The dark
jacket retains covered arms and torso. The strands remain grouped and
the reference jacket is glossier. Artistic sign-off pending. Reviewed
the GPU arrival for Vanta in Police Records and six frames of the final
1080p cut. Both color and clay captures contain 168 frames at 24 fps.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female27_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female27.blend reopened with 300 matching meshes, packed face and 17
bones. Run res://scenes/female27_studio.tscn or capture via
tests/studio_takes.gd with the female27 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female27_face.png.

Square neutral frontal facial albedo of the exact adult fictional woman in this original Arcade game art. Face fills image, ears almost at edges, centers of storm-blue eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve warm medium tan skin, lean face with high cheekbones and softly pointed chin, dark raised brows, dramatic eyeliner and soft muted lips. Pull all dark ash hair away from forehead and cheek as the game has separate hair geometry. Photorealistic skin, flat diffuse light without colored casts, matte gray background, tightly framed above fabric collar, remove jewelry.

### v364 - Arcade agent_female_28

Female Samurai-9, Sniper-36 and Psi-31 use the Arcade 28 face with their
equipped items. Two red face-framing layers and a high side tail move
above a covered teal jacket with green straps. The long layers sit
straighter and the jacket is less glossy than in the illustration.
Artistic sign-off pending. Reviewed the GPU arrival for Sniper-36 in
Police Records and six frames of the final 1080p cut. Both color and
clay captures contain 168 frames at 24 fps.

Rebuild in Blender 4.5 from the repository root with --background
--python experiments/2d_to_3d/female28_studio.py --
E:/CyberCity2085-3d-runtime/longshot-studio and base.obj.
Female28.blend reopened with 300 matching meshes, packed face and 17
bones. Run res://scenes/female28_studio.tscn or capture via
tests/studio_takes.gd with the female28 profile and optional --clay.

Built-in ImageGen used the original Arcade art for female28_face.png.

Square neutral frontal facial albedo of the exact adult fictional woman in this original Arcade game art. Face fills image, ears almost at edges, centers of storm-teal eyes at 34% and 66% width and 37% height, closed lips at 76%, chin at 97%. Preserve light tan warm skin, softly angular jaw, high cheekbones, thick dark gently arched brows, subtle brown eyeliner, scattered freckles, and muted coral lips. Pull all vivid red hair tightly away from forehead and cheek as the game has separate hair geometry. Photorealistic skin, flat diffuse light without colored casts, matte gray background, tightly framed above fabric collar, remove jewelry.

### v365 - Arcade agent_female_30

Samurai-16, Sniper-12 and Psi-11 share the Arcade portrait. The connected
Blender character has a low swept bun, two loose temple locks, a ceramic
ear implant, a petrol field jacket, covered sleeves and olive webbing.
The color take is reproducible with res://scenes/female30_studio.tscn and
res://tests/studio_takes.gd. Pass --clay for geometry. Both takes are
1920x1080, 24 fps and 168 frames. The native Police Records capture shows
Sniper-12 with the mission loadout and the return to tactical view.

Source: E:/CyberCity2085-3d-runtime/longshot-studio/Female30.blend.
Rebuild with Blender 4.5.9 using experiments/2d_to_3d/female30_studio.py,
the base.obj and the packed face source in trial365. 277/277 GLB mesh names
match the editable source, with one 17-bone rig. The facial projection was
generated from the actual Arcade portrait with this ImageGen prompt:

> Create a square front-facing neutral facial skin texture reference for the exact adult fictional cyberpunk woman in the supplied Arcade portrait. Preserve her narrow dark brows, gray-green eyes, high cheekbones, straight narrow nose, angular jaw and neutral natural lips. Face looks straight at camera, orthographic, symmetrical lighting, mouth closed, head upright, ears visible, dark hair pulled back away from all facial features. Forehead starts at approximately 13% from top, pupils at 39%, closed lip seam at 72%, chin at 90%. Full head centered on medium gray background. Even diffuse light, realistic skin texture, no strong cyan or pink scene lighting, no clothing in the face area, no lettering. This will be projected onto a 3D face.

The review compared the reference, two color shots, the clay shot and the
equipped arrival. The revised bun sits lower. The fringe is still
heavier and the collar and glossy trim differ from the Arcade reference.
Tests covered three native recruit handoffs and nine dialogue/mask checks.
The shipped build was not exercised. The next profile is Arcade portrait 31.

### v366 - Arcade agent_female_31

Samurai-21, Sniper-21 and Psi-77 use the same Arcade portrait. The model
adds a modeled one-ear headset, a mauve high ponytail and side-swept
fringe, a gold facial circuit and an amber-trimmed full field jacket.
The color and clay takes use res://scenes/female31_studio.tscn and
res://tests/studio_takes.gd. Each is 1920x1080, 24 fps and 168 frames.
Police Records playback was captured with Sniper-21's mission equipment
and the return to tactical view.

Source: E:/CyberCity2085-3d-runtime/longshot-studio/Female31.blend.
Rebuild with Blender 4.5.9, experiments/2d_to_3d/female31_studio.py and
the isolated base.obj and face input in trial366. The 281 source mesh
names match the GLB and the rig has 17 bones. ImageGen prompt used with
the Arcade portrait:

> Create a square orthographic, front-facing neutral skin texture portrait of the exact fictional adult cyberpunk woman in the supplied Arcade portrait as a reference for a 3D model. Keep the angular upper cheeks, slim pointed chin, dark arched brows, gray-green eyes, natural medium nose and soft closed lips. Preserve pale mauve hair color at the hairline, with the hair pulled back entirely to expose the facial skin, eyebrows and ears. Preserve the thin gold circuit on her left temple and cheek. The dark circular headset is modeled separately, omit it from the image. Head upright, eyes at 42 percent from top, closed lip seam at 72 percent, chin at 90 percent. Symmetric diffuse soft white light, realistic detailed skin, neutral solid medium-gray background, no lettering or scene lighting.

Three mission handoffs and nine dialogue/mask checks passed. The review
shows the headset, face circuit, jacket and continuous neck profile.
Ponytail fiber separation, color contrast and the collar shape still
differ from the reference. The packaged build was not exercised.
Arcade portrait 32 is next. Its unvalidated Blender and GLB export,
build log and inputs are available in trial367.

### v367 - Arcade agent_female_32

Samurai-44, Sniper-108 and Psi-12 use Arcade portrait 32. The character
has a swept cyan undercut, green irises and a segmented graphite gorget
with cyan inlay above a fully covered field outfit. The color and clay
takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot with
res://scenes/female32_studio.tscn and res://tests/studio_takes.gd.
Police Records playback was captured with Sniper-108's mission equipment
and the native tactical return.

Source: E:/CyberCity2085-3d-runtime/longshot-studio/Female32.blend.
Build with Blender 4.5.9, experiments/2d_to_3d/female32_studio.py and the
base.obj and face file in trial367. 288 editable mesh names match the
GLB export and the rig has 17 bones. ImageGen prompt used with Arcade:

> Create a square orthographic front-facing facial texture portrait of the exact adult fictional cyberpunk woman in the supplied Arcade portrait. Preserve her olive complexion, strong dense black eyebrows, pale green irises, rounded full lips, slight freckles on cheekbones and asymmetric dark-rooted cyan hairline. Pull all long fringe away from eyebrows, eyes and cheeks so the entire skin area is visible for projecting onto a separate 3D model. Keep the shaved temple and subtle tiny facial piercing details visible. Neutral face with lips lightly touching. Align eye centers at 43 percent and mouth seam at 72 percent from the top. Symmetric diffuse soft white light, neutral medium gray background, realistic fine skin texture without dramatic scene lighting. No text or accessories covering the face.

Three mission handoffs and nine dialogue/mask checks passed. The side by
side shows the integrated neck plate, layered hair and green eyes. The
cyan sweep is darker and less broad than the Arcade reference, and the
jacket retains more of the shared field tailoring. The packaged build
was not exercised. Next is Arcade portrait 33. Its Blender and GLB export are prepared in trial368 and await Godot review.

### v368 - Arcade agent_female_33

Samurai-256, Sniper-33 and Psi-101 use this shared Arcade portrait.
The connected mesh carries a long magenta side fringe, one-ear headset,
cheek markings and wine-lined field jacket with covered arms and chest.
Two 1080p takes at 24 fps and 168 frames are reproducible through
res://scenes/female33_studio.tscn and res://tests/studio_takes.gd.
Sniper-33's Police Records arrival used the assigned mission equipment
and returned to tactical play. Source Female33.blend is in longshot-studio;
trial368 holds the inputs and build log. Use Blender 4.5.9 with
experiments/2d_to_3d/female33_studio.py. 299 matching meshes, 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Create a square orthographic front-facing facial texture portrait for the same fictional adult woman in the supplied Arcade portrait. Preserve her facial identity, warm medium skin, subtle freckles, rust-brown eyes, firm angled eyebrows, narrow nose, shaped closed lips, and thin angular scar or cybernetic cut on her right cheek on the viewer's left. Retain the saturated electric magenta hairline, but pull the fringe and all hair away from the face and both ears. The headset is modeled separately, omit it. Center the facial landmarks symmetrically, head upright, eyes at about 43 percent from the top, mouth seam at 72 percent and chin at 90 percent. Neutral mouth and expression, soft even white light, realistic detailed face, no scene lighting, medium gray background.

Three native handoffs and nine dialogue/mask checks passed. The visible
neck-to-jacket transition is continuous in the reviewed frames. Fringe
separation and pink highlights differ from Arcade. Packaged build untested.
Next is Arcade 34, with Blender export and inputs in trial369.

### v369 - Arcade agent_female_34

Samurai-231, Sniper-45 and Psi-19 share the Arcade portrait. The model
adds scalp braid rows, a rear plait, green fittings, a chain and a
long-sleeved olive field jacket. The color and clay captures each
contain 168 frames at 1920x1080 and 24 fps. Reproduce in Godot with
res://scenes/female34_studio.tscn and res://tests/studio_takes.gd.
Native Police Records footage shows Sniper-45's equipment, approach
and return to the tactical board.

Editable Female34.blend is in longshot-studio. Rebuild with Blender
4.5.9, experiments/2d_to_3d/female34_studio.py and the inputs in trial369.
499 source mesh names match the runtime GLB. The rig has 17 bones.
The following ImageGen prompt accompanied the real Arcade portrait:

> Create a square headshot for a fictional adult cyberpunk soldier matching the face in the provided game icon. Orthographic camera straight on and a neutral expression, ears visible, dark braid rows swept back off forehead. Show her from the crown to the top of a fully closed, high-neck military shirt covering her entire neck to the jaw and all of her torso and shoulders. Frame tightly around her head. Maintain warm brown skin, warm dark eyes, dark brows, rounded nose and full lips. Uniform neutral white illumination and plain medium gray background. Eyes near 43 percent of the image height and lips near 72 percent. No text. Reference for fitting the facial skin texture in a 3D game.

Three mission handoffs and nine dialogue/mask checks passed. The loose
temple strands are denser and the green scene tint is weaker than in
Arcade. Sleeves and chest remain covered as requested. Packaged build
untested. Next is Arcade portrait 35 with an isolated Blender export in trial370.

### v370 - Arcade agent_female_35

Samurai-49, Sniper-11 and Psi-104 share the Arcade portrait. The model
adds a split black bob, brushed steel necklace and a red-trimmed field
jacket with covered shoulders and sleeves. The chin projection was
adjusted after the first Godot preview to keep the photographic collar
out of the rendered facial area. Both takes are 1920x1080, 24 fps and 168
frames. Reproduce in Godot with res://scenes/female35_studio.tscn and
res://tests/studio_takes.gd. Sniper-11's equipped Police Records arrival
and tactical return were captured.

Female35.blend is in longshot-studio. Rebuild with Blender 4.5.9,
experiments/2d_to_3d/female35_studio.py and the texture and base in
trial370. 475 source mesh names match the runtime GLB, and the rig has
17 bones. ImageGen prompt used with the Arcade portrait:

> Portrait for 3D game character facial texture fitting. Match the adult fictional cyberpunk woman's face from the provided Arcade game portrait. Orthographic camera straight on. Frame tightly around her head from crown down to a fully closed high-neck military shirt covering neck, torso and shoulders. Preserve her warm skin tone, striking dark eyes, straight defined brows, sharp angled cheekbones and softly closed full lips. Match her dark cropped layered hairstyle at the hairline, with fringes temporarily tucked behind both ears so cheeks and brows show. Eyes at 43 percent of frame, closed lip seam at 72 percent. Even diffuse white illumination and plain medium-gray backdrop, realistic skin, no lettering.

Three mission handoffs and nine dialogue/mask checks passed. The
artistic review shows that the bob has a more rigid center part and the
jacket is bulkier than Arcade. Packaged build untested. Next is portrait
36, with the Blender source and prepared projection in trial371.

### v371 - Arcade agent_female_36

Samurai-154, Sniper-22 and Psi-29 share the Arcade portrait. The model
adds a platinum sweep, side comms hardware, the cheek implant markings
and an amber-trimmed long-sleeved field jacket. The two takes are
1920x1080, 24 fps and 168 frames. Reproduce in Godot with
res://scenes/female36_studio.tscn and res://tests/studio_takes.gd.
Sniper-22's native Police Records arrival used the current mission
loadout and completed the handoff to the tactical board.

Editable Female36.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/female36_studio.py and the inputs in trial371. There
are 478 matching mesh names and 17 rig bones. The facial projection was
generated with the following ImageGen prompt and the Arcade portrait:

> Create a square orthographic reference headshot for fitting a 3D game face texture. Match the exact fictional adult cyberpunk soldier in the provided Arcade game portrait. Show her dark intense eyes, strong straight brows, angular cheeks, warm olive complexion, softly closed lips and three short metallic diagonal cybernetic strips high on her left cheek. Her platinum blonde hair is swept back away from the face, with close-cropped side visible. Face front, ears visible, neutral expression, white diffuse balanced illumination and plain gray backdrop. Frame tight around the head to the top of a fully closed high-neck field shirt which covers neck, chest and shoulders. Eyes around 43 percent of frame, closed lip seam around 70 percent. No text.

Three mission handoffs and nine dialogue/mask checks passed. The review
shows the continuous neckline and visible accessories, with a more
compact platinum sweep and bulkier jacket than the reference. The
packaged build was not exercised. Portrait 37 is next; the isolated
Blender model, GLB and inputs are available in trial372.

### v372 - Arcade agent_female_37

Samurai-15, Sniper-15 and Psi-5 share this Arcade face. The model
adds swept scalp braids, a side headset, cyan collar details and
a fully covered field outfit. Both takes are 1920x1080, 24 fps and 168
frames. Reproduce in Godot with res://scenes/female37_studio.tscn and
res://tests/studio_takes.gd. The native Police Records capture follows
Sniper-15 with the mission loadout through the tactical return.

Editable Female37.blend is in longshot-studio. Rebuild with Blender
4.5.9, experiments/2d_to_3d/female37_studio.py and the inputs in trial372.
499 source mesh names match the runtime GLB, and the rig has 17 bones.
The texture was generated from the real Arcade portrait with this prompt:

> Orthographic headshot of the exact fictional adult cyberpunk soldier from the supplied Arcade portrait, to fit a 3D game character's face texture. Face straight ahead with neutral expression, level eyebrows, warm olive complexion, sharp nose and angular cheeks, dark hazel eyes and lightly touching lips. Preserve dark braided hairline swept back, with both brows, ears and cheeks fully exposed. Her dark cyan headset is modeled separately, omit it here. Frame tightly around her head down to a fully closed high-neck field shirt which covers neck, chest and shoulders. Eyes around 43 percent of frame, closed lip seam around 70 percent, chin around 79 percent. Even diffuse soft white light, neutral gray background, no lettering.

Three mission handoffs and nine dialogue/mask checks passed. The framing
was tightened to keep the stage boundary out of the color capture.
The forehead braids, high plait and cyan collar are present, although
the coat silhouette and headset still differ from the Arcade portrait.
Packaged build untested. Next is portrait 38 with the Blender source and
inputs in trial373.

### v373 - Arcade agent_female_38

Samurai-53, Sniper-25 and Psi-2 share the Arcade portrait. The model
adds a high magenta ponytail and layered fringe, cheek markings and a
cyan pendant over covered olive field armor. The hair strand budget was
reduced and the GLB went from 61.5 MB to 54.9 MB. The revised silhouette
was reviewed in Godot in color, clay and a native equipped arrival.
Both takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot with
res://scenes/female38_studio.tscn and res://tests/studio_takes.gd.

Editable Female38.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/female38_studio.py and the inputs in trial373. The
300 source mesh names match the runtime GLB. The rig has 17 bones.
The facial projection was generated with this prompt and the Arcade portrait:

> Exact facial identity of the supplied adult fictional CyberCity arcade protagonist in a neutral, frontal orthographic headshot for 3D face texturing. Preserve the green irises, dark eyebrows, shaped full lips, cheekbones and small crimson freckles and marks under the eyes. Retain the electric pink hairline and tie her hair away from the face so both eyes, cheeks and ears are fully visible. Mouth closed, head upright, eyes at about 43 percent of frame height, lips at about 68 percent and chin around 79 percent. Crop from crown down to the top of a fully closed high-neck field shirt covering her neck and body. Realistic evenly lit skin, neutral plain gray background, no lettering.

Three mission handoffs and nine dialogue/mask checks passed. The review
shows the neckline and jacket layering. The fringe is still less fine
and the ponytail more upright than Arcade. Packaged build untested.
Portrait 39 is already covered. Next is portrait 40 with the Blender
export and inputs in trial374.

### v374 - Arcade agent_female_40

Samurai-48, Sniper-5 and Psi-36 share the Arcade portrait. The model
adds a short indigo sweep, slim earrings, cyan collar inlays and a
fully covered quilted field jacket. The two takes are 1920x1080, 24 fps
and 168 frames. Reproduce in Godot with res://scenes/female40_studio.tscn
and res://tests/studio_takes.gd. The native Police Records capture shows
Sniper-5 with the assigned equipment and the return to tactical view.

Editable Female40.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/female40_studio.py and the inputs in trial374. 299
mesh names match the runtime GLB, and the rig has 17 bones. ImageGen prompt
used with the real Arcade portrait:

> Orthographic square headshot texture reference for the exact fictional adult cyberpunk soldier in the provided Arcade game portrait. Warm skin, serious blue-gray eyes, lower tapered jaw, full lips lightly touching, fine freckles, small mole by the cheek, short dark blue hair swept right with all strands held back so both ears and the full forehead and face are visible. Tight crop from crown to the top of a fully closed high-neck field shirt covering her neck and body. Orthographic camera straight on, head upright, eyes at about 43 percent of frame, lip seam around 67 percent and chin around 78 percent. Soft balanced white lighting, plain medium gray background, realistic fine skin, no text.

All three native handoffs and the three targeted mask checks passed.
For a focused check, run Godot with --path godot/combat_missions_ui
--fixed-fps 24 --quit-after 200 --script res://tests/studio_lips.gd --
female40. Substitute studio_coverage.gd or studio_nape.gd for clothing
and neck checks. All three scripts rejected an unknown name. Omitting
the names uses the complete cast as before. Full GPU regression is
scheduled before publishing the group. The collar light is less bright
and the fringe is shorter and heavier near the temple than Arcade.
Packaged build untested. Next is portrait 41 in trial375.

### v375 - Arcade agent_female_41

Samurai-32, Sniper-55 and Psi-96 share the Arcade portrait. The model
adds a lilac ponytail, a modeled radio headset, golden cheek markings
and yellow ceramic shoulder plating over a fully covered field outfit.
Color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in
Godot with res://scenes/female41_studio.tscn and res://tests/studio_takes.gd.
Native Police Records footage shows Sniper-55 with the assigned equipment
and the native return to the tactical board.

Editable Female41.blend is in longshot-studio. Rebuild with Blender
4.5.9, experiments/2d_to_3d/female41_studio.py and the inputs in trial375.
280 source mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Orthographic square headshot for a 3D game face texture, exact adult fictional cyberpunk soldier from the provided Arcade game portrait. Warm tan complexion, amber-brown eyes, rich dark brows, rounded lip shape and tiny rectangular yellow markings below her right eye. Preserve the pale purple-pink hairline and dark roots but secure long strands away from her eyes and cheeks, both ears visible. Head straight toward the camera, lips together, neutral expression. Exclude the headset because it is modeled separately. Tight crop to the top of a fully closed high-neck field shirt which covers her neck and body. Eyes near 43 percent of frame, lip seam around 67 percent and chin around 78 percent. Even neutral white light, realistic skin, solid medium gray background.

Three mission handoffs and nine full dialogue/mask checks passed, also
covering the portrait 40 with the default unfiltered suite. The layered
breastplate and ponytail still differ from the Arcade reference.
Packaged build untested. Next is portrait 42, whose Blender source and
inputs are in trial376. A separate export for portrait 43 is in trial377.

### v376 - Arcade agent_female_42

Samurai-26, Sniper-76 and Psi-13 share the Arcade portrait. The model adds a draped teal scarf, paired radio cups and a two-tone crop over covered field armor.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/female42_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-76 with the mission loadout through the tactical return.

Editable Female42.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/female42_studio.py and the inputs in trial376.
292 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Square neutral frontal orthographic headshot to fit a 3D face texture, exact adult fictional cyberpunk soldier from the supplied Arcade portrait. Preserve pale warm skin, green-blue irises, dark ambitious brows, small freckles on the high cheekbones and softly closed lips. Show short hair with teal and pink dye only at the hairline, held away from both eyes and cheeks, ears visible with no headphones because those are separately modeled. Eyes at about 43 percent of frame, closed lip seam around 67 percent and chin around 78 percent. Crop tightly at the top of a fully closed high-neck field shirt which covers her neck and body. Ordinary diffuse white studio light, plain medium-gray ground, no text.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The hair crest has a sharper silhouette than Arcade and the scarf is less voluminous.
Packaged build untested. Next is portrait 43.

### v377 - Arcade agent_female_43

Samurai-8, Sniper-77 and Psi-70 share the Arcade portrait. The model adds a side-swept pink ponytail, modeled radio headset, chest insignia and magenta-trimmed covered field jacket.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/female43_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-77 with the mission loadout through the tactical return.

Editable Female43.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/female43_studio.py and the inputs in trial377.
302 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Orthographic square portrait texture for the exact adult fictional cyberpunk soldier in the supplied Arcade game portrait. Warm skin with realistic pores, dark hazel eyes, sharply shaped dark brows, sculpted cheekbones and copper lips lightly touching. Hot pink swept hairline with the long ponytail held away from her face and ears. Her dark headset is modeled separately, omit it here. Head straight toward camera, neutral expression, ears visible, eyes near 43 percent of frame, closed lip seam around 67 percent and chin around 78 percent. Crop from crown down to the top of a fully closed high-neck field shirt which covers neck, chest and body. White diffuse studio illumination, plain gray backdrop, no lettering.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The ponytail and headset remain more compact than the Arcade silhouettes.
Packaged build untested. Next is portrait 45. Portrait 44 is already covered.

### v378 - Arcade agent_female_45

Samurai-4, Sniper-147 and Psi-102 share the Arcade portrait. The model adds an ash side sweep, crimson cheek markings, ear studs and layered red-trimmed field gear.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/female45_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-147 with the mission loadout through the tactical return.

Editable Female45.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/female45_studio.py and the inputs in trial378.
298 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Frontal orthographic square face texture headshot for the exact adult fictional CyberCity arcade soldier in the provided portrait. Match the warm complexion, freckles, hazel-brown eyes, firm angled eyebrows, thin red angular cheek stripes and defined softly closed red-brown lips. Preserve pale ash-brown short sweep at the hairline, with the longer fringe temporarily swept away so the forehead, eyes, ears and cheeks are clear. Head upright and facing camera, neutral expression, white diffuse balanced light, plain medium gray background. Tight crop to the top of a fully closed high-neck field shirt covering neck and body. Eyes near 43 percent of frame, lip seam around 67 percent and chin around 78 percent. No text.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade fringe is fuller and the jacket has a sharper collar break. The new outfit covers the arms and torso.
Packaged build untested. Next is portrait 46.

### v379 - Arcade agent_female_46

Samurai-45, Sniper-16 and Psi-23 share the Arcade portrait. The model adds a platinum ponytail with rose ends, modeled hair clips, crimson face markings and amber field hardware over a covered jacket.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/female46_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-16 with the mission loadout through the tactical return.

Editable Female46.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/female46_studio.py and the inputs in trial379.
306 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Exact adult CyberCity fictional soldier from provided Arcade portrait as a frontal orthographic face texture headshot. Warm natural skin, visible freckles and small red angular marks, green hazel eyes, dark brows, copper lips lightly touching. Platinum blonde hair with pink tips held away from face and ears; leave her true hairline visible. Neutral face straight to camera, no hardware because it is modeled separately. Crop at fully closed high-neck field shirt which covers neck, chest and shoulders. Eyes near 43 percent of frame, lip seam around 67 percent and chin around 78 percent. Soft even white light, neutral medium-gray background, realistic skin, no text.

Three mission handoffs and nine full-cast dialogue and GPU mask checks passed.
The full regression also covered portraits 42, 43 and 45. The ponytail still sits higher and the jacket is bulkier than Arcade.
Packaged build untested. Next is portrait 47. Isolated Blender exports for profiles 47, 48 and 49 are available in trial380 through trial382.

### v380 - Arcade agent_female_47

Samurai-30, Sniper-35 and Psi-61 share the Arcade portrait. The model adds a tied black crop, rainproof jacket, cyan seam accents and a chest radio over a fully covered torso.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/female47_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-35 with the mission loadout through the tactical return.

Editable Female47.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/female47_studio.py and the inputs in trial380.
298 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Orthographic square headshot for a realistic 3D face texture, exact adult fictional cyberpunk soldier from supplied Arcade portrait. Match neutral stern expression, strong straight dark eyebrows, blue-gray eyes, dark hair pulled to a tight high tie, high cheekbones, defined jaw and closed muted lips. Show the real hairline, unobstructed eyebrows and both ears. Portrait straight toward camera, even soft white light, neutral gray background, no markings or lettering. Frame tightly from crown down to fully closed high-neck field shirt which covers neck, chest and body. Eyes near 43 percent of frame, lip seam around 67 percent and chin around 78 percent.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The loose temple locks are denser and the hood and sleeves are bulkier than Arcade.
Packaged build untested. Next is portrait 48.

### v381 - Arcade agent_female_48

Samurai-2, Sniper-10 and Psi-249 share the Arcade portrait. The model adds the magenta side fringe, crimson facial circuitry, green collar inserts and a pendant over covered field gear.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/female48_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-10 with the mission loadout through the tactical return.

Editable Female48.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/female48_studio.py and the inputs in trial381.
302 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Exact adult fictional cyberpunk soldier matching the provided Arcade game portrait, frontal orthographic reference headshot for a 3D facial albedo. Preserve her emerald eyes, full dark-red lips lightly touching, eyebrows, pale warm skin, and especially the thin crimson angular circuit lines following the forehead, temple and cheek from the reference. Keep the vivid magenta swept hairline but hold all the strands away from the face and ears. Neutral expression, eyes near 43 percent of frame, lip seam around 67 percent, chin around 78 percent. Soft even white light, realistic fine skin, neutral gray background, no lettering. Frame tightly from crown down to fully closed high-neck field shirt which covers neck, chest and body.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade sweep is fuller at the crown and its luminous collar rim is brighter.
Packaged build untested. Next is portrait 49.

### v382 - Arcade agent_female_49

Samurai-85, Sniper-209 and Psi-22 share the Arcade portrait. The model adds a violet braid, an asymmetric radio headset, a segmented graphite neck guard and a covered field jacket with cyan trim.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/female49_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-209 with the mission loadout through the tactical return.

Editable Female49.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/female49_studio.py and the inputs in trial382.
502 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Frontal orthographic square face texture reference of exactly the fictional adult CyberCity soldier in the supplied Arcade portrait. Preserve pale warm complexion, expressive brown eyes, prominent dark brows, determined closed lips, straight nose and pointed lower jaw. Reproduce the violet braided hairline and pull all strands back so both eyes, forehead, cheeks and ears are clear. Exclude the headset and accessories which are made separately. Neutral expression and diffuse balanced white light, realistic fine skin, neutral gray background, no lettering. Frame from crown down to fully closed high-neck field shirt which covers neck, chest and body. Eyes near 43 percent of frame, lip seam around 67 percent, chin around 78 percent.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The braid and collar geometry read in clay. The shoulders and neckline are more covered than the Arcade artwork, and the cheek locks are heavier.
Packaged build untested. Next is portrait 50.

### v383 - Arcade agent_female_50

Samurai-6, Sniper-57 and Psi-135 share the Arcade portrait. The model adds a blue-trimmed headset with microphone boom, a short side sweep and a dark rainproof field jacket with the arms and torso covered.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/female50_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-57 with the mission loadout through the tactical return.

Editable Female50.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/female50_studio.py and the inputs in trial383.
299 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Frontal orthographic square face texture headshot for a 3D game character, preserve the identity of the exact adult fictional cyberpunk soldier in the provided Arcade portrait. Match her dark blue-gray eyes, lower tapered jaw, slightly parted-looking but closed muted lips, small freckles and the real asymmetrical short brown hairline with blue sheen. Temporarily brush the fringe away from forehead and cheeks and omit the headset because it is modeled separately. Head straight toward the camera, neutral expression, ears visible, soft even white light, neutral gray backdrop, no lettering. Frame from crown down to fully closed high-neck field shirt which covers neck, chest and body. Eyes near 43 percent of frame, lip seam around 67 percent and chin around 78 percent.

Three mission handoffs and nine full-cast dialogue and GPU mask checks passed.
The full regression also covered portraits 47 through 49. The side fringe is flatter than Arcade and the chest badge is less prominent.
Packaged build untested. Next is portrait 01. Isolated Blender exports for male portraits 01 through 04 are available in trial384 through trial387.

### v384 - Arcade agent_male_01

Samurai-36, Sniper-23 and Psi-66 share the Arcade portrait. The model adds a swept dark quiff, scarred stubble projection, covered graphite jacket and amber shoulder armor. The first coverage pass exposed 305 pixels below the left arm. A longer fitted underarm facing brought the revised coverage peak to zero.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male01_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-23 with the mission loadout through the tactical return.

Editable Male01.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male01_studio.py and the inputs in trial384.
301 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Frontal orthographic square game-face texture headshot for the exact adult fictional cyberpunk soldier in the supplied Arcade portrait. Preserve the stern dark eyes and eyebrows, sun-browned skin, square jaw, dark light stubble, straight nose and scar-like details from the reference, with a neutral expression and closed lips. Dark wet quiff hairline, hold hair away from forehead and both eyes, ears visible. Head straight toward camera, even soft white illumination, neutral gray background, no lettering. Frame tightly from crown to the top of a fully closed high-neck field shirt which covers neck, chest and body. Eyes near 43 percent of frame, lip seam around 67 percent and chin around 78 percent.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The quiff is more compact and the breastplate silhouette is less angular than the Arcade artwork.
Packaged build untested. Next is portrait 02.

### v385 - Arcade agent_male_02

Samurai-116, Sniper-151 and Psi-2 share the Arcade portrait. The model adds a brushed teal undercut, cheek implant projection, modeled ear radios and a high blue-green oilskin jacket over covered field gear.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male02_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-151 with the mission loadout through the tactical return.

Editable Male02.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male02_studio.py and the inputs in trial385.
311 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Frontal orthographic square game-face texture headshot for the exact adult fictional cyberpunk soldier in the supplied Arcade portrait. Match his olive-tan skin, cool dark eyes, broad forehead, firm straight jaw, short dark stubble and neutral expression with closed lips. Preserve the thin dark vertical cybernetic mark on his left cheek and the authentic cropped dark teal pompadour hairline, with brow, eyes and ears fully visible. Face straight toward camera, even soft white illumination, neutral plain gray background, no lettering. Frame tightly from crown down to fully closed high-neck field shirt which covers neck, chest and body. Eyes near 43 percent of frame, lip seam around 67 percent and chin around 78 percent.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The jacket shoulder lining is warmer and the quiff more vertical than in the Arcade portrait.
Packaged build untested. Next is portrait 03.

### v386 - Arcade agent_male_03

Samurai-20, Sniper-18 and Psi-44 share the Arcade portrait. The model adds a shaved temple, swept crop, wire glasses with transparent rose lenses and a fuchsia oilskin jacket. The rims were lowered after the initial Godot preview, and lens materials now retain the glTF transparency.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male03_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-18 with the mission loadout through the tactical return.

Editable Male03.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male03_studio.py and the inputs in trial386.
312 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Frontal orthographic square realistic face texture headshot for the exact adult fictional cyberpunk soldier in the supplied Arcade portrait. Preserve his warm brown complexion, light angular goatee and neat mustache, strong dark eyebrows, greenish hazel eyes, small marks by the eye and serious lips softly together. Match the dark swept-back top with shaved temples, keep eyes and ears visible. Remove glasses because these are modeled separately. Front facing straight at camera, diffuse evenly balanced white light, neutral gray background, no lettering. Frame tightly from crown down to fully closed high-neck field shirt which covers neck, chest and body. Eyes near 43 percent of frame, lip seam around 67 percent and chin around 78 percent.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The eyeglasses are rounder and the coat shoulder blocks broader than the Arcade artwork.
Packaged build untested. Next is portrait 04.

### v387 - Arcade agent_male_04

Samurai-56, Sniper-5 and Psi-12 share the Arcade portrait. The model adds a copper quiff, freckled facial markings, a small pendant and a covered emerald oilskin jacket. Two native arrivals on the same actor show the assigned sniper rifle and plasma carbine respectively. Both return to the tactical board.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male04_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-5 with the mission loadout through the tactical return.

Editable Male04.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male04_studio.py and the inputs in trial387.
309 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Frontal orthographic square realistic face texture reference for the exact adult fictional cyberpunk soldier in the provided Arcade game portrait. Match his reflective blue-green eyes, fair freckled skin, copper eyebrows, reddish short beard and mustache, and the subtle turquoise and red facial markings from the reference. Copper hair swept off his forehead temporarily to leave forehead, eyes and ears visible. Head straight toward camera, neutral expression and lightly closed mouth, neutral soft white lighting, plain medium gray background, no lettering. Frame from crown down to fully closed high-neck field shirt which covers neck, chest and body. Eyes near 43 percent of frame, lip seam around 67 percent and chin around 78 percent.

Three mission handoffs and nine full-cast dialogue and GPU mask checks passed.
The full regression also covered male portraits 01 through 03. The hairstyle remains more vertical and the oilskin folds differ from Arcade.
The native scene passed the five-agent pick/move check from source. In the staged Windows runtime, two runs selected Wraith-7 when clicking Null; the distributed build remains unverified. The robot and Null catalogue donor files match across source and staging. Next is portrait 05. Isolated Blender exports for male portraits 05, 06, 08 and 09 are available in trial388 through trial391. The staged picking follow-up is to compare actor transforms and individual ray intersections at Null's identical screen point in the staged and source scenes.

### v388 - Arcade agent_male_05

Samurai-16, Sniper-103 and Psi-14 share the Arcade portrait. The model adds a swept dark crop, olive rain jacket, red collar facing and a red equipment latch with covered arms and torso.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male05_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-103 with the mission loadout through the tactical return.

Editable Male05.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male05_studio.py and the inputs in trial388.
311 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Frontal orthographic square realistic face texture reference for the exact adult fictional cyberpunk soldier in the provided Arcade game portrait. Match his golden olive complexion, strong straight brows, blue-gray eyes, squared cheekbones, defined jaw and closed lips. Preserve dark short swept crop and its distinctive hairline, with the loose locks temporarily swept off his forehead and both eyes fully visible. Head straight toward camera, neutral expression, white diffuse balanced illumination, plain gray backdrop, no lettering. Frame from crown down to fully closed high-neck field shirt which covers neck, chest and body. Eyes near 43 percent of frame, lip seam around 67 percent and chin around 78 percent.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The coat remains bulkier than Arcade and the loose curl falls on the opposite side in the rendered view. The staged picking issue with the original five-agent cast remains open.
Packaged build untested. Next is portrait 06.

### v389 - Arcade agent_male_06

Samurai-24, Sniper-32 and Psi-41 share the Arcade portrait. The model adds a close ash quiff and an ochre jacket with modeled bellows pockets, snaps and dark pack straps, with the torso and sleeves covered.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male06_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-32 with the mission loadout through the tactical return.

Editable Male06.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male06_studio.py and the inputs in trial389.
313 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Frontal orthographic square realistic face texture reference for the exact adult fictional soldier in the supplied Arcade portrait. Preserve golden tan skin, dark brown eyes, short dark stubble, angular jaw and neutral softly closed lips. Match his dark brown short brushed quiff and undercut temples. Head straight toward camera, brows and ears visible, diffuse neutral white light, neutral plain gray background. Tight framing from crown to fully closed high-neck field shirt which covers neck, chest and body. Eyes near 43 percent of frame, lip seam around 67 percent and chin around 78 percent. No lettering.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade pocket flaps project farther beyond the chest and the collar has a more angular fold.
Packaged build untested. Next is portrait 08. Male portrait 07 is already covered.

### v389 - Portable Windows cast smoke fixture

The staged Police Records smoke produced a headless picking failure
while the equivalent source run passed. Ray diagnostics identified a
generic robot_recruit_assault driver at Wraith-7's position. The staged
fixture wrote its mission handoff before copying robot_66.png, so the
portrait lookup fell back to the generic robot portrait. Its larger
geometry bounds intercepted the click intended for Null. Stage the
source roster's portraits before handoff creation and assert the
five resolved identities. Headless picking/return and production-GPU
playback both passed on the corrected staging fixture. Logs are
staged-pickdiag388.log and staged389-fixed.log under the preview root.
The production installer and full installed catalogue remain untested.

### v390 - Arcade agent_male_08

Samurai-85, Sniper-42 and Psi-129 share the Arcade portrait. The model adds a gray swept quiff, covered olive rain gear and a raised radio with two green indicators. The radio was moved onto the visible strap for the final captures.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male08_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-42 with the mission loadout through the tactical return.

Editable Male08.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male08_studio.py and the inputs in trial390.
317 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Frontal orthographic square realistic face texture reference of exactly the fictional adult CyberCity soldier in the supplied Arcade portrait. Match his golden-tan skin, brown eyes, prominent jawline, very short neat beard, defined nose and firm, closed lips. Dark brushed short quiff with subtle gray highlights, unobstructed eyebrows and both ears visible. Head straight toward camera, neutral expression, white diffuse balanced illumination, neutral plain gray background. Frame from crown down to fully closed high-neck field shirt which covers neck, chest and body. Eyes near 43 percent of frame, lip seam around 67 percent and chin around 78 percent. No lettering.

Three mission handoffs and nine full-cast dialogue and GPU mask checks passed.
The full regression also covered the two preceding male portraits. The jacket remains heavier around the shoulders and the quiff smoother than Arcade.
The staged Windows original cast passed headless and GPU smoke after the portrait fixture fix. The released installer remains unverified. Next is portrait 09. Isolated Blender exports for male portraits 09 through 13 are available in trial391 through trial395.

### v391 - Arcade agent_male_09

Samurai-11, Sniper-37 and Psi-140 share the Arcade portrait. The model adds a scarlet side sweep, violet facial circuitry, a modeled ear radio and a covered violet field jacket with colored yoke inlay.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male09_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-37 with the mission loadout through the tactical return.

Editable Male09.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male09_studio.py and the inputs in trial391.
289 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Orthographic square front-facing realistic face texture reference for the exact adult fictional cyberpunk soldier in the provided Arcade portrait. Preserve pale warm skin, ice-blue eyes, red eyebrows, cropped red beard, determined mouth softly closed and the angular thin violet circuit markings over the temple and forehead. Keep his scarlet asymmetric shaved hairline but sweep the long side fringe back away from the face and both ears temporarily. Ear hardware is modeled separately, omit it here. Head straight toward camera, neutral expression, white diffuse balanced illumination, plain gray backdrop, no lettering. Frame from crown down to fully closed high-neck field shirt which covers neck, chest and body. Eyes near 43 percent of frame, lip seam around 67 percent and chin around 78 percent.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The loose fringe is more rigid than in Arcade and the shoulder silhouette is broader.
The earlier staged Windows smoke passed after the fixture fix. This portrait was tested in the source Godot project. Next is portrait 10. Isolated Blender exports for male portraits 10 through 13 are available in trial392 through trial395.

### v392 - Arcade agent_male_10

Samurai-10, Sniper-7 and Psi-22 share the Arcade portrait. The model adds individual wet fringe groups, storm oilskin and dark bronze lapel fittings over covered field gear.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male10_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-7 with the mission loadout through the tactical return.

Editable Male10.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male10_studio.py and the inputs in trial392.
310 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Frontal orthographic square realistic face texture reference for the exact adult fictional cyberpunk soldier in the provided Arcade game portrait. Warm medium skin, deep brown eyes, clean shaven jaw, full brow and realistic freckles, neutral serious expression with closed lips. Reproduce his black wavy swept hairline but hold the wet curls off the forehead and away from the eyes for texture fitting. Head straight toward camera, ears visible, diffuse neutral white light, neutral gray background, no lettering. Frame from crown down to fully closed high-neck field shirt which covers neck, chest and body. Eyes near 43 percent of frame, lip seam around 67 percent and chin around 78 percent.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade locks are finer and curl nearer the temple. The shaded oilskin is less reflective than the portrait.
Packaged build untested. Next is portrait 11.

### v393 - Arcade agent_male_11

Samurai-57, Sniper-1 and Psi-85 share the Arcade portrait. The model adds swept wet hair, reduced temple locks, worn gold shoulder shells and a lined olive field jacket. The narrower fringe leaves the eye clear under the closer camera.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male11_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-1 with the mission loadout through the tactical return.

Editable Male11.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male11_studio.py and the inputs in trial393.
302 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Frontal orthographic square realistic face texture reference for the exact adult fictional cyberpunk soldier in the provided Arcade game portrait. Warm golden skin, brown eyes, intense straight dark brows, short rugged beard, high cheekbones and firmly closed lips. Preserve dark wet side-swept hairline with the curls temporarily held away from the face and both ears. Head straight toward camera, neutral expression, white diffuse balanced light, plain gray backdrop, no lettering. Frame from crown down to fully closed high-neck field shirt which covers neck, chest and body. Eyes near 43 percent of frame, lip seam around 67 percent and chin around 78 percent.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade piece has more irregular curls and deeper panel relief in the gold shoulder shell.
Packaged build untested. Next is portrait 12.

### v394 - Arcade agent_male_12

Samurai-132, Sniper-13 and Psi-57 share the Arcade portrait. The model adds a close brushed teal undercut, titanium hoops and a tall petrol storm jacket with clasp detail over a covered torso.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male12_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-13 with the mission loadout through the tactical return.

Editable Male12.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male12_studio.py and the inputs in trial394.
308 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Frontal orthographic square realistic face albedo texture reference for the exact adult fictional cyberpunk soldier in the supplied Arcade portrait. Olive-tan skin, dark brows, brown eyes, very short angular beard, strong nose and jaw, subtle vertical cheek implant line. Match the brushed deep teal crop with shaved sides at the hairline, eyes and ears exposed, ear hardware modeled separately. Front facing straight at camera, neutral expression with lips lightly touching, soft balanced white light, neutral gray background, no lettering. Frame from crown down to fully closed high-neck field shirt which covers neck, chest and body. Eyes near 43 percent of frame, lip seam around 67 percent and chin around 78 percent.

Three mission handoffs and nine full-cast dialogue and GPU mask checks passed.
The full regression also covered male portraits 09 through 11. The jacket is less glossy and the crop more vertical than in the Arcade artwork.
The staged Windows original cast passed headless and GPU smoke. The manifest includes all nine Godot resources for the three new profiles. The released installer remains unverified. Next is portrait 13. The three new profiles were also tested together in the native Police Records scene, with selection and move/cover returns for each actor. The full-cast test now allows the longer run an expanding roster requires while preserving the original per-profile checks.

### v395 - Arcade agent_male_13

Samurai-47, Sniper-54 and Psi-35 share the Arcade portrait. The swept crest, cheek circuit and raised magenta emblems identify the portrait. The shoulder flaps and collar use modeled geometry.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male13_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-54 with the mission loadout through the tactical return.

Editable Male13.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male13_studio.py and the inputs in trial395.
311 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Frontal orthographic square realistic albedo headshot of the exact adult fictional cyberpunk soldier in the provided Arcade game portrait. Warm medium skin, deep brown eyes, prominent dark brows, very short angular beard, violet-magenta thin angular markings by the temple and high cheek, and firmly closed lips. Dark aubergine short quiff with shaved sides, eyes and ears exposed, no accessories. Head straight toward camera, neutral expression, white diffuse balanced light, plain gray backdrop, no lettering. Frame from crown down to fully closed high-neck field shirt which covers neck, chest and body. Eyes near 43 percent of frame, lip seam around 67 percent and chin around 78 percent.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The hair crest and collar read in both takes. The Arcade jacket uses brighter and larger magenta graphics, and the Godot jaw appears softer.
The staged Windows original cast passed in v394. This portrait was tested in the source Godot project. Next is portrait 15. Male portrait 14 is already covered. Isolated Blender exports for male portraits 15, 17, 18 and 19 are available in trial396 through trial399.

### v396 - Arcade agent_male_15

Samurai-119, Sniper-69 and Psi-288 share the Arcade portrait. The asymmetric fringe, cheek marks, chartreuse collar and armored sleeves identify the profile.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male15_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-69 with the mission loadout through the tactical return.

Editable Male15.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male15_studio.py and the inputs in trial396.
312 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Frontal orthographic square realistic face texture reference of exactly the fictional adult CyberCity soldier in the supplied Arcade portrait. Golden olive skin, intense brown eyes, prominent dark eyebrows, firm angular jaw, short dark stubble and a discreet reddish cybernetic line by the cheek. Neutral expression, mouth closed, head straight toward camera. Match the dark short swept crop and high temple, with loose curls temporarily held away from forehead and both eyes. Ears visible, soft even white light, neutral gray background, no lettering. Frame from crown down to fully closed high-neck field shirt which covers neck, chest and body. Eyes near 43 percent of frame, lip seam around 67 percent and chin around 78 percent.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade fringe has finer curls. The Godot jacket uses chartreuse trim and a chest device where the portrait shows more prominent red light strips.
Source Godot tested for this profile. Next is portrait 17.

### v397 - Arcade agent_male_17

Samurai-50, Sniper-110 and Psi-9 share the Arcade portrait. Modeled ear communications, blue trim and swept hair carry the Arcade details into a fully sleeved jacket.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male17_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-110 with the mission loadout through the tactical return.

Editable Male17.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male17_studio.py and the inputs in trial397.
310 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Orthographic square frontal headshot for a realistic 3D face texture, exact adult fictional cyberpunk soldier matching the supplied Arcade portrait. Golden tan skin, cool dark eyes, narrow straight nose, defined cheekbones, close dark stubble, subtle dark angular implant marks below the left cheekbone. Preserve smoky dark teal brushed undercut at the hairline, with loose strands temporarily swept off his forehead. Both eyes, eyebrows and ears visible; omit the earpiece which is modeled separately. Front facing straight at camera, neutral expression and closed lips, softly balanced white light, neutral gray background, no lettering. Frame from crown down to fully closed high-neck field shirt which covers neck, chest and body. Eyes near 43 percent of frame, lip seam around 67 percent and chin around 78 percent.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade side view has a looser fringe and a thinner collar. The Godot shoulders are bulkier and the ear module is clearer in profile.
Source Godot tested for this profile. The native capture logged an ObjectDB cleanup warning after the tactical return. Next is portrait 18.

### v398 - Arcade agent_male_18

Samurai-35, Sniper-77 and Psi-139 share the Arcade portrait. The portrait's short beard, pressed-back dark hair and coiled amber shoulder cable carry into the fully sleeved armor.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male18_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-77 with the mission loadout through the tactical return.

Editable Male18.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male18_studio.py and the inputs in trial398.
311 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Frontal orthographic square realistic face texture reference for the exact adult fictional cyberpunk soldier in the supplied Arcade portrait. Match his golden olive skin, hazel-brown eyes, squared brows, mature short dark beard, pronounced jaw and neutral lips lightly touching. Preserve dark brushed quiff and high clipped temples, eyes and ears exposed; omit small radio and accessories because they are modeled separately. Front facing straight at camera, even soft white illumination, neutral plain gray background, no lettering. Frame from crown down to fully closed high-neck field shirt which covers neck, chest and body. Eyes near 43 percent of frame, lip seam around 67 percent and chin around 78 percent.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade portrait has a thicker beard and the amber cable runs higher on the shoulder. The Godot closeup retains those cues with less contrast.
Source Godot tested for this profile. Next is portrait 19.

### v399 - Arcade agent_male_19

Samurai-1, Sniper-97 and Psi-63 share the Arcade portrait. Copper hair, a short beard, purple strap markers and a tall collar carry the Arcade identity into fully covered armor.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male19_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-97 with the mission loadout through the tactical return.

Editable Male19.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male19_studio.py and the inputs in trial399.
313 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Frontal orthographic square realistic face texture reference for the exact adult fictional cyberpunk soldier in the provided Arcade game portrait. Warm fair skin, slightly weathered freckles, dark green eyes, copper brows and short red beard. Preserve the thin dark copper and blue cybernetic marks above the cheek and the red quiff at the hairline, with the loose hair temporarily swept away from forehead and eyes. Head straight toward camera, neutral expression with closed lips, both ears exposed. White diffuse balanced light, neutral gray backdrop, no lettering. Frame from crown down to fully closed high-neck field shirt which covers neck, chest and body. Eyes near 43 percent of frame, lip seam around 67 percent and chin around 78 percent.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade hair crest is taller and its purple strip brighter. The Godot outfit extends both sleeves over the shoulders.
Source Godot tested for this profile. Next is portrait 21.

### v400 - Arcade agent_male_21

Samurai-39, Sniper-3 and Psi-33 share the Arcade portrait. The bronze buckles, brushed dark quiff and full quilted sleeves carry the Arcade identity. A fitted underarm facing covers the speaking poses.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male21_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-3 with the mission loadout through the tactical return.

Editable Male21.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male21_studio.py and the inputs in trial400.
302 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Frontal orthographic square realistic face texture reference for the exact adult fictional cyberpunk soldier matching the provided Arcade game portrait. Warm golden brown complexion, ochre-brown eyes, firm angled eyebrows, small scars, dark short stubble and a strong chin, lips softly closed. Keep the dark brown side-swept hairline and clipped temple, brush longer hair temporarily away from the face. Both eyes and ears visible, no headset. Front facing straight at camera, evenly balanced neutral white lighting, plain gray background, no lettering. Frame from crown down to fully closed high-neck field shirt which covers neck, chest and body. Eyes near 43 percent of frame, lip seam around 67 percent and chin around 78 percent.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade portrait has brighter gold hardware, more angular chest plating and a longer fringe. The capture shows the stitched shoulder lining and continuous neck.
Source Godot tested for this profile. Next is portrait 22. Initial handoff and lips registration errors were corrected. The repeated runtime results are in arrival400b and mask400b logs.

### v401 - Arcade agent_male_22

Samurai-34, Sniper-62 and Psi-86 share the Arcade portrait. Modelled petrol lenses and hinged temples follow the head rig. A second fit raised the frames and reduced opacity to keep eyes visible. The dark goatee and forehead trace identify the Arcade reference.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male22_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-62 with the mission loadout through the tactical return.

Editable Male22.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male22_studio.py and the inputs in trial401.
312 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Frontal orthographic square realistic face texture reference of the exact adult fictional cyberpunk agent in the supplied Arcade portrait. Retain the angular face, broad temples, short dark stubble and narrow goatee, dark brown eyes, brow geometry, warm olive complexion and swept black undercut. Remove eyewear to expose both eyes and temples. Neutral gaze and lips closed, uniform neutral lighting without the Arcade green cast, gray background, square portrait from full crown down to a fully closed dark field jacket that covers neck and shoulders. No lettering. Eye line near 43 percent, lip seam near 67 percent, chin near 78 percent.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade frames are squarer. The Godot oilskin is less reflective, with heavier shoulder overlays and muted teal.
Source Godot tested for this profile. The native capture logged an ObjectDB cleanup warning after the tactical return. Next is portrait 23.

### v402 - Arcade agent_male_23

Samurai-13, Sniper-78 and Psi-3 share the Arcade portrait. Dark swept undercut, cheek marks and modeled neon piping on the raised lapel carry the Arcade details into fully covered armor.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male23_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-78 with the mission loadout through the tactical return.

Editable Male23.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male23_studio.py and the inputs in trial402.
286 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Create a square orthographic frontal texture reference of exactly the fictional adult cyberpunk game character in the provided portrait. Preserve face identity: narrow angular jaw, close dark stubble, warm olive complexion, brown eyes, angled brows, faint marks on cheeks, undercut with thick dark swept-back top. Neutral balanced light, neutral gray background, symmetrical frontal gaze and closed relaxed lips. Full crown through fully closed fitted high-neck shirt, no exposed shoulders or chest. Avoid colored rim light and lettering. Eye line near 43%, lip seam near 67%, chin near 78%.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade neon is wider and brighter and the original hair is swept back more evenly. The armor has broader shoulder overlays in Godot.
Source Godot tested for this profile. The native capture logged an ObjectDB cleanup warning after the tactical return. Next is portrait 24.

### v403 - Arcade agent_male_24

Samurai-142, Sniper-50 and Psi-13 share the Arcade portrait. Hexagonal green optics, ceramic cheek housing and copper fringe reproduce the Arcade silhouette. Jacket sleeves cover both arms and torso.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male24_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-50 with the mission loadout through the tactical return.

Editable Male24.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male24_studio.py and the inputs in trial403.
315 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Square orthographic front-facing realistic face texture reference of exactly the fictional adult cyberpunk game character in the supplied Arcade portrait. Preserve pale warm complexion, angular cheeks, narrow chin, face scars, blue green eyes under the eyewear, copper red stubble and red swept undercut. Remove the eyewear and cheek attachment temporarily to expose both eyes and skin, as those are 3D meshes. Soft neutral white light, neutral gray background, symmetrical frontal gaze and closed relaxed lips. Full crown through fully closed fitted high-neck shirt, shoulders and chest covered, no lettering. Eye line near 43 percent, lip seam near 65 percent, chin near 78 percent.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade image has a stronger copper fringe, a larger cheek actuator and brighter red lining. The Godot scene retains them with more muted contrast.
Source Godot tested for this profile. Next is portrait 26. Male portrait 25 is already covered.

### v404 - Arcade agent_male_26

Samurai-29, Sniper-109 and Psi-36 share the Arcade portrait. Facial circuits, dark stubble and a luminous blue radio mark identify the profile. Olive laminate, webbing and fitted sleeves cover the torso and arms.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male26_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-109 with the mission loadout through the tactical return.

Editable Male26.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male26_studio.py and the inputs in trial404.
311 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Square orthographic frontal photographic face texture reference for the same fictional adult cyberpunk game character in the supplied Arcade portrait. Preserve full black stubble beard, heavy eyebrows, olive complexion, dark brown eyes, prominent chin, cybernetic etched marks on forehead, cheek and nose. Comb thick dark wet fringe back temporarily so all forehead and eyes are visible for texturing. Soft neutral white lighting, gray background, symmetrical frontal gaze and closed relaxed lips. Full crown through fully closed olive high-neck shirt, shoulders and chest covered, no lettering. Eye line near 43 percent, lip seam near 65 percent, chin near 78 percent.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade fringe is broader with more stray strands. The blue indicator sits higher in the portrait than in the Godot model.
Source Godot tested for this profile. Next is portrait 27.

### v405 - Arcade agent_male_27

Samurai-5, Sniper-2 and Psi-37 share the Arcade portrait. Short black crop, blue-gray eyes and temple circuitry carry the Arcade identity. Armored charcoal sleeves cover the exposed upper arms in the reference.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male27_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-2 with the mission loadout through the tactical return.

Editable Male27.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male27_studio.py and the inputs in trial405.
317 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Square orthographic frontal face texture reference of exactly the fictional adult cyberpunk game character in the provided portrait. Preserve angular cheekbones, strong jaw, short dark stubble, warm brown olive skin, cropped dark black textured undercut, tight sides, blue gray eyes and the thin black cybernetic traces beside the eye and across the temple. Soft neutral white lighting without colored gels, neutral gray background, symmetrical frontal gaze and closed relaxed lips. Full crown through fully closed fitted charcoal combat shirt, shoulders and chest covered, no lettering. Eye line near 43 percent, lip seam near 65 percent, chin near 78 percent.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade collar flares farther and its cyan edge is brighter. Godot uses a heavier shoulder silhouette and a longer visible fringe.
Source Godot tested for this profile. Next is portrait 28.

### v406 - Arcade agent_male_28

Samurai-6, Sniper-6 and Psi-328 share the Arcade portrait. The lime collar, dark swept quiff, goatee, face circuitry and status lights carry the Arcade identity into covered tactical armor.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male28_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-6 with the mission loadout through the tactical return.

Editable Male28.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male28_studio.py and the inputs in trial406.
316 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Square orthographic frontal photographic face texture of exactly the fictional adult cyberpunk game character in the supplied Arcade portrait. Retain the broad temples, dark beard and goatee, warm olive complexion, brown eyes, brow shape and sparse dark facial and neck circuitry. Retain the short dark blue-black thick combed-back undercut. Soft neutral white lighting without colored gels, neutral gray background, symmetrical frontal gaze and closed relaxed lips. Full crown through fully closed fitted graphite combat shirt covering shoulders and chest, no lettering. Eye line near 43 percent, lip seam near 65 percent, chin near 78 percent.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade collar is greener and more open. The Godot scene emphasizes gold-green under warm light and covers more of the neck markings.
Source Godot tested for this profile. Next is portrait 29.

### v407 - Arcade agent_male_29

Samurai-87, Sniper-63 and Psi-1 share the Arcade portrait. Copper sweep, short beard and crimson facial traces carry the Arcade identity. Square buckles and brown leather webbing sit over fully covered jacket sleeves.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male29_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-63 with the mission loadout through the tactical return.

Editable Male29.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male29_studio.py and the inputs in trial407.
313 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Square orthographic frontal photographic face texture of the exact fictional adult cyberpunk game character in the supplied Arcade portrait. Retain the angular face and narrow cheekbones, short dark copper beard, fair freckled complexion, gray blue eyes, brow shape and sparse crimson marks around the forehead and beneath the eyes. Retain the dark red swept undercut, with hair temporarily combed off the forehead. Soft neutral white lighting without colored gels, neutral gray background, symmetrical frontal gaze and closed relaxed lips. Full crown through fully closed fitted charcoal combat shirt covering shoulders and chest, no lettering. Eye line near 43 percent, lip seam near 65 percent, chin near 78 percent.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade fringe extends farther sideways and the dark vest exposes skin. Godot preserves the face cues with covered arms and a more upright crest.
Source Godot tested for this profile. Next is portrait 30.

### v408 - Arcade agent_male_30

Samurai-30, Sniper-24 and Psi-17 share the Arcade portrait. Bronze skin, dark brows, sparse stubble and modeled damp fringe carry the portrait. Covered oilskin armor uses teal collar binding and reinforced storm strap stitching.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male30_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-24 with the mission loadout through the tactical return.

Editable Male30.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male30_studio.py and the inputs in trial408.
289 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Square orthographic frontal photographic face texture of exactly the fictional adult cyberpunk game character in the supplied Arcade portrait. Retain the warm bronze complexion, full cheekbones, strong jaw, dark brown eyes framed by heavy brows, straight broad nose, and sparse dark stubble. Keep damp dark hair combed away from the forehead, and retain the shape of the short cut. Soft neutral white lighting without colored gels, neutral gray background, symmetrical frontal gaze and closed relaxed lips. Full crown through fully closed fitted charcoal combat shirt covering shoulders and chest, no lettering. Eye line near 43 percent, lip seam near 65 percent, chin near 78 percent.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade oilskin has larger shiny folds. The Godot jacket is more structured and the fringe separates into longer strands at center.
Source Godot tested for this profile. Next is portrait 31.

### v409 - Arcade agent_male_31

Samurai-63, Sniper-8 and Psi-7 share the Arcade portrait. Modeled ear cup and cable, cheek trace, damp locks and amber shoulder markers identify the Arcade character in fully covered armor.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male31_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-8 with the mission loadout through the tactical return.

Editable Male31.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male31_studio.py and the inputs in trial409.
312 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Square orthographic frontal photographic face texture of the exact fictional adult cyberpunk game character in the supplied Arcade portrait. Retain the warm olive complexion, angular cheeks, dark eyes, narrow brow and sparse dark stubble. Preserve the slim dark cheek trace and small temple marks. Keep short dark undercut with damp swept locks. Remove the headset temporarily to expose both eyes and ears, to be modeled independently. Soft neutral white lighting, neutral gray background, symmetrical frontal gaze and closed relaxed lips. Full crown through fully closed fitted charcoal combat shirt covering shoulders and chest, no lettering. Eye line near 43 percent, lip seam near 65 percent, chin near 78 percent.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade armor carries broader and brighter gold panels. The Godot closeup shows the narrower amber lines and the headset reads better from the side.
Source Godot tested for this profile. Next is portrait 32.

### v410 - Arcade agent_male_32

Samurai-38, Sniper-11 and Psi-101 share the Arcade portrait. Teal-facing storm collar, short dark undercut, red cheek trace and a modeled gunmetal ear hoop carry the Arcade identity.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male32_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-11 with the mission loadout through the tactical return.

Editable Male32.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male32_studio.py and the inputs in trial410.
290 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Square orthographic frontal photographic face texture of the exact fictional adult cyberpunk game character in the supplied Arcade portrait. Retain the warm olive complexion, angular cheekbones, strong jaw, close dark beard, blue gray eyes and the small red cheek trace and dark fine neck circuit. Retain very closely shaved sides with short black brushed top. Remove the ear jewelry temporarily for modeling as a separate mesh. Soft neutral white lighting, neutral gray background, symmetrical frontal gaze and closed relaxed lips. Full crown through fully closed fitted charcoal combat shirt covering shoulders and chest, no lettering.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade side view shows a taller fold and more of the neck circuit. The frontal Godot take shows the teal insert, while the earring is clearer from the side.
Source Godot tested for this profile. Next is portrait 33.

### v411 - Arcade agent_male_33

Samurai-46, Sniper-61 and Psi-77 share the Arcade portrait. Close-sided slick back, faint scar and modeled pink oscillation seams identify the Arcade character in fully sleeved armor.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male33_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-61 with the mission loadout through the tactical return.

Editable Male33.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male33_studio.py and the inputs in trial411.
283 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Square orthographic frontal photographic face texture of the exact fictional adult cyberpunk game character in the supplied Arcade portrait. Retain the narrow cheekbones, angular jaw, close dark stubble, warm brown hair with hard undercut and slicked-back top, neutral warm skin, brown eyes, and faint diagonal cheek scar. Even neutral white lighting, plain gray background, symmetrical frontal gaze and closed relaxed lips. Full crown through fully closed fitted charcoal combat shirt covering shoulders and chest, no lettering.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade traces are thicker and run higher on the shoulders. The Godot closeup uses shorter lines and a more structured collar.
Source Godot tested for this profile. The native capture logged an ObjectDB cleanup warning after the tactical return. Next is portrait 34.

### v412 - Arcade agent_male_34

Samurai-7, Sniper-74 and Psi-21 share the Arcade portrait. Wire-frame green lenses, forehead circuitry, copper and magenta locks and a diamond chest patch identify the profile over fully covered armor.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male34_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-74 with the mission loadout through the tactical return.

Editable Male34.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male34_studio.py and the inputs in trial412.
421 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Square orthographic frontal photographic face texture of the exact fictional adult cyberpunk game character in the supplied Arcade portrait. Retain the warm complexion, angular cheekbones, narrow jaw, small copper goatee, eye shape, and thin angular blue cybernetic traces across the forehead and cheek. Retain copper undercut with asymmetric pink-red long side sweep but move the long hair off the face temporarily. Remove the glasses temporarily to expose eyes and both ears. Even neutral white lighting, plain gray background, symmetrical frontal gaze and closed relaxed lips. Full crown through fully closed fitted charcoal combat shirt covering shoulders and chest, no lettering.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade sweep blends copper into red more gradually, and the Godot frames look rounder. The Godot fringe keeps a stronger magenta edge.
Source Godot tested for this profile. Next is portrait 35.

### v413 - Arcade agent_male_35

Samurai-40, Sniper-160 and Psi-18 share the Arcade portrait. The wet forelock, dual-color facial circuits, lime shell accents and red harness emblem identify the portrait. Fitted layers cover the torso and arms.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male35_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-160 with the mission loadout through the tactical return.

Editable Male35.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male35_studio.py and the inputs in trial413.
288 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Square orthographic frontal photographic face texture of the exact fictional adult cyberpunk game character in the supplied Arcade portrait. Retain the warm bronze complexion, sharp cheekbones, dark stubble, blue gray eyes, narrow brow and thin red and charcoal facial circuit traces. Retain the dark undercut with damp swept locks but keep the eyes uncovered. Balanced neutral white lighting, plain gray background, symmetrical frontal gaze and closed relaxed lips. Frame full crown through fully closed fitted charcoal combat shirt covering shoulders and chest, no lettering.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade shoulder colors and bright collar lamp are more pronounced. Godot retains the facial traces, with subtler lime edges and thicker shoulder straps.
Source Godot tested for this profile. Next is portrait 36.

### v414 - Arcade agent_male_36

Samurai-76, Sniper-33 and Psi-130 share the Arcade portrait. Asymmetric dark fringe, fine temple traces, olive collar and ochre harness seams carry the Arcade identity into covered storm armor.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male36_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-33 with the mission loadout through the tactical return.

Editable Male36.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male36_studio.py and the inputs in trial414.
315 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Square orthographic frontal photographic face texture of the exact fictional adult cyberpunk game character in the supplied Arcade portrait. Retain the warm bronze complexion, square jaw, dark stubble, dark brown eyes, and fine vertical dark traces at temple and neck. Keep dark undercut with asymmetric wet side fringe, eyes clearly visible. Balanced neutral white lighting, plain gray background, symmetrical frontal gaze and closed relaxed lips. Frame full crown through fully closed fitted charcoal combat shirt covering shoulders and chest, no lettering.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade collar has larger wrinkles and the hair fans to the side. The Godot collar is more structured and the fringe hangs slightly lower.
Source Godot tested for this profile. Next is portrait 37.

### v415 - Arcade agent_male_37

Samurai-187, Sniper-9 and Psi-67 share the Arcade portrait. Ash swept undercut, dark temple mark and modeled gunmetal ear hoop carry the portrait into a matte slate jacket with geometric strap inserts.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male37_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-9 with the mission loadout through the tactical return.

Editable Male37.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male37_studio.py and the inputs in trial415.
292 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Square orthographic frontal photographic face texture of the exact fictional adult cyberpunk game character in the supplied Arcade portrait. Retain the warm bronze complexion, angular chin, blue gray eyes, dark stubble, dark ash quiff with blond highlights, dark temple blade mark and angular navy neck circuit. Expose both ears and remove the earring temporarily so it can be modeled as geometry. Balanced neutral white lighting with no blue cast, gray background, symmetrical frontal gaze and closed relaxed lips. Frame the full crown through fully closed fitted charcoal combat shirt covering shoulders and chest, no lettering.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade side view shows more of the angled neck circuit and has finer contrast in the hair. The Godot collar covers the lower neck and the frontal take downplays the ear hoop.
Source Godot tested for this profile. The native capture logged an ObjectDB cleanup warning after the tactical return. Next is portrait 38.

### v416 - Arcade agent_male_38

Samurai-176, Sniper-45 and Psi-27 share the Arcade portrait. Ash swept pompadour, cheek scars, ceramic ear plug and ribbed gold buckles carry the Arcade identity in fully covered armor.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male38_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-45 with the mission loadout through the tactical return.

Editable Male38.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male38_studio.py and the inputs in trial416.
296 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Square orthographic frontal photographic face texture of the exact fictional adult cyberpunk game character in the supplied Arcade portrait. Retain the warm complexion, angular chin, blue-gray eyes, fine cheek scars, dark short stubble and ash brown swept pompadour with lighter tips. Remove the ear plug temporarily to expose both ears for modeling. Balanced neutral white lighting, gray background, symmetrical frontal gaze and closed relaxed lips. Frame the full crown through fully closed fitted charcoal combat shirt covering shoulders and chest, no lettering.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade buckles are larger and brighter. The Godot hairstyle is narrower with less visible ash contrast under the shot lighting.
Source Godot tested for this profile. Next is portrait 39.

### v417 - Arcade agent_male_39

Samurai-97, Sniper-46 and Psi-74 share the Arcade portrait. Scarlet side fringe, violet lenses, forehead circuitry and graphite harness carry the Arcade identity. Sleeves and a base layer cover the arms and torso.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male39_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-46 with the mission loadout through the tactical return.

Editable Male39.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male39_studio.py and the inputs in trial417.
314 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Square orthographic frontal photographic face texture of the exact fictional adult cyberpunk game character in the supplied Arcade portrait. Retain the angular chin, fair warm complexion, scarlet close beard, narrow eyes and the thin black forehead and neck circuitry. Retain scarlet red undercut with an asymmetrical long fringe, held off the face for texturing. Remove purple visor so both eyes and ears are clearly visible, as it will be modeled separately. Balanced neutral white lighting, gray background, symmetrical frontal gaze and closed relaxed lips. Full crown through fully closed fitted charcoal combat shirt covering shoulders and chest, no lettering.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade visor is a wider single silhouette with longer side housings. The Godot lenses read as two framed optics and the jacket adds covered shoulders.
Source Godot tested for this profile. The native capture logged an ObjectDB cleanup warning after the tactical return. Next is portrait 40.

### v418 - Arcade agent_male_40

Samurai-77, Sniper-16 and Psi-155 share the Arcade portrait. Modeled wet hair strands, subtle under-eye circuitry, angular green metal harness fittings and a raised patch identify the profile in fully covered oilskin armor.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male40_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-16 with the mission loadout through the tactical return.

Editable Male40.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male40_studio.py and the inputs in trial418.
313 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Square orthographic frontal photographic face texture of the exact fictional adult cyberpunk game character in the supplied Arcade portrait. Retain the warm bronze complexion, broad angular cheekbones, dark brown eyes, prominent nose, faint under-eye circuitry and close dark stubble. Retain dark damp asymmetric fringe with both eyes clearly visible. Balanced neutral white lighting with no green cast, gray background, symmetrical frontal gaze and closed relaxed lips. Full crown through fully closed fitted charcoal combat shirt covering shoulders and chest, no lettering.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade costume has a flared storm collar, stronger reflected turquoise and more visible hardware. The Godot closeup has a more structured collar and subtler trim.
Source Godot tested for this profile. The native capture logged an ObjectDB cleanup warning after the tactical return. Next is portrait 41.

### v419 - Arcade agent_male_41

Samurai-88, Sniper-10 and Psi-82 share the Arcade portrait. Bronze shoulder pieces, amber lines, cheek circuit and damp fringe carry the portrait motifs into fully covered armor.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male41_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-10 with the mission loadout through the tactical return.

Editable Male41.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male41_studio.py and the inputs in trial419.
288 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Square orthographic frontal photographic face texture of the exact fictional adult cyberpunk game character in the supplied Arcade portrait. Retain the warm bronze complexion, broad angular cheekbones, strong jaw, dark eyes, close beard and thin angular charcoal cheek circuit. Retain dark damp asymmetric fringe with both eyes clearly visible. Balanced neutral white lighting, gray background, symmetrical frontal gaze and closed relaxed lips. Full crown through fully closed fitted charcoal combat shirt covering shoulders and chest, no lettering.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade armor has heavier plating and more prominent amber light. The Godot closeup uses narrower bronze accents and a flexible textile base.
Source Godot tested. The native capture logged an ObjectDB cleanup warning after return. Next is portrait 42.

### v420 - Arcade agent_male_42

Samurai-102, Sniper-14 and Psi-53 share the Arcade portrait. Smoked lenses, ear cuff, cheek markings and teal shoulder trim carry the Arcade identity into fully covered oilskin armor.
The color and clay takes are 1920x1080, 24 fps and 168 frames. Reproduce in Godot
with res://scenes/male42_studio.tscn and res://tests/studio_takes.gd. The native
Police Records capture follows Sniper-14 with the mission loadout through the tactical return.

Editable Male42.blend is in longshot-studio. Build with Blender 4.5.9,
experiments/2d_to_3d/male42_studio.py and the inputs in trial420.
314 editable mesh names match the runtime GLB. The rig has 17 bones.
This ImageGen prompt accompanied the real Arcade portrait:

> Frontal square orthographic realistic face texture reference matching this fictional male Arcade agent. Preserve angular jaw, close dark beard, olive complexion, trimmed swept undercut, small cheek markings and neutral expression. Remove glasses and earrings to expose eyes and ears for separate 3D geometry. Neutral gray background and soft white light, no teal cast. Closed lips, straight gaze, full crown to closed charcoal field shirt with covered shoulders. No text.

Three mission handoffs and three targeted GPU checks for lips, clothing and nape passed.
The Arcade glasses are more angular and the collar flares farther out. Godot retains the tinted lenses with a rounder outline and subtler teal trim.
Source Godot tested for this profile. Next is portrait 43.

### v421 - Face and portrait correction from Pulse through male42

The 85 numbered faces introduced from v320 to v420 now use individual iris,
nose, lip, temple and chin landmarks from their embedded portrait sources.
Run python experiments/2d_to_3d/studio_landmarks.py with MediaPipe 0.10.21
to regenerate the Godot table offline. The shared Godot dressing step fits
the mesh in its rest pose and applies the same displacement to every absolute
expression target. This prevents the cheek displacement from reversing when
multiple expression weights add up to more than one. The lower-face mask
tapers to avoid projecting the gray background on the jaw.

Reproduce with Godot 4.6.3 in godot/combat_missions_ui using
--headless --script res://tests/studio_face_fit.gd for all profiles, or
--rendering-method gl_compatibility --script res://tests/studio_takes.gd -- OUTPUT female44 female29 male42
for three color takes into an existing empty absolute output directory.
Editable Blender files and raw GLBs remain unchanged. The packaged game
and tactical rendering of these changes have not been verified.

Evidence in E:/CyberCity2085-3d-runtime/previews/longshot-closeup/portrait-fit-421/
includes videos/index.html with 85 replacement color takes and Arcade references.
Use videos/ for the latest versions. comparaison-44.jpg compares the rejected
first correction with the final frame 131 at the same pose. All 85 videos
decoded at 1920x1080 and 24 fps with 168 frames each. Face tracking covered
14,280 frames. The largest jaw-to-cheek ratio step was 0.0195 at the beginning
of female33. Inspection of those four frames showed no visible contour jump.
Sampled every profile in color and reviewed speech, pause and blink samples
on female44. Some agents still share similar facial silhouettes and timing.
Full artistic review in motion and updated clay takes remain open.

All 85 imported meshes preserved morph offsets. Both tests in
tests/test_studio_face_fit.py passed. GPU studio_lips.gd passed for female44,
female29, female30, male34 and male42. The studio cast suite reported
197 passed, 19 skipped and one failure in test_tactical_studio_rigs.
The same Invalid motion for male25 was reproduced using the pre-change
studio_human.gd and studio_skin.gdshader from 4cbd9a723.

### v422 - Arcade agent_male_43

Samurai-23, Sniper-25 and Psi-51 resolve to the same Arcade face. The new
Godot take uses a brief listening pause between two phrases, a cyan key
and magenta collar light. The short black beard, swept crest and pink piping
carry the reference into a covered, reinforced jacket. The crest is narrower
than the illustration and the raised collar still hides part of the neck.
The final camera sits slightly higher after eight oral pixels appeared at
frame 160. The revised shot peaks at two in 114 resting frames. Clothing
and nape checks passed. The source shot is silent.

Rebuild in Blender 4.5.9 with experiments/2d_to_3d/male43_studio.py and
the studio directory containing base.obj. Reopened Male43.blend matched
all 283 exported mesh names, 17 bones and the packed male43_face.png.
The face texture came from the earlier Arcade 43 preparation in trial421.
Use res://scenes/male43_studio.tscn and res://tests/studio_takes.gd with
male43, plus --clay for geometry. The two 1080p takes each run 168 frames
at 24 fps. See male43-422/compare.jpg and male43-422/final/ in the preview
directory. The Police Records test uses Sniper-25 with sniper_rifle.

### v423 - Portrait geometry and roster audit

Run python -m tools.studio_roster_audit docs/studio_roster.csv from the checkout.
The four columns separate inventory, model presence and the two manual reviews.
The starter loadouts cover 378 role examples across 100 human and 75 robot
portraits. 289 examples have assets for 96 profiles. 89 examples use fallback.
Missing are male44, 45, 46, 48, 50 and 74 robots. Preserve the five named
references. Earlier male43-422 images are superseded.

Before fitting, male23/24/26/27/28/29 and male31 through 42 were two groups
of duplicate neutral face samples. The generic bases inherited Oracle or Null.
Run experiments/2d_to_3d/studio_head_shapes.py with MediaPipe 0.10.21 to
measure the Arcade images offline. Godot applies bounded contour offsets and
transfers them to the expressions. Male43 instead has a bespoke Blender key
on the body and facial parts, a swept groom, beard, revised jacket and nape.
The common topology still limits brow, eye and skull variation.

From the Godot project run --headless --script res://tests/studio_face_fit.gd
to check neutral geometry and expression deltas. Append -- --sculpt-dir
ABSOLUTE_DIRECTORY to write the 90 offset tables for studio_editable_heads.py.
The separate studies in E:/CyberCity2085-3d-runtime/longshot-studio/portrait-sculpts-423
include the complete runtime fit. Do not feed fitted studies back into the
original exporter. Use the clean masters for rebuilding. Male43.blend is the
bespoke master in that folder. Blender reopened all 91 files with rigs,
packed images, PortraitSculpt and all exported mesh names (inspect.json). Repeat the v422 take with this runtime asset.
For Police Records use the three renamed-recruit handoffs with the native
cast test, capture and --full-body. Manual zoom is uncapped. The test targets
a 740 px body at 1080p through the game zoom function.

Evidence under E:/CyberCity2085-3d-runtime/previews/longshot-closeup/likeness43g
includes review/proof (Arcade, colour, clay, turn), heads.jpg, all91.log,
compare.jpg, motion.jpg, male43.mp4 and male43_clay.mp4, tactical0/1/2.png
and matching logs. The 91 signatures differ at 0.1 mm resolution. The 18
previous duplicates still look too similar in the sheet. Male43 frame 131
has estimated jaw width 1.835 vs 1.919 and eye-to-chin 1.966 vs 1.986 in
interocular units. Single-view landmarks are approximate. Lower the brow,
shape the beard and swept hair, then check support hand placement and the
three loadouts in motion. Gamepad calibration warning during GPU captures.
No artistic approvals inferred. Squad timings, named reference regressions,
male25 tactical failure and full motion reviews remain open.

### v424 - Arcade agent_male_44

Samurai-12, Sniper-12 and Psi-16 share the 44 portrait. The dialogue and
combat mesh has a tapered jaw, hollow under the cheek, narrow bridge and
long chin. A neutral frontal texture was generated from the Arcade portrait.
Copper hair, cheek marks, green shirt points and a leather jacket carry the
identity. The original raised collar occluded the jaw. The replacement opens
out at the front. A late camera lift keeps the lip seam closed in the frame.
The crest still needs a loose lock on the left and the knit neckline looks
too thick. Check the grip and shirt under motion before approval.

Use Blender 4.5.9 --background --python-exit-code 1 --python
experiments/2d_to_3d/male44_studio.py -- E:/CyberCity2085-3d-runtime/longshot-studio
from the repository root. Reopened Male44.blend matched 230 runtime meshes,
17 bones and packed male44_face.png. Follow the v423 dialogue and tactical
checks for male44. Use pytest tests/test_studio_native_cast.py -k male44 with
a fresh --basetemp and pass the three male44 recruit.json files to Godot
--script res://tests/studio_native_cast.gd -- HANDOFF OUTPUT.png --full-body
--show-cover. This measures whole-body zoom, with no fixed manual limit.

See E:/CyberCity2085-3d-runtime/previews/longshot-closeup/male44-424/
verified-takes/compare.jpg, motion.jpg, male44.mp4 and male44_clay.mp4.
Both silent takes have 168 frames at 24 fps and 1920x1080. See roles.jpg,
tactical0-2.png, cover views and logs in the parent directory. Initial role
mapping and lip checks failed. Corrected handoffs, the retained controls
and the final captures passed. Gamepad calibration warning during rendering.
Next compare KeenTools FaceBuilder with the current heads and original
Arcade portraits for male43, male44 and Pulse. Check permitted uses before
incorporating any licensed geometry. No Character Creator or Headshot required.

### v425 - FaceBuilder pilot, local only

KeenTools Blender extension and Core 2026.4.0 installed for Blender 4.5.9
in the Windows user profile. The official extension registers FaceBuilder,
FaceTracker and GeoTracker together. No Reallusion installer launched.
The approved trial is for evaluation here. Verify distribution rights for
the resulting game assets before promotion. No vendor data in the checkout.

E:/CyberCity2085-3d-runtime/studio-tools contains the lab scripts and logs.
Run Blender -b --python-exit-code 1 --python LAB/solve.py -- male_43
from the checkout and repeat for male_44 and female_29. Use a fresh lab
for another experiment. The solver reads the Arcade image at 992 square.
Pulse failed detection at 248. At 992 it placed 19 pins, versus 26 and 23
on 43 and 44. Solving took about 1.5 s per head excluding application startup.
Reopen the three *-fit.blend files. LAB/review.py produces raw face and
three-quarter colour and clay views. LAB/pilot.png reveals unmapped skin,
projected hair and a hole on the nose of Pulse. Do not use the raw bakes.

LAB/measure.py samples neutral and fitted coordinates. LAB/transfer.py applies
bounded offsets to every expression on the original bodies, retaining the
game textures, teeth, eyes and neck. The Male43 master is under
longshot-studio/portrait-sculpts-423. The two other masters are in
longshot-studio. The separate lab project pilot425 contains project.godot,
scripts (studio modules, three actor scripts and combat_signals.gd), tests,
shaders, three scenes and cinematics/materials from v424 plus trial exports.
Run Blender -b --python-exit-code 1 --python experiments/2d_to_3d/check_facebuilder_transfer.py
-- MASTERS LAB/pilot425. This checks 17 bones, 12/11/11 targets, expression
offsets and stationary lower body. 6743/6320/6479 vertices changed by more
than 0.1 mm, with peak displacement 5.2/3.028/5.2 mm respectively.

Run the v423 tests with --path LAB/pilot425 for male43 male44 female29.
LAB/validation425 includes rig.log, fit.log, takes.log, lips.log, nape.log,
coverage.log, pilot.png, motion.jpg and three silent 168-frame 1080p24 MP4s.
The pilot columns are Arcade, current game, transferred pose, second pose
and clay. The projected nose, brow and eyes remain too similar to the
current game versions. The masks protect the existing mouth and eye rig
but also constrain likeness. Next fit corresponding surface landmarks
before transfer, verify the gaze and hair silhouette, then test in combat.
No artistic approvals or changes to the runtime roster from this pilot.

### v426 - Rig surface matching, no replacement of game assets

LAB is E:/CyberCity2085-3d-runtime/studio-tools. Use the same copied project
layout as v425 under LAB/pilot426. Run Blender -b --python-exit-code 1
--python LAB/fit426.py, then LAB/lip426.py from the checkout with v425 source
arrays and masters. The latter rebuilds 43 with lip_margin=.074. Initial
frame 65 showed seven oral pixels. Final resting peaks were 6, 5 and 0.
The new helper compares the outer radial profiles at matching heights about
a common vertical axis. This assumes aligned neutral heads. It preserves
the eye and tooth contact areas. Mean absolute radial residuals on the
32 by 42 sampling grid before and after the Blender change in mm were
3.966 to 1.942 (43), 3.632 to 1.872 (44) and 4.349 to 2.161 (Pulse).
These are differences from the single-view estimate before Godot fitting,
not measures of portrait likeness. The local Core 2026.4.0 EULA 2.1.3
addresses publishing output. Keep software and licensed resources outside
the checkout. No pilot assets have been promoted.

Evidence in LAB/validation426. Use final/male43.mp4, male44.mp4 and
female29.mp4 for the final 1080p24 takes, each with 168 frames. The first
male43.mp4 at the root predates the lip correction. See rig-final.log,
fit-final.log, lips43b.log, lips-other.log, nape43b.log, coverage43b.log,
nape.log and coverage.log. All three pass the rig and motion controls.
Use res://tests/studio_takes.gd -- OUTPUT male43 male44 female29 --angles
on each project. Repeat with --clay for geometry. The three yaw angles
use one expression at 5.65 s. See final/views.png and final/matched.png
(Arcade, game, pilot, pilot clay). The jaw narrows but the likeness change
is subtle. The 43 brow remains severe, 44 hair is too uniform and the
Pulse fringe hides the wrong part of the face. Keep the pilot in the lab.

Nine starter-loadout handoffs under missions were generated by selecting
renamed_recruit and (male43 or male44 or female29) and not female43 and
not female44 in tests/test_studio_native_cast.py. Run the native cast
script on each handoff with OUTPUT.png --full-body --show-cover, then
with a different output and --full-body --show-stride. The latter samples
eight frames along a one-cell approach after all route tests. See
final/tactical.jpg, final/stride.jpg and final/walk.jpg. Repeated handoff
runs can log a gamepad calibration or ObjectDB teardown warning. Close
inspection of the support hand and individual action timing remains open.

Use --audio-driver Dummy --borderless --resolution 1920x1080 --disable-vsync
--quit-after 600 --script res://tests/studio_squad_timing.gd -- SQUAD OUTPUT.png
with validation426/squad.json, alternating game, lab, lab, game. Zoomed
results are in zoom/, earlier overview results at the root. Same RTX 5070 Ti,
Police Records, Samurai-23, male Psi-16 and Pulse, zoom 1.26583, 60 warmup
frames then 240 frames alternating idle and cover. Game medians 12.064 and
12.091 ms, p95 14.017 and 14.103 ms. Pilot medians 11.858 and 11.951 ms,
p95 13.064 and 13.427 ms. This short comparison shows no clear regression.

### v428 - Three local runtime updates

The v427 study had a flat crest, a detached forelock and an obscured eye.
v428 curves each lock around the temple, retaining the Sway offsets. Pulse
now looks back toward the same side as the Arcade illustration. Male43
has a lower outer brow and male44 a lighter copper beard. The body and
expressions use v426. Only the original game topology, material and bone
sets are exported. No FaceBuilder objects, libraries or source arrays
in the game. Masters are LAB/pilot428 with LAB as in v425. The roster audit
now reads these three masters. Earlier source studies remain unchanged.

To reproduce, provide a new OUTPUT with an empty cinematics directory and
run Blender 4.5.9 -b --python-exit-code 1 --python
experiments/2d_to_3d/studio_pilot_groom.py -- LAB/pilot426 OUTPUT Female29 Male44 Male43.
Compare with the runtime exports in godot/combat_missions_ui/cinematics.
Use the v426 angles, masks and native tests on the three identities.
LAB/validation428/final has matched.png (Arcade, v424, v428, clay), views.png,
motion.jpg and tactical.jpg. The three MP4s in validation428 are silent
168-frame 1080p24 Godot takes. Reopened all three rigs. The main project
ran nine Police Records handoffs with --full-body --show-cover --show-stride.
All nine picked the intended actor and produced eight approach frames each.
Gamepad calibration warnings and three ObjectDB teardown warnings persist.
Full tactical review still fails at male25 before the lower garment check.
The 43 lapel remains rounder than Arcade, the 44 front wave needs refinement
and the Pulse jacket/eyeliner and supporting hands still need art review.

### v429 - Arcade agent_male_45

LAB is E:/CyberCity2085-3d-runtime/studio-tools. Use Blender 4.5.9
--background --python-exit-code 1 --python experiments/2d_to_3d/male45_studio.py
-- E:/CyberCity2085-3d-runtime/longshot-studio for the base master.
Run LAB/measure45.py and LAB/fit429.py with Blender from the repository root
using the local solved head. The second pass is required before promotion.
LAB/pilot429/Male45.blend and its cinematics/male45_studio.glb are the
fitted master and export. The radial error against the single-view estimate
fell from 2.508 to 1.358 mm. This metric cannot establish likeness.
The face texture is a generated frontal interpretation of the Arcade portrait.
No KeenTools scene or reference geometry is part of the game.

Open scenes/male45_studio.tscn or run tests/studio_takes.gd -- OUTPUT male45
at fixed 24 fps. For the three angles repeat with --angles, then --angles
--clay. LAB/validation429/final contains matched.png, motion.jpg, male45.mp4
(168 frames, silent), tactical.jpg and logs. Lip test 253/525, pause peak 2,
coverage peak 0, nape 168. The initial camera exposed the edge of the set.
Reframed and repeated the take. The harness is now black. The front lock
still reads as a ribbon, the collar is too regular and the sleeve seams
and supporting hand need closer inspection. No artistic sign-off.

Run python -m pytest -q tests/test_studio_cast.py -k "tactical_studio_rigs or tactical_recruit_rig".
The five-reference scene had been checking every numbered recruit against
the historical wardrobe rules and scene count. Each numbered profile now
gets its own run of the same nine clips. Early run 91/93 passed. The male20
glove envelope overlapped the jacket at rest and the short male47 ridge
had no animated fringe. Changed the resting weight distribution and checked
all five rigid locks against Head. Targeted rerun including both and male45
passed (19 passed, 743 deselected, see final/tests.log). Full rerun pending.
Male45 uses the compatible catalogue motion skeleton shared by male44.
The first Samurai skeleton failed retargeting. The corrected handoff passed
Samurai-26, Sniper-41 and Psi-60 in Police Records with katana, sniper rifle
and arc caster. Run studio_native_cast.gd with each recruit.json from
tests/test_studio_native_cast.py -k "male45 and not female45", output PNG
and --full-body --show-cover --show-stride. Three passes, 24 walk frames.
Gamepad calibration errors and one ObjectDB warning on exit remain.
Full-body zoom only. No new packaged test or artistic acceptance.
Initial single-view solves for male46, 48, 50 available in LAB (19/19/25 pins).

### v430 - Arcade agent_male_46

Warden, Sniper-29 and Psi-15. Field coat, steel hoop, brushed hair and
a short beard with a softer cheek transition. Local LAB/pilot430/Male46.blend,
LAB/validation430/retouch/final, compare.png one directory above. The
collar still catches too much yellow light. Late hair tips look stiff.
The v429 tactical suite rerun passed 94/94 including male20 and male47
(LAB/validation429/final/all-rigs.log). Warden passed 20 targeted tests.

### v431 - Arcade agent_male_48

Samurai-21, Sniper-40 and Psi-65. Narrow lower face, raised crest, chin
beard and lime storm shell. Reframed the first shot and restored the beard.
The crest needs more lateral volume. The lime shell is overly bright in combat.
LAB/pilot431/Male48.blend and LAB/validation431/review48/final.

### v431 - Arcade agent_male_50

Samurai-14, Sniper-58 and Psi-28. Wide jaw and short bridge, wet leather,
blue irises. Rebuilt the hanging locks with curved tips, moved the blink
off the angle comparison. The cut is still too tidy and the collar too
round. LAB/pilot431/Male50.blend and LAB/validation431/review50/final.

Rebuild each using the v429 base command with its own numbered script.
Use LAB/measure46.py then LAB/fit430.py for 46 and LAB/fit431.py for 48
and 50 after the base exports. Local measurements only. The frontal textures
are generated interpretations. Mean radial differences in mm before/after
are 2.606/1.381, 2.818/1.233 and 3.287/1.696. Use the same angle and
mission commands as v429. The updated studio_native_cast.gd accepts
--full-body --show-cover --show-stride --detail for another 3x zoom during
the approach. No fixed upper zoom exists. The four rifle studies reached
6.82 to 6.92. Sniper grips and boots need further animation inspection.

LAB/validation431/final holds portraits.png, zoom.png, dialogues.mp4
(672 frames at 1080p24, silent) and maleNN-tactical.jpg. The full-body
runs in the parent folder span three loadouts each, nine passes with
72 approach frames. Four ObjectDB warnings at shutdown and gamepad
calibration errors. Some 48 shots precede the chin correction. The close
rifle study includes it. Dialogue lips/paused peaks 46 257/528/4,
48 293/567/3, 50 277/579/2. All three coverage peaks zero, nape 168.
Final tests.log 30 passed, 747 deselected across test_studio_native_cast,
test_studio_cast and test_studio_face_fit. Filter for test_studio_face_fit,
cinematic_identity, numbered male46/48/50 and tactical_recruit_rig male20/47.
No full project test, release build or artistic sign-off. 303 human rows
include extra examples on female39 and male47. Only robot_66 has a robot
master so far. The next is robot_01, with amber plates and twin cyan eyes.
The expanded human inventory and face checks passed 11/11 (final/face.log).

### v432 - Arcade robot_01

Robot-30 uses robot01 with the existing robot_combat motion rig. Build
with Blender 4.5.9 --background --python-exit-code 1 --python
experiments/2d_to_3d/wraith_studio.py -- E:/CyberCity2085-3d-runtime/longshot-studio robot01.
This saves Robot01.blend with editable bevels and articulated parent pivots,
then exports robot01_studio.glb with baked exposure. Omitting the last
argument selects Wraith-7. The two exports use separate files. The new
helmet has twin amber rails, recessed oval cyan emitters, a tooth grille
and a moving chin. Global robot recognition uses the explicit model list.

Use studio_takes.gd -- OUTPUT robot01 at 24 fps with 200 or more frames.
Repeat with --angles and --angles --clay. LAB/validation432/final has the
comparison and tactical.jpg. The first shot crossed the edge of the city
plane. Use reframe/final/robot01.mp4 and wraith.mp4 for the final 168-frame
silent takes. studio_collar.gd -- robot01 sampled the final shot and measured
15.89 mm helmet clearance and 47.84 mm backdrop margin. The earlier Wraith
capture stopped early at the 200-frame two-shot limit and was rerun at 410.

Run tests/test_studio_native_cast.py -k robot01 with --basetemp and use
its recruit.json with studio_native_cast.gd and the v431 switches.
Police Records loaded Robot-30 with plasma carbine and heavy pistol. Native
selection, equipment switching, impact, cover and 8-frame approaches passed
at zoom 1.97 and 5.91. Gamepad calibration errors remain. regression.log
records 11 passes including the references, both shoulder rigs, male45 and
robot01 arrivals. The skipped Wraith plaza check passed separately with
CYBERCITY_TEST_STUDIO_GPU=1 (plaza.log). asset.log records 3 passes including
the new emitter UV and pivot test. No new packaged build or full suite.
Review the lower mask and exposed neck loom against the source. The large
carbine is carried one-handed in motion. Grip and full art review remain open.

### v433 - Arcade robot_02 through robot_05

Build with the v432 command replacing the last argument with the profile.
The separate editable masters are Robot02.blend through Robot05.blend in
longshot-studio. Each paired scene and GLB uses its lowercase profile.
All four use the plasma carbine and heavy pistol from the live starter kit.

| Arcade | Handoff | Profile | Helmet fittings | Receiver gap during hold |
| --- | --- | --- | --- | --- |
| robot_02 | Robot-133 | robot02 | violet bridge and hook, dual temple lights | 0.78-0.79 mm |
| robot_03 | Robot-26 | robot03 | green blades, narrow receiver and respirator | 1.20-1.22 mm |
| robot_04 | Robot-90 | robot04 | gold crest, pink cheeks and blue arcs | 0.78-0.79 mm |
| robot_05 | Robot-32 | robot05 | red circular emitters and steel louvers | 0.78-0.79 mm |

The base rig is shared. Each helmet uses a different face assembly. Custom
wrist angles and earlier head settling avoid clipping the perforated grille
or leaving a gap. Robot01 also needed a small head turn. Its final contact
envelope is 2.19 mm from the fingertips. These checks use nested cylindrical
bounds and do not prove triangle-level clearance. Run studio_listen.gd
with -- --model=robot03, studio_collar.gd with -- robot03, and the same
take and mission commands as v432 for each profile. Include --detail for
a second walk with three times the full-body zoom.

LAB/validation433/final holds matched.png, tactical.jpg, original frames
and logs. The opening captures for 05 before its export were discarded
from review. The extra primary-paint guard on these models was missing
from the test expectations. The 02/03 retests and 04/05 tests passed.
Eight native runs passed including cover, equipment swap and 64 walk
frames at 1.96-1.97 and 5.89-5.91. Three ObjectDB shutdown warnings and
controller calibration errors remain. LAB/validation433/review/robots.mp4
is the corrected silent 1080p24 sequence of 672 frames in portrait order.
Review robot01.mp4 in the same folder for the corrected hand contact.
The 25 regression passes include new arrivals, collar, guard, historical
rig and gesture checks. Six follow-up passes cover the new fittings and
the updated robot01 gesture and clearance. See regression.log and fittings.log.
No packaged build, full suite, squad timing or artistic sign-off this batch.
The chassis silhouettes are still too similar. Review the support hand and
the visibility of the crest markings at mission distance. Next robot_06.

### v434 - Arcade robot_06 through robot_09

Use v432 commands with each profile. Robot06.blend to Robot09.blend live
in longshot-studio. Each lowercase profile uses its own GLB and scene.
All four starter loadouts use plasma_carbine and heavy_pistol.

| Arcade | Handoff | Profile | Geometry |
| --- | --- | --- | --- |
| robot_06 | Robot-37 | robot06 | recessed amber sockets, impact frames and shoulder lips |
| robot_07 | Robot-33 | robot07 | golden beak, pink slits, gorget and purple pauldrons |
| robot_08 | Robot-97 | robot08 | vented brow, raised shields, flanges and blue reactor |
| robot_09 | Robot-308 | robot09 | four green optics, antennae and overlapping green plates |

The initial listen test failed for 08. The raised shield occupied the
glove path. Moving the wrist forward in transit alone left the hold
unresolved. Recessing the shield and lowering its rim restored 8.36 mm
minimum separation of the chassis-local boxes over 168 sampled poses.
The receiver gap stays under 0.8 mm during contact. Check studio_listen.gd
and studio_collar.gd as in v433. This covers the sampled radio gesture only.

LAB/validation434 contains before-fix.log (49 passes and one failure)
and regression.log (50 passed, 772 deselected). Repeat pytest on
tests/test_studio_native_cast.py, tests/test_studio_cast.py and
tests/test_studio_face_fit.py with -k 'robot06 or robot07 or robot08 or robot09 or robot01 or robot02 or robot03 or robot04 or robot05 or wraith_listening or wraith_helmet or wraith_shoulder_guards or tactical_studio_rigs or roster_tracks'.
See final/matched.png, final/robots.mp4 (1080p24 silent, 672 frames),
final/clearance.jpg and final/tactical.jpg. Use review/ for the corrected
08 source frames and angles. The capture tool refuses existing frame folders.
Eight native Police Records sessions passed selection, weapon checks, cover
and walks (64 stride captures). Detail is 3x body zoom, 5.75 to 5.89,
not a verified hard maximum. Gamepad calibration errors and two ObjectDB
shutdown warnings persist. The helmets still share too much of the same
outline. The carbine support hand needs close inspection in motion.
Squad timing, all equipment variants, full suite, packaged build and both
artistic approvals remain open. Next profile robot_10 Rampart.

### v435 - Arcade robot_10 through robot_13

Follow v432 commands with each profile. Robot10.blend through Robot13.blend
in longshot-studio have independent crown and jaw proportions and plates.
Each uses a lowercase GLB and scene, plasma carbine and heavy pistol.

| Portrait | Handoff | Profile | Details |
| --- | --- | --- | --- |
| robot_10 | Rampart | robot10 | wide wedge, paired masts, stepped jaw |
| robot_11 | Robot-16 | robot11 | low ivory crown, orange spars and chin |
| robot_12 | Robot-64 | robot12 | high lilac crown, louvres and hooked jaw |
| robot_13 | Robot-11 | robot13 | swept hood, continuous amber strip and respirator |

LAB/validation435/final holds matched.png, tactical.jpg, motion.jpg and
robots.mp4 (1080p24 silent, 672 frames). Use review/ for raw frames of
11 after adding backing plates to the jaw bearings seen floating in clay.
8 Police Records captures passed including cover, equipment checks and
64 stride images. Detail zoom 5.80 to 5.88 is three times body framing.
Controller calibration errors and three ObjectDB exit warnings remain.
71 passed, 771 deselected in regression.log. Repeat v434 with robot10
through robot13 and all_equipped_visuals added to the filter. The first
squad test assumed an absent asset key. Real fallback IDs were present.
Corrected test passed in probe-test2.log. No full suite or package.
Silhouettes differ more, but the shared ear hardware and collar remain
prominent. Check grip, action continuity and both artistic reviews.

Run python -m tools.studio_squad_probe OUTPUT. In Godot use --disable-vsync
--resolution 1920x1080 --quit-after 600 --script res://tests/studio_squad_probe.gd
-- OUTPUT/current.json OUTPUT/current.png with absolute paths and repeat
for prior.json. The two handoffs differ only in robot visuals. On the RTX
5070 Ti, Rook, Longshot, Oracle, Rampart and Robot-11 idling at zoom 0.311141,
60 warmup + 240 measured frames each, squad/prior2.log median 13.281 ms
and p95 14.819 versus current2.log 22.535 and 26.009. Discard the first
pair due to concurrent tests. This is a regression. Next optimize the rigid
panels and retest, then robot_14 Robot-31. Moving squad cost still open.

### v436 - Tactical rigid panel batching

At bind time, pack plates by parent and shader override. Preserve rotating
hinges, rear contact patches, original vertex colours and local projection
coordinates in CUSTOM0 and CUSTOM1. The source GLBs and dialogue are unchanged.
LAB/validation435/panels.log records all 14 profiles, e.g. 862 to 208
mesh nodes on Rampart. Run pytest tests/test_studio_native_cast.py
tests/test_studio_cast.py -k 'robot_panels or squad_probe or robot10 or
robot11 or robot12 or robot13 or tactical_studio_rigs or partial_studio_formation'
(27 passed, 806 deselected, batch-tests.log). Eight native passes in
combined/ cover 10-13 at both zooms. Compare combined/compare.jpg, before
left, after right. Small framing differences due to merged bounds. Gamepad
errors and five ObjectDB shutdown warnings remain.

Repeat v435 with seed 2085. Same 1080p idle framing. In squad/ the generic
pair prior3 and prior4 measured 13.722 and 13.620 ms median, p95 15.633
and 15.153. The optimized detailed pair current3 and current4 measured
16.910 and 16.861 ms median, p95 19.979 and 24.741. The pre-batching
22.535 ms sample predates the fixed seed. The improvement is indicative
and does not close the gap to the generic rigs. Verify motion, support
hand, and extended reviews. Full suite and packaged build not run.

### v437 - Support long weapons with both robot arms and detail the plasma carbine

The old robot pose attached only the right arm. Solve the two rigid links
in chassis space and use the same list of two-handed items as human rigs.
The prop includes a raised battery gauge, annular emitter and six ribs.
Run v436 tests with all_equipped_visuals instead of robot_panels and squad_probe.
Add --inspect-grip to the v435 detail capture. Two palm anchors are checked
within .002 world units at cover and in the eight walk samples. The 1080p
strip is four seconds of slowed poses at eight samples per second encoded
at 24 fps. Warnings include USB setup and five ObjectDB exits. A type inference
error in the first housing test was fixed before these captures. Finger
clearance, full suite, packaged build and artistic sign-off are still open.
26 tests passed, 807 deselected. Eight native runs passed.
LAB/validation435/ready/{board.jpg,grips.jpg,stride.mp4} and grip-tests.log. Previous 9ebcc0f52.
Check firing pose and visual origin then robot_14.

### v438 - Align the plasma carbine and its effect origin through the shooting clip

Police Records uses Shoot for these robots. The earlier pose aimed off
axis. Use the actual source frame at release and sample the equipped
emitter at 0.22 s. No hit resolution or projectile rules changed.
Run Godot with --fixed-fps 120 --quit-after 200 --resolution 1920x1080
--script res://tests/studio_robot_fire.gd -- RECRUIT_JSON OUTPUT_PREFIX --film
using absolute file paths. Reuse 10 through 13 handoffs from v435.
Keep processing enabled so the battlefield camera updates. The previous
frozen-camera take had black frames and was replaced. The final montage
is 120 frames at 1080p24, sampled at 48 Hz plus exact release and endpoint.
Peak palm offset 0.000011 world units, forward dot 1.0 at release and
origin error below 0.0011 map units. The study checks the animation and
effect origin, not projectile playback. Gamepad errors and three ObjectDB
exit warnings persist. A separate headless probe logged a dummy renderer
material error. Repeat pytest on test_studio_native_cast with robot10-13,
all_equipped_visuals, robot_panels and squad_probe.
No full suite, packaged build or final artistic acceptance.
7 pytest passes, 461 deselected. Four native firing studies.
LAB/validation435/volley/{robots.mp4,fire.jpg,robot10.log through robot13.log}, fire-tests.log. Previous be47a1105.
Next robot_14 Robot-31. Inspect stock and finger clearance and moving squad timing.

### v439 - Fit Arcade sentries 14 to 19 and measure moving squads

Use the v432 command for robot14 through robot19. Editable Robot14.blend to
Robot19.blend in longshot-studio share their scene GLB with combat. Each
uses the plasma carbine and heavy pistol. The entries are in review.

| Arcade | Handoff | Fittings |
| --- | --- | --- |
| robot_14 | Robot-31 | gold visor and horns, split grille |
| robot_15 | Robot-51 | round red sensors, recessed brow, red collar |
| robot_16 | Robot-43 | amber crown, intake flanges and respirator |
| robot_17 | Robot-15 | orchid armour, gold crown rail and cheek pivots |
| robot_18 | Robot-113 | cyan brow, four ruby strips with separate reflections |
| robot_19 | Robot-65 | jade prow, green cheek supports and harness |

The first 15 had exposed sensors, then too much brow. Use refit/ for its
final source frames, final/ for compiled views. Silent 1080p24 dialogue
montage 1008 frames in table order. 96 stride samples on Police Records
including cover and detail at three times body zoom. Controller warnings
and six ObjectDB exits. Ear hardware and shoulder silhouette still similar.
Run v434 tests extending the robot filter through robot19 and adding
all_equipped_visuals, robot_panels and squad_probe. 771 deselected.
For movement call prepare_pair(output, ("Robot-31","Robot-113")) from
tools.studio_squad_probe. Use v435 probe with --walk. Five simultaneous
walk clips verified each frame, scripted displacement per frame and
fixed seed. Same RTX 5070 Ti at 1080p, repeated in reverse order after
60 warmup frames and 240 samples. Generic median 15.342 / 15.165 ms
and p95 18.773 / 17.567. Detailed median 21.267 / 20.029 and p95
27.820 / 30.752. Performance gap remains. Exclude pilot due to other jobs.
No full suite, package or artistic sign-off.
103 targeted tests passed plus 12 after reshaping 15 and verifying 18. 12 native runs.
LAB/validation439/final/{matched.png,tactical.jpg,robots.mp4}, squad/*.log, regression.log and refit.log. Previous c4ea4c3fd.
120/175 models, 323/378 starter handoffs. Check stock and distal finger overlap before robot_20 Robot-101.

### v440 - Robot two-hand carbine clearance and recoil

Reposition the robot two-hand grip, change wrist rotation, reduce recoil
travel and retract the shared plasma carbine stock (including human use).
Free fists retain the impact test. A supported left hand must now stay on
the grip during impacts. Check both palms on arrival and during the stride.
Initial cast check rejected held fingers. Seven arrival cases failed while
the old palm offset was in use. Replayed all affected cases.
Use tests/test_studio_native_cast.py -k 'robot or wraith or partial_studio_formation or all_equipped_visuals'.
441 deselected. Rook passed ten clips via studio_tactical_review.tscn
--check-profile=rook with --catalogue pointing to current-catalogue.
Standalone check-only lacks CombatSignals and omitting the catalogue fails.
Use GPU for studio_robot_fire (dummy renderer material error headless).
Police Records robot14 through robot19, six Shoot sessions, 30 samples
each. Minimum stock to chassis plane clearance 11.29 mm in chassis space,
sampled vertices of 16 finger parts clear handle cores by 1.68 mm in
prop space. These proxies cannot exclude all triangle intersections.
Palm drift below 0.000026 and muzzle error 0.001245 in game coordinates.
Twelve native cast passes including detail, 96 stride samples. Reviewed
montage and selected shot frames. Stride is eight poses per second,
volley is half speed, both 1080p24. USB controller and ObjectDB exit
warnings remain. Full suite, human stock visual regression, role variants,
performance gap and final artistic acceptance remain open.
GPU run with CYBERCITY_TEST_STUDIO_GPU=1 on six skipped cases gave
five passes and a West Market failure. The old crop at y=300 missed the
eyes at y=240 in the wider shot. Inspected full frame and head. Check
each strip for length, magenta area and bright core. Fresh retest passed.
27 passed plus all 6 GPU skips replayed successfully after West Market test repair. 12 native runs and 6 fire checks.
LAB/validation439/volley/{robots.mp4,fire.jpg}, grip/{tactical.jpg,stride.mp4}, carry-final.log, gpu440.log, west440.log, market.png, west.png, review440b.log. Previous e9d16eed2.
120/175 models. Next robot_20 Robot-101 and human carbine stock review.
