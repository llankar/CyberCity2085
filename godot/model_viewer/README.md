# Visualiseur 3D Godot

Outil autonome pour inspecter les GLB des personnages. Depuis la racine du dépôt, ouvrir le soldat Tripo avec PowerShell.

```powershell
& .\godot\model_viewer\Open-ModelViewer.ps1 -Model 'D:\Downloads\cyberpunk soldier 3d model.glb'
```

Le lanceur cherche Godot dans le PATH. Utiliser `-Godot` avec le chemin de l’exécutable si nécessaire. Pour changer de modèle, cliquer sur **Ouvrir un GLB**. Glisser avec le bouton gauche pour tourner autour du modèle et utiliser la molette pour zoomer. **Rotation auto** fait tourner la caméra autour de la scène.

Pour tester les mouvements d’un personnage, ouvrir un GLB contenant des clips, par exemple `E:/CyberCity2085-3d-runtime/generated/phase2/support167/human.glb` sur ce poste. Choisir le clip, puis utiliser **Lecture**, **Pause**, la vitesse ou la timeline. Le soldat Tripo fourni ne contient ni squelette ni clips. Le visualiseur écarte les tangentes de cet export à l’import pour laisser Godot les recalculer en mémoire.

## Validation

```powershell
Godot_v4.8-stable_win64_console.exe --headless --path godot/model_viewer --script res://smoke_test.gd -- 'D:/Downloads/cyberpunk soldier 3d model.glb' 'E:/CyberCity2085-3d-runtime/generated/phase2/support167/human.glb'
```

Résultat attendu `MODEL_VIEWER_SMOKE_OK`.

## Transférer les mouvements de CyberCity sur le soldat Mixamo

Le script Python utilise NumPy et SciPy. Le donneur est le personnage Rigify
du catalogue CyberCity. La cible est le GLB Tripo riggé en Mixamo, sans clips
à conserver. Le résultat garde le maillage, la peau et les textures de la
cible et ajoute les douze clips destinés à la revue.

```powershell
python godot/model_viewer/retarget_rigify.py 'E:/CyberCity2085-3d-runtime/generated/phase2/support167/human.glb' 'D:/Downloads/futuristic soldier 3d model.glb' work/model-viewer/soldat-animations-cybercity.glb
Godot_v4.8-stable_win64_console.exe --headless --path godot/model_viewer --script res://retarget_test.gd -- work/model-viewer/soldat-animations-cybercity.glb
& .\godot\model_viewer\Open-ModelViewer.ps1 -Model work/model-viewer/soldat-animations-cybercity.glb
```

Le test natif doit afficher `RETARGET_NATIVE_OK 12`. Pour produire une image
par clip, lancer la même commande de test sans `--headless` et ajouter un
dossier de capture existant après le chemin du GLB. Les captures échantillonnent
une pose par clip. Vérifier en mouvement les appuis, les pans du manteau et
la prise des accessoires avant de promouvoir le modèle dans le catalogue.

Pour `Shoot` et `Melee`, le transfert recalcule la prise du pouce dans le
repère du poignet Mixamo et limite la rotation de ses trois articulations.
Le test de comparaison avec le transfert initial a vérifié que seules les
six pistes des pouces de chacun de ces deux clips ont changé.

## Vérifier un export Tripo

Dans Tripo Studio, charger la référence de face en pose A puis générer le
personnage. Effectuer une retopologie Quad (cible initiale de 10 000 faces
pour un agent humanoïde), puis ouvrir le rig sur le résultat Quad. Utiliser
Humanoïde et le préréglage Mixamo. Dans l'export, sélectionner GLB et garder
le squelette et les textures.

Tester le GLB riggé dans Godot avant de transférer les clips.

```powershell
Godot_v4.8-stable_win64_console.exe --headless --path godot/model_viewer --script res://validate_tripo_agent.gd -- work/tripo-agents/street-medic-rigged.glb
```

Le test exige un maillage triangulé avec une peau reliée à un squelette.
Pour enregistrer une capture de référence, retirer `--headless` et ajouter un
chemin PNG après le GLB. Le test accepte un rig sans clip avant retargeting.

### Street Medic

Sur cet export, le rig Tripo attribue une partie des pans du manteau aux
bras. Le correctif ci-dessous retire ces influences dans la zone basse du
manteau et les redistribue à partir des poids du corps. Appliquer ce correctif
à Street Medic uniquement et examiner de nouveau les poses.

```powershell
python godot/model_viewer/repair_street_medic_coat.py work/tripo-agents/street-medic-animated.glb work/tripo-agents/street-medic-coat-repaired.glb
Godot_v4.8-stable_win64_console.exe --headless --path godot/model_viewer --script res://retarget_test.gd -- work/tripo-agents/street-medic-coat-repaired.glb
```

### Lot Tripo validé dans Godot

Le lot de revue contient Street Medic, Neon Blade, Psi Doctor, Longcoat Gunner,
Magenta Pistol, Trench Sniper, Hooded Infiltrator, Holo Hacker, Blue Mohawk Scout, Ronin Duelist, Rail Sniper, Violet Fixer et Silver Pistol. Le test natif du jeu charge leurs fichiers
depuis `work/tripo-agents/combat-review`.
Les tests de mouvement de chaque GLB se trouvent dans `work/tripo-agents`,
avec les captures de poses et la capture du soin de Street Medic en mission.

```powershell
$review = (Resolve-Path work/tripo-agents).Path
Godot_v4.6.3-stable_win64_console.exe --headless --log-file "$review/review-thirteen-engine46.log" --path godot/combat_missions_ui --script res://tests/portable_actor_catalogue_regression.gd -- "$review/combat-review" "$review/combat-review-index.json"
```

Le résultat `PORTABLE_ACTORS` doit correspondre au nombre de modèles indexés.
Le test attend neuf actions par agent. Les fichiers gardent les noms des
identifiants du catalogue afin de permettre un essai isolé dans le jeu.

Les captures de déploiement des treize agents sur Convoy Crossing se trouvent
dans les dossiers `squad-review-one` à `squad-review-six` sous
`work/tripo-agents`. Chaque dossier contient le handoff, les captures et le
journal du test. Pour rejouer une capture sous Godot 4.6.3, utiliser le
catalogue isolé du premier dossier et le handoff du groupe à revoir.

```powershell
$review = (Resolve-Path work/tripo-agents).Path
$group = "$review/squad-review-two"
$env:CYBERCITY_TEST_ACTOR_ROOT = "$review/squad-review-one/actors_3d"
Godot_v4.6.3-stable_win64_console.exe --log-file "$group/mission.log" --path godot/combat_missions_ui --script res://tests/native_squad_silhouette_capture.gd -- "$group/handoff.json" $group
```

Le journal doit confirmer chaque identifiant exact et afficher
`NATIVE_SQUAD_SILHOUETTE_CAPTURE_PASS`. Examiner `close.png` pour vérifier
les silhouettes et les couleurs à distance de jeu.

Ajouter `--agent-actions` après `$group` pour capturer la marche, la couverture,
le tir et la mêlée de chaque agent du handoff. Le journal `NATIVE_AGENT_ACTION`
confirme le clip sélectionné par le moteur de combat. Les prises nécessitent
un scénario qui équipe effectivement les agents.

### Armored Vanguard, local reduction trial

Blender 4.5.17 reduced the Tripo source from 4,996,130 to 24,000 triangles, retaining UVs and three embedded texture images. The probe and export log are in `work/tripo-agents/local-retopology-probe.py` and `work/tripo-agents/armored-vanguard-local-reduction.log`. Godot 4.8 loaded the reduced asset and captured its rest pose using the static variant of the viewer validator in the same folder. See `armored-vanguard-local-native.log` and `armored-vanguard-local-rest.png`. The console reported restricted access to user logs and the system certificate store. The rig, garment deformation, animated hand grips and mission verification remain open.

An experimental local rig fits a Mixamo skeleton to the character. Blender bone heat failed on the welded proxy, so all 21,989 vertices received up to four normalized distance-based influences. The viewer retarget test passed all 12 clips in Godot 4.8. The experiment and logs are in `work/tripo-agents` as `rig-armored-vanguard.py`, `armored-vanguard-local-rig.log` and `armored-vanguard-local-animated.log`. Visual deformation and mission acceptance remain open.
The viewer captured one pose per clip. Walk, Shoot and Melee were inspected. The silhouette is readable, with the Walk thumb and fingers still needing refinement before equipped mission validation.
Godot 4.6.3 also loaded Armored Vanguard by its exact catalogue ID on Convoy Crossing. See work/tripo-agents/squad-review-armored/agent-actions-retry.log and the four action captures. The initial isolated catalogue lacked the required VTOL. With the review dependencies restored, the mission capture passed and selected Walk, CoverStudy, Shoot and Melee. Equipped grips and full cycles remain open.

