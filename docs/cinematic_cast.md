# Arcade cast close-ups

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
| Oracle | agent_male_16.png | TODO | Dark cropped hair, beard, facial scar and high olive collar with yellow accents. |
| Null | agent_female_06.png | TODO | Asymmetric silver hair, gold hoops, cheek markings and black jacket with yellow webbing. |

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