Append `--sequence` after the capture directory in the viewer test to save nine poses over each clip and check that all bone transforms are finite at those times. Armored Vanguard produced 108 frames in Godot 4.8 in `work/tripo-agents/armored-vanguard-local-sequence`. The contact sheet covers Walk, Run, Shoot, Melee, CoverEnter and CoverExit. The legacy headless command also passed all 12 clips in Godot 4.6.3.
The side-view sequence in work/tripo-agents/armored-vanguard-local-profile makes the coat weighting visible. During Run and CoverEnter the coat panels follow the thighs too closely. Review the garment weights and verify equipped grips before acceptance.
The experimental pelvis reweighting modified 2,516 vertices and passed the 12-clip test, but produced bulkier folds during Run and brought the cloth into the knee area during CoverEnter. Keep the prior GLB for mission review. The comparison is in work/tripo-agents/armored-vanguard-coat-profile/comparison.jpg.
The equipped review candidate mounts ten existing game prop meshes and a WeaponMuzzle node to the right hand. Godot 4.6.3 passed four mission action captures with this candidate on Convoy Crossing. See work/tripo-agents/squad-review-armored-equipped/actions.log. Prop visibility, grip alignment and muzzle placement still need dedicated assertions and close inspection.
The dedicated equipped probe in work/tripo-agents/squad-review-armored-equipped verified prop visibility for all four mission actions and a finite muzzle projection during fire. Close views show the pistol sitting below the grip and the sword at the palm edge. Prop offsets, finger closure and close-range mesh artifacts remain open.
The palm-anchor trial moved the equipment and muzzle by roughly 6 to 7 mm. The Godot close-ups in work/tripo-agents/armored-vanguard-palm-review/comparison.jpg show that this does not correct the prop orientation or finger closure. The existing equipped review GLB remains the baseline.
Two fixed finger-curl variants changed 12 right-hand tracks in each of Shoot and Melee. The close captures in work/tripo-agents/armored-vanguard-curl-review and armored-vanguard-curl-inward-review show that neither variant closes the fingers around the handle. The equipped baseline is retained pending contact-based fitting.
The static close-up comparison in work/tripo-agents/armored-vanguard-face-comparison.jpg isolates cracks introduced during reduction. Raising the target to 48,000 triangles left cracks visible. Welding coincident vertices before reduction removed the visible cracks in the sampled face and collar view at 23,998 triangles. Blender warned about the welded mesh on initial export. The result reimported, was rigged, and passed all 12 clip checks in Godot 4.6.3. Topology and mission deformation still need review.
After welding exported UV duplicates at a 1-micrometre tolerance, the welded candidate had four boundary edges, three non-manifold branch edges near the shoulders and no detected degenerate triangles. The baseline had 17,619 boundary edges under the same test. The welded animated GLB passed four native mission action captures in Godot 4.6.3. See work/tripo-agents/armored-vanguard-topology.log and squad-review-armored-welded/actions.log.
The shoulder cleanup collapsed three edges smaller than 0.5 mm. After GLB reimport the 23,986-triangle mesh had zero boundary edges, non-manifold branch edges or detected degenerate triangles under the same test. The clean rig passed all 12 clips in Godot 4.6.3 and produced 108 profile samples under Godot 4.8. See work/tripo-agents/armored-vanguard-clean-topology.log, armored-vanguard-clean-engine46.log and armored-vanguard-clean-profile/sequence.log.
Blender bone heat succeeded on all 21,077 imported vertices of the clean candidate. Its profile comparison in work/tripo-agents/armored-vanguard-heat-profile/comparison.jpg shows less forward coat pull during Run. Knee overlap in CoverEnter still needs review. The equipped heat-weighted variant passed all four mission actions, prop visibility and muzzle projection in Godot 4.6.3. See work/tripo-agents/squad-review-armored-heat/equipment.log.

For a local reduction trial, run Blender 4.5 in background mode with
`--factory-startup --python-exit-code 1 -P godot/model_viewer/reduce_textured_glb.py -- input.glb output.glb --triangles 24000`.
The script welds coincident vertices before decimation and checks the triangle
budget, UVs and material slots. Review the exported topology and textures
before rigging. A smoke run reduced the cleaned Armored Vanguard mesh from
23,986 to 12,000 triangles, recorded in `work/tripo-agents/reduction-smoke.log`.
The heat-weighted close view confirms the cleaner face and collar during Shoot. Raising the pistol and muzzle by 33 mm in the firing pose increased penetration into the glove, so the trial was discarded. See work/tripo-agents/squad-review-armored-heat/Shoot.png and armored-vanguard-heat-raised-review/Shoot.png.

### Chrome Medic

The 4K Tripo source was reduced locally from 4,928,676 to 23,999 triangles.
A localized edge collapse left 23,996 triangles. Blender bone heat weighted
all 18,865 imported vertices. Godot 4.8 loaded the 12 retargeted clips and
captured poses in `work/tripo-agents/chrome-medic-local-actions`. The Walk
sample retains the character's colors and silhouette. The coat overlap,
equipped motions and native mission review remain open.
The focused Chrome Medic First Aid run passed in Godot 4.6.3 on Convoy Crossing. It loaded her exact catalogue ID, restored the patient to maximum HP, cleared bleeding, consumed one AP and selected MedicalAid. Evidence is in work/tripo-agents/chrome-medic-first-aid/first-aid-only.log and first-aid-pulse.png. The broader adapted test passed treatment before failing a later Psi Focus assertion.
Chrome Medic produced 108 profile samples under Godot 4.8. The review sheet in work/tripo-agents/chrome-medic-profile/review.jpg shows the coat approaching the thigh in the kneeling poses. The equipped review candidate carries the existing catalogue medical case. The First Aid mission test confirms MedicalAid and case visibility in work/tripo-agents/chrome-medic-first-aid/first-aid-equipped.log. The handle contact remains to be reviewed close-up.
The close MedicalAid sequence showed the original case pointing into the forearm. The alternate pose aligns the case downward and renders the label clearly, but the fingers still penetrate the case. Compare MedicalAid-03.png in work/tripo-agents/chrome-medic-case-close and chrome-medic-case-down-close. Neither placement has visual grip acceptance.
Lowering the Chrome Medic case by 24 mm clears most of the glove in the sampled kneeling pose. One finger still overlaps the case face and handle contact remains unclear. The equipped First Aid mission check passed with the clearance candidate. See work/tripo-agents/chrome-medic-case-clearance-close and chrome-medic-clearance-mission/mission.log.

For a character expected to be closed, run Blender with
`--factory-startup --python-exit-code 1 -P godot/model_viewer/check_glb_topology.py -- output.glb`.
The check welds coincident positions in memory before counting open edges,
edges shared by more than two faces, wire edges and degenerate faces.
The cleaned Armored Vanguard and Chrome Medic GLBs passed. The uncorrected
Chrome Medic reduction failed with two boundary edges and one branch edge.
Logs are in `work/tripo-agents/topology-clean-pair.log` and
`work/tripo-agents/topology-open-negative.log`.
The combined review catalogue in work/tripo-agents/combat-review-fifteen loads all 15 agent GLBs under Godot 4.6.3, including the heat-weighted Armored Vanguard and the Chrome Medic case-clearance candidate. The engine46.log records 135 recognized actions and no missing actor lighting layers.

For a reduced static character with a few short branch edges, run
`--factory-startup --python-exit-code 1 -P godot/model_viewer/repair_short_mesh_edges.py -- input.glb output.glb`
in Blender. The default length limit is 0.0005 in mesh units. The script
checks that the repaired surface is closed before export. Reimport
the output with the topology checker. The Chrome Medic repeat run
passed both steps in `work/tripo-agents/short-edge-repair-retry.log`.
- Heavy Breacher: 24,000 triangles after local reduction, closed topology, and 16,686 weighted vertices. Godot 4.6.3 imported all 12 clips. Review captures and logs are under work/tripo-agents/heavy-breacher-local-actions. In-mission movement and attachment validation remain pending.
- The 16-agent review catalogue passes the Godot 4.6.3 portable actor test with 144 recognized actions and no missing actor lighting layers. Heavy Breacher still needs elbow deformation and equipped hand review. The 108 sampled profile poses and contact sheet are in work/tripo-agents/heavy-breacher-profile.
- Heavy Breacher elbow-weight experiment changed 879 vertices and retained all 12 native clips. Matched Shoot and Melee captures at 40% still show the dark upper-sleeve patch. The catalogue retains the prior rig. See work/tripo-agents/heavy-breacher-elbow-review/comparison.jpg.
- Heavy Breacher has a matte GLB candidate after matched material tests removed the near-black sleeve highlight in Godot 4.6.3. All 12 clips passed the native pose check. The material variants and logs are in work/tripo-agents/heavy-breacher-material-review. Equipped mission review is pending.
- Heavy Breacher matte equipment review passed exact loading on Convoy Crossing plus four action captures, equipment visibility and finite muzzle projection in Godot 4.6.3. Close shots show a low pistol and incomplete melee grip. See work/tripo-agents/squad-review-heavy-breacher.
- Heavy Breacher grip probes compared raised, palm-aligned, reverse-curl and raised palm-aligned variants in Godot 4.6.3. The sampled poses animate, but the pistol still needs rotation and contact refinement. See work/tripo-agents/heavy-breacher-grip-palm/comparison.jpg.
- Heavy Breacher has an aimed grip probe with 18 native Shoot and Melee captures. The matched grip still shows separation among inherited pistol components. Review evidence is in work/tripo-agents/heavy-breacher-grip-aim.
- Heavy Breacher component-color captures exposed the slide below the frame. The seated review candidate relocates the slide and sights and passes the two native close-up checks. See work/tripo-agents/heavy-breacher-grip-seated. Equipped mission validation remains open.
- The assembled Heavy Breacher pistol passes four equipped actions and muzzle projection on Convoy Crossing in Godot 4.6.3. The muzzle retains its 1.89 mm nearest-barrel-vertex distance in GLB coordinates. See work/tripo-agents/squad-review-heavy-breacher-seated. Grip contact remains open.
- Reverse-angle close-ups exposed the Heavy Breacher melee prop crossing the wrist. The across-palm candidate aligns the handle with the knuckles and passed two clips sampled at nine poses each. See work/tripo-agents/heavy-breacher-grip-across-palm for the comparison. Contact and mission review remain open.
- Yellow Strike entered Tripo generation using its prepared T-pose reference and the existing sharing-only setting. The export and native animation review are pending.
- Heavy Breacher across-palm grip candidate passed four equipped Convoy Crossing action captures in Godot 4.6.3. See work/tripo-agents/squad-review-heavy-breacher-across-palm. Close-up artistic contact review remains open.
- Red Enforcer generation started from its prepared T-pose reference in Tripo while the Yellow Strike export was pending. Both assets remain under agent review.
- Yellow Strike source exported as a textured 4K GLB and loaded in Godot 4.6.3 with 4,993,934 triangles. Source capture and reduction log are under work/tripo-agents. Its native rig and animation review remain pending.
- Yellow Strike passed closed topology at 24,000 triangles, complete skin weights and a 108-pose Godot 4.6.3 review across 12 clips. The isolated catalogue loads 17 agent models and recognizes 153 actions. See work/tripo-agents/yellow-strike-profile and combat-review-seventeen. Equipped mission review remains open.
- Yellow Strike passed exact loading and four equipped action checks on Convoy Crossing. Native close-ups expose low pistol placement and a melee grip offset. See work/tripo-agents/squad-review-yellow-strike.
- Red Enforcer exported as a 4K GLB and passed its native Godot 4.6.3 source preview at 4,859,418 triangles. The Yellow Strike attachment-alignment candidate passed the two close-up clip checks. See work/tripo-agents for source preview and grip captures.
- Red Enforcer passed closed topology, all 16,753 skin weights and 12 native clips sampled at 108 poses. The 18-agent catalogue recognizes 162 actions. Yellow Strike also passed four aligned-equipment checks on Convoy Crossing. See work/tripo-agents for native logs and captures. Artistic acceptance remains open.
- Red Enforcer passed four equipped Convoy Crossing actions. Close-ups expose grip offsets that need refinement. Drone Handler has an inspected T-pose reference from the game portrait, with its drone left as a separate prop. See work/tripo-agents.
- Drone Handler is queued in Tripo under the existing sharing-only setting. The export, rig and native review are pending.
- Red Enforcer aligned-prop and finger-flexion candidates passed two clips at nine sampled poses each in Godot 4.6.3. See work/tripo-agents/red-enforcer-aligned-curl. Equipped mission and artistic hand review remain open.
- Red Enforcer revised grips passed four equipped Convoy Crossing actions, exact actor selection and muzzle projection in Godot 4.6.3. See work/tripo-agents/squad-review-red-enforcer-aligned.
- Cyber Doc has an inspected front T-pose reference that preserves its asymmetric cybernetic arm, ready for the next Tripo generation.
- Cyber Doc generation has started from the inspected T-pose reference. Drone Handler is still rendering in the same agent batch.
- Twin Blade Adept has an inspected front T-pose reference from the game portrait, with the two blades kept external to the character mesh. Cyber Doc has draft landmarks for its asymmetric arms.
- Drone Handler exported as a 4K GLB and passed its native source preview at 4,983,810 triangles. Veteran Inquisitor has an inspected T-pose reference with its asymmetric cybernetic arm. See work/tripo-agents.
- Drone Handler has a repaired closed mesh with 23,996 triangles and all 20,370 vertices weighted. Godot 4.6.3 passed 108 sampled poses across 12 clips. The drone accessory and mission review are pending.
- The 19-agent native catalogue passes in Godot 4.6.3 with 171 recognized actions. Twin Blade Adept entered the Tripo queue under the existing sharing-only setting.
- Cyber Doc exported a textured 4K GLB and passed its native source preview at 4,993,758 triangles. Drone Handler passed four native Convoy Crossing body animations. The separate drone remains pending.
- Cyber Doc passed topology, weighting and 108 native poses across 12 clips. The asymmetric arm fit and coat need visual action review, followed by mission verification.
- Cyber Doc passed the native Convoy Crossing First Aid scenario, with exact actor loading, MedicalAid selection and the expected treatment effect. The first run lacked the map path. See work/tripo-agents/cyber-doc-first-aid/actions-retry.log.
- The 20-agent native review catalogue loads every exported actor and recognizes 180 actions. Veteran Inquisitor generation started under the existing sharing-only setting.
- Twin Blade Adept source exported as a 4K GLB and passed its native Godot 4.6.3 preview at 4,874,672 triangles. Local reduction, weighting and dual-prop review remain open.
- Twin Blade Adept passed closed topology, all 19,280 skin weights and 108 Godot poses across 12 clips. The two blades, hand contact and combat review remain open.
- Veteran Inquisitor exported as a 4K GLB and passed its native preview at 4,996,302 triangles. Twin Blade Adept joins the 21-agent catalogue, which recognizes 189 actions. See work/tripo-agents for evidence.
- Veteran Inquisitor passed its native 12-clip checks at 108 poses after reduction to 24,000 triangles. Twin Blade Adept has a two-hand test attachment with existing review blades, pending grip, movement and final appearance refinement.
- Twin Blade Adept passed the native two-blade visibility checks on Convoy Crossing with both the baseline review props and the violet blade material. Grip contact and blade clearance through the movement remain open.
- Veteran Inquisitor passed the equipped Convoy Crossing action check. Dreadlock Rifle has an inspected T-pose reference from the Arcade portrait. Grip and accessory artwork remain pending.
- Veteran Inquisitor joins the 22-agent native review catalogue, which recognizes 198 actions. Dreadlock Rifle entered Tripo generation under the existing sharing-only setting.
- Hooded Psion has an inspected T-pose reference. Two Twin Blade Adept finger-flexion probes passed native pose loading but did not close the hands around both handles in the reviewed pose.
- Hooded Psion generation started from its prepared T-pose under the existing sharing-only setting. Dreadlock Rifle was still rendering.
- Redline Runner has an inspected T-pose reference for its next Tripo generation. Dreadlock Rifle and Hooded Psion have draft anatomical landmarks for the rig pass.
- Dreadlock Rifle exported a textured 4K GLB and passed its native source preview at 4,922,840 triangles. Local reduction and native rig review remain pending.
- Dreadlock Rifle passed closed topology, all 20,270 vertex weights and 108 native poses over 12 clips. Redline Runner generation has started. Equipped mission and artistic reviews remain open.
- Hooded Psion exported as a textured 4K GLB and passed its native source preview at 4,935,942 triangles. Dreadlock Rifle joins the 23-agent catalogue, which recognizes 207 actions.
- Hooded Psion passed closed topology, all 19,008 vertex weights and 108 native poses across 12 clips. Its asymmetric arm, coat and psionic mission action still need visual review.
- Redline Runner exported as a 4K GLB and passed its native preview at 4,966,278 triangles. Hooded Psion joins the 24-agent catalogue, which recognizes 216 actions.
- Redline Runner joins the 25-agent native review catalogue. Godot 4.6.3 recognized 225 actions with no missing actor lighting layers. Equipped and artistic acceptance remain open. See work/tripo-agents/combat-review-twenty-five/engine46.log.
- Redline Runner passed four body animation checks on Convoy Crossing in Godot 4.6.3. See work/tripo-agents/squad-review-redline-runner/actions.log. Equipped review remains open.
- Redline Runner passed equipped action selection, conditional prop visibility and muzzle projection on Convoy Crossing. See work/tripo-agents/squad-review-redline-equipped/actions.log.
- Redline Runner aligned attachment review passed both native clip checks across 18 captured poses. Hand contact and equipped mission validation of this variant remain open.
- Redline Runner aligned attachments passed all four equipped Convoy Crossing checks. See work/tripo-agents/squad-review-redline-equipped/aligned/actions.log.
- The existing Aegis catalogue model was captured as a visual reference for the pending new generation. Its native preview reported 21,553 triangles and seven clips. See work/tripo-agents/aegis-catalogue-reference.
- Psi has a front T-pose reference from its Arcade portrait. The energy orb remains a separate effect. See work/tripo-agents/agent-psi-pose-t.png.
- Psi started Tripo generation under the existing sharing-only setting. Export and native validation remain pending.
- Samurai has an inspected front T-pose reference from its Arcade portrait. See work/tripo-agents/agent-samurai-pose-t.png.
- Samurai started Tripo generation under the existing sharing-only setting. Export and native validation remain pending.
- Psi exported a textured 4K GLB. Godot 4.6.3 loaded its 4,903,486-triangle static mesh and reported invalid source tangents. See work/tripo-agents/agent-psi-source-static.log. The optimized mesh still needs validation.
- Psi reduced to 24,000 triangles, passed the Blender closed topology check and loaded in Godot 4.6.3 without the source tangent diagnostic. Rig and game review remain pending.
- Samurai exported a textured 4K GLB and loaded in Godot 4.6.3 with 4,991,868 triangles. Godot reported invalid source tangents. The optimized mesh and rig remain under review.
- Psi and Samurai join the 27-agent native review catalogue. Godot 4.6.3 loaded all 27 models and recognized 243 action mappings. Both new rigs have full vertex coverage and 108 captured poses each. Equipped mission and artistic acceptance remain pending.
- Psi and Samurai passed exact native selection, depth picking and four body clips each on Convoy Crossing. Psi also passed the targeted PsiCast effect and idle-return check. Evidence is in work/tripo-agents/squad-review-psi-samurai. Equipped review remains open.
- Equipped Psi and Samurai review candidates passed eight native Convoy Crossing action captures, conditional equipment visibility and finite muzzle projection. The existing pistol and katana are review fixtures fitted to the new rigs. See work/tripo-agents/squad-review-psi-samurai/equipped. Close grip contact remains open.
- Close-up grip review captured 36 frames across the original and revised Psi and Samurai poses. The finger and thumb track trial still shows grip offsets and distorted fingers, so neither revised model was promoted. See work/tripo-agents/squad-review-psi-samurai/equipped/grip.
- A palm-position trial kept both muzzle sockets aligned with their props and produced 18 more close-up captures. The Samurai katana handle moved nearer the palm, but finger closure and sidearm contact failed artistic review. See work/tripo-agents/squad-review-psi-samurai/equipped/grip/seated-review.jpg.
- A grip orientation trial used the sidearm magazine axis and preserved the muzzle transform with the prop. Godot captured 18 frames. Samurai sidearm placement improved, but finger contact and the Psi sidearm grip still need work. See work/tripo-agents/squad-review-psi-samurai/equipped/grip/oriented-review.jpg.
- Finger joints were refitted against the two source meshes and both rebuilt rigs passed all 12 native clips. The revised equipped Samurai passed Convoy Crossing again. The Psi variant remains under review after visible close-up deformation. See work/tripo-agents/squad-review-psi-samurai.
- Exterior camera comparisons did not reproduce the clipped fragments seen from inside the revised Psi close-up. Both refitted agents passed eight equipped action checks on Convoy Crossing. PsiCast passed the explicit review without a holster model. The authored holster and final grip contact remain open.
- Psi and Samurai now have belt-carried sidearm review variants. Convoy Crossing verified nine matching stowed and drawn parts per actor, action visibility and muzzle projection. PsiCast passed the strict equipment check. Close-ups still leave coat clearance and the visible holster shell open.
- A 64-triangle belt holster shell per agent stays visible when the pistol is drawn. Both candidates passed eight native Convoy Crossing action checks and produced 36 close-up captures. The belt attachment needs further visual work on Psi. See work/tripo-agents/squad-review-psi-samurai/holstered/shell.
- The three remaining armor roles now have twelve native comparison views and an identifier-specific reference brief. The existing standard, Heavy and Aegis variants loaded in Godot 4.6.3 with seven clips each. These views support the pending new generation. See work/tripo-agents/power-armor-references.
- Standard, Heavy and Aegis now have individual clean front T-pose images inspected against their catalogue references. The existing rigs distorted integrated props in the diagnostic T-pose, so the clean reference images were prepared separately with ImageGen. New GLBs remain pending Tripo generation.
- The 27-agent isolated review catalogue was retested with the belt-equipped Psi and Samurai variants. Godot 4.6.3 loaded all 27 and recognized 243 action mappings with no missing actor lighting layer. The three armor reference images are ready and Tripo generation is blocked at a verified zero credit balance.
- Dreadlock Rifle, Hooded Psion and Cyber Doc passed twelve native Convoy Crossing body-action checks in Godot 4.6.3. Hooded Psion also passed the PsiCast effect and idle-return test. See work/tripo-agents/squad-review-specialists. Equipped grips and final artistic acceptance remain open.
- A temporary Dreadlock Rifle prop passed native action visibility and muzzle projection checks. Close-up review exposed fragmented donor geometry, including after an unindexed export, so the variant was not promoted. See work/tripo-agents/squad-review-specialists/dreadlock-equipped.
- A second Dreadlock Rifle donor, the existing Rook carbine, showed fragments in close-up. The same defect was reproduced in the unmodified donor GLB during CarbineFire. Neither donor was promoted. See work/tripo-agents/squad-review-specialists/dreadlock-carbine.
- A solid review volume isolated the Dreadlock Rifle support-hand problem. Refitting both arms reduced the measured wrist gap from roughly 201 mm to 2�21 mm across four samples. Godot close-ups still show finger intersection. The volume and pose remain experimental. See work/tripo-agents/squad-review-specialists/dreadlock-solid-prop.
- SHA-256 checks confirmed that Street Medic, Neon Blade and Psi Doctor in the isolated catalogue match their original Tripo review outputs. Godot 4.6.3 passed twelve body action checks, the PsiCast effect for Psi Doctor and targeted First Aid for Street Medic. See work/tripo-agents/squad-review-original-tripo.
- Neon Blade now has a cyan-blade equipped review variant based on the retained Tripo model. Godot 4.6.3 verified four Convoy Crossing actions and melee-only blade visibility. Six close-ups expose a grip near the pommel that still needs refinement. See work/tripo-agents/squad-review-original-tripo/neon-equipped.
- Neon Blade grip placement was adjusted using the lit blade faces to disambiguate its axis. The updated variant passed four native actions and produced eighteen close-ups over the full melee clip. Recovery clearance still needs refinement. See work/tripo-agents/squad-review-original-tripo/neon-equipped/centered/corrected.
- Neon Blade now has a revised melee recovery pose. The sampled blade distance to torso, neck and head bone landmarks increased from 12.8 mm to 49.5 mm. This is a geometric proxy. Twelve native clips and four Convoy Crossing actions passed. See the clearance comparison in work/tripo-agents/squad-review-original-tripo/neon-equipped/centered/clearance.
- Neon Blade melee surface checks improved from 13 of 25 sampled poses with blade-edge intersections to zero after the final wrist adjustment. The equipped variant passed 12 native clips and four Convoy Crossing actions. The audit covers the lit blade edges at sampled poses. See work/tripo-agents/squad-review-original-tripo/neon-equipped/centered/clearance.
- The retained Street Medic Tripo model now has a medical case review variant. The native First Aid scenario verified treatment, MedicalAid and case visibility during treatment and after returning to Idle. Six close-ups remain available for handle contact and coat review. See work/tripo-agents/squad-review-original-tripo/street-first-aid/equipped.
- Chrome Medic passed four native actions on each of Convoy Crossing and Civic Center. The accompanying evidence index now records successful mission captures for all four body actions on each of the 27 animated agents in review. See work/tripo-agents/squad-review-chrome-coverage.
- A consolidated review catalogue contains eight updated equipped candidates alongside the existing belt-equipped Psi and Samurai. All 27 file hashes were checked. Godot 4.6.3 recognized 243 action mappings, and a shared Convoy Crossing test passed 16 actions and accessory visibility checks. See work/tripo-agents/combat-review-twenty-seven-consolidated.

### Revue des cycles du catalogue

Depuis la racine du depot, fournir le dossier des GLB individuels et le nombre de modeles attendu.

```powershell
Godot_v4.6.3-stable_win64_console.exe --headless --log-file work/tripo-agents/cycles.log --path godot/model_viewer --script res://catalogue_cycle_test.gd -- work/tripo-agents/combat-review-twenty-seven-consolidated/individual 27
```

Le test echantillonne 17 poses sur chacun des 12 clips et verifie les transformations des os et des accessoires. Le catalogue de revue a passe 324 clips et 5 508 poses. Les collisions et la qualite visuelle se verifient sur les captures et en mission.
- All 27 consolidated agents now have native Idle, Walk and CoverStudy comparison captures paired with their Arcade references. The 81 captures and three reviewed comparison sheets document silhouette, colour and coverage follow-up in work/tripo-agents/combat-review-twenty-seven-consolidated/visual-review.
- Longcoat Gunner coat weights were evaluated in a partial thigh-to-hips redistribution trial. The native viewer passed four clips for both variants and captured 72 comparison poses. The candidate exposed more lining in cover without a sufficient visual gain, so the review catalogue retains the prior model.
- Hooded Psion has a review variant that reinforces the existing cyan left-forearm details with a localized emissive mask. Godot 4.6.3 produced 54 comparison captures and passed the native PsiCast effect test. See work/tripo-agents/hooded-psion-forearm-review.
- Hooded Psion forearm variants passed native PsiCast tests at tactical camera distance on Convoy Crossing and Civic Center. The cyan change is subtle under the dominant spell effect. See work/tripo-agents/hooded-psion-forearm-review/mission.
- Hooded Infiltrator cape diagnostics found shoulder influence below the waist. Two rear-panel reweighting trials passed the four native motion checks, but close views still show a stretched panel in cover. The review catalogue retains the prior model. Evidence is in work/tripo-agents/hooded-infiltrator-cape-review.
- A surface-distance cape mask gave Hooded Infiltrator a more continuous lower-panel adjustment. Godot 4.6.3 passed four profile clips and four Convoy Crossing actions. The cover pose shows less horizontal flare and a small fold near the upper attachment. See work/tripo-agents/hooded-infiltrator-cape-review/surface.
- Drone Handler and the existing support-drone fixture passed a native Convoy Crossing composition test. The handler loaded separately, the drone retained Rotor_Spin during movement, and MedicalAid projected from the drone to the handler. See work/tripo-agents/squad-review-drone-handler/with-support.
- A data audit verified distinct file hashes, embedded image signatures and normalized skin weights for the 27 consolidated GLBs. Twelve skinned meshes need topology follow-up. Blender cross-checks reproduced the open topology on Trench Sniper and passed Drone Handler. See work/tripo-agents/combat-review-twenty-seven-consolidated/geometry-audit.csv.
- Trench Sniper small-hole repair reduced open boundary edges from 1,475 to 1,292 while retaining the rig and passing all 12 native clips. Larger garment boundaries remain under review. See work/tripo-agents/trench-sniper-topology-review.
- A targeted Trench Sniper seam weld reduced boundary components from 59 to 29 after Blender reimport. The candidate passed all 12 native clips and four Convoy Crossing actions. The largest openings remain unresolved. See work/tripo-agents/trench-sniper-topology-review.
- Trench Sniper boundary overlays locate the four largest remaining groups around the coat pockets and in the hair. Godot rendered four views of the rigged mesh with the weld diagnostics overlaid. See work/tripo-agents/trench-sniper-topology-review/boundary-localization.jpg.
- Trench Sniper boundary motion was measured across 68 sampled poses. A localized pocket weight adjustment reduced peak edge extension from 18.3 and 24.4 mm to 6.6 and 19.8 mm. Godot passed all 12 clips. The second pocket still needs refinement. See work/tripo-agents/trench-sniper-topology-review/pocket.
- Trench Sniper right-pocket refinement removed stray arm and shoulder weighting from the affected neighborhood. Peak sampled edge extension fell from 19.8 mm to 5.5 mm on that seam. The revised candidate passed 12 clips and four Convoy Crossing actions. See work/tripo-agents/trench-sniper-topology-review/pocket-refined.

### Reparation des petites ouvertures

Le script Blender ferme uniquement les cycles de bord fermes de faible etendue sur le corps skine. Il conserve les ouvertures plus larges pour revue et refuse de produire un fichier si aucune fermeture n est possible.

```powershell
blender -b --factory-startup --python-exit-code 1 --python godot/model_viewer/repair_compact_mesh_boundaries.py -- source-rigged.glb candidate-rigged.glb --max-extent 0.014
```

Le lot de six candidats a passe le reimport Blender et 72 clips dans Godot 4.6.3. Les sources d origine restent disponibles pour comparer l apparence et les accessoires.
- A second compact-boundary batch covered Neon Blade, Psi Doctor, Street Medic, Blue Mohawk Scout and Ronin Duelist. Their five Blender reimports and 60 Godot clip checks passed, as did 20 native body-action checks together on Convoy Crossing. See work/tripo-agents/compact-boundary-batch-remaining.
- Neon Blade and Street Medic now have combined compact-boundary and equipment variants. Convoy Crossing verified both native models, melee-only blade visibility and the targeted First Aid case visibility. The Neon Blade variant retained zero sampled blade intersections across 25 melee poses. See work/tripo-agents/compact-boundary-batch-remaining/equipped.
- A parallel topology review catalogue combines the twelve repaired candidates. All 27 models passed the native cycle and action checks. The structural comparison found fewer open and non-manifold edges, but more degenerate triangles, so this catalogue remains a comparison set. See work/tripo-agents/combat-review-twenty-seven-topology/geometry-comparison.csv.
- A follow-up indexed-face cleanup removed 67 degenerate triangles from the topology review set while retaining vertex attributes, textures, rigs and clips. The 27-model catalogue passed 324 clips, 5,508 sampled poses and 243 action mappings. Open boundaries still need individual review. See work/tripo-agents/combat-review-twenty-seven-topology-clean and experiments/2d_to_3d/remove_degenerate_skin_faces.py.
- The twelve topology-clean review variants passed 48 native body-action checks in three four-agent missions on Convoy Crossing, Civic Center and Industrial Factory Floor. The test recorded exact model selection and matching file hashes. See work/tripo-agents/combat-review-twenty-seven-topology-clean/mission-groups.
- All twelve topology-clean agents with open edges now have native boundary overlays in front, side and back views. The 36 captures locate the largest and densest groups for individual garment and hair review. See work/tripo-agents/combat-review-twenty-seven-topology-clean/boundary-visual.
- Animated boundary review prioritized the worst stretches across the twelve topology-clean agents. Rail Sniper scored 62.1 mm before a localized pelvis weighting adjustment and 18.9 mm after it. The review variant passed all 12 native clips. See work/tripo-agents/combat-review-twenty-seven-topology-clean/boundary-visual.
- Magenta Pistol and Holo Hacker have localized skin-weight review variants. Peak sampled stretch fell from 21.212 to 18.726 mm at the collar and from 18.913 to 17.727 mm at the pelvis, respectively. All 24 native clip checks passed. Compare magenta-holo-probe.csv and magenta-holo-shaped.csv in work/tripo-agents/combat-review-twenty-seven-topology-clean/boundary-visual. Review the collar and pelvis at gameplay distance before selecting either variant.
- The baseline and revised Magenta Pistol and Holo Hacker models were rendered in Godot 4.6.3 for Run, PsiCast and MedicalAid at 17 samples per clip. The comparison sheet shows no visible silhouette regression in the six reviewed poses at its display scale. Maximum changed pixels per paired capture were 273 for Magenta Pistol and 16 for Holo Hacker. See boundary-visual/magenta-holo-visual for the 204 frames, pixel comparisons and renderer logs. Native combat-map and equipment checks for these variants are pending.
- Civic Center and Convoy Crossing loaded both revised models by their exact IDs and passed depth picking and all 16 body-action checks across the two maps. The isolated catalogue verified the two candidate hashes and used existing fixture actors for the opposition and arrival VTOL. See boundary-visual/magenta-holo-mission for the handoffs, logs, hashes and captures. The map captures establish runtime behavior, while close-ups of equipped grips still require dedicated evidence.
- A Holo Hacker tablet prototype adds five rigid surfaces to the left hand of the revised body. Godot 4.6.3 loaded all 12 clips and captured 17 PsiCast poses. The stock cast raises an open hand, so the captured device crosses the palm and reads edge-on rather than as the supported tablet in the portrait. The prototype is retained for comparison in boundary-visual/holo-tablet-review. A dedicated tablet grip and cast pose are required before runtime visibility is wired.
- A revised Holo Hacker PsiCast uses a lowered elbow and palm-up tablet support. The level-screen variant passed all 12 native clips and produced 17 PsiCast captures. The midpoint render shows the screen above the supporting palm. See holo-tablet-review/level. The variant still needs combat visibility, transition and contact tests before promotion.
- Combat now uses EquipmentPsi_* attachments during PsiCast. The Holo Hacker smoke test verified the exact model and tablet visibility during the cast, after return to Idle and on interruption by Shoot. It also passed with the previous model and rejected it when the attachment was required. See holo-tablet-review/mission for logs. The map capture does not resolve finger contact. The GLB is still in the isolated review catalogue.
- A 13 mm offset along the tablet screen normal removed case intersections with body-mesh edges in all 65 sampled PsiCast poses. The nearest sampled hand vertex was 0.13 to 6.73 mm below the case, depending on pose. Godot 4.6.3 passed the native PSI equipment test with the adjusted model and captured 17 poses. The midpoint image shows a slight visible gap, so the variant remains under artistic review. Evidence is in holo-tablet-review/contact-clearance.csv, clearance and mission/clearance.log.
- A PsiCast-only tablet translation track varies the lift from 7.35 to 13.35 mm. In 129 sampled poses, no body edges entered the case and the nearest sampled hand vertex was 0.43 to 2.73 mm below it. Godot 4.6.3 passed all 12 clips and the strict native PSI equipment check. The model and comparison evidence remain in holo-tablet-review/follow and contact-follow.csv. Final in-game framing has yet to confirm readability.
- In the full Convoy Crossing mission, a fixed PsiCast pose with and without the tablet was captured at deployment and close tactical zoom. The screen was distinguishable at both zooms in the inspected crops. The tablet contributed 23 cyan pixels at deployment and 102 at close zoom in the comparison region. Evidence is in holo-tablet-review/follow/tactical; the check covers this map, camera orientation and pose.
- The 27-model tablet review catalogue incorporates the checked Holo Hacker variant. All 27 source hashes match the staged files, including 26 bodies from the clean topology baseline. Godot 4.6.3 passed 324 clips, 5,508 sampled poses, 243 action mappings and the strict Holo Hacker equipment check using this catalogue. See work/tripo-agents/combat-review-twenty-seven-tablet.
- The equipped-clean review catalogue retains Holo Hacker and incorporates the equipped Neon Blade and Street Medic bodies after removing one degenerate triangle from each. The 27-model audit found no degenerate triangles or invalid weights. Godot 4.6.3 passed 324 clips, 5,508 poses and 243 action mappings. Convoy Crossing verified both exact actors, eight body actions, melee-only blade visibility and Street Medic case visibility during targeted First Aid. See work/tripo-agents/combat-review-twenty-seven-equipped-clean.
- Rail Sniper has a two-handed Shoot review pose on the revised coat body. The authored support point was out of reach with the original clip. The adjusted arms reached the point with at least 8.1 mm of modeled reach margin at eleven sampled times. Godot loaded all 12 clips with the textured draft, whose prop rendered fragmented. A solid review prop produced a readable silhouette over nine Shoot captures, but the stock crosses the face in the midpoint view. Both variants remain in work/tripo-agents/rail-sniper-equipped-topology for fit and mission review.
- A lower Rail Sniper aim and shorter stock clear the face in the midpoint capture. The support wrist reached its target at eleven sampled times with a minimum 12.7 mm reach margin. Godot 4.6.3 passed all 12 clips. The Industrial Factory Floor squad check loaded the exact model and verified its fire-only prop and projected muzzle. Final prop artwork and the close-up grip remain open. See work/tripo-agents/rail-sniper-equipped-topology/lowered.
- A Rail Sniper grip audit sampled 41 Shoot poses and measured digit-weighted body vertices against the seven rigid prop volumes. Reshaping the prop reduced the deepest sampled overlap from 12.73 to 4.65 mm, but some fingers moved farther from the grip. The latest candidate passed 12 native clips. Grip contact remains open. See rail-sniper-equipped-topology/finger-contact-v3.csv.
- A Rail Sniper support-wrist revision cleared all sampled left digit vertices from the seven prop volumes over 41 Shoot poses. The right thumb still reached 1.60 mm into the grip, and the maximum left digit gap to its designated surface was 16.12 mm. Godot 4.6.3 passed all 12 clips and produced nine Shoot views. The open support hand remains visible at midpoint. See rail-sniper-equipped-topology/oriented and finger-contact-oriented.csv.
- A bounded digit adjustment for Rail Sniper reduced the deepest sampled finger overlap to 0.12 mm across 41 Shoot poses. The right thumb reaches the grip in the sample and the left index can still sit 16.12 mm from its designated surface. Godot 4.6.3 passed all 12 clips and reverified fire-only prop visibility and muzzle projection on Industrial Factory Floor. See rail-sniper-equipped-topology/digits and finger-contact-digits.csv.
- Rail Sniper now has a detailed review prop with beveled surfaces, graphite finish, and a cyan optic. The larger eleven-part envelope retained the 0.12 mm maximum sampled finger overlap over 41 poses. Godot 4.6.3 passed 12 clips and reverified fire-only visibility and muzzle projection in the Industrial Factory Floor squad test. The painted model remains a review candidate with left-hand contact still open. See rail-sniper-equipped-topology/finish.
- The Rail Sniper review asset with detailed prop is now in the 27-model rail review catalogue. Its SHA-256 matches the Industrial Factory Floor mission asset, and the other 26 files match the prior equipped-clean catalogue. Godot 4.6.3 passed 324 clips, 5,508 poses, 243 action mappings and the strict Holo Hacker PSI equipment check. Geometry audit found zero structural issues and flagged 12 meshes for topology follow-up. See work/tripo-agents/combat-review-twenty-seven-rail.
- Six existing equipped assets in the Rail review catalogue were retested on Convoy Crossing using their exact GLB hashes. Godot 4.6.3 passed 24 body-action checks with exact accessory counts and visibility, five native muzzle projections, and a separate Chrome Medic First Aid case visibility check. See combat-review-twenty-seven-rail/equipment-missions. Close-up finger contact is outside the assertions in this test.
- The six equipped-agent review produced 72 native close-ups over three poses and two angles per hand, including both hands of Twin Blade Adept in Melee. Midpoint review exposed a clearly offset Twin Blade Adept sidearm and loose support fingers on other agents. One Twin Blade Adept left-hand view is obstructed by its costume. The Chrome Medic handle is beside the robotic fingers in the visible view. See equipment-missions/grip/midpoints.jpg for comparison.
- Twin Blade Adept has a revised right-hand sidearm mount registered against the identical nine-part Yellow Strike prop. The shared transform also moves the muzzle socket. Godot 4.6.3 passed all 12 clips and the Convoy Crossing accessory and muzzle tests. Eighteen close-ups show the sidearm nearer the palm and expose the left blade grip from an exterior angle. Finger closure remains open. See work/tripo-agents/twin-blade-palm-review.
- Two opposed finger rotations on Twin Blade Adept raised a fit issue that clip and mission tests could not detect. Godot rendered 36 close-ups, and the first trial passed 12 clips and the Convoy Crossing accessory check. Neither rotation wrapped the fingers around the grip in the inspected midpoint views. Keep the prior palm-realigned asset for comparison. See twin-blade-palm-review/curl and curl-inward.
- A Twin Blade right-hand grip fit measured digit-weighted vertices against the magazine envelope across 41 Shoot poses. The maximum measured gap fell from 18.99 to 7.06 mm and the maximum envelope overlap from 5.83 to 2.50 mm. The resulting GLB passed 12 Godot clips and 18 close-ups. The rotated sidearm appears raised in the inspected close-up, and the proxy excludes the complete accessory surface. Keep it as a fit comparison pending aim and mission checks.
- A constrained Twin Blade Adept grip fit rotates around the existing barrel axis. Across 41 Shoot poses the magazine-envelope gap fell from 18.99 to 11.02 mm and maximum overlap from 5.83 to 1.26 mm. Godot 4.6.3 passed 12 clips, 18 close-ups and the Convoy Crossing accessory and muzzle projection check. The support fingers still need a contact pass. See twin-blade-palm-review/axis and grip-axis-fit.csv.
- A left-wrist-only Twin Blade Adept test reduced the maximum finger gap to the magazine envelope from 26.50 to 20.32 mm and cleared the sampled envelope overlaps in 41 Shoot poses. The mean gap increased from 8.37 to 9.53 mm. Godot 4.6.3 passed 12 clips and captured 24 views of both hands. The fingers still appear open in the midpoint view, so this remains a comparison candidate. See twin-blade-palm-review/left-support.
- Magenta Pistol now has an equipped review GLB on the revised collar body. The nine donor prop pieces and muzzle socket were transferred together into the right hand. Godot 4.6.3 passed 12 clips and eight squad actions on Convoy Crossing, including the native muzzle projection. Six close-ups expose uneven finger contact on the grip. See work/tripo-agents/magenta-equipped-review.
- Two axial grip trials for Magenta Pistol preserved barrel direction across the mount update. The 37-degree roll reduced the maximum sampled magazine-envelope overlap from 6.04 to 0.53 mm over 41 poses, but the banked prop reads poorly in the close-up. Godot 4.6.3 passed 12 clips and verified all nine parts plus muzzle projection in Convoy Crossing. The limited-roll trial measured 4.12 mm overlap and awaits visual review. See magenta-equipped-review/axis and grip-axis-limited.csv.
- The 27-model Magenta review catalogue incorporates the limited-roll Magenta Pistol variant. The 4.96-degree adjustment retained the original barrel direction and reduced the magazine-envelope overlap from 6.04 to 4.12 mm. Convoy Crossing verified all nine prop parts and the muzzle again. The catalogue passed 324 clips, 5,508 poses and 243 action mappings with no structural audit issues. Finger contact remains open. See work/tripo-agents/combat-review-twenty-seven-magenta and magenta-equipped-review/limited.
- Tripo Studio still shows a zero balance and a 70-credit generation price in sharing-only mode. The three distinct armor reference PNGs pass decoding and size checks. The generation subtotal is 210 credits. An all-Tripo estimate including Quad retopology and humanoid rigging is 450 credits at previously observed rates. See work/tripo-agents/power-armor-references/generation-ready.csv.
- The 27-model Twin review catalogue incorporates the axis-preserving Twin Blade Adept variant tested on Convoy Crossing. All 636 animation channels match the prior model and both melee blades remain present. Godot 4.6.3 passed 324 clips, 5,508 poses and 243 action mappings. The geometry audit flagged 12 meshes for topology follow-up. Left-hand contact remains open. See work/tripo-agents/combat-review-twenty-seven-twin.
- A triangle-only boundary trial tested the 27-model Twin catalogue. The first pass closed four loops but added one degenerate face to each of four variants under the catalogue audit. Rechecking candidate area in the same welded coordinate system rejected all 27 eligible loops. No variant passed this repair gate. See work/tripo-agents/compact-triangle-review.
- A slit repair splits the long-edge neighbour through its existing midpoint where positions, UVs, weights and normals agree. It closed three slits across Trench Sniper and Holo Hacker, removing nine open edges with no degenerate triangles or invalid weights. Godot 4.6.3 passed 24 clips, 408 poses and the strict Holo Hacker tablet check. The remaining slit candidates were excluded by the attribute checks. See work/tripo-agents/compact-triangle-review/split.
- Trench Sniper and Holo Hacker slit fixes produced pixel-identical before-and-after renders in all six sampled Idle, Walk and CoverStudy views. Both exact candidates are now in the 27-model slit review catalogue. Godot 4.6.3 passed 324 clips, 5,508 poses and 243 action mappings. Larger seams and the other rejected small slits remain open. See work/tripo-agents/combat-review-twenty-seven-slits and compact-triangle-review/split/visual-diff.csv.
- A split-normal slit repair adds a vertex on the long-edge face, sharing the opposite side position and skin weights while interpolating UVs and normals for the original face. Nine review candidates closed 24 additional slits and removed 72 open edges without new degenerate faces or invalid weights. Godot 4.6.3 passed 108 clips and 1,836 sampled poses. Visual and equipped review are pending. See work/tripo-agents/compact-triangle-review/split-normal.
- A before-and-after review of the nine split-normal variants found 26 of 27 native pose pairs pixel-identical and a two-level change in one pixel in the remaining pair. All accessory meshes, sockets and animation arrays matched the sources. The strict Holo Hacker tablet test passed from the revised GLB. The other equipped mission checks are pending. See compact-triangle-review/split-normal.
- The split-normal Magenta Pistol, Rail Sniper and Street Medic variants passed their equipped mission retests using exact candidate hashes. Convoy Crossing verified Magenta Pistol and targeted First Aid with Street Medic. Industrial Factory Floor verified Rail Sniper. Both firing models retained the expected visibility and muzzle projection. See compact-triangle-review/split-normal mission logs.
- The 27-model split-normal review catalogue incorporates the nine visually checked variants. The two successive slit repairs reduced open edges from 7,757 to 7,676 against the Twin catalogue, with zero degenerate triangles or invalid weights. Godot 4.6.3 passed 324 clips, 5,508 poses and 243 action mappings. Larger seams remain under review. See work/tripo-agents/combat-review-twenty-seven-split-normal.
- The latest catalogue has a fresh inventory of all 7,676 open edges in 903 components on 12 agents. Resampling the largest or densest groups produced 6,120 group-pose measurements across eight clips. The largest sampled extensions were 18.94 mm on Rail Sniper, 18.73 on Magenta Pistol and 17.73 on Holo Hacker. Neon Blade and Hooded Infiltrator were the next highest. See combat-review-twenty-seven-split-normal/boundary-audit.
- A local weighting trial reduced the peak measured boundary stretch from 14.369 to 12.623 mm at the Neon Blade pelvis and from 13.391 to 13.220 mm at the Hooded Infiltrator torso. Godot 4.6.3 passed 24 clips and 408 poses across both candidates. The Hooded Infiltrator change is small and both variants still need visual and equipped comparison. See combat-review-twenty-seven-split-normal/boundary-audit/neon-hood-variants.
- Neon Blade and Hooded Infiltrator boundary-weight candidates were compared in six paired native poses. At most 17 pixels changed in a pair, with no visible silhouette regression in the inspected sheet. The Neon Blade variant passed the Convoy Crossing melee accessory test and retained zero blade-edge intersections over 25 sampled poses. Hooded Infiltrator still needs native mission verification. See neon-hood-variants.
- Hooded Infiltrator passed the native Civic Center mission check with its exact adjusted body. The 27-model shaping review catalogue now includes both mission-tested Neon Blade and Hooded Infiltrator weight variants. All 27 source hashes match, and Godot 4.6.3 passed 324 clips, 5,508 poses and 243 action mappings. Twelve meshes still have topology follow-up. See work/tripo-agents/combat-review-twenty-seven-shaping.
- A local knee-area weighting trial reduced the peak sampled Ronin Duelist boundary stretch from 11.092 to 6.316 mm. A pelvis weighting trial brought the Psi Doctor peak from 9.705 to 7.980 mm. Both variants passed 24 clips and 408 poses combined in Godot 4.6.3, and generated six review captures. Mission retests remain open. See boundary-audit/ronin-psi-variants under combat-review-twenty-seven-split-normal.
- The revised Ronin Duelist and Psi Doctor passed eight native body-action checks together on Convoy Crossing. Psi Doctor also passed the strict exact-model PsiCast effect and idle-return check. The six baseline comparisons show no silhouette change at the reviewed scale, with a maximum of 198 changed pixels on Ronin Duelist. See boundary-audit/ronin-psi-variants.
- The Ronin and Psi Doctor review catalogue incorporates both mission-tested weighting variants by SHA-256. Godot 4.6.3 passed 324 clips, 5,508 poses, 243 action mappings and the Psi Doctor and Holo Hacker PSI effect checks from this catalogue. The geometry audit still flags 12 meshes for boundary follow-up. See work/tripo-agents/combat-review-twenty-seven-ronin-psi.
- A local neck weighting trial reduced Silver Pistol peak sampled stretch from 6.108 to 3.925 mm. A right boot weighting trial reduced the Violet Fixer peak from 5.705 to 3.638 mm. Godot 4.6.3 passed 24 clips and 408 poses across both candidates. Visual and mission comparison remain open. See boundary-audit/silver-violet-variants.
- Silver Pistol and Violet Fixer weighting variants passed eight body-action checks together on Industrial Factory Floor with exact staged hashes. Six paired native captures were reviewed during Run, Melee and Walk. The largest pixel count change was 336 on Violet Fixer during Run, with no visible silhouette regression at the comparison scale. See boundary-audit/silver-violet-variants.
- The 27-model Silver and Violet review catalogue incorporates the two variants tested on Industrial Factory Floor. Godot 4.6.3 passed 324 clips, 5,508 poses and 243 action mappings. The attachment inventory records 13 assets with named equipment groups. It records presence and does not establish artistic or functional acceptance. See work/tripo-agents/combat-review-twenty-seven-silver-violet.
- A portrait-led review records equipment evidence and the next check for all 30 agent IDs. Among 27 current GLBs, it identifies ten missing held accessories, five partial matches, eight present matches still subject to fit review, three runtime-effect or support cases, and one ambiguous portrait. The three armors await generation. The portrait cues guide review and do not define every gameplay loadout. See combat-review-twenty-seven-silver-violet/attachment-coverage.csv and attachment-reference-sheet.jpg.
- Longcoat Gunner has a first equipped review GLB with a nine-part sidearm transferred to the right hand. Godot 4.6.3 passed all 12 clips and verified the exact actor, accessory visibility and muzzle projection on Convoy Crossing. Six close-ups expose uneven finger contact and a sidearm bank that still needs refinement. See work/tripo-agents/longcoat-equipped-review.
- A limited-roll Longcoat Gunner sidearm fit preserved the barrel axis and reduced the maximum sampled magazine-envelope overlap from 6.05 to 0.01 mm across 41 Shoot poses. The peak gap fell from 7.41 to 5.51 mm. Godot 4.6.3 passed all 12 clips, six close-ups and the exact-actor nine-part visibility and muzzle checks on Convoy Crossing. See work/tripo-agents/longcoat-equipped-review/axis.
- Blue Mohawk Scout and Silver Pistol now have equipped sidearm review variants. Axis-preserving fits cleared sampled magazine-envelope overlap over 41 poses each. Both joined Longcoat Gunner for a Convoy Crossing test that verified 12 body actions, all nine parts per actor and three muzzle projections. Godot 4.6.3 passed 36 clips, 612 sampled poses and 18 close-ups. The Scout support hand remains visibly open. See work/tripo-agents/three-sidearm-review.
- The 27-model sidearm review catalogue incorporates the three exact equipped variants tested on Convoy Crossing. Godot 4.6.3 passed 324 clips, 5,508 poses and 243 action mappings. The portrait coverage inventory now lists seven missing accessories, with the three new grips still in review. See work/tripo-agents/combat-review-twenty-seven-sidearms.
- Ronin Duelist has a first equipped review variant with a left-hand blade matching the portrait placement. Godot 4.6.3 passed all 12 clips and eight squad actions on Convoy Crossing, including melee-only blade visibility. Six close-ups expose a hand-near-face pose that still needs a blade clearance and grip check. See work/tripo-agents/ronin-equipped-review.
- The Ronin Duelist left-hand blade edge audit found zero body intersections in 25 sampled Melee poses. The hand carrying the blade traveled only 41.95 mm while the other hand traveled 315.89 mm in the stock clip. A dedicated left-hand melee animation is pending before catalogue promotion. See ronin-equipped-review/blade-audit.log, melee-excursion.log and blade-grip-sheet.jpg.
- A mirrored arm pose gives Ronin Duelist a left-led Melee clip while retaining the other body tracks. The left hand now travels 272.18 mm, compared with 41.95 mm before. The blade edge audit still reports zero intersections across 25 samples. Godot 4.6.3 passed all 12 clips and the Convoy Crossing melee-only accessory check. The handle still needs a contact review. See ronin-equipped-review/left-melee.
- Ronin Duelist hilt edges showed no sampled intersection on the body surface outside the grip hand over 25 Melee poses. Minimum vertex-to-surface distance was 23.94 mm within that scope. Nearest digit-to-hilt vertex distances ranged from 0.55 mm at the pinky to 7.75 mm at the middle finger. These proximity samples leave exact hand-surface contact open. See ronin-equipped-review/hilt-audit.log and hilt-digit-vertex-gap.csv.
- The 27-model Ronin blade review catalogue uses the exact left-melee variant tested on Convoy Crossing. Godot 4.6.3 passed 324 clips, 5,508 poses and 243 action mappings. The attachment inventory now lists six missing portrait accessories. Ronin finger contact remains a review item. See work/tripo-agents/combat-review-twenty-seven-ronin-blade.
- Cyber Doc has a left-hand diagnostic stylus review variant based on the portrait. Godot 4.6.3 passed all 12 clips and the targeted Convoy Crossing First Aid scenario, including tool visibility during MedicalAid and after return to Idle. Six close-ups show an open hand around the stylus. See work/tripo-agents/cyber-doc-tool-review.
- A Cyber Doc finger-only fit cleared 8.23 mm of sampled thumb overlap with the stylus handle proxy, but the pinky remained up to 33.87 mm from the handle. Godot 4.6.3 passed all 12 clips and the targeted Convoy Crossing First Aid visibility test. The midpoint still shows an open grip. The comparison remains in cyber-doc-tool-review/adjusted.
- Repositioning the Cyber Doc stylus reduced the maximum sampled index and middle finger gaps from 11.40 and 21.61 mm to 1.77 and 3.88 mm across 41 MedicalAid poses. The cylindrical proxy detected no overlap. Godot 4.6.3 passed 12 clips, six close-ups and targeted First Aid with tool visibility on Convoy Crossing. The midpoint still shows an open grip. Evidence is in work/tripo-agents/cyber-doc-tool-review/seated and stylus-seat.log.
- A Cyber Doc review variant adjusts the second joints of the ring and little fingers during MedicalAid. Maximum sampled gaps against the stylus proxy fell from 11.12 to 7.46 mm and from 14.76 to 8.60 mm on the selected vertices over 41 poses. Godot 4.6.3 passed 12 clips, six captures and targeted First Aid with tool visibility. The midpoint still shows an open grip. Evidence is in work/tripo-agents/cyber-doc-tool-review/outer and stylus-outer-fit.csv.
- A Cyber Doc thumb opposition trial reduced the maximum distal thumb gap from 41.26 to 10.20 mm over 41 sampled MedicalAid phases. The broader thumb vertex selection still had up to 3.80 mm of overlap with the cylindrical proxy. Godot 4.6.3 passed 12 clips, six close-ups and targeted First Aid with tool visibility. The midpoint shows a more closed thumb with a remaining gap around the handle. See work/tripo-agents/cyber-doc-tool-review/thumb and stylus-thumb-fit.csv.
- A Cyber Doc stylus fit against the four rendered solids reduced the number of sampled MedicalAid poses with selected finger vertices inside the tool from 41 to zero. The maximum nearest graphite-handle distances were 2.72 mm for the thumb and 3.44 mm for the index finger. The audit covers finger vertices and leaves triangle intersections and exact contact open. Godot 4.6.3 passed 12 clips, six close-ups and targeted First Aid with tool visibility. See work/tripo-agents/cyber-doc-tool-review/clear and stylus-mesh-contact.csv.
- The 27-model medical tool review catalogue uses the exact Cyber Doc GLB tested in First Aid on Convoy Crossing. At gameplay distance, the healing effect and target are readable, and grip contact requires a close view. Godot 4.6.3 passed 324 clips, 5,508 poses and 243 action mappings. Geometry audit found zero structural issues and flagged 12 meshes for topology follow-up. Five portrait accessories are still missing. See work/tripo-agents/combat-review-twenty-seven-medical-tool.
- Hooded Infiltrator has a first paired short-blade review variant based on the Arcade portrait, with steel on the right and orange on the left. Godot 4.6.3 passed 12 clips, 12 hand close-ups and four native actions on Convoy Crossing. Both blades were visible only during melee among the four tested actions. The left guard passes close to the face in the midpoint capture. Clearance and exact hand contact remain in review. See work/tripo-agents/hooded-blades-review.
- A Hooded Infiltrator clearance audit sampled 25 Melee poses for each blade, including the guards. No sampled weapon edge crossed a body triangle outside the corresponding grip-hand region. This check leaves exact finger contact, reverse edge crossings and between-sample motion open. See work/tripo-agents/hooded-blades-review/audit-edge-clearance.log.
