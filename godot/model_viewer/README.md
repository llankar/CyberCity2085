# Visualiseur 3D Godot

Outil autonome pour inspecter les GLB des personnages. Depuis la racine du dépôt, ouvrir le soldat Tripo avec PowerShell.

```powershell
& .\godot\model_viewer\Open-ModelViewer.ps1 -Model 'D:\Downloads\cyberpunk soldier 3d model.glb'
```

Le lanceur cherche Godot dans le PATH. Utiliser `-Godot` avec le chemin de l’exécutable si nécessaire. Pour changer de modèle, cliquer sur **Ouvrir un GLB**. Glisser avec le bouton gauche pour tourner autour du modèle et utiliser la molette pour zoomer. **Rotation auto** fait tourner la caméra autour de la scène.

Pour tester les mouvements d’un personnage, ouvrir un GLB contenant des clips, par exemple `E:/CyberCity2085-3d-runtime/generated/phase2/support167/human.glb` sur ce poste. Choisir le clip, puis utiliser **Lecture**, **Pause**, la vitesse ou la timeline. Le soldat Tripo fourni ne contient ni squelette ni clips. Le visualiseur écarte les tangentes de cet export à l’import pour laisser Godot les recalculer en mémoire.

## Parcourir le catalogue 3D

Le bouton **Catalogue 3D** liste les GLB des personnages, véhicules,
équipements et décors du catalogue actif. Filtrer la liste par nom puis
double-cliquer sur un résultat. Le visualiseur affiche un GLB à la fois.

Le bouton **Supprimer le GLB** ouvre une confirmation avec le chemin complet. Confirmer efface définitivement le fichier affich? de son emplacement, vide la vue et actualise le catalogue.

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
- The 27-model hooded blade catalogue uses the exact Hooded Infiltrator GLB tested on Convoy Crossing. SHA-256 checks verified the other 26 GLBs against the preceding catalogue. Godot 4.6.3 passed 324 clips, 5,508 poses and 243 action mappings. The geometry audit reports zero structural issues and 12 meshes needing topology follow-up. Four portrait accessories remain missing. See work/tripo-agents/combat-review-twenty-seven-hooded-blades.
- Heavy Breacher has a compact long-prop review variant based on the silhouette in the Arcade portrait. The donor mesh is mounted to the right hand and the muzzle socket uses the same transform. Godot 4.6.3 passed 12 clips, 12 hand close-ups and four native actions on Convoy Crossing. The prop appears only during Shoot among the tested actions. The close-ups still show an open support hand, and the shoulder carry from the portrait remains open. See work/tripo-agents/heavy-breacher-long-prop-review.
- Heavy Breacher has a shoulder-mounted review variant that reuses the drawn prop mesh. The native equipment states alternated between shoulder and hand on Convoy Crossing, with the shoulder copy visible in Walk, CoverStudy and Melee and the hand copy visible in Shoot. Godot 4.6.3 passed 12 clips and 12 walking close-ups. The midpoint shows the prop at the right shoulder, with full-clip clearance and the firing support grip still open. See work/tripo-agents/heavy-breacher-long-prop-review/shoulder.
- The Heavy Breacher shoulder mount failed its geometric clearance check. All 25 sampled poses per clip in Idle, Walk, Run, CoverStudy and Melee had at least one prop edge crossing a body triangle. The asset remains a review candidate pending a mount adjustment. See work/tripo-agents/heavy-breacher-long-prop-review/shoulder/audit-shoulder.log.
- A Heavy Breacher shoulder offset reduced sampled body crossings from 125 poses to eight. Idle, Walk, Run and CoverStudy each had zero crossings in 25 samples. Melee still had eight, and the walking midpoint shows a visible gap at the shoulder. Godot 4.6.3 passed 12 clips, 12 close-ups and the Convoy Crossing equipment visibility test. See work/tripo-agents/heavy-breacher-long-prop-review/shoulder-clear.
- A shallower Heavy Breacher shoulder angle passed the weapon-edge/body-triangle audit at all 125 samples across Idle, Walk, Run, CoverStudy and Melee. Godot 4.6.3 passed 12 clips, 12 close-ups and four Convoy Crossing actions with the equipment visibility switch. The walking midpoint still shows the prop floating away from the shoulder. This variant remains a clearance reference. See work/tripo-agents/heavy-breacher-long-prop-review/shoulder-angle.
- A Heavy Breacher comparison moved the shoulder prop 15 mm lower and 30 mm forward from the prior clear angle. The selected mount had zero crossings across 125 sampled poses. Two lower mounts had 11 and six Melee poses with crossings. Godot 4.6.3 passed 12 clips, 12 close-ups and four Convoy Crossing actions. The walking close-up still shows a gap at the shoulder. See work/tripo-agents/heavy-breacher-long-prop-review/shoulder-seat.
- A rigid Heavy Breacher shoulder bracket bridged the visible walking gap. The prop still passed the 125-pose edge audit, while the bracket crossed body triangles in all 125 samples. Godot 4.6.3 passed model import, close-ups and mission visibility. The bracket remains a rejected comparison variant. See work/tripo-agents/heavy-breacher-long-prop-review/shoulder-bracket.
- A Heavy Breacher mount on the right clavicle brought the prop about 59 mm closer to the shoulder at mid-Walk and passed the body-edge clearance audit across 125 poses. Mounting to the upper arm produced Melee crossings in every tested offset. Godot 4.6.3 passed 12 clips, 12 close-ups and four Convoy Crossing actions. The clavicle mount is the current review candidate. The firing support grip remains open. See work/tripo-agents/heavy-breacher-long-prop-review/shoulder-arm.
- Heavy Breacher resolved a targeted Pistol Shot on Convoy Crossing with the review long prop. The fire effect origin matched the imported WeaponMuzzle projection, the action cost one AP and the target lost four HP. The isolated fixture used a sprite target, so native target-center projection was outside this check. See work/tripo-agents/heavy-breacher-long-prop-review/shoulder-arm/mission/muzzle.
- The 27-model Breacher review catalogue uses the exact Heavy Breacher GLB tested on Convoy Crossing. Godot 4.6.3 passed 324 clips, 5,508 poses and 243 action mappings. With an existing native enemy GLB in a separate fixture, the fire effect matched both the imported muzzle projection and the target body-center projection. The geometry audit flagged 12 meshes for topology follow-up, and three portrait accessories remain missing. See work/tripo-agents/combat-review-twenty-seven-breacher and heavy-breacher-long-prop-review/shoulder-arm/native-target-fixture.
- Trench Sniper has a long-prop review variant mounted to the right hand. Godot 4.6.3 passed 12 clips, 12 close-ups and four native actions on Convoy Crossing. A resolved shot matched the imported muzzle projection and the 3D target body-center projection. The grip and barrel-down carry from the Arcade portrait remain in review. See work/tripo-agents/trench-sniper-equipped-review.
- Trench Sniper has a barrel-down carry trial with mutually exclusive carried and drawn meshes. Godot 4.6.3 passed 12 clips, 12 walking close-ups and four Convoy Crossing actions, including the native shot origin and target check. The carry clearance audit failed. Across 125 poses, two offsets crossed the body in every pose and the best offset in 98 poses. See work/tripo-agents/trench-sniper-equipped-review/lowered.
- Trench Sniper barrel-down carry with a quarter-turn roll and 60 mm lateral offset passed 125 sampled poses without a prop-edge crossing outside the grip-hand region. The 40 and 50 mm offsets had three and one crossing poses. Godot 4.6.3 passed 12 clips, 12 close-ups and four Convoy Crossing actions, including native shot origin and destination. The walking close-up still shows a gap between the hand and prop. See work/tripo-agents/trench-sniper-equipped-review/lowered-clear.
- A Trench Sniper two-bone carry adjustment moved the right hand toward the lowered prop and closed the visible mid-Walk gap. Godot 4.6.3 passed 12 clips and the Convoy Crossing action and shot checks. The geometric audit found body crossings in 91 of 125 poses, so this adjustment stays out of the review catalogue. See work/tripo-agents/trench-sniper-equipped-review/carry-ik.
- The 27-model Trench review catalogue includes the exact barrel-down GLB tested on Convoy Crossing. Godot 4.6.3 passed 324 clips, 5,508 poses and 243 action mappings. SHA-256 verified the other 26 GLBs. Two portrait accessories remain missing and the Trench hand contact remains open. See work/tripo-agents/combat-review-twenty-seven-trench.
- Armored Vanguard has a first long-prop review variant based on the Arcade silhouette. Godot 4.6.3 passed 12 clips, 12 close-ups and four native actions on Convoy Crossing. The shot effect matched the imported muzzle and the native target center. The close-ups show an open support hand. The diagonal carry from the portrait still needs a mount. See work/tripo-agents/armored-vanguard-long-prop-review.
- Armored Vanguard has a diagonal carry review variant. Godot 4.6.3 passed 12 clips, 12 close-ups, carry and draw visibility on four Convoy Crossing actions, and the native shot origin and destination. The prop-edge clearance audit found crossings in three of 125 poses, all in Melee. The close-up still shows an open grip. See work/tripo-agents/armored-vanguard-long-prop-review/diagonal.
- The 27-model Vanguard review catalogue includes the exact diagonal-carry GLB tested on Convoy Crossing. An outward angle cleared all 125 body-edge samples outside the grip-hand region, including Melee. Godot 4.6.3 passed 324 clips, 5,508 poses and 243 action mappings. The Vanguard carry grip is still visibly open and Dreadlock Rifle is the remaining missing portrait accessory. See work/tripo-agents/combat-review-twenty-seven-vanguard and armored-vanguard-long-prop-review/diagonal-clear.
- Dreadlock Rifle has a long-prop review variant with a rigid mesh adapted from the tested Rail Sniper GLB. Godot 4.6.3 passed 12 clips, 12 close-ups and four Convoy Crossing actions, including diagonal carry visibility and a shot from the native muzzle to a 3D target. The two diagonal mounts each had one body-edge crossing pose out of 125, both during Melee. The hand contact remains open. See work/tripo-agents/dreadlock-rifle-long-prop-review.
- The 27-model Dreadlock review catalogue includes the exact GLB tested on Convoy Crossing. Its diagonal carry had zero prop-edge/body-triangle crossings in 125 sampled poses outside the grip-hand region. Godot 4.6.3 passed 324 clips, 5,508 poses and 243 action mappings. Dreadlock grip contact remains visibly open. All 27 animated agents now have a portrait accessory or a documented runtime treatment in the review inventory. Three armor models remain pending. See work/tripo-agents/combat-review-twenty-seven-dreadlock.
- A tactical-distance review used five squads on Convoy Crossing and checked exact native catalogue keys for all 27 animated agents. Godot 4.6.3 captured 189 frames across Idle, Walk, CoverStudy, Shoot, Melee, MedicalAid and PsiCast. Five inspected sheets document silhouette, coat and material observations. See work/tripo-agents/combat-review-twenty-seven-dreadlock/tactical-review.
- A native baseline for the three playable armor variants loaded the existing reference GLBs and passed 21 action mappings in Godot 4.6.3. The prepared pose references passed SHA-256 and upload-size checks. Tripo Studio showed zero available credits, 70 per H3.5 generation and Share Only privacy. The new armor GLBs are pending. See work/tripo-agents/power-armor-references/runtime-baseline.
- A Convoy Crossing material comparison captured 42 tactical frames for Chrome Medic and Cyber Doc across the baseline and two variants. A body base-color factor of 0.75 reduced near-white pixels in all 14 matched pose crops. In MedicalAid, counts fell from 37 to 14 for Chrome Medic and from 572 to 182 for Cyber Doc on the changed-pixel masks. The GLB accessory materials, geometry, skeletons and animations were verified identical. See work/tripo-agents/medic-material-review.
- The 0.75 body base-color variants for Chrome Medic and Cyber Doc passed 28 matched tactical captures on Civic Center. Centered crops exclude neighboring agents from the comparison. Both exact variants also passed the targeted First Aid fixtures on Convoy Crossing, including Cyber Doc tool visibility and the equipped Chrome Medic case. See work/tripo-agents/medic-material-review/civic, cyber-doc-first-aid and chrome-medic-first-aid.
- The 27-model medic albedo review catalogue uses the exact Chrome Medic and Cyber Doc GLBs tested in targeted First Aid. SHA-256 checks verified the other 25 GLBs against the preceding catalogue. Godot 4.6.3 passed 324 clips, 5,508 poses and 243 action mappings. The geometry audit flagged 12 meshes for topology follow-up. See work/tripo-agents/combat-review-twenty-seven-medic-albedo.
- The equipped Hooded Infiltrator still retained the old rear cape weights. Applying the existing surface mask reweighted 1,471 vertices. Side-by-side Godot views show the cape falling behind the character in CoverStudy and MedicalAid. Godot 4.6.3 passed 12 clips and tested both blades as melee-only on Convoy Crossing. See work/tripo-agents/hooded-cape-equipped-review.
- The 27-model cape review catalogue incorporates the exact equipped Hooded Infiltrator GLB tested on Convoy Crossing. Each blade passed the 25-pose edge clearance audit outside the corresponding grip-hand region. Godot 4.6.3 passed 324 clips, 5,508 poses and 243 action mappings. SHA-256 verified the other 26 GLBs. See work/tripo-agents/combat-review-twenty-seven-cape.
- A full Silver Pistol audit inventoried 80 boundary components and sampled 10,880 component poses. A rear-leg weight adjustment reduced peak extension from 20.63 mm to 5.50 mm on the targeted component. The separate front-coat adjustment increased its peak from 23.76 mm to 34.44 mm and was discarded. Godot 4.6.3 passed 12 clips and 54 comparison frames for the rear-leg variant. See work/tripo-agents/silver-pistol-topology-review.
- A second Silver Pistol front-coat weight adjustment reduced peak extension on the targeted component from 23.76 mm to 0.92 mm, with the rear-leg peak still at 5.50 mm. The largest residual across all 80 components was 9.88 mm. Godot 4.6.3 passed 12 clips, 54 comparison frames and the three-agent Convoy Crossing test with Silver Pistol sidearm visibility and muzzle projection. See work/tripo-agents/silver-pistol-topology-review/front-coat.
- The 27-model Silver coat catalogue uses the exact Silver Pistol GLB tested on Convoy Crossing. SHA-256 verified the other 26 GLBs. Godot 4.6.3 passed 324 clips, 5,508 poses and 243 action mappings. Full boundary audits on the next two candidates measured 6.58 mm peak extension for Trench Sniper and 17.73 mm for Holo Hacker. See work/tripo-agents/combat-review-twenty-seven-silver-coat, trench-sniper-boundary-review and holo-hacker-boundary-review.
- A Holo Hacker local weight trial reduced front-pelvis boundary extension from 16.16 to 3.43 mm in Run and collar extension from 16.35 to 15.78 mm in Melee. The rear-pelvis trial increased the global peak and was discarded. The retained review variant passed 12 clips, 72 comparison frames and the strict native PSI tablet visibility and effect test. See work/tripo-agents/holo-hacker-boundary-review.
- A two-vertex Holo Hacker rear-pelvis adjustment evaluated eight animations and reduced the targeted boundary peak from 17.73 to 14.72 mm. The global peak is now 15.78 mm at the collar during Melee. Godot 4.6.3 passed 12 clips, 36 additional comparison poses and the strict PSI tablet test. See work/tripo-agents/holo-hacker-boundary-review/rear-pelvis.
- The 27-model Holo review catalogue incorporates the corrected GLB tested with the tablet in PsiCast on Convoy Crossing. The show/hide comparison found 33 changed pixels near the projected tablet at deployment zoom and 132 at close tactical zoom. Godot 4.6.3 passed 324 clips, 5,508 poses and 243 action mappings. SHA-256 verified the other 26 GLBs. See work/tripo-agents/combat-review-twenty-seven-holo.
- A Rail Sniper coat weight trial reduced the peak boundary extension from 18.94 to 13.53 mm across 11,968 sampled component poses. The largest local increase elsewhere was 1.44 mm. Godot 4.6.3 passed 12 clips and 14 matched tactical frames on Convoy Crossing. See work/tripo-agents/boundary-11_rail_sniper/candidate.
- The 27-model Rail coat catalogue uses the exact Rail Sniper GLB tested with Rail Shot on Convoy Crossing. The effect matched the imported muzzle and native target center, consuming 2 AP and removing 12 HP. Godot 4.6.3 passed 324 clips, 5,508 poses and 243 action mappings. SHA-256 verified the other 26 GLBs. See work/tripo-agents/combat-review-twenty-seven-rail-coat.
- A constrained Neon Blade coat-tail fit reduced the MedicalAid boundary peak from 18.21 to 6.34 mm and the second targeted component from 15.29 mm to no measured positive extension. The largest remaining peak across 84 components is 14.04 mm. Godot 4.6.3 passed 12 clips, 54 comparison frames and eight squad actions on Convoy Crossing. The right blade audit found zero edge crossings over 25 sampled poses outside the grip-hand region. See work/tripo-agents/boundary-01_neon_blade/tail-two-pairs.
- The 27-model Neon coat catalogue uses the exact Neon Blade GLB tested on Convoy Crossing. SHA-256 verified the other 26 GLBs. Godot 4.6.3 passed 324 clips, 5,508 poses and 243 action mappings. A separate Magenta Pistol coat trial reduced its peak sampled extension from 24.97 to 18.73 mm and passed the 12-clip import check. See work/tripo-agents/combat-review-twenty-seven-neon-coat and magenta-pistol-boundary-review.
- A two-vertex collar adjustment on the Magenta Pistol coat candidate lowered the remaining peak boundary extension from 18.73 to 14.19 mm across 7,888 component poses. Godot 4.6.3 passed 12 clips, 54 comparison frames and the three-agent Convoy Crossing test with sidearm visibility and muzzle projection. See work/tripo-agents/magenta-pistol-boundary-review/collar.
- The 27-model Magenta coat catalogue uses the exact Magenta Pistol GLB tested on Convoy Crossing. Godot 4.6.3 passed 324 clips, 5,508 poses and 243 action mappings. SHA-256 verified the other 26 GLBs. A separate Ronin Duelist elbow and coat weight trial reduced peak boundary extension from 22.51 to 7.75 mm and passed 12 clips plus the 25-pose left blade clearance audit. See work/tripo-agents/combat-review-twenty-seven-magenta-coat and boundary-10_ronin_duelist/candidate.
- The Ronin Duelist elbow and coat candidate passed six grip close-ups and eight squad actions on Convoy Crossing, including melee-only blade visibility. A separate two-vertex Psi Doctor collar trial reduced the peak extension from 16.04 to 12.82 mm and passed the 12-clip import check. See work/tripo-agents/boundary-10_ronin_duelist/candidate and boundary-05_psi_doctor/collar.
- The 27-model Ronin and Psi Doctor fit catalogue uses the exact Ronin GLB tested with the left blade on Convoy Crossing and the Psi Doctor GLB tested with the native PSI effect. Godot 4.6.3 passed 324 clips, 5,508 poses and 243 action mappings. SHA-256 verified the other 25 GLBs. A separate Violet Fixer trial reduced the peak boundary extension from 15.79 to 10.96 mm and passed import of 12 clips.
- The 27-model Violet fit catalogue uses the exact Violet Fixer GLB reviewed in 14 matched tactical frames on Civic Center. SHA-256 verified the other 26 GLBs. Godot 4.6.3 passed 324 clips, 5,508 poses and 243 action mappings. The Arcade portrait shows an elongated object beside the right leg, and its exact shape remains ambiguous. The review GLB does not yet include a separate accessory. See work/tripo-agents/combat-review-twenty-seven-violet-fit and boundary-12_violet_fixer/candidate.
- Violet Fixer Arcade atlas frames identify the right-hand prop as a sidearm, lowered in Idle and raised in Fire. The equipped review variant mounts nine sidearm pieces and the muzzle socket to the corrected actor. Godot 4.6.3 passed 12 clips and the three-agent Convoy Crossing test for draw visibility and muzzle projection. The lowered carry and exact hand contact remain open. See work/tripo-agents/violet-fixer-accessory-review.
- A Violet Fixer lowered sidearm trial passed 12 clips, 12 walking close-ups and the Convoy Crossing draw/carry visibility and muzzle checks. Its best fully sampled mount still crossed body triangles in 31 of 125 poses outside the grip-hand region, mostly in Idle. The walking close-up shows the prop near the wrist. The carry mount remains in review. See work/tripo-agents/violet-fixer-accessory-review/lowered.
- Reanchoring the Violet Fixer lowered sidearm to the grip geometry removed the 31 sampled body crossings seen in the prior trial. The revised mount had zero prop-edge crossings across 125 poses outside the grip-hand region. Godot 4.6.3 passed 12 clips, 12 close-ups and the three-agent Convoy Crossing draw and muzzle checks. Exact finger contact remains open. See work/tripo-agents/violet-fixer-accessory-review/carry-grip.

The 27-agent review catalogue now uses the exact Violet Fixer GLB tested with lowered carry and draw in Convoy Crossing. SHA-256 confirms the other 26 GLBs are byte-identical. Godot 4.6.3 checked 324 clips, 5,508 sampled poses and 243 action mappings. The geometry audit found zero structural issues and flagged 12 meshes for topology follow-up. Evidence is under `work/tripo-agents/combat-review-twenty-seven-violet-equipped`. Exact finger contact is still open.

Violet Fixer's grip audit sampled 25 poses per clip across six clips on the exact review GLB. Using the loaded magazine surface as a geometric proxy, lowered Walk kept the thumb within 1.15 mm while the index and middle fingers stayed 15.75–16.02 mm and 23.50–23.60 mm away. The Shoot sample brought the thumb, index and middle finger within 0.19 mm of that surface. These distances guide a separate finger pose for lowered carry. Evidence is under `work/tripo-agents/violet-fixer-accessory-review/carry-grip/finger-contact.json`.

Copying the Shoot finger rotations to lowered carry did not improve the grip. A separate 10.77 mm mount translation brought the Walk index gap to 5.46–5.61 mm and the middle finger gap to 12.78–12.93 mm. No intersections outside the gripping hand were detected across 125 sampled poses. This candidate awaits Godot close-ups and mission review. Evidence is under `work/tripo-agents/violet-fixer-accessory-review/finger-pose`.

Godot 4.6.3 captured 12 close-ups of the shifted Violet Fixer candidate and verified all 12 action selections for the three-agent Convoy Crossing test, including Violet's draw and muzzle. The Walk comparison shows a smaller gap beside the palm, with the fingers still extended. The reviewed candidate and evidence are in `work/tripo-agents/violet-fixer-accessory-review/finger-pose`.

The aligned catalogue uses the exact shifted Violet Fixer GLB tested in Convoy Crossing. SHA-256 confirms that the other 26 GLBs match the previous catalogue. Godot 4.6.3 passed 324 clips, 5,508 sampled poses and 243 action mappings. Geometry audit found zero structural issues and flagged 12 meshes for follow-up. Evidence is under `work/tripo-agents/combat-review-twenty-seven-violet-aligned`. Violet's finger curl still needs work.

The Violet Fixer finger-flexion candidate bends four fingers on the lowered carry clips. The Walk index gap to the magazine surface fell to 2.62 mm, with the middle finger near 13 mm. Godot 4.6.3 captured 12 close-ups. The comparison shows the index bending toward the grip while other fingers remain apart. Evidence is under `work/tripo-agents/violet-fixer-accessory-review/finger-curl`.

The finger-flexion GLB passed the 12 action selections in Convoy Crossing, including Violet's draw and muzzle check. A GLB channel comparison found 12 edited finger rotations in each of Idle, Walk, Run and CoverStudy. The other eight clips, meshes, skin and attachments matched the previous GLB. The tactical contact sheet and channel comparison are under `work/tripo-agents/violet-fixer-accessory-review/finger-curl/evidence`. Full grip contact still requires close-up review.

The 27-agent review catalogue now uses the exact mission-tested Violet Fixer finger-flexion GLB. SHA-256 confirms the other 26 GLBs match the preceding review catalogue. Godot 4.6.3 passed 324 clips, 5,508 sampled poses and 243 action mappings. The geometry audit flagged 12 meshes for topology follow-up. Violet's grip closure remains partial. Evidence is under `work/tripo-agents/combat-review-twenty-seven-violet-curl`.

The full-cycle boundary audit for the current 27-agent review catalogue covered 12 flagged meshes, 903 boundary components and 184,212 component/pose measurements across all 12 clips. The largest sampled edge extensions were 40.287 mm for Hooded Infiltrator and 27.521 mm for Street Medic. These are measurements of edge extension and require localization and visual confirmation. Evidence is under `work/tripo-agents/combat-review-twenty-seven-violet-curl/boundary-audit`.

Targeted skin-weight trials reduced Street Medic's maximum sampled boundary extension from 27.521 to 16.338 mm. Hooded Infiltrator's target boundary dropped from 40.287 to 14.290 mm, with a separate 38.335 mm peak in Death. Godot 4.6.3 passed 24 clips and 408 poses across both variants. Visual and mission review remain open. See `work/tripo-agents/combat-review-twenty-seven-violet-curl/boundary-audit/fit`.

Hooded Infiltrator's shoulder trial reduced the targeted boundary's peak from 38.335 to 1.011 mm. The remaining whole-model peak is 28.210 mm in Death on a separate boundary. Godot 4.6.3 passed all 12 clips and 204 poses. The before/after sheet covers CoverExit, Death and Melee. Evidence is under `work/tripo-agents/combat-review-twenty-seven-violet-curl/boundary-audit/fit/shoulder`.

The further Hooded Infiltrator shoulder correction reduced the remaining whole-model sampled extension from 28.210 to 19.159 mm. Its 12 clips passed 204 pose checks in Godot 4.6.3. The exact candidate passed four action selections on Convoy Crossing, with both blades visible exclusively in Melee. Evidence is under `work/tripo-agents/combat-review-twenty-seven-violet-curl/boundary-audit/fit/shoulder/residual`.

The Street Medic skin-weight candidate passed the native Convoy Crossing first-aid test, including MedicalAid target selection and case visibility. Hooded Infiltrator's exact mission-tested candidate also passed the viewer capture sequence for Shoot, Death and Melee. Evidence is under `work/tripo-agents/combat-review-twenty-seven-violet-curl/boundary-audit/fit`.

Street Medic and Hooded Infiltrator's exact mission-tested GLBs are integrated in the 27-agent review catalogue. Three before/after pose pairs around Street Medic's MedicalAid peak show a comparable game-view silhouette. SHA-256 confirms the other 25 GLBs match the preceding catalogue. Godot 4.6.3 passed 324 clips, 5,508 poses and 243 action mappings. Evidence is under `work/tripo-agents/combat-review-twenty-seven-medic-hooded-fit`.

Further two-vertex weight adjustments on Street Medic and Hooded Infiltrator yielded only 0.002 mm and 0.114 mm reductions in the respective sampled peak extensions. The mission-tested catalogue assets remain the review versions. Trial evidence is under `work/tripo-agents/combat-review-twenty-seven-medic-hooded-fit` in `medic-refine` and `hooded-refine`.

Holo Hacker's left-shoulder weight trial reduced the whole-model sampled extension peak from 15.777 to 14.715 mm. Godot 4.6.3 passed 12 clips and 204 poses. The Run and Melee before/after sheet shows comparable silhouettes at the reviewed scale. The candidate awaits the mission check for tablet visibility. Evidence is under `work/tripo-agents/combat-review-twenty-seven-medic-hooded-fit/holo-refine`.

The Holo Hacker shoulder candidate passed the tablet check on Convoy Crossing in PsiCast. Comparing the tablet shown and hidden found 33 changed pixels at deployment zoom and 132 at close zoom near the projected tablet. The comparison sheet and exact GLB checksum are under `work/tripo-agents/combat-review-twenty-seven-medic-hooded-fit/holo-refine/mission`.

The 27-agent review catalogue integrates the exact Holo Hacker GLB whose tablet was verified on Convoy Crossing. SHA-256 confirms the other 26 GLBs match the preceding catalogue. Godot 4.6.3 passed 324 clips, 5,508 sampled poses and 243 action mappings. The geometry audit flagged 12 meshes for topology follow-up. Evidence is under `work/tripo-agents/combat-review-twenty-seven-holo-shoulder`.

Rail Sniper's right-shoulder trial reduced the whole-model sampled extension peak from 15.393 to 13.531 mm. Godot 4.6.3 passed 12 clips and 204 poses. The Death and Run pose comparisons show comparable silhouettes. Mission verification of the rifle remains open. See `work/tripo-agents/combat-review-twenty-seven-holo-shoulder/rail-refine`.

Rail Sniper's right-shoulder candidate passed Industrial Factory Floor in Godot 4.6.3. The four-agent scenario passed 16 action selections, including Rail Sniper's rifle draw and muzzle projection check. The exact candidate checksum and mission captures are under `work/tripo-agents/combat-review-twenty-seven-holo-shoulder/rail-refine/mission/evidence`.

The 27-agent review catalogue integrates the exact Rail Sniper GLB whose rifle was verified on Industrial Factory Floor. SHA-256 confirms the other 26 GLBs match the preceding catalogue. Godot 4.6.3 passed 324 clips, 5,508 sampled poses and 243 action mappings. The geometry audit flagged 12 meshes for topology follow-up. Evidence is under `work/tripo-agents/combat-review-twenty-seven-rail-shoulder`.

The three playable armour references still decode and match their recorded SHA-256 checksums. Tripo Studio showed a balance of zero, 70 credits per H3.5 generation, and Partage uniquement. The three generations require 210 credits. The current estimate including retopology and rig is 450 credits for the lot. Evidence is under `work/tripo-agents/power-armor-references/live-preflight.csv`.

The further Magenta Pistol collar adjustment reduced the worst sampled edge extension from 14.194 to 14.162 mm across all 12 clips. The two PsiCast endpoint comparisons show no silhouette improvement at the reviewed scale, so the existing mission-tested GLB remains in the catalogue. Evidence is under `work/tripo-agents/combat-review-twenty-seven-rail-shoulder/magenta-refine`.

The current Drone Handler GLB passed native support-drone checks on Convoy Crossing and Civic Center in Godot 4.6.3. Both scenarios exercised the handler's four actions and the existing drone's rotor and targeted support. A specific deployment animation remains open. See `work/tripo-agents/combat-review-twenty-seven-rail-shoulder/drone-support-review`.

The current Psi GLB passed the native PsiCast effect, return to Idle and sidearm visibility checks on Convoy Crossing and Civic Center. The isolated effect harness failed its muzzle projection assertion, so that assertion was verified separately through the full Convoy Crossing mission, which passed all eight Psi and Samurai action selections. Evidence is under `work/tripo-agents/combat-review-twenty-seven-rail-shoulder/psi-exact-review`.

The current Psi firing grip was measured at 25 Shoot samples and inspected from two camera angles in Godot 4.6.3. Against the closed magazine mesh, the largest detected finger penetration was 2.986 mm at the pinky. Thumb penetration reached 0.579 mm. This local test does not cover penetration against the open pistol frame mesh. Evidence is under `work/tripo-agents/combat-review-twenty-seven-rail-shoulder/psi-exact-review/grip`.

A Psi firing-grip candidate adjusts the base rotations of the thumb and pinky during Shoot. Across 25 samples, thumb vertices were clear of the magazine mesh and maximum pinky penetration fell from 2.986 to 1.474 mm. The exact candidate passed 12 clips and 204 poses in Godot 4.6.3. Close-up and mission review remain open. See `work/tripo-agents/combat-review-twenty-seven-rail-shoulder/psi-exact-review/grip`.

The Psi firing-grip candidate passed eight Psi and Samurai action selections on Convoy Crossing, including sidearm visibility and muzzle projection. Six candidate close-ups and the earlier captures show comparable firing poses. A channel comparison confirms that only two finger rotations changed in Shoot. Evidence is under `work/tripo-agents/combat-review-twenty-seven-rail-shoulder/psi-exact-review/grip`.

The 27-agent review catalogue integrates the exact Psi firing-grip GLB tested on Convoy Crossing. SHA-256 confirms the other 26 GLBs match the preceding catalogue. Godot 4.6.3 passed 324 clips, 5,508 sampled poses and 243 action mappings. The geometry audit flagged 12 meshes for topology follow-up. Psi's pinky still overlaps the magazine in the sampled firing pose. Evidence is under `work/tripo-agents/combat-review-twenty-seven-psi-grip`.

Further adjustment of Psi's pinky reduced sampled magazine penetration by 0.075 mm, so the mission-tested grip remains in the catalogue. Samurai's current GLB was reviewed in 12 Godot close-ups across Shoot and Melee. The firing audit found up to 3.684 mm of middle-finger penetration into the closed magazine mesh. The Melee close-up shows the fingers still open around the katana handle. Evidence is under `work/tripo-agents/combat-review-twenty-seven-psi-grip` in `psi-pinky` and `samurai-grip`.

A Samurai Melee candidate curls four fingers toward the katana handle. Over 25 sampled poses, the worst 15th-percentile surface gap fell from 13.415 to 1.609 mm for the index and from 21.180 to 0.680 mm for the middle finger. Godot 4.6.3 passed 12 clips and 204 poses. The unsigned distance measures proximity only. Intersections and visual review remain open. See `work/tripo-agents/combat-review-twenty-seven-psi-grip/samurai-grip`.

The first Samurai katana grip trial closed the hand visibly but increased overlap with a convex proxy of the handle. A clearance-aware trial removed the sampled index overlap above 0.1 mm, with 5.524 mm remaining at the thumb against the proxy. The second trial passed 12 clips and 204 poses in Godot 4.6.3. See `work/tripo-agents/combat-review-twenty-seven-psi-grip/samurai-grip`.

The Samurai katana grip candidate clears both thumb and index in the sampled convex handle proxy. It passed 12 clips and 204 poses and all eight Psi and Samurai action selections on Convoy Crossing. The close-ups show a more closed hand. The middle finger still overlaps the proxy by up to 2.859 mm. Evidence is under `work/tripo-agents/combat-review-twenty-seven-psi-grip/samurai-grip`.

The 27-agent review catalogue integrates the exact Samurai katana-grip GLB tested on Convoy Crossing. SHA-256 confirms the other 26 GLBs match the preceding catalogue. Godot 4.6.3 passed 324 clips, 5,508 sampled poses and 243 action mappings. The geometry audit flagged 12 meshes for topology follow-up. Middle- and ring-finger overlaps remain on the katana handle proxy. Evidence is under `work/tripo-agents/combat-review-twenty-seven-samurai-grip`.

The Samurai firing-grip candidate clears the index from the sampled magazine volume, with maximum middle-finger penetration reduced to 2.679 mm and ring-finger penetration to 1.212 mm. It passed 12 clips, 204 poses and eight action selections in Convoy Crossing. Close-ups still show an awkward angle between the palm and pistol. Evidence is under `work/tripo-agents/combat-review-twenty-seven-samurai-grip/samurai-shoot`.

Eight Samurai pistol roll offsets were tested around a fixed muzzle point. A 4-degree roll combined with pinky realignment reduced maximum sampled magazine penetration to 0.932 mm. Six Godot close-ups confirmed the weapon loads and remains visible, but the pistol still sits awkwardly in the palm. The candidate remains under review in `work/tripo-agents/combat-review-twenty-seven-samurai-grip/samurai-shoot/roll/4`.

The Samurai Shoot wrist correction rolls the hand around the barrel axis, keeping the barrel direction while moving the muzzle by up to 39.934 mm. The tested pistol appears more upright, and the sampled magazine penetration remains 0.932 mm. Godot 4.6.3 passed 12 clips, 204 poses and eight Convoy Crossing action selections, including native muzzle projection. Evidence is under `work/tripo-agents/combat-review-twenty-seven-samurai-grip/samurai-shoot/wrist`.

The 27-agent review catalogue integrates the exact Samurai upright firing-pose GLB tested on Convoy Crossing. SHA-256 confirms the other 26 GLBs match the preceding catalogue. Godot 4.6.3 passed 324 clips, 5,508 sampled poses and 243 action mappings. The geometry audit flagged 12 meshes for topology follow-up. Evidence is under `work/tripo-agents/combat-review-twenty-seven-samurai-wrist`.

Further Samurai katana grip trials reduced the middle-finger overlap with the convex handle proxy, but increased ring-finger overlap and the number of enclosed vertices. The catalogue retains the mission-tested grip. Evidence is under `work/tripo-agents/combat-review-twenty-seven-samurai-wrist/katana-refine`.

Hooded Psion's Arcade atlas shows a short pistol in Idle, Fire, Melee and Psi. The current review GLB passed native PsiCast tests on Convoy Crossing and Civic Center. A separate drawn-pistol candidate with nine pieces and a muzzle socket passed 12 clips and 204 poses. Lowered carry and mission checks remain open. Evidence is under `work/tripo-agents/combat-review-twenty-seven-samurai-wrist/hooded-psion-review`.

Hooded Psion's lowered sidearm candidate passed a 150-pose clearance audit outside the gripping hand and the native Shoot/PsiCast visibility transition on the Convoy Crossing map. Godot 4.6.3 passed 12 clips and 204 poses. The full mission muzzle check and close-up grip review remain open. See `work/tripo-agents/combat-review-twenty-seven-samurai-wrist/hooded-psion-review/lowered`.

Hooded Psion's exact lowered-sidearm candidate passed 12 Convoy Crossing action selections, including draw visibility and muzzle projection. Godot 4.6.3 captured 12 Walk close-ups. The pistol is partly obscured by the coat from the reviewed angle, and precise finger contact remains open. See `work/tripo-agents/combat-review-twenty-seven-samurai-wrist/hooded-psion-review/lowered`.

The 27-agent review catalogue integrates the exact Hooded Psion sidearm GLB tested on Convoy Crossing. SHA-256 confirms the other 26 GLBs match the preceding catalogue. Godot 4.6.3 passed 324 clips, 5,508 sampled poses and 243 action mappings. The geometry audit flagged 12 meshes for topology follow-up. Evidence is under `work/tripo-agents/combat-review-twenty-seven-psion-sidearm`.

The Hooded Psion grip audit covered 175 poses across seven clips. The lowered pose shows thumb overlap with the magazine and an open grip. Shoot trials reduced middle-finger penetration, but increased the thumb peak, so the mission-tested version remains in the catalogue. Evidence is under `work/tripo-agents/combat-review-twenty-seven-psion-sidearm/grip-audit`.

The Hooded Psion lowered-sidearm translation trial cleared thumb overlap at full offset but caused eight sampled Melee intersections outside the gripping hand. The half-offset candidate retains zero external intersections across 150 poses and reduces peak lowered thumb penetration to 3.009 mm. Close-up and mission review remain open. See `work/tripo-agents/combat-review-twenty-seven-psion-sidearm/grip-audit`.

Hooded Psion's half-offset sidearm candidate passed 12 Convoy Crossing action selections, including draw visibility and muzzle projection. Twelve Walk close-ups show the pistol nearer the hand while the fingers remain partly open. Evidence is under `work/tripo-agents/combat-review-twenty-seven-psion-sidearm/grip-audit`.

The 27-agent review catalogue integrates the exact Hooded Psion adjusted carry GLB tested on Convoy Crossing. SHA-256 confirms the other 26 GLBs match the preceding catalogue. Godot 4.6.3 passed 324 clips, 5,508 sampled poses and 243 action mappings. The geometry audit flagged 12 meshes for topology follow-up. Evidence is under `work/tripo-agents/combat-review-twenty-seven-psion-carry`.

Hooded Psion's directed Walk grip trial reduced the worst nearest index-to-magazine gap from 7.149 to 1.148 mm and the middle-finger gap from 25.405 to 14.559 mm. Neither of these fingers entered the magazine in 25 sampled Walk poses. The six-clip audit found zero intersections outside the carrying hand over 150 poses. Close-ups still show a partial grip. See `work/tripo-agents/combat-review-twenty-seven-psion-carry/grip-curl`.

The directed walking grip for Hooded Psion passed 12 clips, 204 poses and 12 Convoy Crossing action selections, including sidearm draw and muzzle projection. Only four finger rotation channels in Walk differ from the prior GLB. The grip at the middle finger remains partial. See `work/tripo-agents/combat-review-twenty-seven-psion-carry/grip-curl`.

The 27-agent review catalogue integrates the exact Hooded Psion walking-grip GLB tested on Convoy Crossing. SHA-256 confirms the other 26 GLBs match the preceding catalogue. Godot 4.6.3 passed 324 clips, 5,508 sampled poses and 243 action mappings. The geometry audit flagged 12 meshes for topology follow-up. Evidence is under `work/tripo-agents/combat-review-twenty-seven-psion-walk-grip`.

The current review catalogue was captured at tactical camera distance on Convoy Crossing and Civic Center. Godot 4.6.3 verified six exact agent IDs and captured 84 frames across seven clips. Holo Hacker's tablet and Samurai's katana read on both maps. Street Medic's coat and Psi's magenta finish are prominent, while the lowered pistols read less clearly. See `work/tripo-agents/combat-review-twenty-seven-psion-walk-grip/tactical-current`.

Street Medic and Psi body material trials were compared with the Arcade portraits and 28 Godot captures across Convoy Crossing and Civic Center. The diffuse factors moderated Street Medic's coat highlights and shifted Psi toward the darker reference violet. The exact modified GLBs await first-aid and PSI effect checks in mission. Evidence is under `work/tripo-agents/combat-review-twenty-seven-psion-walk-grip/palette-review`.

The 27-agent review catalogue integrates the adjusted Street Medic and Psi body palettes after native verification. Street Medic passed targeted First Aid and case visibility on Convoy Crossing. Psi passed the PSI effect and sidearm visibility checks on Convoy Crossing and Civic Center. Godot 4.6.3 passed 324 clips, 5,508 sampled poses and 243 action mappings on the new catalogue. Evidence is under `work/tripo-agents/combat-review-twenty-seven-palette`.

Street Medic's Arcade atlas shows a left-hand tablet during Idle and movement, a sidearm during cover and fire, and a separate treatment effect. A tablet candidate attaches to the left hand and uses GLB scale tracks for Idle, Walk and Run. Godot 4.6.3 passed 12 clips and 204 poses. Visibility, contact and the separate medical case remain to be verified together in mission. See `work/tripo-agents/combat-review-twenty-seven-palette/street-tablet`.

Street Medic's tablet now uses native EquipmentCarry action visibility. Godot 4.6.3 verified tablet visibility in Idle and Walk, hiding it during cover, fire and targeted First Aid, with the case visible only during First Aid. The initial GLB scale-track trial failed on return to Idle. The tracked `carry_equipment_visibility.gd` regression and the exact GLB mission evidence are available under `work/tripo-agents/combat-review-twenty-seven-palette/street-tablet`.

Street Medic's tablet close-ups revealed hand and coat intersections. A 75-pose box-clearance audit across Idle, Walk and Run found that lifting the tablet by up to 32 mm was insufficient. The tablet remains a mission-tested visibility prototype pending a new attachment position and pose review. See `work/tripo-agents/combat-review-twenty-seven-palette/street-tablet`.

Street Medic's tablet reseating trial reduced the maximum intersecting body edges to 8 in Idle, 22 in Walk and 6 in Run, but the Walk close-up shows the tablet sitting beside the wrist. The candidate remains outside the review catalogue. Evidence is under `work/tripo-agents/combat-review-twenty-seven-palette/street-tablet/reseat`.

Street Medic's outward forearm trial moved the tablet away from the torso in the reviewed Walk close-up. The box audit still detected crossings in all 25 samples of each carry clip. Maximum crossing edges were 289 in Idle, 91 in Walk and 100 in Run. This candidate remains outside the review catalogue. See `work/tripo-agents/combat-review-twenty-seven-palette/street-tablet/outward`.

The later Street Medic tablet fit keeps the case beside the palm. Across 75 sampled poses, intersections outside the carrying hand occurred in one Walk pose and zero Idle or Run poses. The exact GLB passed tablet and case visibility and targeted First Aid on Convoy Crossing. See `work/tripo-agents/combat-review-twenty-seven-palette/street-tablet/outward/reseat`.

The 27-agent review catalogue integrates the exact Street Medic GLB whose tablet and targeted First Aid were verified on Convoy Crossing. SHA-256 confirms the other 26 GLBs match the preceding catalogue. Godot 4.6.3 passed 324 clips, 5,508 sampled poses, 243 action mappings and the carry-visibility regression. Evidence is under `work/tripo-agents/combat-review-twenty-seven-street-tablet`.

Street Medic's sidearm candidate uses the EquipmentDrawnInCover marker to keep drawn equipment visible in cover as well as during firing. The native regression verifies default cover visibility for unmarked actors and the marked exception. Convoy Crossing verified tablet carry, pistol visibility and muzzle projection, and targeted First Aid with the medical case. Close-up hand contact remains open. See `work/tripo-agents/combat-review-twenty-seven-street-tablet/sidearm`.

Street Medic sidearm review sampled CoverStudy and Shoot at 25%, 50%, and 75% from both sides of the right hand in Godot 4.8. The nine sidearm pieces rendered in both clips. At mid-clip the sidearm crosses the coat in CoverStudy and sits too high in the fingers during Shoot. The candidate remains under review pending a cover pose and palm fit correction.

A 180-degree roll and a 10 mm shift toward the wrist improved the sidearm fit during Shoot. Rotating the right upper arm by +30 degrees in CoverStudy moved the sidearm toward the coat's outer edge in the three inspected frames. Godot 4.8 captured all 12 views for each candidate. Full-clip intersection checks, cover transitions, and gameplay verification remain open.

Convoy Crossing verified the CoverStudy arm adjustment with the native renderer, including the switch between tablet, pistol and medical case, the muzzle projection, and targeted First Aid. Separate CoverEnter and CoverExit captures compared the original transitions with two smooth arm rotation ramps. The faster ramp improved clearance near the covered pose. The coat still partially hides the sidearm at mid-transition, so the transition candidate remains under review.

A 25-degree outward forearm adjustment at the middle of CoverEnter and CoverExit kept the sidearm visible in all six inspected exterior views. The adjustment tapers to zero at both clip endpoints. The exact candidate passed Convoy Crossing in Godot 4.8. Continuous clearance and gameplay-distance artistic review remain open.

A 49-pose-per-clip mesh audit compared the original sidearm candidate with the forearm adjustment. Poses with pistol edges crossing skin outside either hand changed from 23 to 37 in CoverEnter, 49 to 22 in CoverStudy, 24 to 36 in CoverExit, and stayed at zero in Shoot. The geometry gate remains open for all three cover clips.

The regional clearance audit attributes most remaining sidearm contacts to surfaces weighted to the right thigh and hips. An earlier forearm adjustment combined with a 42-degree upper-arm rotation reduced intersecting poses outside the hands to 17 in CoverEnter, zero in CoverStudy, 15 in CoverExit, and zero in Shoot, out of 49 each. The transition geometry and native mission review of this candidate remain open.

Holding the outward forearm angle at the standing endpoints of CoverEnter and CoverExit cleared pistol crossings outside the hands in all 97 samples per clip across both transitions, CoverStudy, and Shoot. The same GLB passed Convoy Crossing. It is included in the 27-model sidearm review catalogue, which passed 324 clips and 5,508 sampled poses. The transition clips were reviewed in the model viewer. Native sequencing of those two clips remains unverified.

The consolidated sidearm review catalogue passed structural geometry checks for all 27 GLBs. Twelve skinned meshes remain flagged for topology review. The separate Street Medic pistol check verified nine pieces and 1,236 triangles with valid UVs and indices and zero degenerate triangles. The muzzle and cover marker are attached to the right hand.

Boundary motion was sampled across all 12 clips for both Silver Pistol and Trench Sniper. Silver Pistol's local hem reweighting reduced the maximum measured boundary extension from 9.879 mm to 9.049 mm and the number of edges above 6 mm from seven to five. The candidate passed the 204-pose Godot cycle check. Visual and mission review remain open.

The Silver Pistol hem candidate passed the native Convoy Crossing sidearm scenario. Its 36 before-and-after frame pairs had identical pixels at the standard viewer framing. The exact mission GLB is in the Silver Hem review catalogue, which passed 324 clips and 5,508 sampled poses. Close shoulder review and the Trench Sniper folds remain open.

Close views of Silver Pistol and Trench Sniper covered the shoulder and coat poses flagged in the boundary audit. A local Trench Sniper pocket adjustment reduced the worst boundary extension from 6.582 mm to 5.508 mm across 396 sampled poses and passed the Godot cycle check. The rear coat patches remain visible in the close comparison. Their cause and the candidate's mission validation remain open.

Trench Sniper's rear coat patches align with back-facing cloth in the face-orientation captures during Run and CoverExit. They are nearly absent in Idle. Culling alone exposes the geometry beneath the coat. The pocket-adjusted GLB passed four native Convoy Crossing actions, and the coat deformation remains open.

Trench Sniper's rear coat reweighting reduced back-facing pixels in eight matched diagnostic captures from 51,487 to 5,723. The 396-pose boundary audit still peaks at 5.508 mm. The exact GLB passed Convoy Crossing and is in the Trench Coat review catalogue. The 27-model catalogue passed 324 clips and 5,508 sampled poses. Residual coat patches remain visible in close views.

The Trench Coat review catalogue's twelve flagged meshes were sampled across 396 poses each. Hooded Infiltrator had the largest measured boundary extension. A local shoulder and waist candidate reduced that peak from 19.375 mm to 14.290 mm, passed the Godot cycle check, and was compared in sixteen close views. Mission validation remains open.

The exact Hooded Infiltrator shoulder and waist candidate passed four actions in Convoy Crossing with both blades visible only during melee. A 49-pose blade edge audit found zero crossings outside the hands. The Hooded Fold review catalogue passed 324 clips and 5,508 sampled poses. Fine finger contact remains open.

Street Medic and Psi Doctor seam adjustments reduced peak measured edge extension from 16.339 to 9.802 mm and from 15.004 to 8.335 mm, respectively. The exact GLBs passed native First Aid and PsiCast checks and are included in the Medic Seams review catalogue. The 27-model catalogue passed 324 clips and 5,508 sampled poses.

A torso-only Neon Blade candidate reduced the measured peak boundary extension from 14.043 mm to 13.355 mm across 396 sampled poses and passed the Godot cycle check. The broader torso and hip adjustment increased extension during MedicalAid and was rejected. Close visual and mission checks remain open for the torso-only candidate.

The Neon Blade torso candidate passed Convoy Crossing alongside Street Medic. Its blade was visible only during melee, and a 49-pose blade edge audit found zero crossings outside the hands. The exact candidate is in the Neon Torso review catalogue, which passed 324 clips and 5,508 sampled poses. Fine finger contact remains open.

Magenta Pistol's collar adjustment reduced the measured peak boundary extension from 14.194 to 9.176 mm and passed the native Convoy Crossing sidearm check. The exact GLB is in the Magenta Collar review catalogue, which passed 324 clips and 5,508 sampled poses. Two Holo Hacker trials increased deformation; the catalogue still uses the previous reviewed Holo Hacker GLB.

Holo Hacker's connectivity-limited seam adjustment reduced peak boundary extension from 14.715 to 12.989 mm across 396 poses. The exact GLB passed the native tablet and PsiCast checks and is in the Holo Seam review catalogue. All 27 catalogue models passed the 324-clip, 5,508-pose Godot cycle check.

Rail Sniper and Violet Fixer connected seam adjustments reduced peak measured edge extension from 13.541 to 9.219 mm and from 10.956 to 7.537 mm, respectively. Their exact GLBs passed native sidearm or rifle visibility and muzzle checks in Convoy Crossing and Industrial Factory Floor. The combined review catalogue passed 324 clips and 5,508 sampled poses. Fine hand contact remains open.

Ronin Duelist's connected shoulder seam adjustment reduced peak measured edge extension from 8.868 to 7.117 mm. The exact GLB passed Convoy Crossing with the blade visible only during melee. The 27-model Ronin Seam review catalogue passed 324 clips and 5,508 sampled poses. Fine weapon contact remains open.

Ronin Duelist's left-hand mount adjustment reduced the worst sampled nearest-finger distance to the hilt from 7.635 to 2.302 mm. Across 49 melee poses, no sampled finger vertex penetrated the closed guard and no blade edge crossed the character mesh outside the hands. The hilt surface is open and its distances are unsigned. The exact GLB passed Convoy Crossing and the Ronin Grip catalogue passed 324 clips and 5,508 sampled poses.

A bidirectional surface check found more finger and hilt crossings in the consolidated Ronin grip than in the older mount, despite its shorter unsigned finger distances. A 125-offset sweep found a candidate with fewer crossings than either mount, but a larger thumb gap. The candidate remains under review for finger articulation and visual fit.

A six-degree proximal thumb rotation brought Ronin Duelist's sampled thumb-to-hilt gap from 5.672 mm to 0.774 mm without increasing the 49-pose surface crossing counts. Mid-melee showed zero thumb crossings, with intersections still present on the other fingers. The candidate passed the viewer cycle check and remains under review.

Ronin Duelist's combined finger adjustment kept sampled nearest-hilt gaps below 0.8 mm for all five fingers across 49 melee poses. Hilt and finger crossing counts fell from 156/49 in the prior review catalogue to 68/23, with no sampled crossings outside the hands. The exact GLB passed Convoy Crossing and is in the Ronin Fingers review catalogue. Remaining hilt intersections are open.

Neon Blade's adjusted right-hand mount and thumb pose reduced the measured hilt crossing counts from 247/179 to 79/49 across 49 melee poses. Each sampled finger came within 0.674 mm of the hilt, with no sampled crossings outside the hands. The exact GLB passed Convoy Crossing and is included in the Neon Grip review catalogue. Remaining hilt intersections are open.

Hooded Infiltrator's two blade mounts were adjusted independently. The paired GLB passed Convoy Crossing with both blades visible only during melee. Across 49 sampled poses, neither guard showed sampled finger penetration and no blade edge crossed the character mesh outside the hands. The exact candidate is in the Hooded Grips review catalogue, which passed 324 clips and 5,508 sampled poses. Residual hilt crossings remain open.

Twin Blade Adept's paired mount and index adjustments reduced the sampled index gaps from 8.665 to 2.263 mm on the left and from 7.352 to 1.409 mm on the right. The exact GLB passed Convoy Crossing with both blades visible only during melee. The Twin Grips review catalogue passed 324 clips and 5,508 sampled poses. Residual little-finger gaps and hilt crossings remain open.

Twin Blade Adept's little-finger trial shortened both measured hilt gaps and passed Convoy Crossing. It increased hilt-to-finger crossings by seven on each side, so the trial remains a comparison candidate. The existing Twin Grips review catalogue retains the lower-crossing mount.

Twin Blade Adept's support-hand trial reduced the peak sampled finger-to-magazine gap from 30.897 to 17.266 mm across 41 Shoot poses and removed sampled penetration of the magazine. Only the Shoot left-hand animation tracks changed. The trial passed the Godot cycle check and Convoy Crossing. The support fingers remain open in close views, so the trial remains a comparison candidate.

Twin Blade Adept's support-hand finger trial reduced the mean sampled finger-to-magazine distance from 5.997 to 4.333 mm compared with the wrist-adjusted candidate. The peak measured gap remains 15.943 mm and peak magazine penetration was 0.090 mm. Only ten left-finger rotation tracks in Shoot changed relative to that candidate. The exact GLB passed Convoy Crossing and remains under review for visible support-hand contact.

A timed support-wrist translation reduced Twin Blade Adept's peak sampled Shoot gap from 15.943 to 12.163 mm and mean gap from 4.333 to 3.777 mm. Peak magazine penetration increased to 0.354 mm. The exact candidate passed Convoy Crossing. The close views still show an open grip, so it remains a comparison candidate.

Twin Blade Adept's right-hand Shoot audit now measures the closed magazine, receiver, and trigger surfaces separately. The full finger trial reduced the index-to-trigger gap from 4.910 to 0.645 mm while increasing penetration into the magazine and receiver. Both right-hand trials remain comparison candidates.

Twin Blade Adept's five-degree sidearm roll preserved the muzzle position and bore direction. With a retimed support wrist, the largest sampled support gap was 10.557 mm and magazine penetration was 0.010 mm. Convoy Crossing verified all nine drawn pieces and a finite muzzle projection. The close views still show an open grip, so this remains a comparison candidate.

Power Armor has a new Tripo Smart Mesh source from the no-credit P2.0 trial. Godot loaded the 10,785-triangle GLB and rendered four views of the T-pose. Texture, skeleton, animations, and mission validation remain open. The two remaining Power Armor variants are still pending generation.

The new Tripo Power Armor mesh has a local Blender rig candidate with 65 bones and weights on all 5,425 source vertices. The Rigify library supplied 12 clips. Godot passed 204 sampled poses and rendered 63 action frames for review. Texture and native mission validation remain open.

The Tripo Power Armor candidate now has an embedded 2048×1024 reference-based texture atlas. The UV split preserves the 10,785 triangles and the rig. Godot passed 12 clips and 204 sampled poses, and the native catalogue regression passed all seven armor actions. Projection seams and full mission review remain open.

The textured Power Armor candidate passed three native actions in Convoy Crossing on Godot 4.8. Walk followed a two-cell route for 2 AP, Rifle Burst dealt 7 damage for 1 AP, and Servo Punch dealt 9 damage for 1 AP. Tactical and close captures cover the attack poses. The local texture and rig still need final artistic acceptance.

Power Armor's texture projection preserves position, normal, joint indices and weights on all 32,355 triangle corners. The audit found normalized skin weights, 65 joints and the same 12 animation definitions. Each thumb has weighted geometry on its three articulated joints. Grip clearance still requires a visual check with an attached weapon.

In Convoy Crossing, a temporary BoneAttachment3D followed Power Armor's right hand over 20 Shoot samples. Rifle Burst passed for 1 AP and 7 damage. The candidate still needs a visible rifle and the native WeaponMuzzle attachment before grip and projectile origin can be approved.

A Convoy Crossing trial mounted the catalogue Rook carbine on Power Armor's right hand. Rifle Burst used a finite native muzzle projection and resolved for 1 AP and 7 damage. The mount remains a mission fixture pending a close-up grip check and GLB integration.

The Power Armor Rook candidate embeds its carbine and WeaponMuzzle under the right-hand joint. Godot discovered the muzzle without a fixture override and Convoy Crossing passed Rifle Burst with a finite muzzle projection, 1 AP and 7 damage. The armor geometry, weights and animation definitions match the unarmed candidate. Grip clearance remains open.

The equipped Power Armor candidate passed Walk, Rifle Burst and Servo Punch in Convoy Crossing. The Rook was hidden during the two-cell Walk and Servo Punch, and visible during Rifle Burst. Only the shot exposed a finite muzzle projection in these tests.

Six close-up views of Power Armor's Shoot clip show that the mounted Rook still needs work. Its dark, fragmented silhouette obscures the grip and its upper section crosses the visor in one view. Lowering metalness to 0.20 brightened some panels but did not fix the silhouette or make contact verifiable. The finish trial remains separate from the equipped candidate.

The Rook comparison found identical donor and embedded mesh data. Both have 1,054 triangles and 1,150 boundary edges after positional welding. A double-sided neutral material still shows the gaps in Godot, so the donor mesh needs repair or replacement before grip acceptance.

The runtime catalogue scan found eleven named rifle meshes across three distinct topology profiles. All have open boundaries. A local Rook hole-fill added 179 faces and left 696 boundary edges, so that repair is unsuitable for grip clearance testing.

The Rook voxel-remesh trial produced two closed components with no boundary edges. Godot rendered six close-ups. The gaps are gone, but the 44,070-triangle preview is untextured and still overlaps the visor in one view. It remains a repair reference.

The lighter Rook repair has 8,120 triangles and one closed component. Six Godot close-ups confirmed a continuous silhouette. The coarser reconstruction thickens the weapon and still covers part of the visor from one angle, so this version remains a comparison candidate.

A Godot preview rotated the lightweight Rook and its muzzle together to aim forward. The visor is clear in the inspected 35 percent Shoot frame. The bulky neutral mesh still obscures hand contact, so the orientation remains a preview.

The corrected Rook orientation and muzzle are now embedded in the lightweight comparison GLB. The two 35 percent shots match the Godot preview, and Convoy Crossing passed Walk, Rifle Burst and Servo Punch. The weapon still requires a finished surface and a verified grip.

The Rook finish trial transfers the donor texture into 4,062 vertex colors on the repaired carbine. Godot rendered the colors in six close-ups. The result retains a bright yellow mark at the muzzle and loses fine surface detail, so it remains a comparison candidate.

The cleaned Rook finish replaces the baked yellow flare across 269 vertices. The flare no longer appears in the inspected close-up. The same GLB passed Walk, Rifle Burst and Servo Punch in Convoy Crossing, and the armor skin audit passed. Grip clearance remains open.

The cleaned Rook grip audit sampled 41 Shoot poses. Index-joint centers from both hands enter the repaired carbine volume in 40 samples, while the sampled thumb-joint centers stay outside. These measurements locate a grip issue and do not measure skinned finger-surface clearance.

The Rook grip study screened 125 local translations and retested the eight best on all 41 Shoot samples. A translation removed the sampled joint penetrations but increased mean fingertip clearance from 0.0190 to 0.0332 local units. The next grip correction needs finger posing as well as weapon placement.

The Rook finger study tested 12 bilateral index poses. The embedded Shoot-only trial reduced the deepest sampled joint penetration from 0.0300 to 0.0062 local units and the number of penetrating samples from 200 to 40. Index-tip clearance increased and the glove surface still needs review.

The GLB with adjusted index tracks passed Walk, Rifle Burst and Servo Punch in Convoy Crossing. The before-and-after close-ups at 15, 35 and 60 percent of Shoot show that the carbine still obscures portions of the gloves, so the visual grip remains open.

The glove audit found that all eight Index joints have zero assigned skin weight. The Shoot index adjustment moves the sampled joints without deforming the gloves. Its lower joint penetration therefore does not demonstrate a grip improvement. The index regions need skin weights before pose correction can be evaluated visually.

A conservative index reweighting trial reached only two vertices per glove, both on the proximal segment. The normalized weights pass, but the result is too sparse to articulate the indices. The next revision needs a closer fit between the index bone chains and the glove geometry.

The glove bind-pose review compared three index-chain offsets in orthographic projections. The selected geometric trial found 23, 6 and 18 eligible vertices across the three segments on each hand. The offset still needs to be applied to the rig and checked in motion.

The index rebind trial gives each glove 41 vertices influenced by the three index segments. Godot can now sample the deformed glove surface. The first 41-pose check still finds index and thumb vertices entering the Rook mesh, so the rig correction enables measurement while grip placement remains open.

The fitted Rook offset moves the weapon and muzzle together. After native reimport, none of the sampled index and thumb vertices entered the weapon by more than 0.0001 local units over 41 Shoot poses. Six close-ups were rendered. Full-hand contact and mission regression remain open for this GLB.

The offset Rook candidate passed Walk, Rifle Burst and Servo Punch in Convoy Crossing. Among ten sampled finger regions over 41 poses, only the right pinky crossed the collision threshold. It entered the carbine on 40 poses, with a deepest sample of 0.0133 local units.

Twelve right-pinky pose trials reduced peak Rook penetration at best from 0.0133 to 0.0117 local units. The number of penetrating samples stayed at 280 in that trial. The tested rotations are comparison evidence and leave the grip unresolved.

Fitting the Rook against all ten finger regions reduced peak right-pinky penetration from 0.013286 to 0.000316 local units in the reimported GLB. The other nine regions had zero measured penetration. Thirty small pinky contacts and visual and mission checks remain open.

The all-finger Rook fit passed Walk, Rifle Burst and Servo Punch in Convoy Crossing. Rifle Burst used the revised muzzle projection. Six close-ups confirm the visible grasp still reads poorly against the carbine's very dark finish, so artistic acceptance remains open.

The gunmetal finish brightens the Rook's darkest panels through vertex color only. In the inspected close-up, median luminance of the sampled panel rose from 0 to about 10 out of 255. The finish remains dark and the close-up grip still needs artistic review.

The gunmetal GLB passed Walk, Rifle Burst and Servo Punch in Convoy Crossing. Tripo Studio showed 0 credits in the authorized account, with Smart Mesh P1.0 at 35 credits. Heavy and Aegis generation remains blocked by the available balance.

The three adjacent Smart Mesh results in the Tripo workspace share the original green Power Armor source image. They are alternate meshes for the standard armor. Heavy and Aegis still require their own generations.

The exact gunmetal Power Armor GLB passed the catalogue cycle test with 12 clips, 204 pose samples, 65 bones and one attachment. It also passed all seven armor actions in the native portable catalogue regression. These results cover the equipped candidate.

The current Power Armor review candidate is the gunmetal GLB with SHA-256 590BA7DBFE2B0BCB5F16E588C51AD96EBD0ECCA7A1E69EE6325AB4E274DE6B07. Its cycle, native catalogue, and Convoy Crossing evidence is recorded in the progress register. Heavy and Aegis source images match their recorded checksums and await a Tripo balance sufficient to generate them.

Heavy Power Armor now has its own Smart Mesh P1.0 GLB generated from the orange armor reference. Godot loaded the source and the textured comparison candidate. Local atlas projection preserved 4,958 triangles and gives the armor its orange plates and cyan visor. Rig and mission tests are pending.

Heavy Power Armor now has a local 65-bone rig and 12 retargeted clips. Godot evaluated 204 sampled poses. Blender's bone-heat pass left 292 vertices without weights, so the trial transfers weights from nearby vertices for those points. Deformation and mission checks remain open.

Heavy Power Armor's source mesh and rigged armor mesh passed the welded topology audit with zero open edges, non-manifold edges, loose edges or degenerate faces. Godot rendered 63 frames across seven actions. Mission behavior and close-up deformation still require review.

Heavy Power Armor loaded its exact candidate GLB in Convoy Crossing. Walk interpolated over two cells for 2 AP, Minigun Spray used Shoot and dealt 9 damage for 2 AP, and Rocket Volley dealt 10 damage for 2 AP. The rocket test verifies the area-action rules. Visible hardpoints and their launch origins are still open.

Heavy Power Armor's shoulder candidate assigns 176 previously unweighted plate vertices to the adjacent shoulder and arm bones. The nearest-vertex fallback drops from 292 to 116 vertices. Godot passed the 12 clips and 204 sampled poses. Close-up and mission comparison remain open.

Aegis now has a distinct Tripo Smart Mesh P1.0 GLB generated from its bronze and graphite reference. The local atlas candidate preserves all 4,882 triangles and rendered four native views in Godot. Rigging, shield attachment, and mission verification remain open.

The Aegis local rig trial weights all 3,625 textured vertices and passed 12 clips across 204 pose samples in Godot. The source topology audit found two open edges and fourteen edges shared by more than two faces. Topology repair, deformation review, and shield verification remain open.

The Aegis repair removes 18 triangles around the two shoulder junctions and retains the existing vertex attributes and animation data. Blender found no open, branching or loose edges and no degenerate faces on the resulting 4,864-triangle armor. Godot passed 12 clips and 204 poses and rendered seven action sequences.

The Aegis comparison GLB attaches the existing catalogue shield to the right forearm. The equipped asset passed 12 clips and 204 pose samples. In Convoy Crossing it walked two cells and Shield Bash dealt 6 damage for 1 AP. The borrowed shield has 1,085 boundary edges and still needs repair and clearance review.

The remeshed Aegis shield is a single closed component with 21,324 faces and projected donor colors. Godot 4.8 passed all 12 clips across 204 pose samples and saved one capture per clip. The inspected Melee frame shows a continuous shield outline and a visible central opening. Grip, clearance and the mission check for this exact GLB remain open.

The exact remeshed Aegis GLB also passed Convoy Crossing in Godot 4.8. The native rig interpolated a two-cell Walk for 2 AP, and Shield Bash selected Melee and dealt 6 damage for exactly 1 AP. The tactical capture confirms the action result. Grip and clearance still require a multi-angle review.

Five yaw angles at five Melee samples show that the repaired Aegis shield extends in front of the forearm during the thrust. Fingers appear ahead of the shield edge at 25 and 50 percent, and the rim passes close to the shoulder at 75 percent. The fit remains open for a contact check and mount adjustment.

Two Aegis mount offsets were compared using 25 Godot captures each. The larger lateral offset gives the shoulder more visible clearance in the return pose while preserving apparent hand contact in the thrust. It passed 12 clips across 204 pose samples. Exact contact and mission regression remain open for the offset GLB.

The Aegis shield with the larger offset passed the native Convoy Crossing replay using the staged GLB checksum. Walk traversed two cells for 2 AP, and Shield Bash selected Melee and dealt 6 damage for 1 AP. Exact hand and handle contact still requires verification.

The Arcade human reference audit decoded 73 pending portraits with unique identifiers and distinct pixel hashes. The local audit saves four contact sheets and a CSV with source paths, dimensions and hashes. The 2,555-credit estimate covers initial generation at the observed 35-credit rate. Full-body references and native model validation remain open for these slots.

Arcade agent M02 has a full-body A-pose reference derived from its Arcade portrait. The inspected 1024 by 1536 PNG retains the swept hair, cheek markings and cyan collar. The cargo trousers and boots extend details outside the portrait crop. Tripo generation and Godot validation are pending.

Arcade M04 has an inspected full-body A-pose reference that carries over the orange hair, face marks and green jacket from the Arcade portrait. The asymmetric trousers and boots were extrapolated below the crop. Tripo generation remains pending.

The Arcade M02 Smart Mesh export contains 4,845 triangles and 2,461 vertices. Godot 4.8 loaded the static source in the native viewer smoke test. Texturing, topology checks, rigging and movement validation for M02 remain pending.

Arcade M02's source topology audit found 111 boundary edges and 33 edges shared by more than two faces. A local reconstructed surface has zero such edges and consistent winding. This 178,616-triangle intermediate still requires reduction and silhouette review before rigging.

Two compact M02 voxel reconstructions have 27,952 and 16,196 triangles. Both retain closed edge topology and consistent winding. Godot 4.8 imported the 27,952-triangle candidate in the native viewer smoke test. Fine detail and deformation still require comparison before adopting a mesh.

The twelve-view M02 comparison in Godot shows that both compact voxel variants soften facial features and visually fuse fingers. The denser reconstruction retains more of those details but introduces surface ripples. Neither compact candidate is suitable for the rig; detail-preserving reduction or local source repair remains open.

The M02 component audit localized open surfaces to the head and small waist details. The hybrid trial preserves 3,438 sound source faces, including both hands, and rebuilds the damaged parts. Its 73,702-triangle closed mesh passed static Godot import. Head detail comparison and reduction remain pending.

Smoothing the M02 reconstruction volume before surfacing reduced the hybrid from 73,702 to 28,518 triangles while preserving the 3,438 sound source faces. Six Godot captures show reduced head ripples and some softening of facial details. This is the candidate for the texture and rig trial.

The M02 texture trial embeds a 2048 by 1024 atlas and retains 28,518 triangles. Godot rendered front, close and rear views. The cyan collar and jacket details read on the front. The provisional rear projection repeats front garment details and requires a dedicated rear reference before acceptance.

M02 now uses a dedicated rear reference in the embedded front and back atlas. Godot rendered three views, and the rear capture shows the nape and back panels without front closures. A light seam remains visible at the inner leg. Rig and side seam review are pending.

The textured M02 candidate has a local 65-bone A-pose rig. Blender weighted all 15,706 mesh vertices without nearest-vertex fallback. Godot evaluated 12 transferred game clips at 204 samples with zero failures. Joint deformation, equipment attachments and mission behavior remain open.

Godot rendered 108 samples across twelve M02 clips. The inspected Walk, Shoot and Melee sheet shows alternating footwork and a small floating fragment near the raised hands in Shoot. The exact weighted component responsible remains to be identified. Grip, attachments and mission validation remain open.

The M02 component audit found two waist details following arm and thumb bones. Transferring 843 vertices to adjacent jacket weights removed the floating fragment from the inspected Shoot pose. Godot checked and rendered all twelve clips on the revised candidate. Grip and mission checks remain open.

The corrected M02 GLB loaded by its exact identity in Convoy Crossing. Native action capture passed for Walk, CoverStudy, Shoot and Melee. An enemy fixture displayed as a sprite. Equipped grip and damage resolution still require separate testing.

Arcade M04's Tripo Smart Mesh export contains 4,883 triangles and 2,453 vertices and passed static import in Godot 4.8. The source topology audit found eight boundary edges and five branching edges. Local repair, texture and rig remain pending.

M04's local patch trials did not yield an orientable closed candidate. The reconstructed surface closes the defects at 357,232 triangles. The Blender reduction to 28,589 triangles reopened 95 edges and was rejected. A closed compact mesh and the hands comparison remain open.

M04's reduction was repeated from an empty Blender scene. Welding positions independently of split normals left one triangular opening, which was filled. The resulting 28,578-triangle GLB has zero open or branching edges and zero degenerate faces. Godot rendered six comparison views. The thumbs remain distinct and the other finger outlines are softer.

M04's embedded 2048 by 1024 atlas uses dedicated front and rear references and retains 28,578 triangles. Estimating the backdrop along the image edges removed the gray spill visible in the first front projection. Godot rendered three views. The profile seam, rig and native actions remain open.

M04's A-pose rig weighted all 16,391 source vertices, with six nearest-weight fallbacks. Godot passed twelve clips and 204 sampled poses and rendered 108 frames. A small flying fragment remains in Shoot after the waist detail was reweighted. Wrist components, grip and mission validation remain open.

Transferring M04's 156 small-component vertices to nearby body weights removed the fragment from the inspected Shoot and Melee frames. Godot rendered 108 samples across twelve clips. Convoy Crossing loaded the corrected GLB by its exact ID and passed four native action selections. Equipped grip and damage tests remain open.

Arcade M05 has an inspected full-body A-pose reference derived from its Arcade portrait. It retains the red collar, olive jacket and ochre sleeve patch, with cargo trousers and boots extrapolated below the crop. Tripo generation remains pending.

Arcade M05's 4,800-triangle Smart Mesh source loaded in Godot 4.8. The closed 25,284-triangle reconstruction has zero degenerate faces and rendered six comparison views with its source. Thumbs remain distinct, while some fingers are visually close. The next checks cover texture, rig and movement.

M05 has a front and rear atlas embedded in the 25,284-triangle candidate. Godot rendered three views, including the red collar and rear jacket panels. Light borders remain visible along parts of the arm and leg seams. Rig and movement tests are pending.

M05 has full skin-weight coverage and passed 12 clips across 204 pose samples in Godot. A floating detail traced to 19 waist vertices following the left thumb was corrected, and the fragment is absent in the inspected revised Shoot frame. A light inner-leg seam, equipped grip and mission review remain open.

The corrected M05 GLB loaded by its exact identity in Convoy Crossing and passed four native action selections. The final replay uses the Arcade portrait in the handoff. Equipped grip, attachments and combat damage still require dedicated tests.

M02, M04 and M05 now have review GLBs with an existing game prop and muzzle marker mounted to the right-hand bone. Godot passed 36 clips and 612 sampled poses across the three. Shoot captures show that all three grips still need rotation and placement adjustments before equipped mission validation.

The three Arcade grip trials sampled 41 Shoot poses each. Average distance to the grip proxy decreased for M02, M04 and M05. M04's worst gap increased, and M05 has no independently weighted index region, so its result covers four fingers. All three revisions rendered in Godot. Visual grip and equipped mission acceptance remain open.

The three adjusted Arcade GLBs loaded by exact ID in Convoy Crossing and passed twelve native action selections. Each had nine equipment meshes and a bone-mounted muzzle, with a visible prop and finite muzzle projection in Shoot. On-screen muzzle placement, equipped grip and applied damage remain open.

The three equipped Arcade agents resolved Pistol Shot in native Convoy Crossing. Each exact GLB played Shoot and applied four damage for one action point at two cells. The deterministic replay covers damage and action cost. Visual effect alignment and physical grip still require inspection.

The Convoy Crossing replay matched the stored fire effect origin and endpoint against the native muzzle projection and target body center for M02, M04 and M05. All three still applied four damage for one action point. This verifies the engine coordinates. Multi-angle visual alignment and finger contact remain open.

Arcade M07 and M08 have inspected full-body A-pose references. M07 carries over the gray strap and blue patch. M08 retains the olive uniform and shoulder radio. Trousers and boots were extrapolated below the portraits. Tripo generation remains pending for both.

M07 and M08 now have inspected rear A-pose references matching their front views. Both PNGs are verified at 1024 by 1536. The gray strap on M07 and shoulder radio on M08 stay on their original anatomical sides. Mesh generation is pending.

M07 and M08 were generated in Tripo Smart Mesh P1.0 using the share-only setting. Both exported static GLBs passed native Godot import and matched the triangle counts displayed in Tripo. Tripo charged 35 credits each. Topology repairs, texture, rig and mission checks remain open.

The closed M07 and M08 candidates contain 29,436 and 30,604 triangles, with dedicated front and rear textures. Godot rendered six topology comparison views and three textured views per agent. The M07 harness and M08 radio are visible in front. Profile seams, rig and mission checks remain open.

M07 and M08 now have 65-bone rigs. Direct bone heat failed, and voxel proxy weighting covered all vertices of both textured meshes. Godot passed 24 clips and 408 sampled poses and rendered 216 frames. The movement sheet was reviewed for Walk, Shoot and Melee. Hands, attachment fit and mission behavior remain open.

Equipped M07 and M08 resolved Pistol Shot in native Convoy Crossing for four damage and one action point each. Both fire effects matched the native muzzle and target coordinates. Godot rendered all twelve equipped clips per model. The reviewed Shoot poses still show offset grips, so visual fit remains open.

Arcade M09 and M10 have inspected full-body A-pose references. M09 retains the red hair and violet accents. M10 retains the dark raised collar and cyan patches. Trousers and boots were extrapolated below the portraits. Tripo generation remains pending for both.

M09's 4,988-triangle Tripo source passed static Godot import. The 29,504-triangle repaired candidate has no open or branching edges or degenerate faces. Visual comparison, texturing and rigging remain open. M10 remains queued in Tripo.

M10's 4,799-triangle Tripo source passed the native Godot import test. M09 and M10 both have inspected rear references ready for texture projection. M10 topology repair and both rigs remain open.

The repaired M10 mesh has 32,238 closed triangles and zero degenerate faces. M09 and M10 both have dedicated front and back atlas projections and rendered nine Godot comparison and texture views each. Joint deformation, equipment and mission checks remain open.

M09 and M10 have complete skin-weight coverage with 65 bones each. M09 needed nearest-vertex fallback for 57 vertices. M10 did not need fallback weights. Godot passed 24 clips and 408 sampled poses and rendered 216 frames. The movement review still leaves M09's fallback region and leg seam, equipment fit and mission behavior open.

Equipped M09 and M10 resolved Pistol Shot in Convoy Crossing for four damage and one action point each, with fire effect coordinates matching the native muzzle and target. The M09 fallback audit found 11 head-dominant and 46 upper-torso-dominant vertices near the head and back accessory. Grip and accessory deformation still need visual review.

Arcade M11 and M12 have inspected full-body A-pose references. M11 retains the asymmetrical amber shoulder armor and loose forelock. M12 retains the tall glossy collar, cyan hardware and cheek implant. The lower garments were extrapolated below the portraits. Tripo generation remains pending for both.

M11 and M12 were generated in Tripo Smart Mesh P1.0 with the share-only setting. Their static GLBs passed native Godot import at 4,764 and 4,945 triangles respectively. Tripo charged 35 credits per model. The topology audit and import evidence are recorded in the progress register. Topology repairs, texture, rig and mission checks remain open.

The M11 and M12 textured candidates use 2048 × 1024 front and rear atlases on closed meshes of 57,508 and 28,958 triangles respectively. Godot 4.8 captured three views per candidate and logged shader cache write errors during rendering. Rigging, attachment fit, mission checks and visual acceptance remain open. The two superseded reduced meshes were removed from the ignored work folder.

M11 and M12 have 65-bone rigs with weights on all 32,633 and 16,167 vertices respectively. Transfer used the fitted M09 skeleton and nearest weighted vertices for 126 M11 vertices and 10 M12 vertices. Godot 4.6.3 passed 24 clips and 408 sampled poses across both models. Equipment attachments, visual deformation and mission checks remain open.

The M11 and M12 animation review rendered 108 frames per model in Godot 4.6.3. Walk, Shoot and Melee frames show M11's coat following the hands. A corrected M11 candidate reroutes hand weights to the spine on 190 coat vertices. At mid-clip the maximum measured edge growth dropped from 0.175 to 0.114 local units in Shoot and from 0.224 to 0.105 in Melee. The corrected candidate passed the viewer's 12-clip capture check. Review of the new frames, equipment and mission tests remain open.

The second M11 coat correction redirects hand weights on 215 vertices. At mid-clip the largest edge growth is now 0.068 local units in Shoot and 0.059 in Melee. The side-by-side Godot captures show the coat clearing the face and arms. Equipped M11 and M12 passed Pistol Shot in native Convoy Crossing. Each consumed one action point, dealt four damage and projected the shot from its bone-mounted muzzle to the native target center. Visual grip, other actions and full artistic acceptance remain open.

The same equipped M11 and M12 GLBs passed four more native Convoy Crossing cases in Godot 4.6.3. Each moved two cells with Walk for two action points and used Stun Strike with Melee for one action point and four damage. Both passed the viewer capture test for all 12 equipped clips. The Shoot captures show incomplete grip contact and a detached fragment near M12's sidearm. The equipped models remain review candidates.

The M12 Shoot isolation showed that the floating fragment belongs to the character mesh. Blender found detached torso shells following the thumb and index bones. Reassigning hand influences to the spine on 281 central torso vertices cleared the visible fragment at the reviewed pose. The exact repaired equipped GLB passed Walk, Pistol Shot with muzzle projection, and Stun Strike in native Convoy Crossing. Grip contact and visual review across the full motion remain open.

The M11 grip trial improved the worst sampled finger-to-magazine proxy gap from 8.28 mm to 1.50 mm and removed the measured 5.75 mm proxy overlap. The adjusted GLB passed Pistol Shot and muzzle projection in Convoy Crossing. Three-angle Shoot captures still show an open-looking grip. The same fit stopped for M12 because the index and middle fingers had no vertices above the 0.55 weight threshold. M12 requires a hand-weight review before applying the fit.

The M12 grip candidate increases the dominant index or middle finger influence on 15 right-hand vertices and normalizes the weights. The 41-sample magazine fit then ran, reducing the maximum proxy gap from 31.24 mm to 15.89 mm on the reweighted mesh. Godot 4.6.3 passed the exact fitted GLB's Pistol Shot and muzzle projection in Convoy Crossing. Three-angle comparison still shows an open grip, with support-hand contact unresolved.

The exact grip-adjusted M11 and M12 GLBs each passed Walk and Stun Strike in native Convoy Crossing. Each walked two cells for two action points and dealt four melee damage for one action point. The same GLBs passed the Godot 4.6.3 cycle test with 24 clips, 408 poses and nine finite equipment transforms per model. The hand contact still requires visual refinement.

The M11 and M12 support-palm candidates adjust only the left arm during Shoot. Across 21 samples in the central half of the clip, mean palm-marker distance to magazine vertices fell from 22.68 to 8.03 mm for M11 and from 14.38 to 8.00 mm for M12. The exact candidates passed 24 clips, 408 poses and both native Convoy Crossing shots with unchanged muzzle projections. Three-angle review still shows open support fingers.

The next M11 and M12 Shoot candidates add a capped swing to four left finger roots. Seven of the eight mean fingertip-marker distances to magazine vertices improved over 21 central samples. M12's ring finger worsened from 1.80 to 1.99 mm. The exact candidates passed the 24-clip Godot cycle check and all six Walk, Pistol Shot and Stun Strike cases in Convoy Crossing. The front-view comparison still shows open fingers. Mesh contact and multi-angle visual acceptance remain open.

The support-hand audit measures skinned glove vertices against the closed magazine surface across 21 Shoot poses. M11's finger adjustment reduced inside samples from 195 to 153, with up to 4.70 mm of penetration remaining. M12's adjustment increased inside samples from 55 to 76. Its index lacked a qualifying vertex group and was excluded from this measurement. A middle-only M12 trial held overlap counts steady but increased the measured middle-finger gap from 4.50 to 5.86 mm. Both M12 finger trials remain unpromoted.

The latest palm-clearance trials used the skinned glove and magazine surfaces for selection. M11's 24 mm trial reduced peak penetration from 4.84 to 1.33 mm, with the mean nearest distance increasing from 3.66 to 8.25 mm. M12's 2 mm trial reduced peak penetration from 4.80 to 2.74 mm and inside vertex samples from 55 to 44. Both exact GLBs passed the native cycle and Pistol Shot checks. Three-angle views still show an incomplete grip.

Arcade M14 and M15 have inspected 1024 × 1536 full-body A-pose references. M14 retains its dark swept hair, lime collar and red chest accents. M15 retains its copper hair and dark collar, with darker jacket fabric in the neutral lighting. The lower garments were extrapolated. Tripo generation remains pending for both.

The M13 Arcade mapping resolves to arcade_tripo_agent_psi in the current catalogue. The exact GLB passed 12 clips and 204 poses in Godot 4.6.3. The inspected Idle and PsiCast views match the portrait's horned helmet, violet visor and gold-trimmed coat. Native M13 mission and topology checks remain open.

The M13 body passed the Blender weld audit at 24,000 triangles, with zero open, branching or loose edges and zero degenerate faces. The complete GLB failed the closed-topology check on five sidearm pieces in both carried and drawn configurations. On that exact GLB, native Convoy Crossing passed Mind Spike for seven damage and one action point, including effect placement at the target, a non-looping PsiCast and return to Idle.

M14 and M15 were queued in Tripo Smart Mesh P1.0 Rapid with the share-only setting. Tripo charged 35 credits per model, leaving 8,641 credits. Export and Godot checks are pending.

M15's exported Tripo source passed static Godot import and matched the Studio count of 4,919 triangles. Blender found 27 open and 22 branching edges. A closed 89,236-triangle candidate rendered successfully in Godot but softened the hair and fingers, so it remains a comparison candidate. M14 was still queued on its task page.

The M14 Tripo export matched the Studio count of 4,747 faces and passed static Godot import. Blender found 153 open edges and four branching edges. A local repair trial on M15 removed 30 original faces and produced a 4,904-triangle candidate. It rendered six comparison views in Godot but still has 15 invalid edges and one degenerate face, so it remains a repair candidate.

Local loop closure produced review meshes with 4,910 faces for M14 and 4,922 for M15. Both passed the indexed-edge closure and nondegenerate-face checks and rendered six comparison views each in Godot 4.6.3. Blender's positional weld found zero open edges and zero degenerate faces but still detected 15 branching edges on M14 and three on M15. Both candidates remain under topology review.

The M14 and M15 local meshes now pass the Blender weld audit at 4,910 and 4,922 triangles. Separating near-coincident vertices by at most 0.00000410 local units on M14 and 0.00000200 on M15 cleared all branching edges. Godot 4.6.3 rendered six comparison views per agent. The inspected views retain the source forelocks and hand silhouettes. Texturing, rigging and mission acceptance remain open.

M14 and M15 now have embedded 2048 × 1024 atlases from their front and extrapolated rear references. The textured GLBs retain 4,910 and 4,922 triangles. Three rendered views per agent were inspected. Both 65-bone rigs cover all 3,620 vertices per model and passed 24 clips and 408 poses in Godot 4.6.3. Animated visual review, equipment and mission acceptance remain open.

The equipped M14 and M15 GLBs passed six native Convoy Crossing cases in Godot 4.6.3. Each walked two cells for two action points, and each dealt four damage for one action point with Pistol Shot and Stun Strike. Both shot effects matched the bone-mounted muzzle and target center. The viewer rendered 216 frames. The inspected Walk, Shoot and Melee frames show remaining grip and wrist issues. The viewer displays the sidearm during non-shoot clips, so mission visibility still needs a dedicated check.

Native Convoy Crossing confirmed that all nine hand-mounted sidearm pieces on M14 and M15 appear during Shoot and are hidden during Walk and Melee. The largest sampled Melee stretch originates at the rear shoulder-to-torso transition. A trial transferring part of the shoulder influence to the spine raised the worst measured stretch on both agents, so the mission-tested rigs remain the review candidates.

A local shoulder weight smoothing trial on the equipped M15 reduced maximum Melee edge growth from 0.06285 to 0.05922 local units across 17 samples, with the measured Walk and Shoot maxima unchanged. The M14 sweep produced no candidate meeting the same criteria. The exact M15 candidate passed the native cycle and all three Convoy Crossing action checks, including equipment visibility. Visual acceptance remains open.

The M15 shoulder correction was inspected from three rear angles at 40% of Melee. The rendered coat silhouette remains close to the source. A finer M14 edit reduced peak Melee edge growth from 0.07443 to 0.06948 local units while increasing Shoot from 0.04515 to 0.04737. The exact M14 and M15 candidates passed 24 clips, 408 poses and the six Convoy Crossing action checks, including sidearm visibility. Grip and full visual acceptance remain open.

The M15 grip trial removed sampled right-glove penetration into the closed magazine surface across 21 poses, from 63 observations and 1.90 mm maximum depth to zero. Mean nearest distance increased from 1.56 to 3.06 mm, and the grip still appears open. Its exact GLB passed Pistol Shot and nine-part visibility in Convoy Crossing. M14's right index and middle weights were too sparse for the same fit. Three rear views of the M14 shoulder candidate show a coat silhouette close to its source at the sampled Melee pose.

The M14 hand-transfer trial did not produce strong index weights. The weight audit also identified 56 torso vertices that were following the right hand. A separate torso-only correction reassigned those influences to the spine or pelvis, with the three sampled Walk, Shoot and Melee peak stretch measurements unchanged. The exact corrected GLB passed 12 viewer clips and Pistol Shot in native Convoy Crossing, with all nine drawn pieces visible. Finger placement and full visual acceptance remain open.

M16 and M19 have inspected full-body A-pose references from their Arcade portraits. M16 retains the olive high-collar jacket and yellow shoulders. M19 retains the red crest, tattooed arms and violet shoulder strap. The lower garments were extrapolated and M19's slung prop was omitted from the rigging reference. The existing M17 and M18 catalogue GLBs passed 24 clips and 408 sampled poses in Godot 4.6.3. Their visual and mission checks remain open.

M16 and M19 were submitted in Tripo Smart Mesh P1.0 Rapid with the share-only setting. M16's 4,870-face export passed the Blender weld audit and the static Godot import test. M19 was observed in generation. The balance after both submissions was 8,571 credits. The M17 and M18 reuse comparison showed the hooded mask and red visor matching their Arcade portraits in the sampled views.

The M19 Tripo export matched the Studio count of 5,007 faces and passed static Godot import. The source had 27 open and 34 branching edges. A local repair candidate with 5,046 faces passed the Blender weld audit without open or branching edges or degenerate faces. Six Godot comparison views were inspected. The hair crest, strap and hand silhouettes remain close to the source. Texturing, rigging and mission acceptance remain open.

M16 and M19 now have embedded front and rear atlases at 2048 × 1024, with back details extrapolated from their Arcade clothing. Their textured meshes retain 4,870 and 5,046 triangles. The inspected Godot views show the yellow shoulders on M16 and the red crest and violet strap on M19. Both 65-bone rigs passed 24 clips and 408 poses in Godot 4.6.3. Animated visual review, associated equipment and mission acceptance remain open.

The equipped M16 and M19 candidates passed Walk, Pistol Shot and Stun Strike in native Convoy Crossing. Each sidearm had nine bone-mounted pieces visible during Shoot and hidden during Walk and Melee. Both shot effects matched the muzzle and target center. Godot rendered 216 viewer frames. The inspected poses show open grips and apparent stray geometry near M19's forearm or vest during Melee. The distinctive M19 back prop remains open.

The M19 Melee isolation confirmed that the apparent fragments came from the skinned body. The repair reassigns arm and hand influences on 626 vertices across 13 garment components to the torso or thighs. The strips no longer lift away in the compared mid-Melee view. The exact equipped GLB passed the Godot cycle test and all three native Convoy Crossing action checks, including sidearm visibility. Full visual motion and the distinctive back accessory remain open.

The corrected M19 outfit was reviewed in 36 Godot views across Walk, Shoot and Melee. No detached garment strip was apparent at the four angles and three sampled phases. Convoy Crossing also passed Mind Spike on the exact M17 GLB and Walk and Katana Slash on the exact M18 GLB. The M17 body passed Blender's weld audit. M18's body is closed, with open edges remaining on the katana and sidearm components.

The M18 accessory repair closed the six open sidearm component meshes shared by the drawn and holstered instances and the 33-edge katana boundary. The complete GLB passed Blender's weld audit. Godot 4.6.3 passed 12 clips and 204 poses. The exact repaired GLB passed Walk, Katana Slash and Pistol Shot in native Convoy Crossing, including katana attachment, drawn-pistol visibility and muzzle projection. Close visual review of the caps and grip remains open.

The M13 sidearm repair closed the same 62 open edges in the six shared component meshes. The complete GLB passed Blender's weld audit and 12 clips across 204 poses in Godot 4.6.3. Native Convoy Crossing verified Mind Spike, return to Idle and Pistol Shot with all nine drawn pieces visible. M18's sampled before-and-after viewer silhouettes were similar. Exact grip contact remains open on both agents.

Arcade M20, M22, M23 and M24 have inspected 1024 × 1536 full-body A-pose references. The lower garments were extrapolated. Their Tripo submissions remain pending. The reused M21 catalogue GLB passed 12 clips and 204 poses and rendered 12 views in Godot 4.6.3. Its visual comparison, topology, equipment and mission checks remain open.

M20 and M22 were submitted in Tripo Smart Mesh P1.0 Rapid with the share-only setting for 35 credits each. M20 exported and passed static Godot import. The local 5,122-triangle M20 repair passed the Blender weld audit after closing the remaining boundary cycles. M22 was in generation when checked. M23 and M24 remain ready to submit.

M22's Tripo export matched the Studio count of 5,005 faces and passed static Godot import. The locally repaired 5,040-triangle mesh passed the Blender weld audit. Godot rendered six source and repair views each for M20 and M22. The inspected silhouettes were close to the source, with local surface changes around M22's glasses that still need textured close review.

M20 and M22 now have embedded front and rear atlases at 2048 × 1024. The textured meshes retain 5,122 and 5,040 triangles, and the sampled views show M20's black forelock and M22's teal glasses. Both 65-bone rigs passed 24 clips and 408 poses in Godot 4.6.3. Glasses deformation, equipment and mission acceptance remain open.

The equipped M20 and M22 GLBs passed Walk, Pistol Shot and Stun Strike in native Convoy Crossing. Each gun had nine bone-mounted parts visible during Shoot and hidden during Walk and Melee. Godot rendered 216 equipped frames and 27 head checks on M22. The inspected frames showed the glasses following the head. Some M22 front-waist vertices carry thumb influences and still need visual review.

Arcade M23 and M24 have locally repaired Tripo meshes with 4,904 and 5,118 triangles. Blender verified both after welding at 1e-6, with zero open edges, non-manifold branches, loose edges or degenerate faces. Godot rendered twelve static source and repair views. The textures, rigs and in-mission checks are pending.

Arcade M23 and M24 now have embedded 2048x1024 front and rear atlases and 65-bone rigs. Three static views per character were reviewed. Godot 4.6.3 evaluated 24 clips at 408 sampled poses across both characters. M24 used nearest-neighbor skin weights for 110 vertices, which still need visual motion review. Equipment attachments and in-mission checks are pending.

The equipped M23 and corrected M24 candidates passed six Convoy Crossing cases for movement, shooting and melee. Nine pistol meshes follow the right hand, appear during Shoot and hide during Walk and Melee. The muzzle-to-target effect matched both actors. Reweighting 329 M24 torso vertices removed the visible spike in the compared mid-shot view. Fine grip contact and final artistic acceptance remain open.

The M23 and M24 grip candidates eliminated sampled right-hand penetration into the closed magazine mesh across 21 Shoot poses. The M23 average nearest gap increased, and its middle finger had no vertices above the audit threshold. The exact candidates passed the 24-cycle and six Convoy Crossing checks. Close views still show open fingers, so final hand contact remains pending.

The M24 finger-weight candidate retained magazine clearance for the measured right hand and passed the Godot cycle and Convoy Crossing checks. Close views still show bent finger geometry. M23 requires finger binding work because both middle-finger chains have a maximum vertex influence of 0.1743.

An M23 finger rebind restored middle-finger coverage but increased the maximum measured hand-edge elongation in all three sampled poses. The candidate passed the Godot runtime checks and remains a comparison asset while wrist deformation is addressed.

Local wrist-weight smoothing reduced the maximum measured hand-edge elongation in Walk, Shoot and Melee for M23 and M24. The exact candidates passed the 24-cycle and six Convoy Crossing checks. Magazine contact audits still detect support-hand intersections, and artistic close-up acceptance remains pending.

The M23 and M24 support-hand candidates eliminated measured finger penetration into the closed magazine across 21 Shoot poses. The exact equipped GLBs passed Blender topology, 24 Godot cycle checks and six Convoy Crossing cases. Close views still show open fingers, especially on M24.

Arcade M25 and M26 full-body references were prepared from their portraits and submitted through Tripo Smart Mesh. M26 imported into Godot and its repaired 4,870-triangle mesh passed the Blender weld audit. M25 was still queued at the last check. Both models still need texture, rig and mission validation.

The exact M25 Smart Mesh export was identified after a filename collision in Downloads. Its repaired 4,928-triangle mesh passed the Blender weld audit. M25 has an embedded front-and-rear atlas and a 65-bone rig. The M25/M26 pair passed 24 clips and 408 sampled poses in Godot. M26 now has a projected atlas, 65-bone rig and an equipped candidate verified in Godot across 12 clips and three Convoy Crossing actions. Fine grip contact and artistic review remain open.

Equipped M25 and M26 candidates passed 24 clips and six native Convoy Crossing cases after torso-weight corrections removed the visible detached fragments in the compared poses. M25 shoulder smoothing reduced peak melee edge elongation over 17 sampled poses. Fine support-hand contact remains pending.

M25 support-hand IK reduced the average measured finger-to-magazine gap from 24.85 to 11.99 mm over 21 Shoot poses. The exact M25 and M26 review pair passed 24 clips and six native Convoy Crossing cases. M27 and M28 front and rear references are archived and both Smart Mesh jobs are queued.

The exact M27 and M28 Tripo exports were repaired, textured and rigged. Godot passed 24 clips across 408 sampled poses and six Convoy Crossing cases for the equipped pair. Blender verified both equipped meshes. The 21-pose grip audit still detects magazine intersections on both hands.

M27 and M28 grip refinements passed 24 clips and six Convoy Crossing cases. M27 has no measured magazine penetration across 21 Shoot poses. M28 has three support-hand intersections. M29 was queued in Tripo and its front and rear references are archived. The M30 Holo Hacker catalogue model and tablet variant passed native PsiCast tests, with body topology corrections still pending.

M30's compact closure candidate reduced welded open edges from 784 to 776. The exact candidate passed 12 Godot clips and the strict native PsiCast tablet test. Blender still reports 217 non-manifold branches and one degenerate face.

M30's short-edge collapse reduced the welded body audit from 217 to 129 branches and removed the remaining degenerate face. The 751 open edges still require work. The exact candidate passed 12 Godot clips and strict PsiCast tablet visibility, and static head views were reviewed.

The M30 candidate using a 0.005 short-edge threshold has 29 non-manifold branches, 686 open edges and no degenerate faces in Blender. Godot passed the 12 clips and strict PsiCast tablet test. The compared static head views retain a similar hair silhouette.

M30's residual branch repair removed the last 29 non-manifold branches. After compact closures, Blender reports 590 open edges, zero branches and zero degenerate faces. The exact candidate passed 12 Godot clips and strict PsiCast tablet visibility, with front, head and rear views reviewed.

M30's boundary audit separated 35 simple loops from 14 branched contours. Closing selected loops reduced open edges from 590 to 510, with zero non-manifold branches or degenerate faces. The exact model passed all 12 Godot clips and strict PsiCast tablet visibility.

M30's local hair-cycle closures reduced the final welded open-edge count from 510 to 466, with zero non-manifold branches or degenerate faces. The exact candidate passed all 12 Godot clips and strict PsiCast tablet visibility, and the compared static views retained a similar hair silhouette.

M30 hair-cycle repairs were compared before and after in Godot 4.6.3 on Walk, Melee and PsiCast. Each model produced 36 frames at three points per clip from four angles. The three pairs with the largest pixel changes were reviewed. The hair silhouette and visible tablet placement stayed similar in those poses. Long open contours and artistic acceptance remain pending.

A Blender boundary audit of the reviewed M30 model accounts for all 466 open edges. There are 68 edges in 19 simple loops and 398 in 10 contours that meet at shared vertices. The largest contour is in the head region and contains 277 edges. The next largest contains 40 edges near waist height.

A wider M30 hair closure trial reduced open edges to 436 but introduced five non-manifold branches in the exported GLB. The trial passed 12 animation clips and 204 poses in Godot 4.8. The earlier 466-edge candidate remains selected because its welded audit reports zero branches.

Removing nine surplus faces from the reimported wider hair trial yielded 453 open edges, zero non-manifold branches and zero degenerate faces in the final GLB. Godot 4.8 passed all 12 clips and produced 36 Walk, Melee and PsiCast frames. The remaining boundaries and full artistic review are pending.

The 453-open-edge M30 GLB passed the strict Convoy Crossing PsiCast test in Godot 4.6.3. The test verified tablet visibility during the cast, the effect on the active token, and a return to Idle with the tablet hidden. It also checked that interrupting PsiCast with Shoot hides the tablet. The tactical capture shows the effect clearly, while the tablet itself is too small to assess from that frame.

Closing 17 small M30 loops and removing eight surplus faces after reimport reduced the welded boundary count from 453 to 447. The exported GLB has zero non-manifold branches or degenerate faces. It passed 12 animation clips and the strict native PsiCast check on Convoy Crossing.

A weld tolerance sweep on the exact M30 GLB confirmed 447 open edges from 0.000001 to 0.0001 model units, including 343 in the head region. A 0.0005 global weld reduced the count to 397 and introduced 59 non-manifold branches. The 447-edge model remains the review candidate.

A targeted weld paired two oppositely directed M30 head boundary edges within 0.0005 model units. Reimport of the exported GLB verified 442 open edges, down from 447, with zero non-manifold branches or degenerate faces. Godot 4.8 passed 12 animation clips and 204 poses.

Six additional paired head seams reduced M30 from 442 to 423 open edges with zero non-manifold branches or degenerate faces after reimport. The GLB passed 12 animation clips and the strict native PsiCast check on Convoy Crossing.

The 442-edge and 423-edge M30 variants were compared in Godot 4.8 over 36 matched frames per variant. Review of the largest pixel difference per clip found similar hair silhouettes, action poses and tablet placement in Walk, Melee and PsiCast at the viewer scale.

A 0.003-unit search for paired M30 head seams found 18 additional valid welds. Reimport of the final GLB verified 369 open edges, down from 423, with zero non-manifold branches or degenerate faces. It passed 12 animation clips and the strict native PsiCast check on Convoy Crossing.

The 423-edge and 369-edge M30 variants were compared at 36 matching Walk, Melee and PsiCast frames in Godot 4.8. The three pairs with the largest image differences retained similar head silhouettes and tablet placement at the reviewed scale.

A 0.0045-unit search added 24 paired head welds to M30, reducing open edges from 369 to 298. The reimported mesh has zero non-manifold branches or degenerate faces. Godot 4.8 passed 12 clips and the three reviewed pairs from 36 matched frames retain similar silhouettes.

A 0.006-unit search added three M30 head welds and reduced the open-edge count from 298 to 289. The exported GLB has zero non-manifold branches or degenerate faces and passed 12 animation clips and the strict native PsiCast check on Convoy Crossing.

Nine additional welds below the head reduced M30 from 289 to 253 open edges. The exported GLB has zero non-manifold branches or degenerate faces and passed 12 animation clips and the strict native PsiCast check on Convoy Crossing.

The 289-edge and 253-edge M30 variants were compared at 36 matching frames. The three pairs reviewed showed similar silhouettes and tablet placement. The remaining boundaries comprise 65 edges in 18 simple loops and 188 edges in eight contours with junctions.

A small-loop pass on M30 filled 14 loops and removed eight surplus faces after reimport. The final GLB has 241 open edges, down from 253, with zero non-manifold branches or degenerate faces. It passed 12 animation clips and the strict native PsiCast check.

Three additional M30 body welds reduced the open-edge count from 241 to 229, with zero non-manifold branches or degenerate faces. Godot 4.8 passed 12 animation clips. Three reviewed pairs from 36 matched frames retained similar silhouettes in Walk, Melee and PsiCast.

The latest M30 review GLB has 154 open edges and passed 12 animation clips and the strict native PsiCast check. Further adaptation is deferred until the raw Tripo catalogue exports are collected in family order.

The Arcade humanoid raw-generation queue records 100 distinct portrait IDs with existing references. Twelve source GLBs match their provenance hashes, 27 catalogue aliases need provenance checks, one Tripo job awaits export, and 60 rows have no verified source in the queue. The 256-ID game catalogue inventory covers a separate set of keys.

The Arcade assignments match all 27 named humanoid catalogue IDs and one armor ID. Aegis and Heavy are the two additional armor IDs without Arcade aliases in this mapping. The archived Street Medic, Neon Blade and Psi Doctor GLBs match the recorded original Tripo SHA-256 values.

The 256-ID catalogue reference audit decoded 240 illustrations with distinct file hashes. All 30 agent and 61 vehicle references decoded. Eight enemy and eight robot IDs lack an illustration in the inventory and need an approved visual source before generation.

All 16 catalogue IDs that lack an illustration have an exact-key GLB in the current game catalogue. Godot 4.8 imported those 16 existing assets and captured front and rear views. Those views document their game appearance for reference preparation.

The Arcade source audit recovered nine local Tripo GLBs with matching job logs. Four also match hashes recorded at export. The other five have distinct, structurally valid GLB files and still need independent export provenance confirmation.

The five recovered Arcade sources with job logs now also match independent downloaded GLBs by SHA-256. Street Medic, Neon Blade and Psi Doctor are marked as verified original Tripo assets in the Arcade generation queue.

The remaining 24 Arcade aliases have matching catalogue files and historical Tripo job mentions. Fourteen also have explicit export entries in the progress register. The audit records catalogue hashes and the historical lines so the exact Tripo exports can be confirmed before a regeneration decision.

Eighteen additional Arcade aliases were linked to named Tripo downloads by exact SHA-256 comparison, including nine raw and nine already-rigged exports. Six aliases still require an exact source match.

Five further Arcade alias sources match downloads whose filenames do not identify their catalogue IDs. Longcoat Gunner remains the sole alias pending an exact export match.

The Arcade export audit verified GLB headers and SHA-256 for 47 archived files. Twenty-six use embedded base-color textures, including all 12 with skins. The other 21 have no embedded base-color texture on their mesh primitives.

The M31 Arcade portrait now has a full-length, empty-handed A-pose reference ready for raw Tripo generation. The lower outfit was extrapolated from the portrait.

M34, M35 and M37 have full-length Arcade A-pose references staged for Tripo. Their trousers and boots were extrapolated from the portraits.

M38, M39 and M41 have full-length Arcade A-pose references staged for Tripo. Their trousers and boots were extrapolated from the portraits.

M43, M44 and M46 have full-length Arcade A-pose references staged for Tripo. Their trousers and boots were extrapolated from the portraits.

M47, M48 and M49 have full-length Arcade A-pose references staged for Tripo. Their trousers and boots were extrapolated from the portraits.

M50, F01 and F02 have full-length Arcade A-pose references staged for Tripo. Their trousers and boots were extrapolated from the portraits.

F03, F04 and F06 have full-length Arcade A-pose references staged for Tripo. Their trousers and boots were extrapolated from the portraits.

F07, F08 and F09 have full-length Arcade A-pose references staged for Tripo. Their trousers and boots were extrapolated from the portraits.

F10, F11 and F13 have full-length Arcade A-pose references staged for Tripo. Their trousers and boots were extrapolated from the portraits.

F14, F15 and F16 have full-length Arcade A-pose references staged for Tripo. Their trousers and boots were extrapolated from the portraits.

F17, F18 and F19 have full-length Arcade A-pose references staged for Tripo. Their trousers and boots were extrapolated from the portraits.

F22, F23 and F26 have full-length Arcade A-pose references staged for Tripo. Their trousers and boots were extrapolated from the portraits.

F27, F29 and F31 have full-length Arcade A-pose references staged for Tripo. Their trousers and boots were extrapolated from the portraits.

F34, F35 and F37 have full-length Arcade A-pose references staged for Tripo. Their trousers and boots were extrapolated from the portraits.

F38, F39 and F40 have full-length Arcade A-pose references staged for Tripo. Their trousers and boots were extrapolated from the portraits.

F41, F42 and F44 have full-length Arcade A-pose references staged for Tripo. Their trousers and boots were extrapolated from the portraits.

F45, F46, F47, F49 and F50 complete the 51 Arcade A-pose references staged for Tripo submission. Generation and export of these 51 models remain pending.

Longcoat Gunner is traced to the archived Tripo rigged export. The download and the original review model share the exact mesh, materials, skin and 11,847,352 source buffer bytes. The review model adds 12 animation clips.

The 51 Arcade agent references awaiting Tripo submission decode as distinct 1024 × 1536 PNGs and match their character folder IDs. At the observed 35-credit rate, the submission estimate is 1,785 credits.

The base Power Armor, Aegis and Heavy Tripo sources were verified as three distinct exports. The base source matches its UUID-named download by SHA-256. Aegis and Heavy match their original export hashes in the progress register.

The deployed catalogue contains a distinct local GLB for each of the 256 inventory keys. These files supply comparison references. The inventory records mesh, skin and animation counts for each baseline.

Godot 4.8 created a scene with a non-empty mesh from all 48 verified Arcade exports. Fourteen files reported invalid tangents during loading and need a shading check during adaptation.

The general catalogue ledger joins the 256 keys to verified visual references and local comparison GLBs. It also links all 30 agent-family keys to their archived Tripo assets. The separate Arcade queue tracks additional portrait-based agents.

At the previously observed 35-credit rate, the documented queue of 51 Arcade agents and 226 other general catalogue entries would cost 9,695 credits. The last observed balance of 8,256 leaves a projected gap of 1,439 credits for this scenario.

M29 completed in Tripo and its raw GLB was downloaded and archived with a verified SHA-256. The export did not change the observed 8,256-credit balance.

The exact M29 download imported into Godot 4.8 as one non-empty mesh. M31 is held out of the submission batch until its first submission can be confirmed in Tripo history.

M31 completed in Tripo and its raw GLB was downloaded and archived with a verified SHA-256. The generation used 35 credits and the balance after export was 8,221.

M34 was submitted in Tripo Smart Mesh P1.0 at 35 credits. Its raw export is pending.

The completed M34 raw Tripo GLB was downloaded and archived with a verified SHA-256. The export did not change the observed 8,186-credit balance.

M35 was submitted in Tripo Smart Mesh P1.0 at 35 credits. Its raw export is pending.

The completed M35 raw Tripo GLB was downloaded and archived with a verified SHA-256. The export did not change the observed 8,151-credit balance.

The exact M31, M34 and M35 raw Tripo exports each imported into Godot 4.8 as one non-empty mesh.

M37 was generated in Tripo for 35 credits in share-only mode. The downloaded raw GLB matched its archived copy and Godot 4.8 imported one non-empty mesh. The Arcade queue has 47 remaining submissions, with M38 next.

M38 is queued in Tripo (job ac3d38a9-4fe7-473a-ba9c-9719d5b055b5), after a 35-credit debit in share-only mode. The verified submission manifest contains 46 further Arcade references.

M39 was generated in Tripo for 35 credits in share-only mode. Its raw GLB matched the archived copy by SHA-256 and Godot 4.8 imported one non-empty mesh. M38 remained queued, and 45 further Arcade references awaited submission.

M41 is queued in Tripo (job ee802c1f-03a2-4e3d-bc11-fd10e2e134e8) after a 35-credit debit in share-only mode. M38 also remains queued. The verified manifest contains 44 further Arcade references.

M43 was generated in Tripo for 35 credits in share-only mode. Its raw GLB matched its archived copy by SHA-256 and Godot 4.8 imported one non-empty mesh. M38 and M41 remained queued, with 43 further Arcade references awaiting submission.

M38 completed in Tripo and its exported raw GLB matched its archived copy by SHA-256. Godot 4.8 imported one non-empty mesh. The export did not change the observed 7,976-credit balance.

M44 was generated in Tripo for 35 credits in share-only mode. Its raw GLB matched its archived copy by SHA-256 and Godot 4.8 imported one non-empty mesh. M41 remained queued, with 42 further Arcade references awaiting submission.

M46 was generated in Tripo for 35 credits in share-only mode. M41 completed on its existing job. Both raw GLBs matched their archived copies by SHA-256, and Godot 4.8 imported one non-empty mesh from each. The Arcade queue has 41 references left to submit.

M47 was generated in Tripo for 35 credits in share-only mode. The archived raw GLB matched its download by SHA-256, and Godot 4.8 imported one non-empty mesh. The Arcade queue has 40 references left to submit.

M48 was generated in Tripo for 35 credits in share-only mode. The archived raw GLB matched its download by SHA-256, and Godot 4.8 imported one non-empty mesh. The Arcade queue has 39 references left to submit.

M49 and M50 were submitted in Tripo for 35 credits each in share-only mode. M50's archived raw GLB matched its download by SHA-256, and Godot 4.8 imported one non-empty mesh. M49 remained queued, with 37 further Arcade references awaiting submission.

F01 was generated in Tripo for 35 credits in share-only mode. Its archived raw GLB matched its download by SHA-256, and Godot 4.8 imported one non-empty mesh. M49 remained queued, with 36 further Arcade references awaiting submission.

F02 was submitted for 35 credits in Tripo share-only mode. Tripo listed both F02 and M49 as generated resources. Their raw GLB exports and Godot checks are pending. The verified submission manifest contains 35 further Arcade references.

The 63 archived Arcade sources passed the SHA-256, GLB header, and native Godot 4.8 mesh checks. Godot reported invalid tangents for 14 of the imported sources. The archive has 27 sources with embedded base color textures and 13 with skins. F02 and M49 still await export from Tripo.

The current raw-generation budget estimate covers 35 unsubmitted Arcade references and 226 other catalogue entries. At the observed Arcade rate of 35 credits per generation, the estimate is 9,135 credits against the last observed balance of 7,696. Prices for the other families and finishing costs still need verification.

The existing F02 and M49 Tripo jobs were exported at the unchanged balance of 7,696 credits. Both archived GLBs matched their downloads by SHA-256 and Godot 4.8 imported a non-empty mesh from each.

F03 was generated for 35 credits in Tripo share-only mode. Its archived raw GLB matched its download by SHA-256, and Godot 4.8 imported a non-empty mesh. F04 is next in the Arcade queue.

F04 was submitted in Tripo share-only mode for 35 credits and is queued under job ddd2e34b-d9cc-4da2-9d6b-369d5ea10865. The verified manifest contains 33 further Arcade references.

F06 was generated for 35 credits in Tripo share-only mode. Its archived raw GLB matched its download by SHA-256, and Godot 4.8 imported a non-empty mesh. F04 remains queued and F07 is next to submit.

F07 was generated for 35 credits in Tripo share-only mode. Its archived raw GLB matched its download by SHA-256, and Godot 4.8 imported a non-empty mesh. F04 remains queued and F08 is next to submit.

F08 was generated for 35 credits in Tripo share-only mode. Its archived raw GLB matched its download by SHA-256, and Godot 4.8 imported a non-empty mesh. F04 remains queued and F09 is next to submit.

F04 and F09 were exported from Tripo and archived with matching SHA-256 checksums. Godot 4.8 imported a non-empty mesh from each. F09 cost 35 credits in share-only mode and F04 completed on its existing job. F10 is next to submit.

F10 was generated for 35 credits in Tripo share-only mode. Its archived raw GLB matched its download by SHA-256, and Godot 4.8 imported a non-empty mesh. F11 is next in the Arcade queue.

F11 was generated for 35 credits in Tripo share-only mode. Its archived raw GLB matched its download by SHA-256, and Godot 4.8 imported a non-empty mesh. F13 is next in the Arcade queue.

F13 was generated for 35 credits in Tripo share-only mode. Its archived raw GLB matched its download by SHA-256, and Godot 4.8 imported a non-empty mesh. F14 is next in the Arcade queue.

F14 and F15 were submitted for 35 credits each in Tripo share-only mode. F15's archived raw GLB matched its download by SHA-256, and Godot 4.8 imported a non-empty mesh. F14 remains queued and F16 is next to submit.

F16 was generated for 35 credits in Tripo share-only mode. Its archived raw GLB matched its download by SHA-256, and Godot 4.8 imported a non-empty mesh. F14 remains queued and F17 is next to submit.

F14 and F17 were exported from Tripo and archived with matching SHA-256 checksums. Godot 4.8 imported a non-empty mesh from each. F17 cost 35 credits in share-only mode and F14 completed on its existing job. F18 is next to submit.

F18 and F19 were submitted for 35 credits each in Tripo share-only mode. F19's archived raw GLB matched its download by SHA-256, and Godot 4.8 imported a non-empty mesh. F18 remains queued and F22 is next to submit.

F18 and F22 were exported from Tripo and archived with matching SHA-256 checksums. Godot 4.8 imported a non-empty mesh from each. F22 cost 35 credits in share-only mode and F18 completed on its existing job. F23 is next to submit.

F23 and F26 were submitted for 35 credits each in Tripo share-only mode. F26's archived raw GLB matched its download by SHA-256, and Godot 4.8 imported a non-empty mesh. F23 remains queued and F27 is next to submit.

F23 and F27 were exported from Tripo and archived with matching SHA-256 checksums. Godot 4.8 imported a non-empty mesh from each. F27 cost 35 credits in share-only mode and F23 completed on its existing job. F29 is next to submit.

F29 was generated for 35 credits in Tripo share-only mode. Its archived raw GLB matched its download by SHA-256, and Godot 4.8 imported a non-empty mesh. F31 is next in the Arcade queue.

F31 was generated for 35 credits in Tripo share-only mode. Its archived raw GLB matched its download by SHA-256, and Godot 4.8 imported a non-empty mesh. F34 is next in the Arcade queue.

F34 was submitted in Tripo share-only mode for 35 credits and is queued under job 865c24d1-696d-41fc-96c1-7777e854a6cc. The verified manifest contains 13 further Arcade references.

F35 was generated for 35 credits in Tripo share-only mode. Its archived raw GLB matched its download by SHA-256, and Godot 4.8 imported a non-empty mesh. F34 remains queued and F37 is next to submit.

F34 and F37 were exported from Tripo and archived with matching SHA-256 checksums. Godot 4.8 imported a non-empty mesh from each. F37 cost 35 credits in share-only mode and F34 completed on its existing job. F38 is next to submit.

F38 was submitted in Tripo share-only mode for 35 credits and is queued under job d49bcb7b-6e2a-4b07-be1a-8c9361e1283a. The verified manifest contains 10 further Arcade references.

F38 completed on its existing Tripo job. Its archived raw GLB matched its download by SHA-256, and Godot 4.8 imported a non-empty mesh. F39 was submitted for 35 credits in share-only mode and remains queued. F40 is next to submit.

F39 completed on its existing Tripo job. Its archived raw GLB matched its download by SHA-256, and Godot 4.8 imported a non-empty mesh. F40 was submitted for 35 credits in share-only mode and remains queued. F41 is next to submit.

F41 was submitted in Tripo share-only mode for 35 credits and is queued under job f92da141-cbe4-4aa5-9def-2bd6b87f1418. F40 remains queued. The verified manifest contains seven further Arcade references.

F40 and F42 were exported from Tripo and archived with matching SHA-256 checksums. Godot 4.8 imported a non-empty mesh from each. F42 cost 35 credits in share-only mode. F41 remains queued and F44 is next to submit.

F41 and F44 were exported from Tripo and archived with matching SHA-256 checksums. Godot 4.8 imported a non-empty mesh from each. F44 cost 35 credits in share-only mode and F41 completed on its existing job. F45 is next to submit.

F45 was generated for 35 credits in Tripo share-only mode. Its archived raw GLB matched its download by SHA-256, and Godot 4.8 imported a non-empty mesh. F46 is next in the Arcade queue.

F46 was generated for 35 credits in Tripo share-only mode. Its archived raw GLB matched its download by SHA-256, and Godot 4.8 imported a non-empty mesh. F47 is next in the Arcade queue.

F47 was generated for 35 credits in Tripo share-only mode. Its archived raw GLB matched its download by SHA-256, and Godot 4.8 imported a non-empty mesh. F49 is next in the Arcade queue.

F49 and F50 were generated in Tripo share-only mode for 70 credits total. The Arcade source audit verified 100 GLBs and Godot 4.8 loaded 100 non-empty meshes. Godot reported invalid tangents for 14 identifiers. The audit found 73 sources without an embedded base-color texture and 87 without a skin. Agent finishing and gameplay review remain open.

The 30 canonical agent candidates passed Godot 4.8 native import and the existing cycle test (360 clips, 6,120 sampled poses). The exact candidate hashes and logs are under work/tripo-agents/reference-audit. The imported candidates emitted no invalid-tangent diagnostics. Surface topology, equipment coverage and tactical-scale review remain open.

A topology pass removed 37 degenerate triangles from the Magenta Pistol, Trench Sniper, Hooded Infiltrator, Holo Hacker, Blue Mohawk Scout, Ronin Duelist and Silver Pistol review candidates. The original buffer data and all non-index primitive references were preserved. A second cleanup pass found no remaining degenerate skinned triangles under the same test. Godot 4.8 passed 84 clips and 1,428 sampled poses. Evidence is under work/tripo-agents/reference-audit/agent-degenerate-repair. Seams and tactical-scale review remain open.

Convoy Crossing captured Walk, CoverStudy, Shoot and Melee for the seven repaired agents and their seven baselines. All four capture logs reached the native squad silhouette marker and the 28 paired actor crops had a maximum mean absolute RGB difference of 0.009141 on the 0�255 scale. The shell sessions reported exit status 1 despite producing all capture markers. See work/tripo-agents/reference-audit/agent-degenerate-repair for the captures and comparison. Close-up seam and grip checks remain open.

The Heavy armor review candidate has two unmeshed native mounts on the right forearm and shoulder. Godot 4.8 matched both attachments to their animated joints over 102 samples and passed all 12 clips. The candidate and logs are under work/tripo-agents/power-armor-references/power_armor_heavy/tripo-p1/socket-candidate. Visible props and their fitted offsets remain open.

The exact Heavy socket candidate passed the exported geometry audit with 4,958 triangles and no reported boundary, non-manifold, degenerate-face or weight issues. Convoy Crossing loaded both native mounts and passed Move, Minigun Spray and Rocket Volley across two Godot runs with exit code 0. Rocket Volley was verified as an area action. Dedicated animation and visible equipment remain open.

A Heavy armor palette trial selectively darkened the orange atlas regions. Godot 4.8 passed the Convoy Crossing Shoot case on the exact trial GLB, including both mounts. The before/after sheet shows less yellow in the armor plates, with bright upper-plate highlights still visible. Evidence is under the Heavy socket candidate's palette-review directory.

The Heavy armor exposure trial retained the graded atlas and reduced the base-color factor to 0.72. In matched Convoy Crossing captures, orange pixels with red at 250 or above fell from 696 to 491. The rougher material trial increased this count to 790. Both variants passed the native Shoot case with both mounts present. The exposure trial is the candidate for equipment fitting.

Arcade M29 now has a closed 4,834-triangle candidate with an embedded front-and-rear atlas and a 65-bone rig. Blender passed the exported animated GLB topology check, and Godot 4.8 passed 12 clips and 204 sampled poses. Visual movement, equipment fit and mission review remain open.

The exact M29 animated GLB loaded in Convoy Crossing. Godot 4.8 returned exit code 0 and captured Walk, CoverStudy, Shoot and Melee at tactical scale. Equipment fit and close-up hand review remain open.

Arcade M31, M35 and M39 passed Blender topology and native Godot import after local source-mesh repairs. M34, M37 and M38 need further work at their remaining topology defects. Evidence is under the corresponding human-reference-audit directories and m31-m39-topology-review.

M34, M37 and M38 passed Blender topology and native Godot import after repairing intersecting boundary loops. Godot rendered 18 static views of the six repaired Arcade meshes in the M31�M39 batch. The visual review and native checks are in m31-m39-topology-review. Textures and rigs remain open.

The six repaired M31�M39 agents have untextured rig candidates. Blender verified all six animated GLBs after export, and Godot 4.8 passed 72 clips and 1,224 sampled poses. The joint placement starts from M28 and still needs visual fitting, especially where bone heat used nearest-weight fallback. Evidence is under m31-m39-topology-review.

M31, M34 and M35 now have front-and-back atlases, weighted rigs and animated GLB candidates. Godot 4.8 passed 36 clips, 612 sampled poses and nine captures. The M31�M39 review directory contains the comparison sheet. Tactical motion and equipment validation remain open.

The six M31�M39 agents now have textured animation candidates. A visual defect on M39 led to reassignment of 301 vest vertices to nearby torso weights. The corrected candidate passed visual capture. The six exact review candidates passed Blender topology and Godot 4.8 cycle validation (72 clips and 1,224 poses). Tactical and equipment review remain open.

Convoy Crossing loaded all six exact textured M31�M39 candidates. Both Godot 4.8 runs exited successfully and captured 24 tactical animation poses. The reviewed M39 frames show no detached vest fragments. Equipment and resolved combat action tests remain open.

The equipped M29 candidate passed Blender topology, 12 Godot animation cycles and three native Convoy Crossing action cases. The drawn prop was visible in Shoot and hidden in Walk and Melee. The muzzle projection matched the game effect. The sampled magazine contact audit still found finger intersections, so grip fitting remains open.

A 125-offset sweep for M29 found no placement that eliminated all sampled right-hand intersections under the support-hand constraint. An offset trial lowered maximum sampled penetration to 0.55 mm on the right and 0.29 mm on the left, while increasing average finger gaps. It passed 12 animation cycles and the native Convoy Crossing fire check. Finger fitting remains open.

The six M31�M39 equipped candidates passed Blender topology and Godot checks covering 72 clips and 18 resolved Convoy Crossing cases. All six showed the drawn prop during Shoot and hid it during Walk and Melee. Finger contact needs further fitting, especially on M37. See the equipped-candidates evidence directory.

M34, M35 and M37 grip trials reduced sampled intersections and passed three native Convoy Crossing fire checks. Support-hand and finger fitting remain open. In a separate Arcade mesh batch, M41, M43, M44, M46, M47, M48 and M49 passed Blender topology and native Godot import after local repairs.

The seven repaired M41�M49 agents passed 84 clips and 1,428 sampled poses on their draft rigs. M41, M43 and M44 now also have textured animated candidates, verified through Blender topology, 36 Godot clips and nine static captures. M47 and M48 require particular attention during visual skinning review because of the larger nearest-weight fallback groups.

M46 through M49 now have projected front and rear atlases and animated GLB candidates. All seven textured M41�M49 candidates passed Blender topology and Godot 4.8 validation of 84 clips and 1,428 poses. The M46/M49 review frames show small detached fragments that need component-weight review.

M46 and M49 received targeted weight fixes on disconnected garment components. The detached fragments are absent in the compared front views. Blender verified both corrected GLBs and Godot 4.8 passed 24 clips and 408 sampled poses. Tactical and equipment review remain open.

The seven equipped M41�M49 GLBs passed Blender topology and Godot tests of 84 clips and 21 resolved Convoy Crossing cases. Finger contact remains open. M50 and eight early Arcade female mesh candidates also passed local topology and native static import checks. Evidence is under the m41-m49-topology-review and m50-f09-topology-review directories.

M50 and eight early Arcade female candidates passed 108 clips and 1,836 sampled poses on their draft rigs. The batch fit elbow and wrist anchors from local A-pose mesh sections. F09 required hair, eyewear and waist component reweighting, with the corrected candidate passing 12 clips and three visual checks. Textures and tactical review remain open.

M50 and F01�F03 have animated GLBs with projected front and rear atlases. Blender verified all four textured exports, and Godot 4.8 passed 48 clips and 816 sampled poses. Twelve views were rendered for the material review. Equipment and tactical review remain open.

The M50�F09 batch now has nine textured animated GLBs. Blender verified all nine exports and Godot 4.8 passed 108 clips and 1,836 sampled poses. F09 retains the hair, eyewear and waist weight fix after UV seam splitting. Equipment and tactical review remain open.

The F03 garment-weight fix removed the lateral strand in the compared poses. Nine M50�F09 equipped candidates passed Blender topology, 108 Godot clips and nine native fire cases. Walk, melee and grip review remain open for these exact candidates. A further nine F10�F19 sources passed local topology and static native import.

Nine M50�F09 equipped candidates passed 18 resolved Walk and Melee cases, completing 27 native action cases alongside the earlier fire checks. The F10�F19 mesh batch passed 108 clips on draft rigs. F10, F11, F13 and F14 also passed Blender topology and Godot checks with their front and rear atlases embedded.

All nine F10�F19 review models now have textured animated GLBs that pass Blender topology and Godot cycle checks. The five F15�F19 models have a fifteen-view inspection set. The nine equipped variants also passed 108 clips and 1,836 poses, with mission and grip tests still open.

The nine equipped F10�F19 candidates passed Blender topology and 27 native Convoy Crossing action cases. The equipped pieces were visible during fire and hidden during walk and melee. Sampled right-hand grip intersections reached 3.18 mm on F14 and 3.17 mm on F19. Grip adjustment and final artistic review remain open.

Five F20�F29 sources (F22, F23, F26, F27 and F29) now have closed meshes of 4,826 to 5,172 triangles. All five passed Blender topology and static Godot import. Textures, rigging and mission review remain open.

The five F20�F29 retopology candidates have draft rigs. Godot 4.8 passed 60 clips and 1,020 sampled poses. A fifteen-frame Walk, Shoot and Melee review exposed detached fragments on F27 and F29. Component weighting, textures and mission checks remain open.

F27 and F29 received component weight corrections on 262 and 427 vertices. The compared Walk, Shoot and Melee frames show the previously detached fragments in place. All five review GLBs passed Blender topology and 60 Godot clips across 1,020 poses. Texture and mission review remain open.

F22, F23, F26, F27 and F29 now have animated GLBs with dedicated front and rear textures. All five exports passed Blender topology and Godot 4.8 cycle checks across 60 clips and 1,020 poses. The fifteen-view review flagged close-up distortion on F26. Equipment and mission checks remain open.

F26 had two large boundary loops across the head before fan closure. Weight and projection trials left the visible faceting in place. A voxel-remeshed comparison candidate removed the radial artifacts in the reviewed close-up at 17,004 triangles. Projection seams and mission review remain open. The five-candidate comparison set passed Blender topology and 60 Godot clips across 1,020 poses.

F22, F23, F26, F27 and F29 passed 15 native Convoy Crossing action cases with their mounted equipment. The five exact GLBs passed Blender topology and 60 Godot clips across 1,020 poses. The right-hand grip review logged intersections up to 2.37 mm on F27 and 2.20 mm on F23. Grip and artistic review remain open.

Six F30�F39 candidates passed local topology, static native import and draft rig checks. Godot 4.8 sampled 72 clips and 1,224 poses. The 18-frame review flagged protruding hair strands on F37 and F38. Hair weights, textures and mission checks remain open.

F37 and F38 received head-component weight corrections on 637 and 650 vertices. The compared action frames show less frontal strand extension and no rear projection in the reviewed F38 fire pose. All six review GLBs passed Blender topology and 72 Godot clips across 1,224 poses. Textures and tactical review remain open.

F31, F34, F35, F37, F38 and F39 have animated GLBs with dedicated front and rear textures. All six passed Blender topology and 72 Godot clips across 1,224 poses. The 18-view review flagged visible hair projection seams. Equipment and tactical review remain open.

The six equipped F31�F39 candidates passed Blender topology, 72 Godot clips across 1,224 poses, and 18 native Convoy Crossing actions. The grip audit found the largest sampled intersections on F37, at 1.14 mm on the right and 0.39 mm on the left. Grip and artistic review remain open.

Nine F40�F50 candidates passed local topology, static Godot import and draft rig checks. Godot 4.8 tested 108 clips across 1,836 sampled poses. The 27-frame review flagged protruding fragments on F46 and F49. Component weighting, textures and tactical review remain open.

F46 and F49 received component weight corrections on 493 and 570 vertices. The compared poses show reduced protrusions, with fragments still visible around the F49 legs. All nine review GLBs passed Blender topology and 108 Godot clips across 1,836 poses.

F49 now transfers garment weights from the adjacent trouser surface to 209 vertices. The leg pieces follow the trousers in the compared Walk, Shoot and Melee frames. The exact F49 GLB passed Blender topology and the nine-model set passed 108 Godot clips across 1,836 poses.

Nine F40�F50 review models have animated GLBs with dedicated front and rear textures. All nine passed Blender topology and Godot 4.8 cycle checks across 108 clips and 1,836 poses. The 27-view review revealed a projection artifact on F47 hair. Equipment and tactical review remain open.

F47 now projects the rear atlas onto 166 additional hair triangles. The duplicate face pattern disappears from the ponytail in the compared close-up. The exact nine-model set passed Blender topology and 108 Godot clips across 1,836 poses. Equipment and tactical review remain open.

The nine equipped F40�F50 candidates passed Blender topology, 108 Godot clips across 1,836 poses, and 27 native Convoy Crossing actions. The grip audit found the largest sampled intersections on F41, at 4.50 mm on the right and 0.43 mm on the left. Grip and artistic review remain open.

The 27 textured Tripo sources were matched to their canonical candidates by SHA-256 and staged under their Arcade IDs. All 27 passed native import and 324 Godot clips across 5,508 poses. Blender passed seven candidates under the closed-mesh audit and flagged twenty with body or accessory defects. The original Tripo lineage is recorded under work/tripo-arcade-portraits/textured-lineage-review.

Accessory boundary repairs passed Blender on F25, F28, M03, M13, M18 and M45. F48 still has non-manifold edges on both blades. The seven candidates passed 84 Godot clips across 1,428 poses, with attachment and tactical review still open.

Boundary repair across material primitives closed both F48 katanas and the F12 medical case and lid. Both exact GLBs passed Blender topology and 24 Godot clips across 408 poses. Tactical visibility and visual review remain open.

Eight agents with repaired accessories loaded by their exact canonical IDs in Convoy Crossing. Two four-agent squads produced 32 native Walk, CoverStudy, Shoot and Melee captures. The run verifies animation selection. Resolved damage and close accessory visibility remain open for these candidates.

Compact closures reduced open body edges on Neon Blade, Street Medic and Psi Doctor. All three trial GLBs passed 36 Godot clips across 612 poses. Non-manifold edges remain, and the Street Medic and Psi Doctor trials introduced degenerate faces. These are comparison candidates pending further topology work.

Local branch removal and compact closures reduced non-manifold body edges to 4, 1 and 0 on Neon Blade, Street Medic and Psi Doctor. The exact exports passed 36 Godot clips across 612 poses. Open boundaries remain on all three, and one degenerate face remains on each medic candidate. The originals remain the reference.

The branch-repair candidates for Neon Blade, Street Medic and Psi Doctor retain 52, 42 and 26 open boundary components. Their largest spans are 113, 121 and 85 mm in model units. Eighteen Godot comparison frames show similar silhouettes, with image-mask overlap from 96.88% to 99.81% across nine pairs. The open contours still require local geometry work.

A second local closure trial reduced open body edges on Neon Blade, Street Medic and Psi Doctor to 300, 130 and 175. Street Medic and Psi Doctor report no non-manifold edges or degenerate faces in the trial exports. All three still have open boundaries. Godot passed 36 clips across 612 poses.

The larger simple-loop trial reduced open body edges to 254, 130 and 158 on Neon Blade, Street Medic and Psi Doctor. All three exports report zero non-manifold edges and degenerate faces, and passed 36 Godot clips across 612 poses. Complex boundaries remain the main source of open edges.

Decomposing branched boundaries into cycles and closing each with a separate weighted center produced closed GLBs for Neon Blade, Street Medic and Psi Doctor. Blender reported zero open, non-manifold or degenerate geometry on all three. Godot passed 36 clips and 612 poses, and 18 comparison frames were reviewed. Tactical validation remains open.

The closed Neon Blade, Street Medic and Psi Doctor candidates loaded by their exact canonical IDs in Convoy Crossing. Fourteen native animation selections included MedicalAid and PsiCast. The katana and medical case were visible in their intended clips. The Psi Doctor export has no EquipmentPsi mesh. Resolved effects and final visual review remain open.

Cycle-based closure produced closed Blender-verified candidates for F05, F36, M33 and M40. Five other candidates retain open edges or a degenerate face. Both Godot passes succeeded across 108 and 84 clips respectively. Visual and tactical checks remain open for these exports.

The closed F05, F36, M33 and M40 exports loaded under their canonical IDs in Convoy Crossing and produced 16 native action captures. The remaining topology work includes small loops on M30 and M32, larger loops on F33 and M36, and one degenerate face on F32.

The remaining F32, F33, M30, M32 and M36 candidates passed the closed-mesh Blender audit and 60 Godot clips across 1,020 poses. The larger patches on F33 and M36 need visual review, and all five need tactical checks on these exact exports.

The five closed F32, F33, M30, M32 and M36 candidates loaded by their canonical IDs in Convoy Crossing and produced 20 native animation captures. Twelve comparison frames on F33 and M36 showed similar silhouettes after the larger closures. Resolved combat effects and detailed artistic review remain open.

The consolidated 27-agent textured catalogue passed Blender topology, 27 Godot native imports and 324 clips across 5,508 poses. All 27 exact hashes now have native Convoy Crossing action captures. This verifies model loading and clip selection. Resolved effects, grip and artistic acceptance remain open.

The Arcade review set has 100 exact GLBs. All passed native Godot import and 1,200 clips across 20,400 poses. The strict Blender audit passed 85 exports and flagged 15, listed in the Arcade coverage review repair queue.

Accessory closures brought ten of the fifteen flagged Arcade exports through the strict Blender audit. The five remaining exports have three to 24 open body edges. All fifteen repaired candidates passed 180 Godot clips across 3,060 poses.

M04, M05, M07, M08 and M09 passed Blender topology and 60 Godot clips across 1,020 poses after body boundary closure. The closed Arcade manifest now identifies 100 verified geometry exports by SHA-256. Mission and visual checks on the fifteen repaired variants remain open.

All fifteen repaired Arcade variants loaded from their verified hashes in Convoy Crossing. Three squads produced 60 native Walk, CoverStudy, Shoot and Melee captures. Resolved effects and final visual acceptance remain open.

The first enemy generation batch has a native Godot import pass for enemy_commander. The archived GLB hash and import log are under work/tripo-enemies/generation.

The Corp 37 commander joins the enemy generation archive with a verified native Godot import.

The Corp 37 elite GLB has passed native Godot import and is archived with its hash and import log.

The Corp 37 grunt GLB passed native Godot import and is archived with its hash and import log.

The Corp 37 heavy GLB passed native Godot import and is archived with its hash and import log.

The armored Corp 37 commander has a verified native Godot import and an archived GLB with its SHA-256.

The armored Corp 37 elite and grunt GLBs are archived and both passed native Godot import.

Tripo enemy generation: Godot 4.8 loaded the Corp 37 heavy and psi armor GLBs with one mesh each. The native import logged invalid tangents for both. The generation phase has 10 of 127 enemy models loaded; tangent correction remains for the final adaptation phase.

The armored Corp 37 sniper GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for later correction. The enemy generation phase now has 11 of 127 enemy models loaded.

Godot 4.8 loaded the Corp 37 psi and sniper and the Corp Samurai commander with one mesh each. All three reported invalid tangents for the final adaptation phase. The enemy generation phase now has 14 of 127 enemy models loaded.

The Corp Samurai elite GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 15 of 127 enemy models loaded.

The Corp Samurai grunt GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 16 of 127 enemy models loaded.

The Corp Samurai heavy GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 17 of 127 enemy models loaded.

The armored Corp Samurai commander GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 18 of 127 enemy models loaded.

The armored Corp Samurai elite GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 19 of 127 enemy models loaded.

The armored Corp Samurai grunt GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 20 of 127 enemy models loaded.

The armored Corp Samurai heavy GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 21 of 127 enemy models loaded.

The armored Corp Samurai psi GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 22 of 127 enemy models loaded.

The armored Corp Samurai sniper GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 23 of 127 enemy models loaded.

The Corp Samurai psi GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 24 of 127 enemy models loaded.

The Corp Samurai sniper GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 25 of 127 enemy models loaded.

The standard enemy elite GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 26 of 127 enemy models loaded.

The standard enemy grunt GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 27 of 127 enemy models loaded.

The standard enemy heavy GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 28 of 127 enemy models loaded.

The first mutant GLB (enemy_mutant_01_hulk) loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 29 of 127 enemy models loaded.

The Spine Stalker GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 30 of 127 enemy models loaded.

The Acid Psychic GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 31 of 127 enemy models loaded.

The Four Arm Brawler GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 32 of 127 enemy models loaded.

The Irradiated Medic GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 33 of 127 enemy models loaded.

The Pit Fighter GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 34 of 127 enemy models loaded.

The Sewer Veil and Crystal Growth GLBs each load with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 36 of 127 enemy models loaded.

The Toxin Carrier GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 37 of 127 enemy models loaded.

The Bone Blade GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 38 of 127 enemy models loaded.

The Cyber Graft GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 39 of 127 enemy models loaded.

The Plague Monk GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 40 of 127 enemy models loaded.

The Scrap Shield GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 41 of 127 enemy models loaded.

The Crawler GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 42 of 127 enemy models loaded.

The Horned Warlord GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 43 of 127 enemy models loaded.

The Gasmask Scavenger GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 44 of 127 enemy models loaded.

The Glowing Vein GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 45 of 127 enemy models loaded.

The Blind Sonar GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 46 of 127 enemy models loaded.

The Hive Scarred GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 47 of 127 enemy models loaded.

The Rust Mangler GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 48 of 127 enemy models loaded.

The Sewer Boar GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 49 of 127 enemy models loaded.

The Two Head Hound GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 50 of 127 enemy models loaded.

The Rat King GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 51 of 127 enemy models loaded.

The Rad Stag GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 52 of 127 enemy models loaded.

The Six Leg Wolf GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 53 of 127 enemy models loaded.

The Plated Crocodile GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 54 of 127 enemy models loaded.

The Vulture Raptor GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 55 of 127 enemy models loaded.

The Mole Brute GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 56 of 127 enemy models loaded.

The Horned Bear GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 57 of 127 enemy models loaded.

The Acid Lizard GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 58 of 127 enemy models loaded.

The Cyber Hyena GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 59 of 127 enemy models loaded.

The Bone Panther GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 60 of 127 enemy models loaded.

The Mutant Elk GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 61 of 127 enemy models loaded.

The Scarab Dog GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 62 of 127 enemy models loaded.

The Cave Gorilla GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 63 of 127 enemy models loaded.

The Quillback Beast and Scrap Turtle GLBs each load with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 65 of 127 enemy models loaded.

The Irradiated Cougar GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 66 of 127 enemy models loaded.

The Mandible Horse GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 67 of 127 enemy models loaded.

The Bat Wing Dog GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 68 of 127 enemy models loaded.

The mutant commander GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 69 of 127 enemy models loaded.

The mutant elite GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 70 of 127 enemy models loaded.

The mutant grunt GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 71 of 127 enemy models loaded.

The mutant heavy GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 72 of 127 enemy models loaded.

The Novatek hybrid commander GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 73 of 127 enemy models loaded.

The Novatek hybrid elite GLB loads with one mesh in Godot 4.8. The importer reported invalid tangents for the final adaptation phase. The enemy generation phase now has 74 of 127 enemy models loaded.

## Production du catalogue 3D

1. Générer et archiver les exports GLB texturés dans Tripo Studio, dans l’ordre suivant : agents, ennemis, robots (45), véhicules, armes et équipements. Réutiliser les exports déjà archivés qui correspondent au catalogue. Conserver les fichiers sources de Téléchargements et utiliser les crédits disponibles en mode Partage uniquement.
2. Pour chaque export, vérifier uniquement le chargement natif du GLB dans Godot et la présence d’un maillage. Consigner le résultat par identifiant. Reporter les avertissements sans échec de chargement à la phase finale. Distinguer une tentative échouée d’un import réussi dans le registre.
3. Une fois toutes les familles générées et leurs imports vérifiés, traiter ensemble la retopologie, le rig, les animations, les matériaux, les points d’attache, l’intégration au jeu et la validation visuelle à distance de jeu.

Le soldat hybride Novatek porte le total a 75/127 ennemis charges. Le journal "enemy_novatek_hybrid_grunt-import.log" confirme un maillage et le journal moteur signale des tangentes invalides a corriger en phase finale.

Godot 4.8 a charge un maillage pour chacun des deux GLB hybrides Novatek, lourd et psi. Le total est de 77/127 ennemis. Les deux journaux moteur signalent des tangentes invalides a traiter en phase finale.

Le sniper hybride Novatek et l'ennemi psi ont chacun charge un maillage dans Godot 4.8. Total : 79/127 ennemis. Les deux exports signalent des tangentes invalides, a traiter en phase finale.

Sawblade Marauder charge un maillage dans Godot 4.8. Total : 80/127 ennemis. Le journal moteur signale des tangentes invalides a traiter en phase finale.

Scrap Sniper charge un maillage dans Godot 4.8. Total : 81/127 ennemis. Le journal moteur signale des tangentes invalides a traiter en phase finale.

Chain Hook et Wasteland Medic chargent chacun un maillage dans Godot 4.8. Total : 83/127 ennemis. Les deux journaux moteur signalent des tangentes invalides a traiter en phase finale.

Tire Armor Brute et Flame Lancer chargent chacun un maillage dans Godot 4.8. Total : 85/127 ennemis. Les deux journaux moteur signalent des tangentes invalides a traiter en phase finale.

Shield Brawler et Mohawk Duelist chargent chacun un maillage dans Godot 4.8. Total : 87/127 ennemis. Les deux journaux moteur signalent des tangentes invalides a traiter en phase finale.

Dust Preacher charge un maillage dans Godot 4.8. Total : 88/127 ennemis. Le journal moteur signale des tangentes invalides a traiter en phase finale.

Nailgunner charge un maillage dans Godot 4.8. Total : 89/127 ennemis. Le journal moteur signale des tangentes invalides a traiter en phase finale.

Drone Scavenger, Explosive Thrower et Armored Queen chargent chacun un maillage dans Godot 4.8. Total : 92/127 ennemis. Les journaux moteur signalent des tangentes invalides a traiter en phase finale.

Skull Helm Heavy, genere en H3.0 avec textures 2K pour 30 credits, charge un maillage dans Godot 4.8. Total : 93/127 ennemis. Le journal moteur signale des tangentes invalides a traiter en phase finale.

L'import natif Godot 4.8 de la copie adaptee de Skull Helm Heavy charge un maillage sans erreur de tangentes. La copie sous work/tripo-enemies/adaptation omet l'attribut TANGENT et conserve le bloc binaire et ses trois textures. Les journaux du test et le manifeste accompagnent le GLB. Le rendu en jeu reste a verifier.

Cinq GLB adaptes (Sawblade Marauder, Tire Armor Brute, Flame Lancer, Scrap Sniper et Chain Hook) chargent chacun un maillage dans Godot 4.8 sans erreur de tangentes. Chaque copie conserve les trois textures sources. Preuves : work/tripo-enemies/adaptation/raiders-first-five-import.json, raiders-first-five-import.log et raiders-first-five-engine.log.

Les huit raiders de Wasteland Medic a Armored Queen chargent chacun un maillage dans Godot 4.8 sans erreur de tangentes. Les preuves sont dans work/tripo-enemies/adaptation/raiders-second-batch-{import.json,import.log,engine.log}. Les 14 raiders archives ont desormais une copie corrigee et un test natif reussi.

Les six hybrides Novatek (commandant, elite, soldat, lourd, psi et sniper) chargent chacun un maillage dans Godot 4.8 sans erreur de tangentes. Preuves par identifiant : work/tripo-enemies/adaptation/novatek-hybrids-{import.json,import.log,engine.log}. Total corrige : 20 GLB.

Dix GLB du lot Commander, Corp 37 et Corp Samurai corriges et charges dans Godot 4.8 : 10 reussites, zero echec et aucune erreur de tangentes. Total : 30 GLB corriges. Identifiants, sommes de controle et journaux dans work/tripo-enemies/adaptation/enemy-batch-04-{import.json,import.log,engine.log}.

Douze GLB du lot Corp Samurai, ennemis generiques et Hulk mutant corriges. Godot 4.8 a charge un maillage par fichier sans erreur de tangentes. Total : 42 GLB corriges. Identifiants, sommes de controle et journaux dans work/tripo-enemies/adaptation/enemy-batch-05-{import.json,import.log,engine.log}.

Seize GLB de mutants archives, de Spine Stalker a Hive Scarred, corriges et testes dans Godot 4.8. Un maillage par modele, zero echec et aucune erreur de tangentes. Total : 58 GLB corriges. Identifiants, sommes de controle et journaux dans work/tripo-enemies/adaptation/enemy-batch-06-{import.json,import.log,engine.log}.

Rust Mangler et quinze animaux mutants corriges et testes dans Godot 4.8. Un maillage par modele, zero echec et aucune erreur de tangentes. Total : 74 GLB corriges. Identifiants, sommes de controle et journaux dans work/tripo-enemies/adaptation/enemy-batch-07-{import.json,import.log,engine.log}.

Huit GLB supplementaires (Irradiated Cougar, Mandible Horse, Bat Wing Dog, quatre mutants generiques et Psi) corriges et testes dans Godot 4.8. Un maillage par modele, zero echec et aucune erreur de tangentes. Total : 82 GLB corriges. Preuves work/tripo-enemies/adaptation/enemy-batch-08-{import.json,import.log,engine.log}.

Les onze derniers GLB ennemis archives ont ete retestes individuellement. Les onze signalaient des tangentes invalides dans la source et leurs copies corrigees chargent chacune un maillage dans Godot 4.8 sans cette erreur. Les 93 ennemis archives sur 127 ont une copie corrigee. Preuves du lot : work/tripo-enemies/adaptation/enemy-batch-09-{import.json,import.log,engine.log}.

Skull Helm Heavy : decimation Blender 4.5.17 de 970804 a 24000 triangles. Le GLB de 7301604 octets conserve les UV et les trois textures embarquees. Godot 4.8 a charge un maillage sans erreur de tangentes. Preuves work/tripo-enemies/adaptation/optimized.

Skull Helm Heavy : la decimation directe laissait 14586 aretes de bord. La soudure de 22723 sommets coincidents avant decimation donne 24000 triangles, sans bord ouvert, branche, arete libre ni face degeneree selon Blender 4.5.17. Le GLB de controle charge un maillage dans Godot 4.8 sans erreur de tangentes. Preuves work/tripo-enemies/adaptation/optimized/welded.

Skull Helm Heavy : captures Godot 4.8 a cadrage identique de la source (970804 triangles) et de la copie soudee (24000 triangles). La vue de face conserve la silhouette, les pointes des epaulieres et les textures visibles. La masse est solidaire du maillage dans cette version a une primitive. Preuves work/tripo-enemies/adaptation/optimized/welded/{source.png,reduced.png,source-capture.log,reduced-capture.log}.

Skull Helm Heavy : quatre captures Godot 4.8 de profil et de dos, a angles et cadrages apparies. La copie a 24000 triangles conserve le contour du casque, des epaulieres et du tissu dechire. Les reflets varient legerement sur le baudrier et les plaques. Preuves work/tripo-enemies/adaptation/optimized/welded/{source-side.png,reduced-side.png,source-rear.png,reduced-rear.png}.

Skull Helm Heavy : apres soudure de controle a 1e-6, Blender trouve une seule composante connexe dans la source (485400 sommets) et dans la version reduite (11998). La masse ne peut donc pas etre extraite par separation automatique des ilots. Preuves work/tripo-enemies/adaptation/optimized/welded/{check-components.py,source-components.log,components.log}.

Soldat hybride Novatek : soudure avant decimation, 4974246 vers 23998 triangles. Blender 4.5.17 confirme zero bord ouvert, branche, arete libre et face degeneree. Godot 4.8 a charge et capture les deux GLB. En vue de profil, silhouette et couleurs proches; texture de peau et plis plus lisses sur la copie. Preuves work/tripo-enemies/adaptation/optimized, prefixe enemy_novatek_hybrid_grunt.

Soldat hybride Novatek : quatre captures Godot 4.8 a cadrages apparies de face et de dos. La source et la copie reduite montrent un gant droit detache sous le haut du bras. Les vues confirment un defaut de la source qui bloque la validation du rig de ce bras. La silhouette et le harnais restent proches, les plis et le relief de peau sont plus lisses apres reduction. Preuves work/tripo-enemies/adaptation/optimized, prefixe enemy_novatek_hybrid_grunt et suffixes source-front, reduced-front, source-back, reduced-back.

Elite hybride Novatek : maillage reduit de 4999352 a 24000 triangles avec UV. Blender 4.5.17 confirme une topologie fermee sans branche, arete libre ni face degeneree. Godot 4.8 charge le modele et capture une vue statique avec les deux mains visibles. Preuves work/tripo-enemies/adaptation/optimized, prefixe enemy_novatek_hybrid_elite.

Elite hybride Novatek : Blender confirme une seule composante de 11990 sommets apres soudure de controle. Les captures Godot 4.8 de profil et de dos montrent une tete avancee, des bras bas et des appuis asymetriques. Il faut ajuster les articulations a cette pose avant ponderation. Preuves work/tripo-enemies/adaptation/optimized/enemy_novatek_hybrid_elite-{components.log,side.png,rear.png,side.log,rear.log}.

Elite hybride Novatek : premier rig local de 18 os ajuste approximativement a la pose de repos, 16172 sommets ponderes par bone heat. Godot 4.8 importe un maillage skinned de 24000 triangles. Preuves work/tripo-enemies/adaptation/optimized : GLB rigged, rig-novatek-elite.py, novatek-elite-rig.log et novatek-elite-rigged-import.log.

Elite hybride Novatek : clip de controle JointRangeTest exporte et lu dans Godot 4.8. Angles mesures au milieu du clip : environ 39,87 degres aux deux coudes et 24,92 aux deux genoux. Capture inspectee : mouvement visible, pincement a revoir au coude gauche. Preuves work/tripo-enemies/adaptation/optimized/novatek-elite-{joint-test.log,flex.png} et enemy_novatek_hybrid_elite-joint-test.glb.

Elite hybride Novatek : comparaison de trois clips de flexion dans Godot 4.8 (axe local initial, signe du coude gauche inverse, puis axe transversal du personnage converti en espace local). Les variantes atteignent environ 40 degres aux coudes et 25 aux genoux. Inverser le signe change la direction du mouvement, mais le pincement visible du coude gauche persiste. Preuves work/tripo-enemies/adaptation/optimized, captures novatek-elite-flex*.png et journaux associes.

Elite hybride Novatek : pivot du coude gauche recentre a partir des coupes du maillage, puis recalcul des poids par bone heat (16172/16172 sommets). Godot 4.8 relit JointRangeTest avec environ 39,87 degres aux coudes et 24,92 aux genoux. La capture montre encore une cassure locale de l avant-bras gauche. Preuves work/tripo-enemies/adaptation/optimized, prefixe novatek-elite-elbow-fit.

Elite hybride Novatek : poignet et axe de la main gauche recentres sur les coupes du maillage, 16172 sommets reponderes. Godot 4.8 relit la meme flexion a environ 40 degres. Les vues de profil appariees montrent un effet faible et le pli du coude reste visible. Candidat conserve pour comparaison. Preuves work/tripo-enemies/adaptation/optimized, prefixe novatek-elite-wrist-fit.

Elite hybride Novatek : transition des poids lissee sur 231 sommets du proxy soude du coude gauche, puis transfert sur les 16172 sommets du GLB. Test Godot 4.8 a 39,87 degres reussi. Le profil montre un contour legerement adouci autour du coude, avec un pli encore visible. Preuves work/tripo-enemies/adaptation/optimized, prefixe novatek-elite-elbow-smooth.

Elite hybride Novatek : six clips CyberCity transferes sur le rig de 18 os (Idle, Walk, Run, Melee, Hit, Death). Godot 4.8 valide 6/6, 17 a 18 pistes par clip, poses finies et mouvement des clips hors Idle. Les captures Walk et Melee montrent une torsion du bras et des appuis a corriger avant integration. Preuves work/tripo-enemies/adaptation/optimized : enemy_novatek_hybrid_elite-actions.glb, novatek-actions.log et dossier novatek-elite-actions.

Elite hybride Novatek : variante de locomotion conservant 40 pour cent des rotations de bras transferees sur Walk et Run, relativement a la pose de repos. Godot 4.8 valide les six clips et 54 poses echantillonnees. Les bras restent plus bas sur les vues Walk inspectees; les contacts au sol et la torsion en melee restent ouverts. Preuves work/tripo-enemies/adaptation/optimized/novatek-actions-gait.log et dossier novatek-elite-actions-gait.

Elite hybride Novatek : mesure Blender sur 33 poses de Walk. Avant ajustement, le sommet le plus bas varie de -0,05663 a +0,03873 unite; apres ajustement vertical du bassin, de -0,00187 a +0,00170. Godot 4.8 valide les six clips du GLB ajuste. La course conserve sa phase aerienne; glissement horizontal, poses de melee et integration en mission restent a verifier. Preuves work/tripo-enemies/adaptation/optimized : novatek-ground-{audit,adjusted}.csv, novatek-walk-ground-native.log et enemy_novatek_hybrid_elite-walk-ground.glb.

Elite hybride Novatek : audit Blender de la marche corrigee, 65 poses et deux pieds. Avec un seuil de 0,02 unite entre la semelle ponderee et le sol, le recul longitudinal median de la cheville en appui est de 0,86 unite/s a gauche et 0,34 a droite. Le deplacement lateral cumule vaut 0,014 et 0,040 unite. Les deux appuis appellent des compensations differentes; ce test local ne mesure pas une trajectoire en mission. Preuves work/tripo-enemies/adaptation/optimized/novatek-foot-drift.{py,csv,log}.

Elite hybride Novatek : trajectoires Godot rectilignes de meme longueur (0,6651 unite par cycle), 65 poses chacune. La compensation longitudinale par phase reduit la vitesse RMS de glissement des chevilles en appui de 0,4488 a 0,1283 unite/s. Les phases utilisent le seuil de semelle de l audit Blender. Preuves work/tripo-enemies/adaptation/optimized/novatek-phase-route*. Le glissement lateral et le comportement en mission restent ouverts.

Elite hybride Novatek : variante Melee avec rotation axiale des avant-bras et des mains ramenee a 35 pour cent de la valeur transferee. Godot 4.8 valide les six clips sur 54 poses. La comparaison au meme instant (Melee-03) montre un effet visuel faible; la flexion forte du bras persiste. Candidat experimental conserve dans work/tripo-enemies/adaptation/optimized, avec novatek-melee-twist.log et les captures novatek-elite-melee-twist.

Elite hybride Novatek : GLB avec reperes provisoires GripLeft et GripRight centres sur les paumes. Godot 4.8 importe les reperes sous BoneAttachment3D. Sur neuf poses Melee, apres actualisation du squelette, derive locale maximale inferieure a 8e-8 unite pour chaque repere. L orientation et le placement d un accessoire equipe restent a verifier. Preuves work/tripo-enemies/adaptation/optimized : enemy_novatek_hybrid_elite-grips.glb et novatek-grip-test.log.

Elite hybride Novatek : test de prise droite dans Godot avec un cylindre calibre de 0,18 unite, faute d accessoire du catalogue identifie pour cette unite. Six captures Idle et Melee; le cylindre suit la paume et passe pres de la cuisse en flexion. La prise avec un accessoire de jeu et son alignement final restent a verifier. Preuves work/tripo-enemies/adaptation/optimized/novatek-equipped-check et journal homonyme.

Elite hybride Novatek : la doctrine du jeu prevoit un tir de precision pour les elites et commandants (game/combat/precision_orders.py). Ajout du clip Shoot au GLB de controle, avec conservation du recalage de la marche et des attaches. Godot 4.8 valide 7 clips sur 63 poses. Shoot-03 montre une visee trop basse et des mains proches du torse; le clip reste experimental. Preuves work/tripo-enemies/adaptation/optimized/novatek-precision.log et dossier novatek-elite-precision.

Elite hybride Novatek : variante Shoot avec bras droit avance, avant-bras oriente a environ 1,7 degre au-dessus de l horizontale du modele au plateau, et transition progressive. Godot 4.8 valide 7 clips sur 63 poses. Shoot-03 montre la main droite en avant du torse. L orientation de la prise avec equipement et le tir en mission restent a verifier. Preuves work/tripo-enemies/adaptation/optimized/novatek-aim-fit.log et novatek-elite-aim-fit/Shoot-03.png.

Elite hybride Novatek : fixture Godot Convoy Crossing avec carte GLB native et catalogue temporaire. Le rendu de combat selectionne individual/enemy_novatek_hybrid_elite et declenche Shoot via l action fire du token. Capture inspectee a 0,23 s. Rail Sniper et VTOL utilisent leurs sprites dans cette fixture. Preuves work/tripo-enemies/adaptation/optimized/mission-probe/{probe.gd,probe.log,novatek-shoot.png}.

Elite hybride Novatek : dans la fixture Convoy Crossing, le chemin de deplacement visuel normal deplace le candidat d une case (3,1) vers (4,1). Godot confirme le clip Walk et une phase indexee par la distance, ainsi que l arrivee du token et un deplacement 3D de 0,981 unite. Preuves work/tripo-enemies/adaptation/optimized/mission-probe/{probe-walk.gd,probe-walk.log,novatek-walk.png}. La compensation par phase mesuree en isolation reste a evaluer dans la mission.

Elite hybride Novatek : minutage de Walk remappe selon la distance d appui. Une composante lineaire de 10 pour cent garde les cles strictement croissantes. La variante charge et joue Walk dans Convoy Crossing, arrive sur la case cible apres 0,982 unite de trajet 3D. Preuves work/tripo-enemies/adaptation/optimized/mission-probe-phase/{probe-walk.log,novatek-walk.png}. Le gain de glissement mesure en isolation reste a quantifier en mission.

Elite hybride Novatek : comparaison image par image des variantes Walk sur la meme case de Convoy Crossing, a 60 images/s fixes. Les deux atteignent (4,1). Le seuil de semelle sous 0,02 unite ne laisse que 2 a 3 intervalles par pied. La vitesse horizontale RMS baisse pour le pied droit (5,76 vers 2,36 unite/s) et augmente pour le gauche (1,31 vers 2,38). Echantillon insuffisant pour valider un gain general en mission. Preuves work/tripo-enemies/adaptation/optimized/novatek-mission-contacts.log et walk-contacts.csv dans les deux fixtures.

Elite hybride Novatek : comparaison sur six cases rectilignes de Convoy Crossing, de (3,1) a (9,1). Les deux variantes Walk arrivent et parcourent 5,897 unites mesurees. Sur 33 intervalles d appui par variante, le RMS horizontal du pied droit passe de 5,25 a 2,39 unite/s, celui du gauche de 2,00 a 2,30. Le seuil d appui utilise une semelle estimee. Preuves work/tripo-enemies/adaptation/optimized/novatek-mission-multiple.log et walk-multiple-contacts.csv dans les deux fixtures.

Elite hybride Novatek : deux variantes Walk testees sur six cases avec virage a 90 degres dans Convoy Crossing. Arrivee commune en (0,4). Avec compensation, le glissement horizontal RMS mesure au pied droit baisse de 4,70 a 2,40 unite/s; au pied gauche il monte de 1,98 a 2,90. Le seuil d appui repose sur une semelle estimee. Preuves work/tripo-enemies/adaptation/optimized/novatek-mission-turn.log et walk-turn-contacts.csv dans les deux fixtures.

Elite hybride Novatek : variante Walk melangeant 55 pour cent de compensation et 45 pour cent de minutage lineaire. Godot termine les deux trajets de six cases. RMS gauche/droit : 1,60/1,72 en ligne droite et 1,72/1,81 en virage, contre 2,00/5,25 et 1,98/4,70 sans compensation. La variante est retenue pour revue; la semelle reste estimee et le catalogue actif intact. Preuves work/tripo-enemies/adaptation/optimized/novatek-mission-balanced-*.log et mission-probe-balanced.

Elite hybride Novatek : trois captures a la distance tactique de Convoy Crossing, aux images 8, 24 et 42 du trajet avec virage. La silhouette voutee, le casque clair et le marquage ennemi restent lisibles; le contact fin des pieds reste difficile a juger en image fixe. Le token atteint (0,4). Preuves work/tripo-enemies/adaptation/optimized/mission-probe-balanced/{walk-distance-08.png,walk-distance-24.png,walk-distance-42.png,review.log}.

Elite hybride Novatek : sequence silencieuse de revue du virage dans Convoy Crossing, 24 images Godot, 1280x720, 30 i/s, 0,8 s. MP4 decode sans erreur. Six images echantillonnees montrent l acteur lisible pendant le trajet; la revue artistique continue des appuis et de l equipement reste ouverte. Preuves work/tripo-enemies/adaptation/optimized/mission-probe-balanced/{novatek-walk-review.mp4,walk-review-contact-sheet.png,video.log}.

Lourd hybride Novatek : soudure avant decimation, 4982476 vers 24000 triangles. Blender 4.5.17 confirme une topologie fermee, sans branche, arete libre ni face degeneree. Godot 4.8 a charge et capture les deux GLB. De dos, le casque, le volume lateral et les plaques restent reconnaissables. Preuves work/tripo-enemies/adaptation/optimized, prefixe enemy_novatek_hybrid_heavy.

Lourd hybride Novatek : captures Godot 4.8 de face et de profil a cadrage identique source/copie. Le bouclier, le casque et la posture sont conserves; les reflets et details fins du visage sont plus lisses. Blender trouve une seule composante de 11924 sommets apres soudure de controle. Le bouclier ne se separe donc pas par ilots. Preuves work/tripo-enemies/adaptation/optimized, prefixe enemy_novatek_hybrid_heavy.

Lourd hybride Novatek : projections orthogonales des 11924 sommets et audit des aretes coupees. Le bouclier occupe le cote X negatif, mais un plan X=-0,21 traverse aussi la botte (aretes de Z=0,007 a 0,595). Une coupe plane sur toute la hauteur est ecartee. Preuves work/tripo-enemies/adaptation/optimized/novatek-heavy-shield-probe.csv et novatek-heavy-shield-projections.png.

Lourd hybride Novatek : masque colore de 3550 faces teste dans Godot 4.8. La selection couvre le bord superieur et la majeure partie de la plaque basse, mais laisse des portions de la face interne et de la jonction a la main. Le GLB de controle conserve ses 24000 triangles. Preuves work/tripo-enemies/adaptation/optimized/novatek-heavy-shield-mask-refined.{png,log}.

Lourd hybride Novatek. Godot 4.8 importe le prototype de separation du bouclier avec deux maillages et 24 000 triangles (20 450 pour le corps, 3 550 pour la plaque). Le controle Blender echoue avec 166 aretes ouvertes sur chaque piece, sans branche, arete libre ni face degeneree. Preuves dans work/tripo-enemies/adaptation/optimized/novatek-heavy-shield-split*.log.

Lourd hybride Novatek. Fermeture automatique rejetee apres reimport Blender. Corps avec 26 aretes ouvertes et 8 aretes a plus de deux faces, bouclier avec 149 aretes ouvertes. Le contour avant fermeture presente sept sommets de degre quatre aux memes positions sur les deux pieces. Corriger la selection autour de ces sommets avant de fermer les boucles. Preuves work/tripo-enemies/adaptation/optimized/novatek-heavy-shield-{cap-topology,boundary}.log.

Lourd hybride Novatek. Six changements de selection eliminent les sept croisements du contour avant fermeture, tout en conservant 24 000 triangles. Le remplissage Blender reste invalide apres reimport. Corps avec 146 aretes ouvertes, bouclier avec 21 aretes ouvertes et 11 aretes a plus de deux faces. Preuves work/tripo-enemies/adaptation/optimized/novatek-heavy-shield-simple*.log.

Lourd hybride Novatek. Fermeture experimentale par triangles autour du centre de chacune des quatre boucles (146, 5, 4 et 3 aretes). Blender confirme apres reimport deux maillages sans arete ouverte, branche ni face degeneree. Godot 4.8 importe 24 316 triangles, deux maillages, sans rig ni clip et enregistre une capture. Les croisements de faces et les textures de fermeture restent a verifier. Preuves work/tripo-enemies/adaptation/optimized/novatek-heavy-shield-fan* et enemy_novatek_hybrid_heavy-shield-fan.glb.

Lourd hybride Novatek. Copie Godot avec bouclier ecarte de 0,26 unite et surfaces de fermeture colorees. Import de 2 maillages et 24 316 triangles, capture enregistree. Le BVH Blender signale 231 paires de triangles fermeture-coque sur le corps et 61 sur le bouclier, hors paires partageant un sommet. La fermeture en eventail est rejetee pour le rig. Preuves work/tripo-enemies/adaptation/optimized/novatek-heavy-shield-exploded.{log,png} et novatek-heavy-shield-exploded-godot.log.

Lourd hybride Novatek. Triangulation sur le contour par diagonales courtes, avec un sommet decale de 0,0001 unite pour fermer une boucle triangulaire du bouclier deja occupee par une face. Apres reimport Blender, les deux maillages (24 302 triangles) restent fermes. Le BVH passe de 231 a 17 paires fermeture-coque pour le corps et reste a 61 pour le bouclier. Il detecte aussi 6 et 5 paires entre faces de fermeture. Prototype non retenu pour le rig. Preuves work/tripo-enemies/adaptation/optimized/novatek-heavy-shield-contour*.log.

Lourd hybride Novatek. La triangulation penalise les intersections avec la coque. Le BVH Blender releve zero paire fermeture-coque sur les deux pieces hors sommets partages, et une paire entre triangles de fermeture sur le corps. Les deux pieces restent fermees apres reimport. Godot 4.8 importe le prototype eclate de 24 302 triangles et enregistre la capture. Preuves work/tripo-enemies/adaptation/optimized/novatek-heavy-shield-collision*.

Lourd hybride Novatek. Rotation locale d une diagonale du corps. Apres reimport du GLB eclate, le controle BVH ne detecte aucune intersection impliquant la fermeture entre triangles sans sommet commun. Les deux pieces restent fermees, sans face degeneree. Godot 4.8 importe et capture 24 302 triangles sur deux maillages. Le materiau de diagnostic reste en place. Preuves work/tripo-enemies/adaptation/optimized/novatek-heavy-shield-local*.

## Previsualisation sur les cartes de CyberCity

Le menu propose Gros plan, Carrefour du centre-ville, Marche neon et Tunnel de maintenance. Changer de decor conserve le modele et son clip. Glisser avec le bouton gauche pour tourner, avec le bouton droit pour deplacer la vue, et utiliser la molette pour zoomer. Recentrer retablit le cadrage.

Le visualiseur ouvre les GLB du catalogue du jeu. Il lit maps_3d.json dans le dossier CYBERCITY_DEV_3D_CATALOGUE, ou dans E:/CyberCity2085-3d-runtime/current-catalogue par defaut. Il applique son propre eclairage et conserve l'echelle du GLB.

Pour reproduire le test de changement de decor, executer :

    Godot_v4.8-stable_win64_console.exe --headless --path godot/model_viewer --script res://validate_preview_maps.gd -- 'chemin/vers/modele.glb'

Le test affiche quatre lignes PREVIEW_OK. En mode graphique, ajouter un dossier de sortie apres le chemin du GLB pour enregistrer les quatre captures.

Reprise agents. Neon Blade F20, Street Medic F21 et Psi Doctor F43 : SHA256 par export, 12 captures Godot 4.8 (gros plan et trois cartes pour chaque agent), 12 clips detectes par agent, changement de decor, zoom et orbite verifies. Planche inspectee : lame et kit medical lisibles. Pose fixe dans les captures, effets et validation artistique finale ouverts. Preuves work/agent-map-review/{contact.png,agent_female_*/}. Aucun credit engage.

Convoy Crossing, trois exports agents a empreintes connues. Psi Doctor : effet psi declenche sur le jeton, clip PsiCast sans boucle, retour Idle, capture et code 0. Neon Blade : equipement visible en Melee et masque aux trois autres actions echantillonnees. Suite trois agents : 12 selections/captures natives, code 0 apres avoir limite l assertion de lame a Neon Blade dans la copie du test. Le premier essai appliquait cette assertion a Street Medic. La prise sur toute la duree et First Aid avec ce GLB exact restent ouverts. Preuves work/agent-map-review/{psi-result.log,psi-effect.png,neon-grip/retry.log}.

Street Medic F21 repare, SHA256 75F557805F3C33BA08A49AF294A6B9FD2303C4ABE83EF94436F5E0CFB52E04EF. Convoy Crossing dans Godot 4.8, NATIVE_FIRST_AID_TARGET_PASS et sortie 0. First Aid cible le bon allie, rend 1 PV jusqu au maximum, retire le saignement et coute 1 PA. Le clip natif MedicalAid est selectionne et l effet va du soigneur au patient. Preuves work/agent-map-review/street-first-aid/{hash.txt,handoff.json,result.log,first-aid-target.png,first-aid-pulse.png}. Prise du kit sur la duree non verifiee.

Revue des prises sur les GLB repar�s F20 et F21. Godot 4.8 capture neuf instants par clip de 0 a 100 pour cent, deux angles par instant, 36 vues au total, deux codes 0. La garde de Neon Blade reste au niveau de la main sur les vues lisibles; le kit de Street Medic suit la main et le pan du manteau masque partiellement le kit au debut et a la fin. Les vues echantillonnees ne mesurent pas la penetration des doigts ni du manteau. Preuves work/agent-map-review/full-grips/{Melee-sheet.jpg,MedicalAid-sheet.jpg,*-result.log}.

Street Medic F21 exact, MedicalAid. Audit aretes du maillage MedicalPack201_medical_box contre triangles du corps deforme, neuf poses. Hors triangles a poids majoritaire de main : 285 croisements au depart, 4 a 12,5 %, zero aux cinq poses entre 25 et 75 %, 270 a 87,5 % et 285 a la fin. Les autres pieces du kit ne sont pas couvertes. Le probe Neon Blade sur une seule primitive du sabre rapporte des contacts mais ne distingue pas la lame de la poignee. Preuves work/agent-map-review/full-grips/{medical-regions.log,melee-clearance.log,audit-regions.py}.

Street Medic F21. Prototype MedicalAid avec rotation de l epaule droite vers l exterieur, essais 18 et 38 degres. Variante 38 degres a transition de retour plus longue : zero croisement boitier hors faces a poids majoritaire de main sur neuf poses, contre quatre poses touchees sur le GLB source. Godot 4.8 capture 18 gros plans, code 0. Le contact des doigts et la transition in-game restent a revalider. Preuves work/agent-map-review/full-grips/{medical-arm-asym.glb,asym/clearance.log,asym/godot.log}.

Street Medic F21 correction asymetrique : seule la rotation RightArm de MedicalAid change; maillages, peau, materiaux et donnees source conserves. Blender 7/7 maillages fermes. Godot 4.8 First Aid Convoy Crossing code 0 sur GLB exact. Echantillonnage dense : 7/49 poses avec croisements boitier hors main, toutes entre 64,6 et 85,4 %, pic 323 a 83,3 %. Distance du poignet a la pose initiale Idle aux bornes du clip, environ 231 mm source et 298 mm corrige. Variante non retenue pour integration. Preuves work/agent-map-review/full-grips/asym/{isolation.log,topology.log,clearance-49.log,idle-transition.log,convoy}.

Street Medic F21. Nouveau profil de rotation de l epaule sur MedicalAid. Audit dense du boitier hors faces majoritairement ponderees par la main : 2/49 poses touchees contre 7/49, pic 36 contre 323. Residus : 4 a 66,7 % et 36 a 77,1 %. Blender 7/7 maillages fermes. Godot 4.8 capture 18 gros plans, code 0. Le raccord Idle reste ouvert et First Aid n a pas ete rejoue sur ce GLB exact. Preuves work/agent-map-review/full-grips/{medical-arm-profile.glb,profile/clearance-49.log,profile/topology.log,profile/godot.log}.

Street Medic F21 MedicalAid affine : deux poses sur 49 avec croisements hors main, deplaces a 64,6 et 75 %, pic 10 contre 36. Les rotations d epaule aux bornes sont identiques au candidat precedent; le raccord Idle reste ouvert. Godot 4.8 18 gros plans et First Aid Convoy sur GLB exact code 0. Neon Blade F20 : primitive emissive de la lame, zero croisement sur neuf poses Melee, distance minimale sommet-corps 28,62 mm; la poignee reste hors de cet audit. Preuves work/agent-map-review/full-grips/refined/{clearance-49.log,endpoints.log,viewer.log,convoy,neon-blade.log}.

Street Medic F21 MedicalAid, retouche locale. Zero croisement du boitier hors faces a poids majoritaire de main sur 49 poses echantillonnees. Blender 7/7 maillages fermes, First Aid Convoy Crossing code 0 sur ce GLB exact. Dans une scene isolee Godot a 60 i/s, le raccord MedicalAid vers Idle fait passer le plus grand deplacement du poignet entre deux images de 297,7 mm sans fondu a 31,3 mm avec 0,20 s de fondu. Le fondu reste a valider avec le controleur de combat avant integration. Preuves work/agent-map-review/full-grips/{medical-arm-local.glb,local/clearance-49.log,local/topology.log,local/idle-result.log,local/convoy}.

Street Medic F21. Controleur de combat : fondu de 0,20 s de MedicalAid vers Idle. Convoy Crossing avec GLB exact code 0, First Aid valide, kit masque en Idle et pas maximal au poignet de 31,3 mm a 60 i/s. Regression native Godot code 0, conserve les essais de couverture, impact et mort. Poignee, couvercle, loquets et anneaux : zero croisement hors surfaces a poids majoritaire de main sur neuf poses par piece. Preuves work/agent-map-review/full-grips/local/{convoy/transition.log,native-action-regression.log,handle.log,lid.log,latch.log,latch_rings.log}.

Street Medic F21, GLB medical-arm-local exact. Revue visuelle Godot 4.8 de 18 vues rapprochees sur neuf instants de MedicalAid. Le kit suit la paume; les doigts restent partiellement ouverts a plusieurs instants (notamment 12,5 et 50 %) et la poignee est peu lisible depuis ces angles. Prise acceptable pour l essai fonctionnel, finition gros plan ouverte. Preuves work/agent-map-review/full-grips/local/hand-close/{hand-sheet.jpg,result.log}, empreinte dans local/convoy/hash.txt.

Street Medic F21. Prototype de flexion des quatre doigts droits sur MedicalAid, 12 pistes reechantillonnees, pouce intact. Godot 4.8 capture 18 gros plans. Audit de la poignee : croisements doigts/poignee 41->33 a 12,5 %, 60->52 a mi-clip, mais 46->62 a 37,5 %. Le rendu reste inegal et le candidat n est pas integre. Preuves work/agent-map-review/full-grips/local/finger-curl/{curl.py,street-medic-curl.glb,result.log,handle.log,comparison.jpg}.

Street Medic F21. Flexion des doigts modulee par phase sur MedicalAid. Audit poignee sur 49 poses par GLB: 1870 -> 1656 intersections arete-triangle cumulees (36 poses en baisse, 10 identiques, 3 en hausse; pire regression +6 a 6,2 %). Godot 4.8 capture 18 gros plans, code 0. Prototype de gros plan; la variante de mission reste la reference. Preuves work/agent-map-review/full-grips/local/finger-curl/{curl-phased.py,phased-summary.log,reference-49.log,phased-49.log,phased/result.log}.

Agents Arcade repares M02/M04/M05/M07/M08 : 5/5 SHA256 conformes au closed-manifest et cinq nouveaux imports Godot 4.8, chacun avec un maillage skinned et 12 clips. Planche comparee avec portraits HUD et captures de tir Convoy archivees pour les memes GLB. Les accents bleu, orange, rouge et olive distinguent quatre variantes. M02 et M07 demeurent proches a distance de jeu; la vue de tir ne permet pas de trancher la prise ni la fidelite du visage. Preuves work/agent-map-review/repaired-group-0/{manifest.csv,arcade-and-game-review.jpg,*.log}.

Deuxieme groupe Arcade repare M09/M10/M11/M12/M14. Cinq empreintes conformes et cinq imports Godot 4.8 avec un maillage skinned et 12 clips chacun. Planche inspectee avec portraits HUD et tirs Convoy archives des memes GLB. Les accents de M09, M11 et M14 restent lisibles; M10 et M12 sont plus proches en vue tactique. M14 (6 208 triangles) reste lisible sur la vue de tir, controle anime et finition des prises ouverts. Preuves work/agent-map-review/repaired-group-1/{manifest.csv,arcade-and-game-review.jpg,*.log}.

Troisieme groupe Arcade repare M15/M16/M19/M20/M22 : 5/5 empreintes conformes et 5/5 imports Godot 4.8 avec un maillage skinned, 12 clips et 6 168 a 6 420 triangles. Planche comparee avec portraits HUD et tirs Convoy archives. Col de M15, bras nus de M19 et teinte cyan de M22 lisibles en vue tactique. M20 tres sombre; niveau de detail en mouvement et contact des mains ouverts. Les trois groupes repares couvrent maintenant 15/15 imports et revues statiques, sans validation artistique finale. Preuves work/agent-map-review/repaired-group-2/{manifest.csv,arcade-and-game-review.jpg,*.log}.

Marche comparee des agents Arcade M02/M07/M10/M12/M20, cinq GLB hashes conformes. Godot 4.8 capture 24 poses par agent sur le carrefour a camera fixe, clip Walk de 1,208 s, sans deplacement tactique. MP4 muet de 24 images, 1250x300, 1,2 s. Les cols distinguent M02 et M07 de dos et le sac distingue M10 de M12; le manteau sombre de M20 se fond davantage dans le sol. Preuves work/agent-map-review/walk-comparison/{walk-comparison.mp4,agent_male_*/hash.txt,agent_male_*/result.log}.

Convoy Crossing M02/M07/M10/M12/M20 : GLB exacts, cinq trajets natifs de six cases avec virage a 90 degres, de (1,1) a (4,4). Cinq codes 0, Walk observe et destination atteinte. Premier essai M02 rejete: acteur en cache avant bascule sur le catalogue isole; cache et jetons recrees dans le test. Dix captures inspectees a deux instants; M20 reste moins contraste et les deux paires proches se distinguent peu sur ces vues. L ennemi VTOL de contexte reste en sprite faute de fixture. Les traces des pieds ne constituent pas une validation des appuis. Preuves work/agent-map-review/tactical-turn/{comparison.jpg,agent_male_*/retry.log,agent_male_*/walk-turn-contacts.csv}.

M20 : atlas eclairci par correction gamma 0,84. Convoy Crossing, trajet natif de six cases avec virage, Walk et arrivee verifies. Deux vues comparees : veste et jambes un peu plus lisibles, gain modeste. Variante de revue non integree. Preuves work/agent-map-review/tactical-turn/m20-atlas-lift/{comparison.jpg,hashes.csv,retry.log}. Appuis et validation sur autres sols ouverts.

M20 tunnel de maintenance : Godot 4.8, deux GLB a empreintes consignees, 24 poses Walk chacun et deux sorties code 0. Trois paires inspectees a cadrage fixe : details de veste et de pantalon un peu plus lisibles avec gamma 0,84, silhouette toujours sombre. Marche sur place, appuis en deplacement non verifies. Variantes non integrees. Preuves work/agent-map-review/tactical-turn/m20-tunnel.

M20 variante eclaircie : Convoy Crossing, Walk et arrivee verifies a 60 i/s. 46 mesures par pied. Entre images consecutives avec les deux hauteurs a moins de 0,05 unite du minimum observe, deplacement horizontal median/max gauche 0,055/0,282 et droite 0,068/0,159 unite. Mesure sur les os, sans detection sole-sol ni separation du virage. Preuves work/agent-map-review/tactical-turn/m20-atlas-lift/{walk-turn-xyz.csv,xyz-summary.log,xyz.log}.

M20 Convoy Crossing, repere de semelle estime sous ToeBase en pose de repos, anime par Foot. Trajet valide a 60 i/s. Seuil y <= 0,05 unite sur deux images, virage distingue par delta yaw > 0,01 rad. Hors rotation : 29 intervalles par pied, mediane 0,062 G / 0,056 D. En rotation : deux intervalles par pied, pics 0,337 G / 0,161 D. Le seuil detecte la proximite du sol, pas le contact exact du maillage. Preuves work/agent-map-review/tactical-turn/m20-atlas-lift/{capture-sole.gd,walk-turn-sole.csv,sole-summary.log,sole.log}.

M20 Walk : decalages initiaux 25/50/75 % testes dans Convoy Crossing, 3/3 arrivees et codes 0. A 50 %, pic pres du sol pendant rotation gauche 0,337 -> 0,195 (deux intervalles), droite 0,161 -> 0,144 (deux contre un intervalle). Medianes hors rotation 0,062 -> 0,067 G et 0,056 -> 0,059 D. Mesures proxy, choix non integre. Preuves work/agent-map-review/tactical-turn/m20-atlas-lift/phase-summary.log et walk-turn-phase-*.csv.

M20 Convoy Crossing, virage inverse (1,1) vers (1,4) puis (4,4). Phases 0 et 50 %, sorties 0. Pic repere semelle au virage : gauche 0,262 -> 0,140 (2 intervalles chacun), droite 0,220 -> 0,194 (2 puis 1). Medianes en ligne droite augmentent de 0,005 gauche et 0,003 droite. Le decalage reste un candidat, contact reel et revue continue ouverts. Preuves work/agent-map-review/tactical-turn/m20-atlas-lift/{capture-reverse.gd,reverse-summary.log,reverse-*.log,walk-reverse-phase-*.csv}.

M20 quatre relectures Godot 4.8 a 60 i/s simulees : deux sens par deux phases, 4/4 trajets complets. Comparatif muet de 46 images a 30 i/s (ralenti 2x), cadrage tactique centre sur le jeton. L image inspectee confirme la difference de pose au virage; pieds partiellement masques par le marquage cyan. Pas de validation visuelle definitive des appuis. Preuves work/agent-map-review/tactical-turn/m20-atlas-lift/{m20-turn-comparison.mp4,video-*.log,video-comparison}.

M20 Convoy Crossing : deux relectures du virage a 0 et 50 %, avec zoom 1,65x et marqueurs tactiques masques dans le script de capture. Deux arrivees et codes 0 apres correction de l ID du premier essai. Comparatif MP4 muet et image 23 inspectee : pieds visibles, pose d appui differente, contact exact encore difficile a juger sous cet angle. Decalage conserve en test. Preuves work/agent-map-review/tactical-turn/m20-atlas-lift/{capture-clear.gd,m20-clear-turn.mp4,clear-comparison.png,clear-*-retry.log}.

M20 camera laterale fixe dans Convoy Crossing. Deux essais, trajet termine et codes 0. La capture composite masque la scene; capture directe du SubViewport inspectee sur six images, acteur trop petit et parfois masque. Revue des semelles FAIL pour ce cadrage. Preuves work/agent-map-review/tactical-turn/m20-atlas-lift/{side-inspection.jpg,side-viewport.log,capture-side-viewport.gd}.

Convoy Crossing M04/M05/M09/M15/M19 : cinq empreintes conformes et 5/5 trajets natifs de six cases avec virage a 90 degres, Walk et arrivee verifies. Dix captures inspectees : couleurs et silhouettes distinctes; M09 ressort davantage que M19 malgre une tenue proche. Appuis exacts non mesures. Couverture de cette verification : 10/15 agents repares. Preuves work/agent-map-review/tactical-turn/next-five/{comparison.jpg,agent_male_*/result.log,agent_male_*/hash.txt}.

Convoy Crossing M08/M11/M14/M16/M22 : cinq SHA256 conformes, cinq trajets natifs de six cases avec virage et Walk, arrivee (4,4). Dix captures inspectees : accents de M14 et M22 visibles, M11/M16 plus proches. Couverture 15/15 pour ce trajet sur agents Arcade repares. Appuis exacts et acceptation artistique restent ouverts. Preuves work/agent-map-review/tactical-turn/last-five/{comparison.jpg,agent_male_*/result.log,agent_male_*/hash.txt}.

Arcade M01/M03/M06/M13/M17 : 5 SHA256 conformes au registre et 5 trajets Convoy de six cases avec virage, Walk et arrivee verifies. Couverture de ce test 20/100 IDs du manifeste Arcade. Planche inspectee : M13 violet intense, a comparer au portrait et aux materiaux dans le visualiseur; jugement artistique et appuis exacts ouverts. Preuves work/agent-map-review/tactical-turn/arcade-extension-01.

M13 / agent_psi : Godot 4.8 importe le GLB exact avec 20 maillages, 1 skin, 26 660 triangles et 12 clips. Gros plan et portrait Arcade confirment la palette violette et le casque cornu. Trois materiaux inspectes, aucun emissiveFactor; violet visible hors mission. Pas de correction de teinte retenue. Preuves work/agent-map-review/tactical-turn/arcade-extension-01/agent_male_13/{portrait-comparison.jpg,materials.log,close.log}.

Arcade M18/M21/M23/M24/M25 : cinq SHA256 conformes, cinq trajets natifs de six cases avec virage, Walk et arrivee verifies. Couverture de ce test 25/100 IDs. Dix captures inspectees : couleurs de M21, M23 et M24 lisibles, M18 et M25 restent sombres. Appuis exacts et acceptation artistique non verifies. Preuves work/agent-map-review/tactical-turn/arcade-extension-02.

Arcade F01/F02/F03/F04/F05 : cinq SHA256 conformes, cinq trajets natifs Convoy de six cases avec virage, Walk et arrivee verifies. Couverture de ce test : 30/100 IDs. Dix captures inspectees; les accents cyan de F02, magenta de F03 et jaune de F04 restent lisibles. Appuis exacts et acceptation artistique ouverts. Preuves work/agent-map-review/tactical-turn/arcade-extension-03.

Arcade F06/F07/F08/F09/F10 : cinq empreintes conformes et 5/5 trajets Convoy de six cases avec virage, Walk et arrivee verifies. Couverture du trajet 35/100 IDs. Dix captures inspectees; F07 et F10 ont une palette proche en vue tactique, F08 et F09 restent distinctes. Appuis exacts et acceptation artistique ouverts. Preuves work/agent-map-review/tactical-turn/arcade-extension-04.

Arcade F11/F12/F13/F14/F15 : cinq empreintes conformes et 5/5 trajets Convoy de six cases avec virage, Walk et arrivee verifies. Couverture du trajet 40/100 IDs. Dix captures inspectees; manteau blanc F12 et cheveux magenta F13 distincts, F11 et F15 plus sombres. Appuis exacts et acceptation artistique ouverts. Preuves work/agent-map-review/tactical-turn/arcade-extension-05.

Arcade F16/F17/F18/F19/F20 : cinq empreintes conformes et 5/5 trajets Convoy de six cases avec virage, Walk et arrivee verifies. Couverture du trajet 45/100 IDs. Dix captures inspectees; haut clair F19 et col rouge F20 distincts, tenue de F20 plus sombre. Appuis exacts et acceptation artistique ouverts. Preuves work/agent-map-review/tactical-turn/arcade-extension-06.

Arcade F21/F22/F23/F24/F25 : cinq empreintes conformes et 5/5 trajets Convoy de six cases avec virage, Walk et arrivee verifies. Couverture du trajet 50/100 IDs. Dix captures inspectees; manteau blanc F21 et accents jaunes F25 visibles, tenue de F24 moins contrastee. Appuis exacts et acceptation artistique ouverts. Preuves work/agent-map-review/tactical-turn/arcade-extension-07.

Arcade F26/F27/F28/F29/F30 : cinq empreintes conformes et 5/5 trajets Convoy de six cases avec virage, Walk et arrivee verifies. Couverture du trajet 55/100 IDs. Dix captures inspectees; haut clair F29 et accents orange F28 lisibles, tenue olive F30 moins contrastee. Appuis exacts et acceptation artistique ouverts. Preuves work/agent-map-review/tactical-turn/arcade-extension-08.

Arcade F31/F32/F33/F34/F35 : cinq empreintes conformes et 5/5 trajets Convoy de six cases avec virage, Walk et arrivee verifies. Couverture du trajet 60/100 IDs. Dix captures inspectees; haut clair F34 et accents bleus F32 visibles, silhouettes sombres F31/F35 moins distinctes. Appuis exacts et acceptation artistique ouverts. Preuves work/agent-map-review/tactical-turn/arcade-extension-09.

Arcade F36/F37/F38/F39/F40 : cinq empreintes conformes et 5/5 trajets Convoy de six cases avec virage, Walk et arrivee verifies. Couverture du trajet 65/100 IDs. Dix captures inspectees; haut clair F38 et chevelure violette F39 ressortent, palettes bleues de F36/F37/F40 plus proches. Appuis exacts et acceptation artistique ouverts. Preuves work/agent-map-review/tactical-turn/arcade-extension-10.

Arcade F41/F42/F43/F44/F45 : cinq empreintes conformes et 5/5 trajets Convoy de six cases avec virage, Walk et arrivee verifies. Couverture du trajet 70/100 IDs. Dix captures inspectees; manteau clair F43 et accents verts F44 visibles, F45 moins contrastee. Appuis exacts et acceptation artistique ouverts. Preuves work/agent-map-review/tactical-turn/arcade-extension-11.

Arcade F46/F47/F48/F49/F50 : cinq empreintes conformes et 5/5 trajets Convoy de six cases avec virage, Walk et arrivee verifies. Couverture du trajet 75/100 IDs, dont F01 a F50. Dix captures inspectees; violets F48/F49 lisibles et distincts par contraste, palettes F47/F50 proches. Appuis exacts et acceptation artistique ouverts. Preuves work/agent-map-review/tactical-turn/arcade-extension-12.

Arcade M26/M27/M28/M29/M30 : cinq empreintes conformes et 5/5 trajets Convoy de six cases avec virage, Walk et arrivee verifies. Couverture du trajet 80/100 IDs. Dix captures inspectees; jaune de M28 et bleu de M30 distincts, M27/M29 proches a distance de jeu. Appuis exacts et acceptation artistique ouverts. Preuves work/agent-map-review/tactical-turn/arcade-extension-13.

Arcade M31/M32/M33/M34/M35 : cinq empreintes conformes et 5/5 trajets Convoy de six cases avec virage, Walk et arrivee verifies. Couverture du trajet 85/100 IDs. Dix captures inspectees; violet M33 et accents jaunes M31/M35 visibles, manteau M32 se fond davantage dans le terrain. Appuis exacts et acceptation artistique ouverts. Preuves work/agent-map-review/tactical-turn/arcade-extension-14.

Arcade M36/M37/M38/M39/M40 : cinq empreintes conformes et 5/5 trajets Convoy de six cases avec virage, Walk et arrivee verifies. Couverture du trajet 90/100 IDs. Dix captures inspectees; manteaux M36 et M40 distincts, M37 et M38 plus proches. Appuis exacts et acceptation artistique ouverts. Preuves work/agent-map-review/tactical-turn/arcade-extension-15.

Arcade M41/M42/M43/M44/M45 : cinq empreintes conformes et 5/5 trajets Convoy de six cases avec virage, Walk et arrivee verifies. Couverture du trajet 95/100 IDs. Dix captures inspectees; accents magenta M43, verts M44 et rouges M45 visibles, armures M41/M42 proches. Appuis exacts et acceptation artistique ouverts. Preuves work/agent-map-review/tactical-turn/arcade-extension-16.

Arcade M46/M47/M48/M49/M50 : 5/5 trajets Convoy de six cases avec virage, Walk et arrivee verifies. Comparatif inspecte : M48 et M49 facilement distincts, M47 et M50 plus proches. Audit des 100 GLB utilises : SHA256 recalcule et conforme au manifeste, journal de reussite et deux captures pour 100/100. Cinq anciens fichiers hash.txt illisibles, controles directement sur les GLB. Appuis exacts et acceptation artistique ouverts. Preuves work/agent-map-review/tactical-turn/{arcade-route-coverage.csv,arcade-extension-17/comparison.jpg}.

Audit Arcade par SHA256 : 100/100 trajet, 100/100 topologie rattachee au GLB exact (85 initiaux, 10 accessoires, 5 corps), 15/100 tir et visibilite par journaux recoupes. Les 100 chemins source correspondent a la version initiale de revue, mais leurs empreintes divergent du champ source_sha256, qui se rapporte possiblement a une etape precedente. Provenance amont et prises individuelles a confirmer. Preuves work/agent-map-review/tactical-turn/arcade-evidence-audit.{csv,log}.

Provenance Arcade : 100/100 SHA256 source_sha256 distincts retrouves dans les exports locaux et verifies sur les fichiers. Le champ source du closed-manifest pointe vers une etape de revue, source_sha256 vers le brut. Neuf identifiants disposent dans sources-tripo-retrouvees.csv d un job Tripo et d un journal present; rattachement explicite a un job non encore recoupe pour les 91 autres. Preuves work/agent-map-review/tactical-turn/arcade-raw-lineage.{csv,log}.

Provenance Arcade : 50/100 sources brutes exactes ont un journal local de generation contenant un unique UUID sur la ligne de leur identifiant. Avec les 9 liens explicites deja verifies, 57/100 ont une piste de job (2 recoupements); les 50 UUID restent des candidats lorsque le journal ne lie pas explicitement le job au hash exporte. 43 sans piste par cette methode : 27 alias et 16 IDs Arcade directs. Preuves work/agent-map-review/tactical-turn/arcade-tripo-job-audit.{csv,log}.

Provenance des 27 alias Arcade : 17 UUID candidats dans les lignes historiques associees au nom du personnage, 14 recus nominatifs et 24 empreintes brutes retrouvees dans le manifeste des exports deplaces sur E. Quinze ont a la fois un candidat historique et une trace de fichier deplace. Ces rapprochements ne prouvent pas le lien direct job vers SHA256. Preuves work/agent-map-review/tactical-turn/arcade-alias-job-audit.{csv,log}.

Provenance Arcade : les 16 IDs directs restants ont chacun un UUID unique dans leur journal individuel. M29/M31/M34/M35 ont en plus une ligne historique reliant identifiant, UUID et SHA256 brut exact. Bilan cumule : 90/100 avec piste de generation, dont 13 liens job/empreinte documentes; 10 alias sans candidat UUID. Aucun nouvel export ni debit. Preuves work/agent-map-review/tactical-turn/arcade-direct-job-audit.{csv,log}.

Dix alias Arcade precedemment sans piste : trois candidats historiques supplementaires M01 Cyber Doc, M06 Heavy Breacher et M30 Holo Hacker. Pistes cumulees 93/100, liens exacts job/SHA256 inchanges. Inspection des dix GLB : trois sans skin, six rigges sans clip et Street Medic F21 riggee avec 12 clips. Le job Street Medic a la ligne 32 concerne le rig, pas la generation. Ces fichiers amont correspondent donc a plusieurs etapes de production. Preuves work/agent-map-review/tactical-turn/arcade-alias-unresolved-stages.{csv,log}.

Convoy Arcade tir M17/M18/M21/M23/M24 avec GLB exacts. M18/M23/M24 : 3 PASS, effet ancre, 9/9 elements visibles pendant Shoot, 4 degats pour 1 PA. M17/M21 : 2 FAIL avant tir, ni WeaponMuzzle ni noeuds EquipmentDrawn dans ces GLB; verifier armement propre au role avant adaptation. Couverture du tir exact 18/100; visibilite ne valide pas contact des doigts. Preuves work/agent-map-review/fire-extension-01/{manifest.csv,mounts.log,agent_male_*.log}.

M17 Hooded Psion : effet psi natif, PsiCast non boucle et retour Idle PASS dans Convoy sur GLB Arcade exact. M21 Longcoat Gunner est une apparence sniper, M17 une apparence psi; le test Pistol reste FAIL pour les deux GLB exacts. Deux variantes canoniques de revue identifiees avec pistolet, WeaponMuzzle et 12 clips; elles restent des donneurs a comparer avant transfert. Preuves work/agent-map-review/fire-extension-01/{m17-psi.log,m17-psi.png,mounts.log,alternate-mounts.log}.

M21 Longcoat Gunner sur Convoy : le GLB Arcade de reference echoue au tir de precision faute de WeaponMuzzle. Le candidat conserve le corps et les clips et ajoute un fusil adapte a la pose Shoot. Godot 4.8 confirme le clip Shoot, 1/1 element equipe visible, le depart de l'effet au point d'attache et 11 degats pour 2 PA. SHA256 candidat : 9B93BAECE7E26BF70BFF7F14C1553574978104F5FE2B90BB76470860DBF44C26. Script, GLB, journal et captures sous work/agent-map-review/fire-extension-01/m21-precision/. La capture confirme la silhouette du fusil a distance de jeu. Prise de la main gauche, pouces et port du fusil pendant les deplacements a verifier avant promotion.

M21 variante fusil porte : Godot 4.8 confirme le basculement des accessoires Idle/Walk/Shoot/Idle et 11 degats pour 2 PA. Les gros plans montrent que la main gauche ne soutient pas correctement le fusil en Shoot et que le manteau masque partiellement la prise en Walk. Pas de promotion. Fixture, captures des deux mains et journaux : work/agent-map-review/fire-extension-01/m21-precision/carry/.

M21 essai IK main gauche pendant Shoot : sur 31 poses, distance paume-cible moyenne 129,18 -> 70,76 mm et maximale 132,68 -> 80,52 mm. Le contact ne passe pas. Convoy confirme Idle/Walk/Shoot/Idle, effet ancre, 11 degats pour 2 PA. Candidat experimental non selectionne. Preuves work/agent-map-review/fire-extension-01/m21-precision/carry/support/{fit-support.py,fit.log,run.log}.

M21 pose Shoot a deux mains : rapprochement du poignet droit de 92,52 mm au maximum et correction des deux bras. Sur 121 echantillons de la pose corrigee, ecart paume gauche vers le point d'appui estime : 0,12 mm en moyenne et 4,48 mm au maximum. Convoy confirme Idle/Walk/Shoot/Idle, effet ancre, 11 degats pour 2 PA. Les gros plans montrent la paume sous le fusil et un rapprochement du fusil vers le visage. Contact des pouces, degagement du visage et du manteau encore a verifier. Candidat hors catalogue. Preuves work/agent-map-review/fire-extension-01/m21-precision/carry/two-hands/.

M21 audit des croisements d'aretes du fusil sur 25 poses par clip. Visage (faces influencees par Head) : 25/25 en pose a deux mains initiale, 12/25 avec cible du poignet droit abaissee de 90 mm, 0/25 avec cible abaissee de 120 mm. Variante 120 : paume gauche a 21,4 mm au maximum du point d'appui estime, croisements des deux pouces 25/25, hors main droite pendant Walk 9/25. Convoy confirme le cycle des clips et 11 degats pour 2 PA. Hors catalogue. Preuves work/agent-map-review/fire-extension-01/m21-precision/carry/{two-hands,two-hands-clearance,two-hands-clearance-120}/.

M21 correction audit Walk : le calcul precedent de 9/25 omettait la matrice locale du fusil porte. Appliquee, la reference a -60 mm donne 4/25. Essais -30/-45/-75/-90 mm : 6/6/2/2 poses avec croisement sur 25 hors main droite. Variante -75 mm sans decalage en profondeur retenue pour revue. Convoy passe Idle/Walk/Shoot/Idle et 11 degats pour 2 PA. Les comptages Shoot portent sur le fusil en position de tir et restent valides. Dossier work/agent-map-review/fire-extension-01/m21-precision/carry/carry-screen/.

M21 port du fusil : 18 combinaisons filtrees aux deux poses Walk en defaut, puis audit dense de la variante roulis 45 degres et axe [-0.20,-0.93,0.34]. Aucun croisement d'arete en dehors de la main porteuse sur 101 poses Walk et 101 poses Idle. Convoy confirme Idle/Walk/Shoot/Idle et 11 degats pour 2 PA. Le gros plan Walk a 50 pour cent montre le fusil separe de la main. Variante geometrique de revue, pas de promotion. Preuves work/agent-map-review/fire-extension-01/m21-precision/carry/{carry-screen/angle-screen.log,carry-angle/dense.log,carry-angle/run.log,carry-angle/Right/Walk-50-1.png}.

M21 port du fusil, correction du bras droit. Compensation integrale : 90/101 poses Walk avec croisement hors main, rejetee. Demi-compensation : 0/101 Walk et 0/101 Idle, residu de portee maximal Walk 11,95 mm. Convoy confirme Idle/Walk/Shoot/Idle et 11 degats pour 2 PA. Le gros plan montre le fusil rapproche mais la poignee ne se loge pas encore entre les doigts. Variante hors catalogue. Preuves work/agent-map-review/fire-extension-01/m21-precision/carry/{carry-grip,carry-grip-half}/.

M21 port dorsal sur Spine2, fusil en diagonale contre le manteau. Profondeur 100 mm : croisements 25/25 en Walk et Idle. Profondeur 120 mm : zero croisement sur 101 poses Walk et 101 Idle, toutes les faces du corps incluses. Captures arriere inspectees. Convoy confirme le basculement du fusil dorsal vers la prise de tir et retour, 11 degats pour 2 PA. Pas de sangle ajoutee. Variante de revue, pouces en Shoot a corriger avant promotion. Preuves work/agent-map-review/fire-extension-01/m21-precision/carry/back-carry/.

M21 Shoot : ajustement de la rotation du pouce gauche uniquement sur la variante port dorsal. Audit d'aretes : gauche 25/25 -> 0/25, visage 0/25, droite toujours 25/25. Les essais de rotation seule a droite sont rejetes. Gros plan du pouce gauche et validation Convoy avec retour Idle, 11 degats pour 2 PA. Variante hors catalogue. Preuves work/agent-map-review/fire-extension-01/m21-precision/carry/{thumb-review,thumb-review-margin}/.

M21 pouce droit : les 400 intersections d'aretes sur 25 poses de Shoot proviennent de la seule primitive 3 (poignee). La reduire en section jusqu'a 40 pour cent ne change pas le resultat. Un deplacement transversal de 25 mm supprime les intersections mesurees avec les deux pouces et le visage, et garde 0/101 sur Walk et Idle. Godot confirme 11 degats pour 2 PA. Le gros plan montre toutefois la poignee detachee du chassis du fusil : essai rejete. Preuves work/agent-map-review/fire-extension-01/m21-precision/carry/right-thumb/.

M21 jonction de poignee : translation transversale 25 mm et extension 30 mm cote chassis. Les enveloppes convexes poignee/chassis ont un interieur commun de rayon 1,19 mm ; le gros plan montre la jonction fermee, mais la poignee reste au bord du gant et la prise n'est pas validee artistiquement. Shoot : 0/25 croisements pour chacun des pouces et le visage. Port dorsal : 0/101 Walk et 0/101 Idle. Convoy passe avec 11 degats pour 2 PA. Candidat hors catalogue. Preuves work/agent-map-review/fire-extension-01/m21-precision/carry/grip-junction/.

Arcade Convoy M03/M13/M25/M26/M27/M28/M29/M31 : 8/8 GLB exacts verifies par SHA256. Godot 4.8 confirme 8/8 effets attaches au point de tir natif et a la cible, 9/9 elements visibles pendant Shoot par agent, et 4 degats pour 1 PA. Comparatif a distance tactique inspecte ; le contact des doigts et la validation artistique restent ouverts. Couverture fonctionnelle du tir sur les GLB exacts : 26/100. Preuves work/agent-map-review/fire-extension-02/{manifest.csv,results.log,comparison.jpg,agent_male_*-engine.log}.

Arcade Convoy M34/M35/M37/M38/M39/M41/M43/M44 : 8/8 GLB exacts verifies par SHA256. Godot 4.8 confirme 8/8 tirs depuis le marqueur natif vers la cible, 9/9 elements de pistolet visibles pendant Shoot par agent, et 4 degats pour 1 PA. Comparatif a distance tactique inspecte ; contact des doigts et validation artistique ouverts. Couverture fonctionnelle 34/100. Parmi les 66 restants, 46 ont les neuf elements du pistolet et le marqueur, 20 n'ont pas d'accessoire de tir EquipmentDrawn et demandent un controle par role. Preuves work/agent-map-review/fire-extension-03/{manifest.csv,results.log,comparison.jpg,pending.csv}.

Arcade Convoy : 46/46 GLB supplementaires avec pistolet verifies par SHA256 et par six lots Godot 4.8 (six codes 0). Controle recoupe par identifiant : point de tir natif et cible, 9/9 elements visibles pendant Shoot, 4 degats pour 1 PA et deux captures pour chacun. Couverture fonctionnelle du tir au pistolet sur GLB exacts : 80/100. Les 20 autres sont inventories avec alias, empreinte, clips, accessoires et action proposee; les roles incertains sont signales. Validation des doigts et artistique ouvertes. Preuves work/agent-map-review/fire-extension-04/{manifest.csv,verified.csv,results.log,special-action-queue.csv,comparison-*.jpg}.

Arcade Convoy actions de role sur 5 GLB exacts (SHA256 du manifeste). F12 Chrome Medic et F21 Street Medic : First Aid rend 2 PV, stoppe le saignement, montre le kit fixe au squelette dans MedicalAid et le masque au retour Idle. F20 Neon Blade : Katana Slash, 7 degats, accessoire visible dans Melee puis masque. F43 Psi Doctor et M17 Hooded Psion : Mind Spike, 7 degats, effet psi_strike et PsiCast. Chaque action coute 1 PA et revient a Idle ; 5 codes Godot 0. La fixture utilise la duree du clip (MedicalAid 5,21 s). Couverture d'au moins une action fonctionnelle 85/100. Prises et validation artistique ouvertes. Preuves work/agent-map-review/special-actions-01/{manifest.csv,results-final.log,check.gd,agent_*-engine.log,agent_*.png}.

Arcade actions de role : comparaison des 15 GLB restants. Huit ont des variantes locales equipees avec memes os, parents et matrices de repos; six ont des variantes equipees sans correspondance exacte du repos et F30 n'a aucun donneur equipe trouve sous l'identifiant recherche. M01 Cyber Doc : stylet de soin transfere sur LeftHand du GLB Arcade, corps et clips conserves. Convoy confirme MedicalAid, 2 PV rendus, saignement retire, 1 PA et retour Idle avec accessoire masque. Candidat SHA256 7609A6296FE0F625AC83C52AA72A4E5B103B22C1D2B9AE36ACB1EDFAD9413500, hors catalogue, prise visuelle ouverte. Couverture GLB strictement exacts 85/100. Preuves work/agent-map-review/special-actions-02/{ranked-donors.csv,ranked.log,fit-cyber-doc.py,cyber-doc-engine.log,agent_male_01.png}.

Arcade F24 Dreadlock Rifle et F36 Rail Sniper : accessoires repris depuis donneurs au meme repos et attaches RightHand, sans modifier corps ni clips. F24 recoit le fusil en main, son marqueur et le fusil porte; F36 recoit le railgun en main et son marqueur. Convoy confirme Shoot et effet du marqueur natif vers la cible; Rifle Burst 7 degats/1 PA et Rail Shot 12 degats/2 PA. Gros plans gauche : F24 proche du fusil mais les doigts et la prise restent a verifier; F36 doigts ouverts et appui incomplet. Port hors tir F36 a faire. Candidats hors catalogue; 85/100 GLB strictement exacts avec une action validee. Preuves work/agent-map-review/special-actions-03/{fit-rifles.py,fit.log,candidate-hashes.csv,results.log,agent_female_*-grip}.

Arcade M06/M30/M33/M42 : quatre candidats avec corps et clips Arcade conserves, accessoires repris sur les os correspondants. Convoy : M06 Shotgun Blast 9 degats, M33 Pistol Shot 4, M42 Rifle Burst 7 ; tous a 1 PA avec effet au marqueur natif et basculement port/tir/repos. M30 Holo Hacker : test d'integration Mind Spike, 7 degats/1 PA, tablette visible pendant PsiCast et masquee au retour Idle. Ce scenario ne fixe pas l'action definitive du hacker. Sept executions Godot code 0; avertissement d'ouverture d'une manette dans un journal. Candidats hors catalogue, prises et validation artistique ouvertes. Preuves work/agent-map-review/special-actions-04/{manifest.csv,fit-role-props.py,results.log,carry-results.log,agent_male_*-engine.log}.

Arcade F05/F32/F33/M32/M36/M40 : six candidats issus des GLB Arcade, accessoires transferes en compensant la difference des matrices de repos de chaque os porteur. Convoy : F05/F32/F33 tir 4 degats/1 PA, M36 tir de precision 11 degats/2 PA, M32/M40 katana 7 degats/1 PA et retour Idle. Six codes 0; journaux manette sur deux essais. F30 exact verifie SHA256 : composition avec drone natif separe, Rotor_Spin conserve en mouvement, effet MedicalAid du drone au centre du handler, quatre clips natifs du handler. Deployment du drone et validation artistique ouverts. Couverture des GLB exacts : 85 actions fonctionnelles et une composition de soutien supplementaire. Candidats equipes hors catalogue, prises ouvertes. Preuves work/agent-map-review/special-actions-05/{fit-role-props.py,candidate-hashes.csv,results.log,drone/run.log,drone/drone-support.png}.

Audit Arcade sur 100 identifiants : 100 empreintes GLB de reference recalculees et conformes aux preuves de trajet. Convoy : 80 tirs pistolet, 2 soins, 2 attaques psi, 1 katana sur GLB exacts, plus F30 en composition de soutien. Les 14 autres ont une action verifiee sur un candidat equipe distinct. Sur les 288 GLB du catalogue runtime, 7 references Arcade sont identiques octet pour octet et aucun des 14 candidats n'est present a l'identique. 100 prises incompletes ou non validees artistiquement. Catalogue : 122 IDs de carte, 92 fichiers de carte, 288 exports acteurs. Preuves work/agent-map-review/arcade-coverage-audit/{coverage.csv,runtime-matches.csv,results.log,runtime-matches.log,catalogue-check.log}.

Arcade revue des 14 candidats equipes : 14 empreintes recoupees, 168 gros plans Godot 4.8, trois instants par action et deux angles pour chaque main. Comparatifs a mi-clip inspectes. F24/F36/M36 et M42 presentent un appui ouvert; F32/F33 et M33 demandent un recalage du pistolet; les katanas M32/M40 restent proches des gants mais la garde et les trajectoires restent a verifier. Aucune prise declaree validee. Preuves work/agent-map-review/arcade-grip-review/{manifest.json,run.log,comparison-1.jpg,comparison-2.jpg,observations.csv}.

Arcade F24/F36 : correction IK de l'appui gauche dans Shoot. Apres abaissement des cibles droites de 100 mm, ecart maximal paume gauche vers cible estimee sur 121 poses : F24 14,98 mm (110,21 avant) ; F36 18,82 mm (116,24 avant). Visage et pouce gauche : 0/25 croisements mesures par agent ; pouce droit : 25/25, chaque fois sur la poignee. Gros plans inspectes : appui rapproche mais doigts ouverts. Convoy confirme Rifle Burst 7 degats/1 PA et Rail Shot 12 degats/2 PA. Port hors tir F36 encore ouvert. Variantes hors catalogue. Preuves work/agent-map-review/special-actions-06/{fit-support-lower.py,audit-shoot.py,results.log,*-0.100-clearance.log,agent_female_*-grip}.

Arcade F24/F36 : correction de la primitive de poignee, translation transversale de 35/25 mm et extension de 30 mm cote chassis. Interieur commun des enveloppes convexes poignee/chassis de rayon 7,11/2,00 mm. Sur 25 poses Shoot par modele : 0 croisement visage et deux pouces, contre 25/25 au pouce droit avant retouche. Godot confirme 7 degats/1 PA et 12 degats/2 PA. Gros plans inspectes : jonctions visibles, doigts ouverts et appuis encore a reprendre. Port F24 a reauditer apres retouche de la geometrie partagee ; port F36 a faire. Variantes hors catalogue. Preuves work/agent-map-review/special-actions-07/{fit-junction*.py,*-clearance.log,results.log,agent_female_*-grip}.

Arcade F24/F36 : port dorsal sur Spine2, fusils a 120 mm du plan central au repos. Le port a la main de F24 avait 0/101 croisements Walk et Idle mais flottait a cote des doigts; il est ecarte visuellement. Port dorsal F24 et F36 : 0/101 croisements avec l'ensemble du corps dans Walk et Idle pour chacun. Godot confirme basculement port/tir/repos et degats/AP inchanges (7/1 et 12/2); vues arriere inspectees. Pas de sangle modelee, doigts en Shoot encore ouverts. Candidats hors catalogue. Preuves work/agent-map-review/special-actions-08/{fit-back.py,audit-carry.py,F24-back-dense.log,agent_female_36-dense.log,F24-back-engine.log,agent_female_36-engine.log,F24-back,agent_female_36-carry}.

Arcade F24/F36 : essai de flexion des quatre doigts par main (24 pistes Shoot par GLB). Sur 25 poses par agent, visage et pouces restent a 0 croisement. Audit separe Index/Middle/Ring/Pinky : F24 0/25 des deux cotes avant et apres; F36 gauche 0/25, droite 25/25 et 450 croisements cumules sur la poignee, avant comme apres. Gros plans : flexion visible, prise encore partiellement ouverte. Convoy confirme tirs 7/1 et 12/2 et retour au port dorsal. Aucun candidat promu. Preuves work/agent-map-review/special-actions-09/{curl.py,audit-fingers.py,*-before.log,*-after.log,results.log,agent_female_*-grip}.

Arcade F36 : index droit sans croisement, majeur/annulaire/auriculaire traversaient la poignee sur 25/25 poses. Translation locale de 20 mm : 0/25 pour chaque doigt droit audite, 0/25 pour visage et pouces, interieur commun des enveloppes poignee/chassis de rayon 1,70 mm. Port dorsal 0/101 Walk et Idle. Godot confirme 12 degats/2 PA et retour au port. Gros plan : doigts plus degages, prise complete non validee. F24 : distances minimales estimees des sommets de l'index/majeur/annulaire/auriculaire droits vers l'enveloppe de poignee : 52,56/43,33/59,60/11,49 mm sur les poses auditees ; le contact reste a ajuster. Preuves work/agent-map-review/special-actions-10/{F36-digits.log,F36-digits-final.log,F36-face-thumbs-final.log,F36-carry-final.log,F36-engine.log,F24-contact.log,Shoot-50-1.png}.

Arcade F24 : essai de poignee inclinee, extremite cote chassis conservee. A 75 pour cent de la correction calculee, distances min index/majeur/annulaire/auriculaire 14,35/5,49/14,35/1,38 mm contre 52,56/43,33/59,60/11,49 mm en reference, sans croisement des quatre doigts ni du visage. En revanche le pouce droit traverse la poignee sur 25/25 poses ; la rotation du pouce testee ne corrige pas le croisement. Essais de cisaillement ecartes, reference precedente conservee, Godot non relance pour ces variantes rejetees a l'audit. Preuves work/agent-map-review/special-actions-11/{fit-shear-scaled.py,fit-thumb.py,clearance-0.75.log,distance-0.75.log,clearance-thumb.log}.

Arcade F24 : criblage d'une poignee coudee a section constante, sommet preserve. Neuf combinaisons (debut du coude 55/70/85 pour cent, decalage de base 35/45/55 mm) avec section alignee sur les faces originales : toutes croisent le pouce droit a mi-Shoot. Controle sans coude : 0 ; a 85 pour cent du manche, decalages de 5/10/20 mm : 2/8/14 croisements. Le conflit concerne donc aussi la partie basse de la poignee. Essais ecartees sans relance Godot ; candidat de revue precedent conserve. Preuves work/agent-map-review/special-actions-12/{fit-bend-exact.py,exact-screen.log,small-*.log}.

Arcade F32/F33/M33 : recalage rigide des neuf pieces visibles du pistolet et de WeaponMuzzle dans le repere de la main droite. Audit aretes/triangles du chargeur sur 25 poses : F32 200 -> 350 croisements (essai ecarte), F33 2575 -> 600, M33 1700 -> 900. Le pouce droit reste en intersection dans les trois cas ; M33 deplace une partie des croisements vers annulaire et auriculaire. Les trois tirs Godot passent avec marqueur natif, 9 pieces visibles et 4 degats/1 PA. F33/M33 restent des variantes de revue, aucun candidat promu. Preuves work/agent-map-review/special-actions-13/{fit-pistol.py,audit-grip.py,*-before.log,*-after.log,results.log,agent_*-grip}.

Arcade F33/M33 : recherche de rotation de Thumb1 droit sur Shoot, guidee par intersections des aretes du chargeur avec les triangles de la main; 25 poses auditees par candidat. F33 : 600 -> 0 croisements cumules du pouce, autres doigts droits 0/25. M33 : 575 -> 100 croisements du pouce, toujours 25/25, autres doigts non corriges. Deux tirs Godot code 0, 4 degats/1 PA et 9 elements visibles. Gros plans : placement du pistolet et contact de l'index encore ouverts, surtout M33; audit limite au chargeur. Aucune promotion. Preuves work/agent-map-review/special-actions-14/{fit-thumb.py,*-clearance.log,results.log,agent_*-grip}.

Arcade F33 Magenta Pistol : audit des neuf pieces, 25 poses Shoot. Chargeur et index droit sans croisement, mais autres pieces croisent pouce/majeur/annulaire/auriculaire droits et main gauche sur 25/25; visage 0/25. Port a la hanche sur Hips, canon vers le bas recale selon le marqueur : 0/101 croisements corps dans Idle et Walk. Convoy confirme port/tir/repos et 4 degats pour 1 PA. Gros plan du port inspecte; etui et prise artistique restent ouverts. Candidat hors catalogue. Preuves work/agent-map-review/special-actions-15/{audit.log,fit-holster-axis.py,axis-dense.log,axis-engine.log,axis-captures}.

Arcade F32/M33 : port du pistolet fixe sur Hips, canon bas, positions laterales -200/-215 mm. Sur chacun, 0/101 croisements corps pendant Idle et Walk. Godot code 0 : port/tir/repos et 4 degats/1 PA, 9 pieces visibles en Shoot. Audit des neuf pieces en main : pouce, quatre autres doigts droits et main gauche ont des intersections sur 25/25 chez les deux agents ; visage sans croisement. Gros plans du port inspectes, etui et prise artistique non finalises. Candidats hors catalogue. Preuves work/agent-map-review/special-actions-16/{fit-holster.py,*-dense.log,*-shoot.log,results.log,agent_*-carry}.

Arcade F32/F33/M33 : recherche de transformation rigide des neuf pieces et du marqueur de tir, port a la hanche conserve. Trois poses de criblage, croisements aretes-pistolet avec les mains avant/apres : F32 1834/365, F33 1243/0, M33 1766/961. Audit 25 poses : F33 aucune intersection detectee avec les doigts droits, main gauche et visage; F32 pouce/index/auriculaire droits degages mais majeur/annulaire restent 25/25 et main gauche 13/25; M33 les deux mains restent touchees. Trois validations Convoy, 4 degats/1 PA et retour au port. Le gros plan F33 montre un pistolet encore incline, contact de l'index et direction du canon a confirmer avant promotion. Preuves work/agent-map-review/special-actions-17/{fit-pistol.py,*-fit.log,*-shoot.log,*-engine.log,agent_female_33-grip}.

Arcade F33 : axe estime centre du canon vers WeaponMuzzle, erreur relative a l'avant local du personnage a 0,22 s reduite de 66,84 a 0,00 degre. Alignement de l'axe seul ecarte visuellement (arme retournee). Variante redressee : pistolet dans le bon sens sur le gros plan, 0/25 croisements doigts droits/visage, 0/101 sur le corps hors mains, mais main d'appui gauche 19/25. Godot code 0, 4 degats pour 1 PA et retour a la hanche. Candidat hors catalogue. Preuves work/agent-map-review/special-actions-18/{align-upright.py,upright-aim.log,upright-clearance.log,upright-body.log,upright-engine.log,upright/Shoot-50-1.png}.

Arcade F33 : correction du bras gauche en Shoot (cible de poignet decalee de 50 mm vers le cote et 40 mm vers le bas). Un premier essai 0/25 montrait encore 2 poses touchees a 101 echantillons. Le candidat retenu pour revue donne 0/101 croisements des neuf pieces avec le maillage du corps entier; l'axe du canon et la main droite sont inchanges. Convoy confirme 4 degats/1 PA et retour au port a la hanche. Gros plan : la main gauche est degagee mais l'appui reste ouvert; pas de promotion. Preuves work/agent-map-review/special-actions-19/{fit-left.py,selected.txt,all-body-final.log,engine.log,Shoot-50-1.png}.

Arcade F33 : distances au maillage sur 25 poses. Dans la variante sans croisement, paume gauche vers chassis 13,56/16,12/66,97 mm min/mediane/max, paume droite 5,81/7,03/7,03 mm, index droit vers detente 38,38 mm. Rotation ciblee de l'index : 24,20 mm vers detente et 5,24 mm vers chassis, 0/101 croisements du pistolet avec le corps. Convoy confirme 4 degats/1 PA et retour a la hanche. Gros plan : la prise reste ouverte, notamment la main d'appui, pas de promotion. Preuves work/agent-map-review/special-actions-20/{measure-contact.py,*-contact.csv,index-fit.log,all-body.log,engine.log,Shoot-50-1.png}.

Arcade katana M32/M40 : GLB equipes precedemment valides a 7 degats/1 PA recopies pour audit. Primitive de lame : 0/101 croisements corps sur chacune des trois lames; M32 : 0/101 croisements entre ses deux katanas. Primitive de finition comprenant la poignee et des surfaces non emissives : 0/25 hors de la main porteuse pour les trois katanas, mais 25/25 avec la main porteuse. Godot 4.8 capture 24 vues du mouvement; silhouettes et prise restent en revue, aucune promotion. Preuves work/agent-map-review/special-actions-21/{manifest.json,audit-katana.py,audit-pair.py,*-blade-dense.log,*-clearance.log,M32-pair.log,run.log,agent_male_*-Melee-*.png}.

Arcade katana M32/M40 : partage de la primitive de finition en zones poignee/garde selon axe de lame. Sur neuf poses, aucun croisement de garde avec les doigts audites; les croisements de prise sont dans la poignee. Affinage radial a 82 pour cent hors garde : compte cumule par doigt M32 gauche 2466 -> 2061, droite 1188 -> 1089, M40 gauche 1818 -> 1719. Les doigts initialement touches le restent sur 9/9. Les trois primitives de lame, indices et matrices d'attache sont identiques a l'octet. Convoy confirme 7 degats/1 PA et retour Idle pour les deux. Variantes hors catalogue. Preuves work/agent-map-review/special-actions-22/{audit-regions.py,fit-handle.py,*-regions.log,*-refined.log,blade-preservation.log,results.log}.

Arcade katana M32/M40 : recentrage transversal de la poignee seule, garde et lame conservees. M32 : index droit et majeur gauche passent de 9/9 a 0/9 croisements, trois autres doigts gauches et deux droits restent touches. M40 : primitive de finition et lame sans croisement avec l'ensemble du corps sur 101 poses Melee, contre main gauche touchee sur les 9 poses de reference. Gros plan M40 : manche au bord de la paume, fermeture des doigts insuffisante. Deux essais Convoy passent (7 degats/1 PA et retour Idle). Candidats hors catalogue. Preuves work/agent-map-review/special-actions-23/{fit-center.py,*-refined.log,M40-dense.log,results.log,Melee-50-1.png}.

Arcade M40 : quatre niveaux de flexion des doigts gauches dans Melee. Variante de revue 1,5 : distances min index/majeur/annulaire 1,26/6,19/4,85 mm contre 1,41/7,39/5,61 ; pouce et auriculaire s'eloignent de 0,15 et 0,72 mm. Audit 101 poses : 0 croisement lame, finition hors main et finition/main porteuse. Godot code 0, Katana Slash 7 degats/1 PA et retour Idle. Gros plan : manche encore au bord du gant et pouce ouvert, candidat non promu. Preuves work/agent-map-review/special-actions-24/{curl-katana.py,measure-contact.py,*-contact.csv,dense.log,engine.log,Melee-50-1.png}.

Arcade M40 : rotation locale du pouce gauche pendant Melee, guidee par la geometrie de poignee. Distance minimale mesuree pouce/manche 11,06 -> 0,86 mm, index 1,26 -> 0,40 mm. Test de croisements sur 101 poses : 0 pour la lame, la finition hors main, et la finition contre la main porteuse. Godot code 0, 7 degats/1 PA et retour Idle. Gros plan : pouce rapproche, contact complet de la paume encore a valider. Candidat hors catalogue. Preuves work/agent-map-review/special-actions-25/{fit-thumb.py,contact.csv,dense.log,engine.log,Melee-50-1.png}.

Arcade M32 : correction ciblee de cinq doigts sur Melee. Audit poignee par doigt : annulaire et auriculaire gauches et annulaire droit passent de 9/9 a 0/9 poses avec croisements; index gauche et auriculaire droit restent touches sur 9/9. Deux lames sans croisement avec le corps sur 101 poses et sans croisement l'une avec l'autre sur 101 poses. Godot code 0 : 7 degats/1 PA et retour Idle, captures des deux mains. Candidat hors catalogue. Preuves work/agent-map-review/special-actions-26/{fit-digit.py,regions.log,blades.log,pair.log,engine.log,Left,Right}.

Arcade M32 : second essai phalanges index gauche et auriculaire droit, croisements poignee encore 9/9 pour chacun; auriculaire 333 -> 324 croisements cumul�s sur 9 poses, index 342 inchange. Deux katanas portes en parallele sur Spine2, acces port visible Idle et Walk, masque pendant Melee puis restaure au repos. Audit corps : 0/101 repos et 0/101 marche pour chaque katana; pas de croisement entre eux dans leur repere rigide commun. Godot code 0, Katana Slash 7 degats/1 PA et retour Idle. Gros plan du port inspecte, fourreaux et prises ouverts. Candidat hors catalogue. Preuves work/agent-map-review/special-actions-27/{fit-segment.py,regions.log,fit-carry.py,carry-dense.log,carry-pair.log,engine.log,Walk-back-1.png}.

Arcade M40 : katana porté en fourreau dorsal sur Spine2. Enveloppe de lame vérifiée à la génération. Audit géométrique : 0/101 poses avec croisement sur chacune des deux parties, en Idle comme en Walk. Convoy dans Godot : port visible, masqué pendant Melee, restauré au retour Idle, 7 dégâts pour 1 PA. Le VTOL utilise le sprite de secours dans cette fixture. Capture de dos inspectée, fixation du fourreau et prise en main à revoir à distance de jeu avant promotion. Preuves work/agent-map-review/special-actions-28/{fit-scabbard.py,audit-carry.py,carry-dense.log,melee-carry.gd,engine.log,Walk-back-1.png}.

M40, revue avec la caméra tactique de Convoy à 1920 × 1080 : Idle et Melee à 25 %, 50 % et 75 %. À ce cadrage, le signal de dégâts et le journal identifient le coup. Le katana se détache peu du terrain et la fixation du fourreau est trop petite pour être jugée. Test Godot PASS, cible 100 → 93 PV, un PA consommé et retour Idle. Le VTOL utilise un sprite de secours dans cette fixture. Preuves work/agent-map-review/special-actions-28/{tactical-review.gd,tactical-engine.log,tactical-*.png}.

M40 sur Corporate Plaza en 3D native, caméra tactique à 1920 × 1080 après quatre crans de zoom (×1,57). Capture Idle stabilisée après 0,4 s, et Melee à 25 %, 50 % et 75 %. À mi-coup, la lame claire se détache du mur sombre. Au repos, le fourreau reste difficile à distinguer du manteau. Godot PASS, 7 dégâts pour 1 PA et retour Idle. Le VTOL utilise le sprite de secours dans la fixture. Preuves work/agent-map-review/special-actions-28/urban/{urban-review.gd,engine.log,tactical-*.png}.

M40 : deux bagues métalliques ajoutées au fourreau, visibles en gros plan. Audit des trois parties : 0/101 poses avec croisement sur Idle et Walk. Godot Corporate Plaza PASS : 7 dégâts pour 1 PA et retour au port. Les bagues se lisent sur la capture de dos. La liaison au vêtement reste à matérialiser avant promotion. Preuves work/agent-map-review/special-actions-29/{fit-scabbard.py,audit-carry.py,carry-dense.log,urban-review.gd,engine.log,Walk-back-1.png}.

M40 : écart directionnel des deux bagues au dos sur la variante 120 mm. Idle 73,63 et 35,54 mm. Walk 61,81–66,83 et 34,26–34,95 mm. Chaque rayon touche le maillage sur 101/101 poses. Variante rapprochée de 30 mm : 0/101 poses avec croisement sur les trois parties, en Idle comme en Walk. Corporate Plaza Godot PASS, 7 dégâts pour 1 PA et retour Idle. Preuves work/agent-map-review/special-actions-30/{measure-gap.py,gaps.csv,fit-scabbard.py,depth-090.log,engine.log}.

M40 : sur la variante rapprochée, écarts axiaux aux deux bagues de 43,63 et 5,54 mm en Idle, 31,81–36,83 et 4,26–4,95 mm en Walk. Deux pattes de cuir ajoutées. Première version : 57/101 poses Walk avec croisement. Version amincie : 0/101 sur Idle et Walk. Godot Corporate Plaza PASS, 7 dégâts pour 1 PA et retour au port. Gros plan inspecté. Un jour subsiste derrière la patte haute, à traiter avant intégration. Preuves work/agent-map-review/special-actions-31/{measure-gap.py,gaps-090.csv,fit-scabbard.py,tabs-initial.log,tabs-audit.log,engine.log,Walk-back--1.png}.

M40 : bague haute déplacée de 18 % à 30 % de la longueur du fourreau. Écart axial à cette bague de 4,99 mm en Idle et 3,61–4,01 mm en Walk, sur 25 poses par clip. Autre bague : 43,63 mm en Idle et 31,81–36,84 mm en Walk. Audit des quatre parties : 0/101 poses avec croisement sur chaque clip. Godot Corporate Plaza PASS, 7 dégâts pour 1 PA et retour Idle. Preuves work/agent-map-review/special-actions-32/{fit-scabbard.py,gaps.csv,audit.log,engine.log}.

M40 : trois positions de seconde bague comparées. Réglage à 40 % retenu : écart axial de 6,26 à 14,12 mm pour cette bague et de 3,61 à 4,99 mm pour la première sur le criblage de 9 poses par clip. Pattes raccourcies. Audit complet des quatre parties : 0/101 poses avec croisement sur Idle et Walk. Godot Corporate Plaza PASS : 7 dégâts pour 1 PA et retour au port. Gros plan de dos inspecté, deux bagues visibles. Preuves work/agent-map-review/special-actions-33/position-40/{fit-scabbard.py,gaps.csv,audit.log,engine.log,Walk-back--1.png}.

M40 : comparaison avec le GLB Arcade réellement référencé, arcade_tripo_agent_diverse_10_ronin_duelist.glb. Les 12 noms de clips et les 65 os dans leur ordre sont identiques. Le candidat ajoute le katana main gauche et le fourreau dorsal. Godot Corporate Plaza : transitions Walk, CoverStudy, Shoot, Hit, Death, Idle vérifiées, Melee 7 dégâts pour 1 PA puis retour au port. Le fourreau est seulement visible sur Idle et Walk. Les transitions par absence de fourreau en couverture et sur impact restent à revoir avant promotion. Preuves work/agent-map-review/special-actions-34/{arcade-compare.log,verify-clips.gd,engine.log}.

M40 : le préfixe EquipmentCarry_CoverHit_ garde le fourreau affiché en couverture et à l’impact. Le candidat obtient 0/101 poses avec croisement sur chacune des quatre parties pour CoverStudy et Hit. Godot Corporate Plaza valide Walk et Idle visibles, CoverStudy et Hit visibles, Shoot et Death masqués, Melee masqué puis retour au port (7 dégâts/1 PA). Preuves work/agent-map-review/special-actions-35/{fit-scabbard.py,audit-dense.py,audit-dense.log,verify-clips.gd,engine.log}.

M40 : le candidat est chargé par sa clé arcade_tripo_agent_diverse_10_ronin_duelist dans un catalogue de test. Corporate Plaza Godot PASS : Walk, Idle, CoverStudy et Hit avec fourreau visible, absence du fourreau pendant Melee, 7 dégâts pour 1 PA puis retour au port. Gros plans à mi-clip, deux angles arrière. Les bagues restent lisibles à l’impact. En couverture, l’extrémité basse se détache du dos sous un angle, à revoir avant promotion. Preuves work/agent-map-review/special-actions-36/{arcade-verify.gd,capture-poses.gd,engine.log,tactical-cover.png,tactical-hit.png,CoverStudy-back-1.png,Hit-back-1.png}.

M40 : inclinaisons rigides de 2° et 4° autour des bagues, déplacement de pointe de 8,28 et 16,55 mm vers le dos. Criblage Godot/maillage : pas de croisement détecté sur 25 poses CoverStudy et Hit pour les deux variantes. En Walk, le fourreau croise le corps sur 5/25 à 2° et 6/25 à 4°. Les pattes croisent aussi sur 8/25 à 4°. Capture Godot 2° inspectée : amélioration faible en couverture. Les deux variantes sont écartées au profit du candidat précédent. Preuves work/agent-map-review/special-actions-37/{fit-scabbard.py,audit.py,angle-2.log,angle-4.log,CoverStudy-back-1.png}.

M32 : recherche de translation des deux poignées sur la prise entière. Main gauche : réglage d’origine conservé. Main droite : décalage local (-7,5 ; -7,5 ; -6,0) mm, croisements poignée/main 2100 → 1100 sur 25 poses. Les deux doigts ciblés restent touchés sur 25/25, les autres régions par doigt contrôlées restent dégagées. Lames contre le corps et entre elles : 0/101. Convoy Godot PASS, 7 dégâts pour 1 PA et retour au port dorsal. Candidat hors catalogue. Preuves work/agent-map-review/special-actions-38/{fit-grip.py,fit-left.log,fit-right.log,regions.log,blades.log,pair.log,engine.log}.

M32 : rotation de -9° autour du centre de la poignée droite, croisements poignée/main 1100 → 925 sur 25 poses, auriculaire 825 → 700 mais encore 25/25, index gauche inchangé. Pas de croisement lame/corps ni lame/lame sur 101 poses. Godot Convoy PASS : 7 dégâts pour 1 PA et retour au port dorsal. Gros plans avant/après inspectés : le manche reste visuellement au bord des doigts, sans prise de paume convaincante. Candidat hors catalogue. Preuves work/agent-map-review/special-actions-39/{fit-grip.py,fit-left.log,fit-right.log,regions.log,blades.log,pair.log,engine.log,before,after}.

M32 : mesure de la distance médiane des dix sommets de paume les plus proches du manche, 9,17 mm à gauche et 6,44 mm à droite. Un déplacement radial seul améliore la distance mais augmente les croisements de main. Prototype droit à 8 mm avec reprise de la première phalange de l’auriculaire : paume 3,57 mm sur le déplacement, croisements région auriculaire 700 → 650, encore 25/25 poses. Pas de croisement lame/corps ni lame/lame sur 101 poses. Convoy Godot PASS, 7 dégâts pour 1 PA et retour au port. Gros plan : le pommeau reste au bord du gant et la paume ne paraît pas refermée sur le manche. Prototype hors catalogue. Preuves work/agent-map-review/special-actions-40/{fit-palm.py,fit-left.log,fit-right.log,prototype-pinky.log,regions.log,blades.log,pair.log,engine.log,Melee-50-1.png}.

M32 : déplacement axial puis combiné. À droite, essai +12 mm axial et +8 mm radial : distance médiane de paume 5,19 → 3,51 mm, croisements poignée/main 1175 → 1120. Toutefois, l’auriculaire remonte de 650 à 875 croisements sur 25 poses. Le gros plan montre le pommeau toujours au bord du gant. À gauche, aucun réglage combiné ne réduit à la fois écart et croisements. Lames dégagées du corps et entre elles sur 101 poses. Godot Convoy PASS : 7 dégâts pour 1 PA et retour au port dorsal. Variante combinée écartée. Preuves work/agent-map-review/special-actions-41/{fit-axial.py,fit-combined.py,fit-left.log,fit-right.log,combined-left.log,combined-right.log,regions.log,blades.log,pair.log,engine.log,Melee-50-1.png}.

M32 : axe du manche droit aligné sur la rangée des articulations, rotation de 56,42°. Variante recentrée à 75 % (29,68 mm) : la poignée passe sous les doigts en gros plan, mais index, annulaire et auriculaire croisent sur 9/9 poses et la lame touche le corps sur 33/101 poses. Rotation seule : doigts droits dégagés sur 25 poses, mais prise visuellement ouverte et lame contre corps sur 25/101. Aucun croisement entre lames sur 101 poses pour les deux variantes. Captures Godot réussies sur les deux variantes. Variantes écartées. Preuves work/agent-map-review/special-actions-42/{fit-centered.py,centered-right.log,regions.log,blades.log,pair.log,centered,rotated}.

M32 : compensation du poignet droit avec la poignée réorientée, 101 clés Melee. Comparaison sur 201 poses : écart maximal de 6,35 mm à l’origine du katana. Les cinq régions de doigts droits sont dégagées sur 25/25, index gauche encore touché sur 25/25. Aucune intersection de lame avec le corps ou entre les deux lames sur 101 poses. Godot Convoy PASS, 7 dégâts pour 1 PA et retour au port dorsal. Gros plan : la prise droite reste ouverte, le manche est trop près du bord du gant. Candidat hors catalogue. Preuves work/agent-map-review/special-actions-43/{compensate-wrist.py,fit.log,trajectory.log,regions.log,blades.log,pair.log,engine.log,Melee-50-1.png}.

M32 : essai de prise droite recentrée, compensation épaule/coude/poignet et reprise des premières phalanges index, annulaire et auriculaire. L’annulaire passe de 9/9 poses touchées avant retouche à 0/25 après. Index et auriculaire restent à 25/25 et un contact traversant apparaît sur le pouce droit (25/25). Index gauche inchangé. Lames dégagées du corps et entre elles sur 101 poses. Godot Convoy PASS : 7 dégâts pour 1 PA et retour au port. Gros plan inspecté : poignée mieux entourée, pouce et index à reprendre. Variante non retenue pour le catalogue. Preuves work/agent-map-review/special-actions-44/{compensate-wrist.py,fit-finger.py,regions-baseline.log,regions.log,blades.log,pair.log,engine.log,Melee-50-1.png}.

M32 : quatre réglages de phalanges testés en optimisant les croisements de la main droite entière. Le pouce 1/2 est ajusté, les essais de l’index 2 et de l’auriculaire 2 retiennent leur rotation initiale. À 25 poses, index droit 925 → 825 croisements, pouce 200 et auriculaire 1000 inchangés, tous trois touchés sur 25/25. Annulaire et majeur droits dégagés. Aucune intersection des lames contre le corps ni entre elles sur 101 poses. Godot Convoy PASS : 7 dégâts pour 1 PA et retour au port. Gros plan inspecté, défauts de prise encore visibles. Candidat hors catalogue. Preuves work/agent-map-review/special-actions-45/{fit-hand.py,fit-*.log,regions.log,blades.log,pair.log,engine.log,Melee-50-1.png}.

M32 : comparaison de trois placements intermédiaires avec compensation du bras. Position 25 % retenue pour revue, puis reprise de l’index et de l’auriculaire droits. Audit final grandeur réelle : 0/25 poses avec intersection dans chaque région de doigt droit pour le manche et la garde. Index gauche encore 25/25, 950 croisements. Aucune intersection des lames contre le corps ni entre elles sur 101 poses. Godot Convoy PASS : 7 dégâts pour 1 PA et retour au port dorsal. Gros plan inspecté : la main droite reste ouverte visuellement, la poignée n’est pas encore validée artistiquement. Candidat hors catalogue. Preuves work/agent-map-review/special-actions-46/{fit-between.py,fit-finger.py,regions-*.log,selected-*.log,blades.log,pair.log,engine.log,Melee-50-1.png}.

M32 : essai de repositionnement gauche, rotations des trois phalanges de l’index et translation locale de la première. Aucun réglage retenu. À mi-Melee, les 38 croisements arête/surface sont concentrés sur quatre triangles. Le poids cumulé d’index à leurs sommets est de 24,6 à 76,4 %, le reste étant principalement porté par l’os de la paume. Le défaut se situe donc dans la zone de transition à la base de l’index. Audit final : index gauche 25/25, autres régions contrôlées dégagées; lames/corps et lames/lames 0/101. Aucun test Godot relancé dans ce lot. Preuves work/agent-map-review/special-actions-47/{screen-offset.log,index-*.log,diagnose-index.py,regions-final.log,blades.log,pair.log}.

M32 : repondération des six sommets touchés entre paume et index, huit variantes, toutes aggravent les croisements par rapport aux 950 de référence sur 25 poses. Retouche radiale locale de 4 mm avec atténuation aux sommets voisins : 825 croisements, index gauche encore touché sur 25/25, autres régions par doigt dégagées. Lames/corps et lames/lames 0/101. Godot Convoy PASS : 7 dégâts pour 1 PA et retour au port dorsal. Gros plans Idle, Walk et Melee inspectés. Candidat hors catalogue. Preuves work/agent-map-review/special-actions-48/{reweight-index.py,reweight.log,fit-index-surface.py,surface.log,regions.log,blades.log,pair.log,engine.log,*-50-1.png}.

M32 : la retouche précédente du gant avait séparé quatre groupes de sommets dupliqués, avec un écart maximal de 3,34 mm au repos non skinné. La variante de revue recolle les quatre coutures à coordonnées identiques et conserve 825 croisements index/poignée sur 25 poses. Les déplacements supplémentaires testés ne réduisent pas ce total. Lames dégagées du corps et entre elles sur 101 poses. Godot Convoy PASS : 7 dégâts pour 1 PA et retour au port dorsal. Captures Idle, Walk et Melee enregistrées, gros plan Melee inspecté. Candidat hors catalogue. Preuves work/agent-map-review/special-actions-49/{fit-index-patch.py,patch.log,seams.log,seam}.

M32 : réduction du rayon du manche gauche testée de 5 à 30 %. Criblage sur trois poses Melee : 99 croisements de référence contre 105 pour chacune des variantes. Le candidat à coutures corrigées est conservé. Aucun nouveau test Godot dans ce lot. Preuves work/agent-map-review/special-actions-50/{fit-handle.py,fit.log}.

Import natif des archives Tripo ennemies sous Godot 4.8 headless : 11/11 exports examinés ont chargé chacun un maillage avec au moins une surface, code 0. Le lot rassemble les exports du dossier generation sans journal individuel portant le suffixe -import.log. Les diagnostics de tangentes glTF et de décodage indexé restent à traiter. Le journal par identifiant et le script de test sont dans work/tripo-enemies/import-review/{engine.log,import.gd}. Ce test couvre le chargement statique. La retopologie, le rig et le rendu en jeu restent hors de cette validation.

Inventaire historique de 127 ennemis rapproché des exports Tripo et des journaux Godot par identifiant. 93/127 archives présentes, toutes associées à un résultat positif avec maillage. 34 identifiants sans archive dans le dossier generation, aucun export hors inventaire. Registre work/tripo-enemies/import-review/coverage.csv. Le rapprochement porte sur les identifiants et les journaux de chargement; empreintes historiques, retopologie, rig et rendu en jeu non vérifiés dans ce lot.

Recherche locale des 34 ennemis manquants dans work, archives 3D sur E: et Téléchargements. Seul enemy_sniper apparaît par nom exact, 78 copies de fixture identiques par SHA-256, aucune provenance Tripo établie. La file confirme 34/34 TODO avec illustration présente et sans identifiant de génération. Aucun export Tripo supplémentaire confirmé; couverture maintenue à 93/127. Preuves work/tripo-enemies/import-review/{missing-name-matches.txt,sniper-hashes.csv,missing-queue.csv}.

Godot 4.8 headless : 11 originaux chargent chacun un maillage avec 22 diagnostics ERROR. Les 11 copies corrigees chargent chacune un maillage avec code 0 et zero diagnostic ERROR. Les 82 autres copies restent a retester. Preuves work/tripo-enemies/import-review/{engine.log,repaired-engine.log,import.gd}.

Godot 4.8 headless : 93/93 copies ennemies corrigées chargent chacune un maillage. Sept lots supplémentaires terminés avec code 0. Les huit journaux totalisent 93 identifiants distincts et zéro diagnostic ERROR ou WARNING. Les 93 GLB déclarent une texture de couleur. Rendu visuel, rig et validation en jeu à vérifier. Preuves work/tripo-enemies/import-review/{repaired-*.log,material-inventory.csv}.

Revue matériaux Godot 4.8 Compatibility : six paires source/copie corrigée capturées (Corp 37, Corp Samurai, mutant humanoïde, animal mutant, hybride Novatek, raider). Planche inspectée : couleurs et motifs principaux restent visibles sur les six copies. Différences de pixels présentes; contrôle statique sous un éclairage et un angle par modèle. Rig et rendu tactique à vérifier. Preuves work/tripo-enemies/import-review/{material-review.gd,material-engine.log,materials-pairs.jpg}.

Inventaire des rigs ennemis : les 93 copies corrigées sont statiques. Sur 43 fichiers optimisés et fixtures, 25 contiennent un maillage skinné et 21 des clips. Les 21 sont des variantes ou tests du même Novatek Hybrid Elite. Godot 4.8 Convoy Crossing sélectionne la variante phase-balanced sous la clé exacte : Walk actif, virage effectué, destination atteinte, code 0. Capture tactique inspectée, silhouette visible et contraste faible avec le terrain. Les autres actions et ennemis restent à vérifier. Preuves work/tripo-enemies/import-review/{rig-inventory.csv,novatek-tactical}.

Novatek Hybrid Elite phase-balanced sur Convoy Crossing : sélection Godot des clips Idle, Shoot, Melee, Hit et Death vérifiée dans le moteur tactique. Cinq captures à mi-clip, code 0. Capture Melee inspectée. Le test appelle la sélection de clips et ne mesure ni les dégâts ni la réponse des cibles. Preuves work/tripo-enemies/import-review/novatek-tactical/{actions.gd,actions.log,action-*.png}.

Sur Convoy Crossing, le Novatek Hybrid Elite phase-balanced atteint sa cible par la résolution normale de tir ennemi, avec une graine de test déterministe (58 % de chance). PV 30 → 23, clip Shoot et réaction Hit observés, capture enregistrée, code 0. Le scénario appelle la résolution de tir directement; le choix autonome par IA et les autres attaques restent à vérifier. Preuves work/tripo-enemies/import-review/novatek-tactical/{attack.gd,attack.log,enemy-shot.png}.

Godot Convoy Crossing, Novatek Hybrid Elite phase-balanced : en fin de tour normale, premier tour ennemi verrouillage de précision [0,1,1], cible à 30 PV. Deuxième tour sans déplacer la cible, graine déterministe, tir autonome et clips Shoot/Hit observés. Cible à 12 PV, retour au tour joueur, capture enregistrée, code 0. Le premier essai limité à un tour ne déclenchait pas de tir. Preuves work/tripo-enemies/import-review/novatek-tactical/{ai-attack.gd,ai-attack.log,ai-first-turn-only.log,enemy-ai-shot.png}.

Novatek Hybrid Elite sur Convoy Crossing : après le verrouillage de (1,1), le joueur se déplace via une commande normale vers (2,1). Le tour ennemi signale la perte du verrou et vide la marque. Le Novatek effectue un tir ordinaire, Shoot et Hit observés, PV 30 → 23 contre 30 → 12 dans le test où la cible reste sur la case. Retour au tour joueur, code 0. Preuves work/tripo-enemies/import-review/novatek-tactical/{lock-loss.gd,lock-loss.log,enemy-lock-loss-shot.png}.

Godot 4.8 headless : 25/25 candidats ennemis skinnés chargent chacun un squelette de 18 os et un maillage lié. Les 25 sont des variantes ou fixtures du Novatek Hybrid Elite, dont quatre sans clip. Un seul identifiant ennemi dispose donc de ce rig vérifié dans ce dossier. Le contrôle ne mesure pas la qualité de déformation. Preuves work/tripo-enemies/import-review/{check-rigs.gd,native-rigs.log,rig-inventory.csv}.

Recherche hors optimized dans work et les archives 3D sur E: parmi les GLB nommés enemy*. 628 fichiers contiennent un maillage skinné, regroupés sous sept noms de fichier. Hors Novatek Hybrid Elite et Salvage Warbot, les noms sont génériques. Aucune nouvelle filiation entre un rig et un export Tripo ennemi distinct confirmée. Certains dossiers temporaires sous work étaient illisibles. Aucun nouveau test Godot dans ce lot. Preuves work/tripo-enemies/import-review/{rig-scan-paths.txt,external-rigs.csv,external-rig-examples.csv}.

Provenance des rigs ennemis : comparaison SHA-256 des images intégrées dans les 628 GLB skinnés repérés hors optimized avec les images des 93 sources Tripo archivées. Une correspondance exacte : la fixture Novatek Hybrid Elite retrouve sa source homonyme. Aucun rig générique ne partage une image intégrée identique avec ces sources. Une texture réencodée ou remplacée peut masquer une filiation. Preuve work/tripo-enemies/import-review/external-rig-texture-matches.csv. Aucun nouveau test Godot exécuté dans ce lot.

Skull Helm Heavy soudé et Novatek Hybrid Heavy optimisé : 24 000 triangles chacun, trois images embarquées par modèle avec les mêmes empreintes que leurs sources Tripo respectives. Godot 4.8 headless : 2/2 imports avec un maillage, code 0. Aucun squelette dans ces deux GLB. Skull Helm Heavy soudé retenu comme prochain candidat de rig sur la base de son contrôle topologique antérieur. Preuves work/tripo-enemies/import-review/{optimized-provenance.log,optimized-native.log}.

Skull Helm Heavy : premier rig local sur le maillage soudé Tripo à 24 000 triangles. Blender 4.5.9 calcule les poids de 16 523 sommets sur 18 os. Après export, les 16 552 sommets GLB ont des poids finis, positifs ou nuls, normalisés à 1. Le GLB embarque trois images. Godot 4.8 importe le squelette et le maillage lié, code 0. La déformation en mouvement et la tenue de la masse solidaire restent à vérifier. Candidat hors catalogue. Preuves work/tripo-enemies/import-review/skull-helm-rig/{rig-skull-helm.py,blender.log,weights.log,godot.log}.

Skull Helm Heavy : six captures Godot de trois poses (repos, coude droit à 55 degrés, foulée simulée), deux angles, code 0. Le bras et les jambes suivent le squelette. En flexion du coude, le manche de la masse se courbe visiblement. Candidat hors catalogue. Preuves work/tripo-enemies/import-review/skull-helm-rig/{pose-review.gd,pose-review.log,pose-*.png}.

Skull Helm Heavy : 1 683 sommets de la région de la masse reçoivent un poids unique sur RightHand. Blender exporte le rig de 18 os. Godot capture repos, flexion du coude à 55 degrés et foulée, code 0. La masse suit la main et le manche reste visuellement droit dans la flexion inspectée. La jonction avec le gant, les contacts avec le corps et les clips complets restent à contrôler. Preuves work/tripo-enemies/import-review/skull-helm-rig/rigid-mace/{rig-rigid-mace.py,blender.log,pose-review.log,pose-elbow-0.png}.

Skull Helm Heavy : transfert local des clips Idle, Walk et Run depuis le donneur Rigify. Godot 4.8 lit 17 poses finies par clip; main droite fixe en Idle et mobile en Walk et Run. Captures inspectées à mi-clip : le transfert brut ramène les bras derrière le torse et déforme le contour des épaulières. Variante non retenue pour le catalogue. Le dégagement de la masse sur le cycle reste à mesurer après correction de la pose des bras. Preuves work/tripo-enemies/import-review/skull-helm-rig/rigid-mace/locomotion/{retarget-locomotion.py,retarget.log,check-locomotion.gd,godot.log,Walk-08.png,Run-08.png}.

Skull Helm Heavy : épaules, coudes et poignets de Walk et Run ramenés à 25 % des écarts angulaires au repos. Godot lit 17 poses finies par clip, 2 exécutions graphiques code 0. En face les bras longent le corps et les épaulières gardent un contour plus régulier. En profil la masse reste rigide mais approche la jambe arrière; en face elle passe sous la semelle projetée. Les contacts réels et la hauteur au sol sont à mesurer avant intégration. Preuves work/tripo-enemies/import-review/skull-helm-rig/rigid-mace/locomotion/arm-review/{fit.log,front.log,side.log,Walk-08.png,side/Run-08.png}.

Skull Helm Heavy : audit par skinning de la masse et des faces pondérées aux jambes sur 51 poses par clip. Walk : 51/51 poses avec intersection jambe, 51/51 sous le sol nominal, minimum -102,28 mm. Run : 35/51 avec intersection, 36/51 sous le sol nominal, minimum -131,20 mm. La masse passe aussi sous la semelle la plus basse sur 51/51 en Walk et 40/51 en Run. Le port actuel reste hors catalogue. Preuves work/tripo-enemies/import-review/skull-helm-rig/rigid-mace/locomotion/arm-review/{audit-mace.py,mace-clearance.csv,mace-clearance.log}. Aucun nouveau test Godot dans ce lot.

Skull Helm Heavy : trois amplitudes de port de masse testées. Variante médiane retenue : 0/51 poses avec intersection masse/jambes dans Walk et Run. Hauteur minimale au-dessus du sol nominal : 288,24 mm en Walk et 114,91 mm en Run. Godot lit 17 poses finies par clip, code 0. Capture Walk inspectée : masse rigide et visible à côté du corps. Les contacts avec le haut du corps, la transition Idle et le rendu tactique restent à vérifier. Preuves work/tripo-enemies/import-review/skull-helm-rig/rigid-mace/locomotion/arm-review/carry/{fit-carry.py,1.0/dense.log,1.0/front.log,1.0/Walk-08.png}.

Skull Helm Heavy : audit initial du haut du corps, 51/51 poses touchées en Idle et 0/51 en Walk et Run. Même pose de port appliquée au repos : 0/51 croisements contre les faces contrôlées des jambes et du haut du corps pour Idle, Walk et Run. Aucune pose sous le sol nominal. Godot Convoy Crossing sélectionne le GLB exact, suit le trajet avec virage et revient à Idle, code 0. La continuité entre les clips et le contact avec la main porteuse restent à examiner. Preuves work/tripo-enemies/import-review/skull-helm-rig/rigid-mace/locomotion/arm-review/carry/idle/{upper-clearance.log,leg-clearance.log,tactical/engine.log}.

Skull Helm Heavy : Melee, Hit et Death transférés en conservant Idle, Walk et Run. Godot lit 17 poses finies par nouveau clip, code 0. Audit 51 poses par clip : croisements masse/jambes 36/51, 51/51, 24/51; masse/haut du corps 18/51, 51/51, 14/51. Masse sous le sol nominal sur 23/51 poses Melee et 14/51 Death. Capture de mêlée inspectée. Candidat de combat hors catalogue. Preuves work/tripo-enemies/import-review/skull-helm-rig/rigid-mace/locomotion/arm-review/carry/idle/combat/{retarget.log,godot.log,legs.log,upper.log,Melee-08.png}.

Skull Helm Heavy Hit : port Idle repris sur le bras droit, avec rebond atténué et écartement de 12 degrés. Sur 51 poses, 0 croisement de la masse avec les faces contrôlées des jambes et du haut du corps. Hauteur minimale 134,93 mm au-dessus du sol nominal. Godot lit 17 poses finies avec main mobile, code 0; capture à mi-clip inspectée. Transition vers Idle, Melee et Death restent à qualifier. Preuves work/tripo-enemies/import-review/skull-helm-rig/rigid-mace/locomotion/arm-review/carry/idle/combat/hit-carry/{fit-hit-offset.py,offset-12}.

Skull Helm Heavy Melee : balancement guidé pendant la frappe, avec bras droit écarté de 24 degrés. Audit de 51 poses : aucun croisement de la masse avec les faces contrôlées des jambes et du haut du corps. Hauteur minimale 140,11 mm au-dessus du sol nominal. Godot lit 17 poses finies avec main mobile, code 0; capture à mi-frappe inspectée. La résolution du coup en mission, Death et les transitions restent à vérifier. Preuves work/tripo-enemies/import-review/skull-helm-rig/rigid-mace/locomotion/arm-review/carry/idle/combat/hit-carry/melee/{fit-melee.py,final}.

Skull Helm Heavy Death : six amplitudes du bras droit comparées. Réglage 60 degrés retenu pour revue. Sur 51 poses, 0 croisement de la masse contre les faces contrôlées du corps et hauteur minimale 23,65 mm au-dessus du sol nominal. Godot lit 17 poses finies, code 0. En fin de chute, la masse reste levée et tenue en main; la pose finale et le coup de mêlée restent à vérifier à distance tactique. Preuves work/tripo-enemies/import-review/skull-helm-rig/rigid-mace/locomotion/arm-review/carry/idle/combat/hit-carry/melee/final/death-review/{fit-death.py,offset-60}.

Skull Helm Heavy chargé sous sa clé exacte dans Convoy Crossing. Deux résolutions ennemies à portée adjacente, graine déterministe, code 0 : thème raider réel, tir avec 9 dégâts et réaction Hit, aucun clip Melee; thème mutant_animal utilisé uniquement dans la fixture, mêlée native avec 12 dégâts, clips Melee et Hit, capture enregistrée. Le comportement raider actuel traite cet identifiant comme une unité de tir. Aucun changement de règles ni promotion du GLB. La chute tactique reste à vérifier. Preuves work/tripo-enemies/import-review/skull-helm-rig/rigid-mace/locomotion/arm-review/carry/idle/combat/hit-carry/melee/final/death-review/offset-60/tactical/{attack.gd,raider.log,mutant_animal.log,enemy-melee.png}.

Skull Helm Heavy raider sous sa clé exacte sur Convoy Crossing : Rifle Burst fatal depuis Rail Sniper, 1 PV restant retiré, 1 PA consommé, Death joué. Première exécution : le panneau de victoire masque la chute. Seconde avec un autre ennemi maintenu en vie : capture vers 1,65 s, corps au sol et masse levée visibles, code 0. Le second ennemi utilise un sprite de secours dans cette fixture. Preuves work/tripo-enemies/import-review/skull-helm-rig/rigid-mace/locomotion/arm-review/carry/idle/combat/hit-carry/melee/final/death-review/offset-60/tactical/{death.gd,death.log,tactical-death.png,victory-death.log}.

Skull Helm Heavy : raccord de Hit et Melee au port Idle sur 100 ms à chaque extrémité. Écart de position du poignet ramené à 0 mm et écart angulaire à 0 degré aux jonctions mesurées, contre des écarts allant jusqu’à 180 mm auparavant. Audit de 51 poses par clip : aucun croisement de la masse avec les zones du corps contrôlées ni passage sous le sol nominal. Godot lit Hit, Melee et Death sur 17 poses chacun, code 0. Walk, Run et entrée Death conservent leurs écarts. Preuves work/tripo-enemies/import-review/skull-helm-rig/rigid-mace/locomotion/arm-review/carry/idle/combat/hit-carry/melee/final/death-review/offset-60/transitions.

Skull Helm Heavy : entrée Death raccordée à Idle sur 160 ms, décalage initial du poignet 202,07 mm et 59,71 degrés ramené à zéro; pose finale conservée. Audit de 51 poses : aucun croisement de la masse avec les zones du corps contrôlées ni passage sous le sol nominal. Godot Convoy Crossing code 0 : tir fatal, 1 PA, Death joué et capture enregistrée. Le second ennemi de la fixture utilise un sprite de secours. Walk et Run restent à raccorder. Preuves work/tripo-enemies/import-review/skull-helm-rig/rigid-mace/locomotion/arm-review/carry/idle/combat/hit-carry/melee/final/death-review/offset-60/transitions/death-start.

Skull Helm Heavy : fondu de 160 ms de Walk/Run vers Idle uniquement sous sa clé de catalogue. Les cycles restent identiques. Mesure Godot à quatre phases de chaque cycle : plus grand saut du poignet à 60 Hz de 151,50 à 22,67 mm. Convoy Crossing code 0 : trajet avec virage et retour Idle. Le fondu d’entrée en marche, le dégagement pendant le fondu et le profil raider à distance restent à traiter. Preuves work/tripo-enemies/import-review/skull-helm-rig/rigid-mace/locomotion/arm-review/carry/idle/combat/hit-carry/melee/final/death-review/offset-60/transitions/death-start/{stop-transition.gd,stop-transition.log,tactical/stop-transition.log}.

Skull Helm Heavy : sur Convoy Crossing, saut maximal du poignet au départ de marche de 55,88 mm sur les douze premières images; trajet et retour Idle réussis, code 0. Essai isolé Godot à temps manuel : départ sans fondu 53,72 mm par image, fondu de 160 ms avec avance explicite 6,37 mm, fondu avec pause et seek 0 mm car la pose reste figée pendant le test. Le fondu de départ reste à intégrer et vérifier avec le pilotage par distance. Preuves work/tripo-enemies/import-review/skull-helm-rig/rigid-mace/locomotion/arm-review/carry/idle/combat/hit-carry/melee/final/death-review/offset-60/transitions/death-start/{start-transition.gd,start-transition.log,tactical/verify-start.gd,tactical/start-transition.log}.

Skull Helm Heavy : fondu Idle vers Walk de 160 ms sous sa clé de catalogue. Pendant ce délai, le mixeur reste actif et la phase continue de suivre la distance; ensuite la marche reprend son échantillonnage en pause. Sur le même trajet Convoy Crossing, saut maximal du poignet au départ de 55,88 à 36,83 mm sur les douze premières images. Virage, arrivée et retour Idle réussis, code 0. Le dégagement de la masse pendant le fondu reste à vérifier. Preuve work/tripo-enemies/import-review/skull-helm-rig/rigid-mace/locomotion/arm-review/carry/idle/combat/hit-carry/melee/final/death-review/offset-60/transitions/death-start/tactical/start-blended.log.

Skull Helm Heavy : audit de 108 poses exportées par le mixeur Godot en test isolé. Départ Walk 12 poses; arrêts Walk et Run 48 poses chacun, quatre phases de départ. Aucun croisement de la masse avec les faces contrôlées des jambes et du haut du corps, et aucune pose sous la semelle la plus basse. Minimum 138,67 mm au-dessus du sol nominal. Mesure sur échantillons, en dehors du calage de la route tactique. Preuves work/tripo-enemies/import-review/skull-helm-rig/rigid-mace/locomotion/arm-review/carry/idle/combat/hit-carry/melee/final/death-review/offset-60/transitions/death-start/{blend-poses.gd,blend-clearance.csv,blend-upper-clearance.csv}.

Skull Helm Heavy sur Convoy Crossing : 52 poses de trajet avec virage et 12 poses après retour Idle, enregistrées depuis le squelette réellement joué sous la clé du modèle. Après reconstruction du maillage skinné en coordonnées locales, 0/64 croisements avec les faces contrôlées des jambes et du haut du corps. Aucune pose sous la semelle la plus basse. Minimum 288,06 mm au-dessus du plan nominal local. Godot code 0. Le clip Run isolé et la route en marche sont des preuves distinctes. Preuves work/tripo-enemies/import-review/skull-helm-rig/rigid-mace/locomotion/arm-review/carry/idle/combat/hit-carry/melee/final/death-review/offset-60/transitions/death-start/tactical/{route-clearance.log,route-poses.json,route-leg-clearance.csv,route-upper-clearance.csv}.

Novatek Hybrid Heavy : bouclier séparé replacé sur sa position source, décalage d’inspection de 0,26 supprimé. Les deux matériaux de coupe de diagnostic sont remplacés par du métal sombre. Godot 4.8 importe 2 maillages et 24 302 triangles, code 0. Capture inspectée : plaque visible près du bras, jonction de la poignée à vérifier en mouvement. Aucun rig à ce stade. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/{prepare-shield.py,front.log,front.png}.

Novatek Hybrid Heavy : Godot 4.8 importe le candidat avec 18 os et 2 maillages skinnes (code 0). Les vues au repos, en flexion de 30 degres et en foulee sont exportees. La flexion entraine un morceau de la coque superieure avec le bouclier et ouvre la jonction pres de l epaule. Validation visuelle de la flexion : FAIL. Reprendre le detourage pour conserver la coque sur le bras superieur et tester la plaque sur l avant-bras. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/{rig-heavy.py,rigged-heavy.glb,native-rig.log,pose-review.gd,pose-elbow-0.png,pose-elbow-1.png}.

Novatek Hybrid Heavy : plaque basse rigide sur RightForeArm, coque superieure liee aux poids du corps les plus proches avec transition progressive. Godot 4.8 importe 18 os et 2 maillages skinnes, code 0. Captures au repos, en foulee et a +/-30 degres. Le jour a l epaule observe a -30 degres est ferme sur la vue de profil. A +30 degres, la jonction au coude se pince encore. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/{rig-heavy-shell.py,shell-review}.

Novatek Hybrid Heavy : audit Blender sur 61 poses de -30 a +30 degres. Transition de poids elargie de 0,16 a 0,24 m. Sur 1 620 triangles de jonction, le maximum par pose sous la moitie de leur aire au repos passe de 42 a 30. Sur les 1 165 triangles de plaque basse audites, ecart relatif maximal de 0,031 %. Godot affiche quatre poses, code 0. Le pli reste visible a +30 degres. Cet audit mesure les aires, pas les intersections. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/{audit-flexion.py,rig-heavy-wide.py,shell-review/flexion.csv,wide-review}.

Novatek Hybrid Heavy : trois pivots de coude compares sur 61 poses. Avec le pivot abaisse de 3 cm, le pire nombre de triangles de jonction sous la moitie de leur aire passe de 30 a 25. Le maximum de triangles de plaque en chevauchement avec le corps passe de 55 a 51, dont 42 au repos pour ce candidat. Godot capture quatre poses, code 0. Le pli reste visible et les chevauchements au repos demandent une correction du detourage ou du montage. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/{audit-plate-overlap.py,pivot-distal,pivot-proximal,pivot-anterior,wide-review}.

Novatek Hybrid Heavy : huit deports lateraux compares sur 61 poses de -30 a +30 degres. Le plus petit deport teste sans chevauchement de la plaque basse et du corps est de 15 mm. Resultat confirme apres reimport du GLB sur 1 165 triangles de plaque, de 51 triangles touches au pire a 0. Godot capture quatre poses, code 0. Le pli de la coque reste visible a +30 degres. Couverture limitee a la plaque basse et a la flexion isolee. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/{audit-mount-offset.py,pivot-distal/mount-offset.csv,mount-15mm}.

Novatek Hybrid Heavy : transfert Idle, Walk et Run depuis support167/human.glb. Le transfert brut fait traverser le buste au bouclier dans les captures. Variante de garde : amplitude locale du bras droit ramenee a 18 % dans Walk et Run. Godot 4.8 lit 17 poses finies par clip, la main bouge en marche et en course, et la plaque reste au flanc sur la vue de profil a mi-course. Collisions sur les cycles entiers, appuis et mission a verifier. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/mount-15mm/locomotion/{retarget.py,godot.log,guard}.

Novatek Hybrid Heavy : audit BVH apres reimport Blender, 61 poses par clip. Garde precedente : chevauchements plaque basse/corps sur 61 Idle, 61 Walk et 20 Run. Garde a 5 % : 0 Idle, 2 Walk, 8 Run. Garde locale fixe par rapport au torse : 0/183 sur la plaque basse. Godot lit 17 poses par clip, code 0; la main reste mobile en marche et en course dans le repere du squelette. Coque haute, transitions et appuis en mission a verifier. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/mount-15mm/locomotion/{audit-clips.py,guard,guard-soft,guard-fixed}.

Novatek Hybrid Heavy : Convoy Crossing charge le GLB de garde fixe sous individual/enemy_novatek_hybrid_heavy. A 60 FPS fixes, trajet de six cases avec virage, Walk observe, arrivee puis retour Idle, code 0. Plus grand saut du poignet au demarrage sur les douze premieres images : 73,59 mm dans le repere du squelette. Capture tactique inspectee. Releve des os des pieds disponible; contact des semelles au sol et glissement non verifies. Le journal signale un avertissement manette. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/mount-15mm/locomotion/guard-fixed/tactical.

Novatek Hybrid Heavy : reutilisation du fondu natif de 160 ms sous sa cle exacte, au depart Idle vers Walk et au retour Walk ou Run vers Idle. Convoy Crossing, meme route de six cases et cadence de 60 images/s : saut maximal du poignet au depart de 73,59 a 37,62 mm sur douze images; Walk, virage, arrivee et retour Idle verifies, code 0. Le retour Idle est confirme, son amplitude de raccord ne fait pas partie de cette mesure. Appuis des semelles et degagement du bouclier pendant le fondu a verifier. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/mount-15mm/locomotion/guard-fixed/tactical/{walk.log,verify-blend.gd,blend.log,blend-turn-contacts.csv}.

Novatek Hybrid Heavy : reconstruction des maillages depuis les matrices Godot de Convoy Crossing, 47 poses de trajet avec virage et 12 poses apres retour Idle. Aucun chevauchement detecte entre les 1 165 triangles de plaque basse et le corps sur les 59 poses. Le point bas des sommets de semelle varie de -79,61 a +34,93 mm dans le repere local pendant le trajet et de -5,12 a +34,19 mm au raccord final. Cette mesure est relative au zero de l acteur; la hauteur du terrain et le glissement restent a mesurer. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/mount-15mm/locomotion/guard-fixed/tactical/{verify-clearance.gd,route-poses.json,audit-route.py,route-shield-sole.csv,route-audit.log}.

Novatek Hybrid Heavy : comparaison des points bas des deux semelles avec le GLB Convoy Crossing. Les matrices mondiales Godot et des rayons verticaux vers le maillage Plane donnent 94 points sur le trajet, dont 9 a plus de 10 mm sous la surface. Plage de -54,61 a +79,45 mm en marche et de +19,88 a +79,63 mm sur les 24 points du raccord final. Mission code 0. Mesure ponctuelle, sans mesure du glissement ni correction appliquee. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/mount-15mm/locomotion/guard-fixed/tactical/{verify-terrain.gd,terrain-route.log,audit-terrain.py,terrain-sole.csv,terrain-audit.log}.

Novatek Hybrid Heavy : correction de la translation verticale du bassin sur 121 instants par clip. Idle et Walk places sur le plan de Convoy Crossing, Run releve uniquement aux instants de penetration. Meme trajet Godot, code 0 : 9 a 0 points sous le terrain de plus de 10 mm en marche (94 points), pire ecart de -54,61 a -6,18 mm. Au retour Idle, 2/24 points a -10,37 mm au pire; le saut maximal du poignet au depart augmente de 37,62 a 53,42 mm. Garde basse sans intersection sur les 59 poses du trajet et du raccord. Run et glissement en mission non verifies. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/mount-15mm/locomotion/guard-fixed/tactical/{sample-sole.py,clip-sole.csv,grounded}.

Novatek Hybrid Heavy : derive horizontale du centre de semelle sur intervalles rectilignes apres demarrage, avec points bas a 10 mm au plus du terrain aux deux instants. Sur le candidat corrige, RMS par image de 110,87 mm a 1 case par cycle (30 intervalles), 101,52 mm a 0,75 case (27), 104,07 mm a 1,25 case (29). Les ensembles en appui different selon la cadence. A 1,25 case, aucun des 118 points mesures ne passe a plus de 10 mm sous le terrain et le saut de depart descend de 53,42 a 47,72 mm. Le glissement reste visible dans la mesure; cadence non appliquee au jeu. Missions code 0. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/mount-15mm/locomotion/guard-fixed/tactical/grounded/{stance-drift.csv,stride-0.75,stride-1.25}.

Novatek Hybrid Heavy : orientation comparee a cadence identique de 1,25 case par cycle, 29 memes intervalles en appui sur Convoy Crossing. La rotation de 180 degres augmente le glissement RMS de 104,07 a 192,27 mm par image, mission code 0. Un ajustement d angle calcule sur ces memes intervalles ne descend qu a 103,80 mm. Le centre de semelle recule de 50,96 mm par image en moyenne dans le repere de l acteur, pour 128,21 mm de translation du trajet; composante laterale RMS 7,09 mm. Orientation initiale conservee. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/mount-15mm/locomotion/guard-fixed/tactical/grounded/{analyze-facing.py,facing-fit.log,stride-1.25,stride-1.25-reversed}.

Novatek Hybrid Heavy : recalage temporel de Walk d apres le recul local des semelles sur 121 phases. Distance de cycle estimee a 0,836674 case. Convoy Crossing code 0 : derive RMS de 81,36 mm sur 25 intervalles en appui, contre 101,52 a 110,87 mm parmi les cadences fixes testees (intervalles differents). Saut du poignet au depart de 41,52 mm; aucun point sous le terrain de plus de 10 mm en marche et un a -10,14 mm au retour Idle. Le glissement demeure. Variante de revue non promue. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/mount-15mm/locomotion/guard-fixed/tactical/grounded/phase-retime.

Novatek Hybrid Heavy : comparaison a 0,836674 case par cycle sur Convoy Crossing, code 0. Le recalage de Walk donne une derive RMS de 81,36 mm contre 101,94 mm a progression lineaire, 25 intervalles par variante mais contacts distincts. Saut au depart de 51,15 a 41,52 mm. Hit et Death transferes sans perdre les trois clips de locomotion; Godot lit 17 poses finies chacun. Sur 61 poses par clip, la garde du bras porteur reduit les poses avec chevauchement de plaque de 61 a 34 pour Hit et de 61 a 8 pour Death. Aucun chevauchement dans Idle, Walk et Run dans cet audit. Les clips de combat restent a corriger avant validation. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/mount-15mm/locomotion/guard-fixed/tactical/grounded/{linear-0.836674,phase-retime/combat}.

Novatek Hybrid Heavy : comparaison de trois ecartements du bras porteur, 12, 24 et 36 degres. Aucun chevauchement detecte entre plaque basse et corps sur 61 poses de Hit et 61 de Death pour chaque variante. Le plus petit angle teste, 12 degres, est retenu pour revue. Godot lit 17 poses finies par clip, code 0; capture de Hit inspectee. Les raccords avec Idle et le contact au sol pendant la chute restent a verifier en mission. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/mount-15mm/locomotion/guard-fixed/tactical/grounded/phase-retime/combat/{clear-arm.py,audit-combat.py,offset-12,offset-24,offset-36}.

Novatek Hybrid Heavy : dans Convoy Crossing, Rifle Burst non fatal retire 7 PV sur 50, joue Hit et revient a Idle; la variante fatale retire 1 PV et joue Death jusqu a 2,3 s. 1 PA par tir et code 0 pour chaque scenario. Audit des matrices natives : 0 chevauchement plaque basse/corps sur 20 poses Hit et 140 Death. Hit reste au-dessus du plan de la carte. Death fait passer la plaque sous le plan sur 90 poses, jusqu a -294,61 mm : FAIL au sol. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/mount-15mm/locomotion/guard-fixed/tactical/grounded/phase-retime/combat/offset-12/tactical/{combat.gd,Hit.log,Death.log,Hit.png,Death.png,combat-clearance.csv,clearance.log}.

Novatek Hybrid Heavy : correction de hauteur du bassin de Death d apres 241 echantillons du corps et du bouclier. Convoy Crossing, tir fatal, 1 PA, code 0. Sur 140 poses natives de Death, zero chevauchement plaque basse/corps. Le maximum de penetration de la plaque passe de 294,61 mm a 0,66 mm sur une seule pose. Point bas du corps a +2 mm du plan sur la derniere pose mesuree; chute visible a distance tactique. La correction est evaluee sur le plan de cette carte. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/mount-15mm/locomotion/guard-fixed/tactical/grounded/phase-retime/combat/offset-12/ground-death/{height.csv,ground-death.py,Death.log,Death.png,combat-clearance.csv,clearance.log}.

Novatek Hybrid Heavy : le profil novatek_hybrid lourd choisit FIRE, 9 degats sur Rail Sniper dans Convoy Crossing. Shoot transfere avec garde du bras droit; Godot joue Shoot et la cible joue Hit, code 0. Sur 61 poses de Shoot, zero chevauchement detecte entre plaque basse et corps. Le GLB de revue ne porte pas encore le fusil a pompe ni son point de bouche; placement et synchronisation du tir restent a verifier. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/{mount-15mm/locomotion/guard-fixed/tactical/grounded/phase-retime/combat/offset-12/ground-death/offense,shoot-audit}.

Novatek Hybrid Heavy : fusil a pompe repris du Heavy Breacher et monte sur LeftHand, orientation ajustee au tir a 0,20 s. Convoy Crossing code 0 : fusil visible, WeaponMuzzle charge sous le fusil, position projetee finie, Shoot et Hit observes, 9 degats. Capture tactique inspectee. Prise en gros plan, alignement dynamique de la bouche avec la cible et collisions du fusil restent a verifier. Candidat hors catalogue. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/shotgun-review/{fit-shotgun.py,attack.gd,attack.log,enemy-shot.png}.

Novatek Hybrid Heavy : six captures de prise par montage. Axe longitudinal estime par analyse des sommets du fusil. Montage initial : 3,53 degres vers le point vise a 0,217 s, mais canon oriente vers l arriere du personnage en gros plan. Variante avant avec compensation de 180 degres limitee au scenario de test : 2,84 degres, 9 degats, code 0. Le gros plan montre encore une intersection de la crosse avec le corps et une main ouverte. Validation visuelle de la prise : FAIL. Aucun changement de l orientation du jeu. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/shotgun-review/{measure-barrel.py,aim.log,grip-22-0.png,forward}.

Novatek Hybrid Heavy : comparaison de positions du fusil sur cinq poses de Shoot. Montage avant initial : 64 a 96 triangles du fusil en intersection avec les faces du torse selectionnees. Epaule libre ecartee de 24 degres et deplacement local du fusil [0, 0,06, 0,06] : aucune intersection detectee avec ces faces ni avec le bouclier sur les cinq poses apres reimport. Godot code 0, 9 degats et ecart de direction 5,22 degres au point mesure. En gros plan la main ne ferme toujours pas sur la poignee. Variante hors catalogue; collisions de la main et du bras hors de cet audit. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/shotgun-review/{audit-fit.py,fit-shoulder.py,shoulder-24-offset}.

Novatek Hybrid Heavy : diagnostic de la prise, poids maximal de LeftHand a 0,201 sur le rig du candidat arme, aucun sommet majoritaire. Un essai replace le poignet et la direction de paume sur le maillage au repos puis recalcule les poids. Le poids maximal monte a 0,805. Godot 4.8 importe le candidat avec 18 os et 2 maillages skinnes, code 0. Le nouveau repos modifie le bras libre; clips et montage du fusil a recalculer puis a comparer avant remplacement du candidat de mission. Pas encore d os de doigts. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/shotgun-review/{probe-palm.py,palm.log,palm-rig}.

Novatek Hybrid Heavy : points de coude, poignet et paume releves par rayons sur deux vues du maillage dans Godot. Repositionnement du bras libre et recalcul des poids : 1 139 sommets sous influence majoritaire de LeftHand, contre 4 dans le premier essai. Godot importe 18 os et 2 maillages. Six clips retransposes depuis le donneur; candidat Shoot avec amplitude des bras ramenee a 5 % du transfert brut. Sur la capture, la main arrive sous la poignee, mais les doigts ne serrent pas encore. Le nouveau repos demande de reappliquer et verifier les corrections de locomotion et de combat avant remplacement. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/shotgun-review/palm-rig/{locate-palm.gd,palm-surface.log,surface-fit}.

Novatek Hybrid Heavy : fusil translate de 52 mm vers l avant et de 12 mm vers le bas a la pose de tir. Sur les gros plans la poignee rejoint la paume; les doigts restent modeles sans articulation individuelle. Aucun chevauchement detecte avec les faces du torse selectionnees ou le bouclier sur cinq poses. Convoy Crossing code 0, Shoot et Hit verifies, 9 degats, angle de bouche estime a 6,34 degres au point mesure. Compensation de l orientation limitee a la fixture. La locomotion, Hit et Death doivent etre revérifies sur le squelette refait avant integration. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/shotgun-review/palm-rig/surface-fit/hold/palm-grip.

Novatek Hybrid Heavy : corrections de 16 pistes par clip reprises sur Idle, Walk, Run, Hit et Death pour les os au repos identique; bras libre et Shoot issus du nouveau rig. Audit 61 poses par clip, 0 chevauchement plaque basse/corps sur 366 poses. Convoy Crossing code 0 pour marche avec virage et retour Idle, Hit et retour Idle, Death, et Shoot a 9 degats. Marche : 0/94 points de semelle a plus de 10 mm sous le plan. Recalage supplementaire de Death : 0/140 poses avec plaque basse sous le plan, garde minimale 6,70 mm; point bas du corps au pire -1,69 mm et a +31,98 mm sur la derniere pose mesuree. Course testee uniquement en clip, compensation d orientation du tir dans la fixture. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/final-rig-review.

Novatek Hybrid Heavy equipe : le chargeur natif applique une orientation de tir de PI, une compensation de marche de -PI et une distance de 0,836674 case par cycle uniquement pour le modele exact portant EquipmentDrawn_NovatekShotgun. Convoy Crossing, fixture sans surcharge de ces metadonnees : tir a 9 degats, point de bouche valide, ecart de 6,34 degres; marche de six cases avec virage et retour Idle, saut initial de 41,52 mm, deux codes 0. Le catalogue actif contient encore la version precedente. Revue de la marche animee a distance de jeu et remplacement du GLB restent ouverts. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/final-rig-review/{native-aim.gd,native-aim.log,native-walk.gd,native-walk.log}.

Novatek Hybrid Heavy equipe integre au catalogue actif E:/CyberCity2085-3d-runtime/current-catalogue/actors_3d/individual. Cycles Walk et Run inverses dans le temps afin que le corps et le fusil regardent vers le trajet; meme orientation native pour marche et tir. Convoy Crossing charge le catalogue actif sans substitution du chemin : six cases avec virage et retour Idle, Shoot et Hit avec 9 degats, deux codes 0. Essai de marche avant integration : 84,32 mm RMS sur 26 intervalles en appui et aucun point mesure a plus de 10 mm sous le plan sur le trajet ou au raccord. Glissement encore visible dans la mesure et Run non rejoue en mission. Ancienne version conservee, empreintes et chemin dans catalogue-promotion.log. Preuves work/tripo-enemies/import-review/novatek-heavy-rig/final-rig-review/forward-gait.

Novatek Hybrid Psi : reprise du GLB Tripo existant, aucun credit depense. Soudure de 51 600 sommets coincidents puis reduction de 4 997 084 a 23 998 triangles. Godot importe 23 997 triangles, un maillage, code 0; le profil, les griffes et la tenue restent reconnaissables. Apres reimport Blender : 2 aretes ouvertes et 1 branche, aucune face degeneree. Le GLB actif de 20 000 triangles a 9 clips; la capture Idle montre des deformations importantes. Candidat reduit hors catalogue, sans rig. Preuves work/tripo-enemies/import-review/novatek-psi/{reduction.log,topology.log,source.png,reduced.png,active-idle.png}.

Novatek Hybrid Psi : collapse local de l arete de branche de 0,125 mm; apres reimport Blender, 23 994 triangles, zero arete ouverte, branche ou face degeneree. Godot importe le maillage texture. Squelette asymetrique de 18 os construit a partir des relevés de surface sur quatre vues; 16 482 sommets ponderes, un maillage skinné importe. Quatre poses natives capturees, flexion a 30 degres inspectee. Griffes et leur jonction doivent etre controlees sur les cycles; aucun clip encore transfere. Candidat hors catalogue. Preuves work/tripo-enemies/import-review/novatek-psi/{repair.log,closed-topology.log,surface-joints.log,rig-psi.py,native-rig.log,pose-review.log,pose-elbow-0.png}.

Novatek Hybrid Psi : Idle, Walk et PsiCast transferes depuis la bibliotheque locale. Le transfert brut leve ou croise les griffes contre le buste; amplitudes locales des bras ramenees a 0 %, 12 % et 24 % respectivement. Godot lit 17 poses finies par clip et les captures montrent un port plus proche du repos. Convoy Crossing code 0 sur profil novatek_hybrid psi : PsiCast joue, cible joue Hit, 2 PV retires. Intersection des griffes sur les cycles, marche et autres actions natives restent a verifier; candidat hors catalogue. Preuves work/tripo-enemies/import-review/novatek-psi/{retarget.py,clips.log,controlled-claws}.

Novatek Hybrid Psi : audit BVH sur 61 poses par clip avant et apres limitation des bras. Les 2 294 triangles de griffes selectionnes ne croisent pas les 13 387 triangles controles du tronc et des jambes dans Idle, Walk ni PsiCast. La hauteur locale minimale des griffes dans les clips corriges reste au-dessus de 0,163 m. Ce controle exclut les autres regions et les paires partageant un sommet. Convoy Crossing code 0 : six cases avec virage, Walk et retour Idle, 59 poses capturees. Orientation de marche a +90 degres appliquee uniquement dans le scenario de test. Preuves work/tripo-enemies/import-review/novatek-psi/{audit-claws.py,claw-audit.log,controlled-claws/claw-audit.log,controlled-claws/tactical/walk.log}.

Novatek Hybrid Psi : Hit et Death transferes et amplitudes des bras limitees. Dans Convoy Crossing, tir non fatal de 7 degats puis retour Idle, tir fatal puis Death jusqu a 2,3 s, 1 PA et code 0 chacun. Avant correction, point bas du corps a -272,83 mm en local sur 241 poses de Death. Correction verticale du bassin jusqu a +249,83 mm pour le plan de la carte, tir fatal rejoue code 0. Audit BVH sur 61 poses par clip : zones de griffes en chevauchement avec le tronc ou les jambes sur 26 poses de Hit et 19 poses de Death; 0 sur Idle, Walk et PsiCast. Contact du corps a recalculer depuis les poses natives. Preuves work/tripo-enemies/import-review/novatek-psi/controlled-claws/combat.

Novatek Hybrid Psi : ecartement de 12 degres dans Hit et inclinaison distincte de -40 degres dans Death. Sur 61 poses par clip, 0 chevauchement detecte entre les triangles controles des griffes et du corps, contre 26 poses de Hit et 19 de Death auparavant. Convoy Crossing code 0 sur les deux reactions. Reconstruction du corps depuis les poses Godot : 20 poses Hit et 140 Death, aucun point sous le plan de la carte. Minimum Death +1,99 mm, derniere pose mesuree +11,30 mm. Preuves work/tripo-enemies/import-review/novatek-psi/controlled-claws/combat/{clear-pitch.py,pitch--40}.

Novatek Hybrid Psi : hauteur du bassin recalee sur 121 instants dans Idle et Walk. Convoy Crossing code 0 sur le meme trajet. Les points mesures a plus de 10 mm sous le plan passent de 15/94 a 0/94 en marche, pire ecart de -17,36 a -0,69 mm. Au retour Idle, fourchette de 0 a +6,76 mm sur 24 points, contre +21,88 a +28,64 mm. Le test utilise toujours un decalage de marche local a la fixture. Inventaire de l actif : neuf clips, dont Shoot, Melee, CoverStudy et MedicalAidPrototype absents du candidat actuel. Preuves work/tripo-enemies/import-review/novatek-psi/controlled-claws/combat/pitch--40/{terrain-sole.csv,ground-walk}.

Novatek Hybrid Psi : ajout des quatre clips de la version active au candidat avec appuis corriges, ce qui retablit les neuf noms : Idle, Walk, Hit, Death, PsiCast, Shoot, Melee, CoverStudy et MedicalAidPrototype. Godot lit 17 poses finies par clip ajoute, code 0. Audit sur 61 poses par clip : Shoot et les cinq clips deja verifies sans chevauchement detecte dans les zones controlees; Melee 21 poses en chevauchement, CoverStudy 61, MedicalAidPrototype 58. Le profil novatek_hybrid psi choisit PsiCast en attaque standard; les autres clips restent utilisables par les actions du moteur et demandent une revue. Preuves work/tripo-enemies/import-review/novatek-psi/full-clips/{retarget.py,adjust.py,clips.log,claw-audit.log,claw-audit.csv}.

Novatek Hybrid Psi : six combinaisons de poses comparees pour CoverStudy, Melee et MedicalAidPrototype. Corrections retenues par clip : inclinaison/ecartement 20/24, -35/18 et 35/40 degres. Audit de 549 poses sur les neuf clips : aucun chevauchement detecte entre les triangles controles des griffes, du tronc et des jambes. Les griffes restent au-dessus de 0,14 m local sur les trois clips retouches. Godot lit 17 poses de chacun de ces clips, code 0, avec un avertissement manette. Raccords, orientation native et promotion encore ouverts. Preuves work/tripo-enemies/import-review/novatek-psi/full-clips/{clear-extra.py,audit-extra.py,angles-*,cleared}.

Novatek Hybrid Psi : nouveau GLB a neuf clips integre au catalogue actif sur E:. Le chargeur applique +90 degres uniquement au modele exact portant le marqueur NovatekPsiForwardNegativeX. Avant integration, Convoy Crossing code 0 pour marche, PsiCast a 2 degats, Hit non fatal et Death. Apres remplacement, code 0 pour marche avec virage et retour Idle, puis PsiCast a 2 degats, depuis le chemin du catalogue sans substitution. Ancien GLB conserve; empreintes et chemin dans catalogue-promotion.log. Les raccords des clips secondaires et leur validation artistique globale restent ouverts. Preuves work/tripo-enemies/import-review/novatek-psi/full-clips/cleared/native.

Novatek Hybrid Sniper : source Tripo existante reduite de 4 998 204 a 23 998 triangles apres soudure de 53 843 sommets coincidents. Blender apres reimport : zero arete ouverte, branche ni face degeneree. Godot code 0, un maillage texture; silhouette, manteau et fusil reconnaissables en gros plan. Une seule composante soudee de 11 975 sommets, donc le fusil ne se detache pas par ilot. L actif contient 7 clips, un fusil separe et un point de bouche; des deformations visibles motivent la reprise. Source reduite hors catalogue et sans rig, aucun credit depense. Preuves work/tripo-enemies/import-review/novatek-sniper/{reduction.log,topology.log,components.log,active-front.png,source-front.png,reduced-front.png}.

Novatek Hybrid Sniper : quatre vues Godot et releves 3D de la bouche, du fut et des zones de prise. Masque provisoire de 2 056 faces avec enveloppe, couleur de texture et selection de la partie avant du canon. Deux captures natives : le canon et la plus grande partie du boitier sont couverts; il manque des faces au niveau du fut et des mains et le masque prend un petit morceau de la ceinture. La coupe reste a affiner avant separation. Preuves work/tripo-enemies/import-review/novatek-sniper/{locate-rifle.gd,rifle-surface.log,mask-rifle.py,rifle-mask.csv,rifle-mask.png,rifle-mask-opposite.png}.

Novatek Hybrid Sniper : masque affine par composantes (29 fragments retires) et remplissage de 42 faces enclavées. Le morceau de ceinture n est plus pris dans la selection. Separation experimentale : 22 092 triangles de corps et 1 906 de fusil, total 23 998. Godot importe et affiche les deux pieces en vue eclatee, code 0. Blender confirme deux boucles ouvertes par piece (140 et 22 sommets), sans branche. Une partie du boitier et de la prise reste solidaire du corps; la coupe est a reprendre avant fermeture et rig. Preuves work/tripo-enemies/import-review/novatek-sniper/{refine-split.py,refined-mask.png,rifle-exploded.png,split-topology.log}.

Novatek Hybrid Sniper : extension locale du masque au boitier et au chargeur d apres les points releves en vue eclatee. La piece fusil passe de 1 906 a 2 141 triangles et la capture Godot montre le chargeur sur le fusil separe. Fermeture par triangulation standard rejetee (branches et bords ouverts apres reimport). Fermeture en eventail : zero bord ouvert, branche ou face degeneree, mais 109 paires en intersection sur le corps et 75 sur le fusil avec les faces de fermeture. Les deux variantes restent hors rig. Preuves work/tripo-enemies/import-review/novatek-sniper/receiver-fit/{mask.py,rifle-exploded.png,cap.log,capped-topology.log,fan-topology.log,fan-audit.log}.

Novatek Hybrid Sniper : triangulation locale des boucles puis optimisation des diagonales sans deplacer les bords. Intersections impliquant la fermeture : corps 109 en eventail, puis 84 et 39; fusil 75, puis 16 et 0. Apres reimport Blender, les deux maillages sont fermes, sans branche; Godot importe 2 maillages et 24 348 triangles, code 0. La fermeture du fusil est retenue pour revue; les 39 paires restantes concernent celle du corps. Preuves work/tripo-enemies/import-review/novatek-sniper/receiver-fit/{cap-local-ears.py,optimize-caps.py,ears.log,optimized-caps.log,optimized-topology.log,optimized-native.log}.

Novatek Hybrid Sniper : subdivision locale des faces de fermeture du corps sans deplacer le bord d origine. Les intersections BVH passent de 39 a 26, puis a 14 apres trois nouvelles rotations de diagonales. Le fusil conserve 0 intersection de fermeture. Godot importe 2 maillages et 24 356 triangles, code 0. Le candidat reste hors rig de production; les contacts restants sont regroupes pres du boitier et des mains. Preuves work/tripo-enemies/import-review/novatek-sniper/receiver-fit/{sculpt-cap-patches.py,patches.log,patched-topology.log,patched-rotated.log,patched-rotated-native.log}.

Novatek Hybrid Sniper : fermeture du corps ramenee de 14 a 13 intersections BVH sur la derniere passe locale, fusil toujours a 0. Premier squelette de revue de 18 os et 15 530 sommets de corps ponderes, joints poses depuis les releves Godot. Fusil skinné rigidement sur RightHand. Godot importe 2 maillages lies au squelette et capture repos, flexions de +/-15 degres et foulee, code 0. Le fusil suit la main droite; la main gauche ne suit pas encore le fut en flexion. Rig hors catalogue, intersections de fermeture du corps encore ouvertes. Preuves work/tripo-enemies/import-review/novatek-sniper/{rig-joints.log,rig-sniper.py,native-rig.log,pose-review.log,pose-elbow-0.png,receiver-fit/fine.log}.

Novatek Hybrid Sniper : Idle, Walk et Shoot transferes et main gauche liee a une cible au repos dans le repere de la main droite par cinematique inverse a deux os. Godot, 17 poses par clip, code 0 : ecart maximal poignet-cible de 55,93 a 0,10 mm en Walk et de 147,15 a 0,015 mm en Shoot. La mesure porte sur les os; le gros plan laisse voir une surface de fermeture pres du boitier. Contact des doigts, fermeture du corps et action tactique restent a verifier. Preuves work/tripo-enemies/import-review/novatek-sniper/linked-grip/{link-support.py,solve.log,unlinked/godot.log,godot.log,Shoot-08.png}.

Novatek Hybrid Sniper : couleur des faces de fermeture ajustee et WeaponMuzzle ajoute au bout du canon sous RightHand. Convoy Crossing code 0 : Shoot, Hit de la cible, 11 degats et point de bouche projete. Ecart de direction mesure a 18,31 degres en 3D dont 4,47 degres en azimut; compensation de cap ajoutee uniquement dans le scenario de test. Audit BVH du fusil contre 10 581 faces controles du corps : 0/61 poses en Idle et Walk, 61/61 en Shoot, maximum 71 triangles du fusil. Candidat hors catalogue. Preuves work/tripo-enemies/import-review/novatek-sniper/linked-grip/mission/{finish-rifle.py,finish.log,attack.gd,attack.log,enemy-shot.png,audit-rifle.py,rifle-overlap.csv,rifle-overlap.log}.

Novatek Hybrid Sniper : trois placements compares dans Shoot. Retenu pour revue : poignet droit deplace de 85 mm vers l exterieur, 40 mm vers le haut et 50 mm vers l avant, canon releve de 16 degres; prise gauche recalculee. Sur 61 poses, chevauchements du fusil avec les faces controlees du corps de 61 a 0. Godot, 17 poses Shoot : ecart poignet gauche/cible au plus 0,032 mm. Convoy Crossing code 0 : 11 degats, cible Hit, ecart de direction 9,95 degres contre 18,31 auparavant. Raccord d entree, point de bouche dans le chemin normal et clips restants ouverts. Preuves work/tripo-enemies/import-review/novatek-sniper/linked-grip/mission/{aim-pose.py,aim-.085}.

Novatek Hybrid Sniper : couverture des sept clips de l actif restauree, avec prise gauche recalculee pour Hit, Death, Melee et CoverStudy. Sur 61 poses par clip, la variante Hit a poignet droit decale de 70 mm vers l exterieur, 20 mm vers le haut et 60 mm vers l avant elimine les chevauchements controles (44 poses a 0). Convoy Crossing code 0 : Hit, 7 degats, 1 PA et retour Idle. Melee descend a 23 poses en chevauchement, Death a 18 avec une autre variante; CoverStudy reste a 61 poses. Les variantes secondaires restent en revue. Preuves work/tripo-enemies/import-review/novatek-sniper/linked-grip/full-clips/{retarget.py,clear-extra.py,rifle-overlap.log,clear-.07,clear-.10}.

Novatek Hybrid Sniper : port du fusil recale pour Melee et Hit, haut du corps stabilise dans CoverStudy et Death. Audit Blender : aucun chevauchement detecte entre fusil et faces controlees du corps sur 427 poses des sept clips. Godot omettait certaines pistes constantes au repos : apres maintien de ces pistes dans CoverStudy et Death, ecart maximal du poignet gauche apres enchainement ramene de 474,93 a 0,62 mm sur Death. Sur 17 poses de chaque clip, CoverStudy 0,69 mm, Melee 2,94 mm, Hit 29,00 mm. Reactions et appuis a verifier avec ce candidat dans la mission. Preuves work/tripo-enemies/import-review/novatek-sniper/linked-grip/full-clips/{clear-extra.py,clear-forward,torso-carry/explicit-rest}.

Novatek Hybrid Sniper : translation verticale de Death recalee sur 241 echantillons, hausse maximale 116,90 mm. Dans Convoy Crossing, Hit puis Idle et Death apres tir fatal, 1 PA et code 0 chacun. Reconstruction native : aucun sommet du corps ni du fusil sous le plan sur 20 poses Hit et 140 Death; minimum du corps en Death +0,10 mm, fin a +2,00 mm. Mesure des raccords dans le repere du squelette : poignet gauche saute de 178,90 mm a l entree de Hit et de 1,00 mm au retour Idle; entree de Death 102,77 mm. Candidat hors catalogue. Preuves work/tripo-enemies/import-review/novatek-sniper/linked-grip/full-clips/torso-carry/explicit-rest/ground-death/{height.csv,Hit.log,Death.log,audit-floor.py,native-floor.csv,floor.log}.

Novatek Hybrid Sniper : raccord depuis Idle integre sur 115 ms dans Hit et 150 ms dans Death. Convoy Crossing code 0 : saut du poignet gauche au changement de clip de 178,90 a environ 0 mm (Hit) et de 102,77 a environ 0 mm (Death). Plus grand mouvement par image sur les dix premieres images : 38,02 et 26,69 mm respectivement. Retour Hit vers Idle : 1,00 mm. Aucun sommet sous le plan sur les 160 poses natives des deux clips. Audit Blender des 427 poses et des faces controlees : 0 chevauchement fusil/corps. Preuves work/tripo-enemies/import-review/novatek-sniper/linked-grip/full-clips/torso-carry/explicit-rest/ground-death/entries/{smooth-entry.py,floor.log,native-floor.csv,overlap.log}.

Novatek Hybrid Sniper : translation du bassin recalee dans Idle et Walk. Dans Convoy Crossing, points de semelle a plus de 10 mm sous le plan passes de 17/94 a 0/94; pire ecart de -28,82 a -0,61 mm. Au retour Idle, 24 points entre 0 et +4,53 mm. Le chargeur applique les orientations uniquement au modele exact portant NovatekSniperBoreReference. Tests sans surcharge de la fixture : marche et retour Idle, Shoot a 11 degats et point de bouche valide, code 0. Ecart de tir 6,61 degres en 3D contre 9,95, azimut 2,07 degres. Candidat hors catalogue; finition de la coupe et glissement restent ouverts. Preuves work/tripo-enemies/import-review/novatek-sniper/grounded-review.

Novatek Hybrid Sniper : trois sommets proches de la fermeture du corps ajustes, deplacement maximal 18 mm. Intersections de fermeture de 13 a 8, confirmees apres reimport du GLB anime; le fusil reste a 0. Aplicage des positions sur les doublons UV sans modifier les pistes d animation. Audit des 427 poses : aucun chevauchement detecte entre fusil et zones controlees du corps. Convoy Crossing code 0 : Shoot, 11 degats, cible Hit et point de bouche valide. Candidat hors catalogue. Preuves work/tripo-enemies/import-review/novatek-sniper/{receiver-fit/seam-wide.log,receiver-fit/seam-wide-topology.log,grounded-review/seam-review}.

Novatek Hybrid Sniper : la recherche de directions supplementaires avec limite de 18 mm confirme le minimum mesure de 8 intersections de fermeture du corps. Marche recalee sur 121 phases des semelles; distance calculee de 0,813089 case par cycle. Convoy Crossing code 0 : derive RMS de 106,01 a 95,10 mm par image dans les intervalles en appui, sur ensembles de 30 puis 27 intervalles. Aucun des 118 points mesures ne passe a plus de 10 mm sous le plan, retour Idle confirme. Cadence appliquee seulement dans le scenario de test. Preuves work/tripo-enemies/import-review/novatek-sniper/{receiver-fit/seam-directions.log,grounded-review/seam-review/drift.log,grounded-review/seam-review/phase}.

Novatek Hybrid Sniper integre au catalogue actif sur E: avec retour possible a l ancien GLB et empreintes verifiees. A cadence egale de 0,813089 case par cycle, marche recalee a 95,10 mm RMS contre 111,77 mm pour le cycle lineaire (27 intervalles dans chaque variante, contacts differents). Le chargeur applique la cadence au GLB exact avec marqueur. Convoy Crossing depuis le catalogue : marche de six cases avec virage et retour Idle, tir a 11 degats et point de bouche valide, deux codes 0. Huit intersections internes de fermeture restent ouvertes au suivi et glissement non elimine. Preuves work/tripo-enemies/import-review/novatek-sniper/grounded-review/seam-review/{linear,phase/catalogue-promotion.log,phase/catalogue-verify-walk.log,phase/catalogue-attack.log}.

enemy_psi : export Tripo deja disponible, aucun credit depense. Soudure de 69 306 sommets coincidents puis reduction de 4 996 036 a 23 998 triangles, UV et textures conservees. Blender apres reimport : zero arete ouverte, branche ni face degeneree. Godot code 0 et rendu du meme manteau, casque et finitions; une composante soudee de 11 897 sommets, donc les pans ne se detachent pas par ilot. L actif contient 9 clips et deforme le manteau dans la vue de controle. Le candidat reduit est sans rig et hors catalogue. Preuves work/tripo-enemies/import-review/enemy-psi/{source.png,active.png,reduced.png,reduction.log,topology.log,components.log,rest-views.log}.

### Enemy Psi rig validation

The reduced Tripo candidate has 23,998 triangles and a 20-bone rig with two
coat bones parented to the hips. The nine clips from the active model were
transferred to the candidate. A native Godot 4.6.3 check loaded each clip and
sampled 17 poses for finite bone transforms. The clip review, coat collision
check and in-mission validation are pending. The candidate and validation files
are in the local `work/tripo-enemies/import-review/enemy-psi` directory.

The grounded candidate was checked at 2,031 poses, including the midpoints
between animation keys. The skinned mesh stayed above its rest floor.
Godot loaded all nine corrected clips. Visual contact and collision review
remain open, including up to 59 mm of clearance in Death.

A shorter correction window reduced the maximum Death floor clearance to
32.30 mm, with 0.50 mm over the last quarter. The candidate still needs coat
work. The edge audit found severe stretching around the weighted panels,
and the final Death capture shows visible distortion.

An experimental weight smoothing pass reduced peak stretching on the same
4,314 edges from 100.68x to 59.88x in Death. The nine clips still load in
Godot. Hand and coat influences still need to be isolated. CoverStudy has
43 to 45 mm of floor clearance in this candidate.

Constraining arm influence by surface distance from the wrists reduced peak
Death stretching on the same edges to 11.61x. The nine clips load in Godot,
and the revised CoverStudy stays within 0.65 mm of its rest floor.
The final Death capture still shows angular folds around the coat.

Of three wrist transitions compared on the same edges, the most gradual
reduced the Death maximum to 5.57x and left four edges above 2x in the
worst Walk sample. Godot loaded all nine clips. Hand poses and collisions
still require review before promotion.

The candidate loaded through the combat renderer in Convoy Crossing and
walked six cells with a turn before returning to Idle. Wrist jumps exceeded
230 mm at both transitions. A test-only 160 ms crossfade froze the gait under
distance-driven playback, so it was rejected.

Keeping the mixer active during distance-driven playback preserved the
gait in the test fixture. A 240 ms crossfade reduced wrist movement per
frame at departure and arrival to under 22 mm. The fixture supplies the
blend setting. Runtime activation and foot-contact drift remain to be tested.

The tactical loader enables the 240 ms blend for an enemy Psi GLB carrying
the PsiCoatWalkBlend node. The marked and unmarked variants both completed
the mission walk. The marked candidate reproduced the transition improvement
using the loader configuration while the unmarked candidate kept its original
transitions.

In the mission trace, reconstructed sole anchors drifted at the default
one tile per animation cycle. Shorter test strides reduced right-foot
drift but increased left-foot drift. The audit used the actor's floor
plane. Terrain clearance and the gait phase still require review.

Sampling 241 phases isolated the backward-moving stance windows from the
low swing intervals. The 0.40-tile test stride reduced RMS drift in those
windows on both feet. At 0.28 tiles, no complete stance window was sampled
between adjacent 60 Hz mission frames. No test stride was promoted.

At 240 frames per second, the 0.28-tile test stride gave the smallest measured
stance drift on both feet. Terrain rays found clearance below the soles,
so vertical placement still needs correction. The cadence remains a fixture
setting pending visual review.

Lowering the candidate by 24 mm in the Convoy Crossing fixture brought
the lowest sole samples within 1 mm of the terrain, with no penetration in
400 rays. The 0.28-tile cadence reached 27.43 animation cycles per second
in the mission trace. The height and cadence settings remain experimental.

A BVH audit found coat-to-leg intersections in six clips. Partial thigh
rotation reduced the peak triangle-pair counts in Death, CoverStudy, PsiCast
and MedicalAidPrototype, with intersections remaining. Godot loaded all nine
clips of the experimental candidate.

Clip-specific coat angles removed detected panel-to-leg intersections in
six of nine clips. Death, CoverStudy and MedicalAidPrototype still have
intersection samples. The adjusted GLB loaded all nine clips in Godot.

Phase-dependent panel angles reduced collision samples in Death and
MedicalAidPrototype, with slightly higher worst-case pair counts.
CoverStudy stayed within 2.54 mm of the rest floor after alignment.
The nine corrected clips loaded in Godot.

A localized 12 mm mesh adjustment reduced peak intersection counts in
Death and MedicalAidPrototype. CoverStudy still needs a separate correction.
Godot loaded all nine clips after ground alignment. The mesh trial kept
the original normals, with shading review pending.

The persistent CoverStudy intersections concentrate near the bent right
knee. Panel translations, local rest-mesh shifts and knee-angle variants
did not improve the peak count. The localized 12 mm candidate remains
the review reference.

A CoverStudy-only morph reduced the peak from 108 to 99 intersection
pairs. Godot activated the morph in CoverStudy and reset it in Idle and
Walk. The deformation reached about 80 mm locally, so the trial remains
outside the active catalogue.

A Convoy Crossing mission test loaded the localized 12 mm enemy Psi
candidate and exercised the normal attack path. PsiCast started after
the approach, the target reacted and took damage, and the caster
returned to Idle with no pending damage.

The marked Psi candidate blends from CoverStudy into Hit and Death in
the combat renderer. Mission traces reduced the first-frame wrist jump
to 0.5 mm for both reactions. Floor and cloth checks during the blend
remain open.

Sampling the full early reaction exposed missing rest tracks in Hit.
Explicit rest tracks corrected the raised final pose, but the terrain
audit found penetration during the blend. The experimental GLB remains
outside the active catalogue.

A brief pelvis lift kept the test Hit transition above the terrain in
the first 24 samples at 120 Hz. The lift is currently baked into the
experimental Hit clip. A separate transition clip is needed to preserve
the standing reaction.

The tactical loader selects CoverReaction for the marked Psi candidate
when hit in CoverStudy. The standing reaction still uses Hit. Both paths
passed in Convoy Crossing, with no terrain penetration in the first
24 sampled poses of either clip.

Security Checkpoint reproduced the grounded cover reaction. The full Death
trace revealed terrain penetration later in the clip, after the initial
blend. The candidate stays outside the active catalogue while those
frames and cloth intersections are reviewed.

A localized Death pelvis correction removed measured terrain penetration
on both Convoy Crossing and Security Checkpoint. Each trace checked 279
reaction poses. Coat-to-leg intersections remain at the same peak count,
so cloth review is still open.

A localized CoverStudy morph reduced peak intersections to 93 pairs
with a 35 mm displacement limit. Its weight faded out in the mission
transition and terrain clearance stayed positive. Blend intersections
remain unchanged.

A tactical-angle visibility check found exposed coat-to-leg contacts
in the Death and CoverReaction traces. The most frequently visible
Death contacts are on the right panel. The audit samples model faces
without scene occlusion or effects.

A timed Death morph improved the sampled fitting poses, but increased
the worst-case visible intersections in the full mission trace. The
variant was rejected. Terrain clearance remained positive.

Wrist close-ups revealed that the coat weight changes partly hide the
right glove in PsiCast. Restoring local hand weights exposed the glove
but increased stretch around the boundary. The restoration was rejected
pending a topology review of the glove and coat connection.

The right glove segmentation found three closed attachment loops below
the wrist. A split trial imported in Godot. The resulting openings need
caps, and the fingers are still partly obscured in the PsiCast close-up.

The exported glove split now includes both sides of all three capped
loops. Topology checks found no open or branched edges. The right
fingers are visible in PsiCast and the comparable hand edges stretch
less. The cap surfaces still need in-mission review.

The left glove needed a weight correction at the forearm. It had no
local attachment loop to split. No sampled left-hand edge doubled in
length after the correction. The two-glove candidate completed the
Convoy Crossing psi attack, with coat contact checks still open.

The two-glove candidate completed both tactical reactions on Security
Checkpoint. A small Death height correction kept the sampled poses above
terrain. Tactical-angle checks found a few exposed contact faces in Walk
and PsiCast, while Idle and Hit contacts were occluded by the model.

The coat-to-leg segmentation found no isolated cut loop in the exposed
Death contact region. Local thigh and knee weight transfers increased
peak intersections, so the grounded two-glove model remains the review
candidate.

The Tripo Sawblade Marauder was reduced to 24,000 triangles and loaded
in Godot. The welded mesh is closed, with the saw and body in one
connected component. The active two-mesh rig remains the reference for
the hand attachment and seven clips.

The Tripo Sawblade Marauder candidate has a 19-bone rig with SawGrip
parented to RightHand. All seven clips loaded in Godot and the grip bone
stayed fixed relative to the hand in 119 sampled poses. Mesh rigidity at
the blade and grip remains to be verified.

The candidate's disk and exposed shaft now use rigid weights. Explicit
rest tracks prevent the crouched leg pose from persisting into Melee.
All seven corrected clips loaded in Godot. Body collisions and tactical
contacts remain open.

Sawblade Marauder's Melee and Shoot clips had no detected blade-to-body
intersections in the sampled zones. Other clips still have contacts. A
mission fixture exercised Melee presentation directly. It did not apply
damage or validate the enemy's gameplay attack selection.

Wrist angle adjustments reduced peak saw-to-body intersections in Idle,
Walk, Hit and CoverStudy. The Death adjustment was rejected because it
increased collision duration. The adjusted candidate loaded all seven
clips in Godot.

In Convoy Crossing, a fixture-only walk crossfade reduced saw-hub motion
at departure and arrival. The feet continued moving along the route.
Terrain samples stayed above the map, with visible foot clearance
remaining during the gait.

The marked Sawblade candidate now uses a 180 ms walk blend through the
tactical loader. Adjusting Walk height reduced clearance under the lower
sole in Convoy Crossing. Sideways and forward stance drift still need
measurement.

The 120 Hz mission traces isolated stance drift on both feet. A
0.65-tile trial stride reduced longitudinal drift. Lateral RMS stayed
under 0.8 mm. The tested stride is still confined to the fixture.

A wider Walk cycle kept both leg lengths fixed and reduced stance drift
at the same test cadence. Convoy Crossing completed with the wider
candidate. Blade-to-body intersections remain in Walk.

An experimental step brought the blade hub closer to the target in
the melee presentation fixture. Blade-to-body intersections appeared
at some poses. The fixture measured center distance and did not verify
contact or damage.

World-space mesh traces found brief blade-to-target contact in the
original Melee animation. The added step caused deeper and longer
intersections and was rejected. The normal raider attack still
selects Shoot and damages the target.

A timed Death wrist curve reduced blade-to-body collision poses in
Convoy Crossing. Terrain clearance stayed positive. Peak per-frame
grip movement increased, so the reaction transition still needs review.

A 180 ms blend from Idle into Death for the marked Sawblade candidate
removed the abrupt grip jump in Convoy Crossing. The terrain trace
stayed positive. The blend added four collision samples over the
wrist-curve-only trial, with the same peak pair count.

A weapon split trial closed both sets of seam loops and loaded in Godot.
The model separates into the body and two rigid saw pieces. The missing
shaft section inside the grip must be bridged before testing a release.

A textured shaft section bridges the separated saw parts. The Death
release trial stayed above terrain and had no detected blade-to-body
contact after landing. Contact during release and small post-landing
drift remain open.

The saw motion is baked in actor space for the release candidate.
The measured landing point stayed fixed in Convoy Crossing, and Melee
retained its two target contact samples. Pre-landing body contacts remain.

The marked detachable-saw candidate holds the grip on the right hand
until release. In Convoy Crossing, the rendered grip stayed aligned
through the walk and early Death poses, and the saw stayed stationary
after the clip ended. The rendered collision audit remains open.

A 0.30-second release trial reduced collision samples and cumulative
contacts in the rendered mission trace. The peak contact count remained
unchanged. The early-release marker keeps the grip constraint in sync
with the experimental clip.

The early peak contact count is concentrated around the gripping hand.
A brief wrist adjustment reduced the separate blade-to-leg peak from
86 to 43 pairs in the rendered mission trace. Grip and landing checks
still passed.

### Journal de lancement Windows

Le lanceur transmet un chemin absolu dans le dossier temporaire Windows
(`CyberCity2085-model-viewer-<PID>.log`). Ce chemin accessible en ecriture
evite le plantage au demarrage de Godot 4.6.3 lorsque le journal utilisateur
par defaut est inaccessible.

### Revue de la chute du Sawblade Marauder

Sur Convoy Crossing, le banc `trace-death-silhouette.gd` capture huit poses par variante a la camera de combat, de 0 a 1 seconde apres le debut de Death. La planche `death-silhouette-comparison.jpg` montre le disque plus loin de la cuisse entre 0,066 et 0,2 s avec le poignet ajuste. Le disque et la hampe sont lisibles une fois separes du personnage. Les quatre captures a partir de 0,30 s sont identiques pixel par pixel. Les deux executions Godot sortent avec le code 0 et 295 poses. Le test confirme le maintien avant lacher et la stabilite au sol. Les contacts residuels pres de la jambe au debut et la validation artistique en mouvement restent ouverts.

La variante avec compensation du fondu conserve la duree de 0,18 s et borne la correction du poignet a 48 degres dans les cles du GLB. Sur Convoy Crossing, les intersections disque et jambes passent de 209 a 10 paires cumulees sur 295 poses natives, de dix a deux poses touchees et de 43 a 6 paires au pic. La garde minimale au terrain reste a 25,1 mm. Deux tests Godot et un audit Blender reussis. La sequence `mission-death-compensated/death-motion.gif` contient 72 images a 30 images/seconde. Le candidat reste en revue.

Le meme GLB avec compensation a ete teste sur une route de six cases avec virage et retour Idle. La prise de la scie reste a moins de 0,001 mm de sa position de reference sur les 106 poses mesurees. L'attaque normale du raider joue Shoot, declenche Hit sur la cible (30 a 26 PV), puis revient a Idle. Le test de presentation Melee revient aussi a Idle et l'audit Blender releve le contact du disque avec la cible sur 4 des 121 poses a 120 Hz, avec un pic de 10 paires de triangles. La presentation Melee est declenchee par le banc de test.

Un tir recu depuis l'interface de combat fait passer le Sawblade de 50 a 43 PV et coute un PA au tireur. Hit joue puis revient a Idle. Sur 40 poses de Hit, le decalage maximal entre la scie et la reference dans la main est de 0,00013 mm, avec 25,1 mm de garde minimale au terrain. Le banc `trace-hit-hold.gd` enregistre les poses apres la contrainte du squelette.

La camera laterale de `trace-death-side-angle.gd` observe la meme scene par un viewport partage. Les 295 poses exportees sont identiques octet pour octet a celles du test principal. La sequence `mission-death-side-angle/side-angle.gif` montre la scie portee contre la silhouette au debut, puis le disque et la hampe distincts au lacher et au sol. L'audit geometrique reste la reference pour les deux contacts brefs du debut. Le GLB actif et le candidat contiennent les memes sept noms de clips. Le candidat pese environ 24,4 Mio, contre 8,7 Mio pour le GLB actif.

Le candidat 2K conserve les trois textures (couleur, normales et rugosite/metallicite) et passe de 24,4 a 10,5 Mio. Le script `resize-sawblade-textures.py` verifie que chaque bloc hors images est identique apres reconditionnement, ainsi que les declarations de materiaux et d'animations. Sur Convoy Crossing, le test natif Death sort avec code 0 et sa trace de 295 poses est identique a la 4K. La planche `texture-4k-vs-2k.jpg` montre les deux versions a la camera de combat.

### Skull Helm Heavy en mission

Le candidat Skull Helm Heavy encaisse un tir de Rail Sniper sur Convoy Crossing, de 50 a 43 PV pour un PA. Godot 4.6.3 joue Hit puis revient a Idle, code 0. Sur les 40 poses du squelette jouees en mission, l'audit ne trouve aucun croisement de la masse avec les zones du haut du corps et des jambes controlees, ni de passage de la masse sous la semelle. La capture et les journaux sont dans `work/tripo-enemies/import-review/skull-helm-rig/mission-hit`.

La comparaison Death oppose le GLB actif et le candidat Skull Helm Heavy dans le meme cadrage de Convoy Crossing. Deux tirs fatals declenchent Death jusqu'a la fin du clip, un PA chacun. Six phases capturees par version figurent dans `mission-death-comparison/skull-helm-comparison.jpg`. Sur les 286 poses natives du candidat, la masse reste au-dessus de la semelle et les audits ne trouvent aucun croisement avec les zones du corps controlees. La masse reste levee et tenue dans la pose finale. Le second ennemi est maintenu en vie pour eviter le panneau de victoire.

Le candidat Death a 45 degres abaisse progressivement la masse entre 1,15 et 2,10 s par la piste du poignet. Par rapport au candidat precedent, la hauteur moyenne finale des sommets de la masse baisse de 231 mm. Sur 286 poses natives, son point le plus bas reste a au moins 43,7 mm du terrain mesure et les deux audits de corps ne trouvent aucun croisement. La variante a 55 degres a ete ecartee apres 49 poses sous le terrain sur le meme test. Preuves dans `skull-helm-rig/mission-death-mace-45`.

Le meme GLB a 45 degres passe le test Death en 286 poses et fournit un GIF de 71 images a 30 images/s. La fixture de melee declenche Melee et Hit, avec 12 degats. Avec son theme raider de production, le jeu retire 9 PV a distance et joue Hit sur la cible. Le test de l'animation de l'attaquant echoue : le candidat a une masse et son GLB ne contient pas Shoot. L'asset actif utilise un fusil et dispose de Shoot. Cette incompatibilite de role reste ouverte avant integration.

Les manifestes 2D associent deja Skull Helm Heavy et Sawblade Marauder a Melee et ne declarent pas Fire pour ces deux identifiants. Sur les vingt variantes raider numerotees, les vingt declarent Melee et six declarent aussi Fire. Le moteur de combat choisit actuellement la melee par faction, et les raiders restent sur le chemin de tir. Les manifestes visuels documentent l'intention artistique, tandis que le choix d'une attaque par variante modifierait les portees et la resolution tactique. Le registre par identifiant est dans `skull-helm-rig/raider-art.csv`.

### Enemy Commander

La reduction locale du GLB Tripo archive ramene le Commander de 4 984 394 a 23 998 triangles et preserve ses UV et materiaux. Le controle apres soudure de verification trouve un seul composant et zero bord ouvert, branche ou face degeneree. Godot 4.6.3 charge un maillage statique et rend une vue de profil ou l'armure et la lame rouge restent lisibles. Le candidat et les preuves sont dans `work/tripo-enemies/import-review/commander-retopo`. Le rig et les mouvements restent a preparer.

Le rig Commander a 18 os et 18 261 sommets ponderes. Les 189 sommets selectionnes de la lame sont lies uniquement a la main droite. Les sept clips du Commander actif (Idle, Walk, Shoot, Melee, Death, Hit et CoverStudy) ont ete transferes sur le nouveau squelette. Godot 4.6.3 importe le candidat avec un maillage lie au squelette, 23 998 triangles et sept clips. L'audit en mouvement des poids de la poignee, des appuis et de l'armure reste ouvert.

Godot a fait jouer les sept clips du Commander sur 17 poses chacun et enregistre une capture par clip. L'audit numerique de 61 poses par clip confirme la rigidite de la pointe et releve jusqu'a 6,07 mm de deformation dans la zone plus large de la lame pendant Death. La marche penetrait le plan nominal de 51,57 mm sur 161 echantillons. La variante `commander-walk-grounded.glb` corrige la hauteur du bassin dans Walk et garde entre 3 et 8,6 mm au-dessus du plan nominal. CoverStudy et Death restent a recaler avant le test de mission.

Le candidat `commander-grounded.glb` lie les 291 sommets de la zone mesuree de la lame a la main droite et elimine la deformation de cette zone dans les sept clips. L'ajustement du bassin ramene les minima Death et CoverStudy a 0,5 mm au-dessus du plan de repos hors moteur. Sur Convoy Crossing, le tir fatal et la lecture jusqu'au bout de Death passent dans Godot avec 291 poses et six captures. La mesure sur la carte releve encore 160 poses sous la surface du terrain au point skinned le plus bas, jusqu'a 58,29 mm. La validation du terrain reste ouverte.

La variante `commander-convoy-death.glb` ajoute une levee progressive de 65 mm au bassin entre 0,93 et 1,25 s dans Death. Sur deux cellules de Convoy Crossing, les deux tirs fatals et les deux audits reussissent avec 291 poses par cellule. Le point skinned le plus bas reste a au moins 6,71 mm de la surface mesuree et termine a 11,51 mm. Le calage est mesure ici pour cette carte et ces deux emplacements. Il reste a verifier sur d'autres terrains.

Sur Ruined Downtown, le candidat a son echelle d'export passe Death et le declenchement en mission de CoverStudy. Le point skinned le plus bas reste respectivement a 6,71 et 25,63 mm ou plus, sur 291 et 174 poses. La capture montre cependant un Commander d'environ 1 m, contre 1,77 m pour le modele actif. Une variante ramenee a 1,77 m passe le test d'execution Death, mais l'audit detecte une penetration de 7,38 mm au pire sur 14 poses. Utiliser l'echelle du modele actif pour poursuivre le calage avant integration.

A 1,77 m, un ajustement bref du bassin pendant Death corrige la penetration relevee entre 1,325 et 1,433 s sur Ruined Downtown. Trois tests natifs passent avec le meme GLB : Death (291 poses, minimum 1,12 mm au-dessus du terrain), CoverStudy (174 poses, minimum 26,11 mm) et attaque du Commander (Shoot, Hit cible, 30 a 23 PV, retour Idle). La coherence visuelle du tir avec la lame reste a examiner.

Le candidat Commander a 1,77 m parcourt six cases avec virage et retour Idle sur Ruined Downtown. Le marqueur GLB `CommanderWalkBlend` active le fondu existant de 160 ms pour ce modele. Sur les 106 poses de chaque variante, le saut maximal du poignet au depart passe de 231 a 35 mm. Sur la route complete, le saut maximal mesure de la main droite passe de 422 a 62 mm. L'audit du point skinned le plus bas reste positif (minimum 6,7 mm avec fondu). Le glissement des pieds et le rendu du tir restent a examiner.

Sur les segments droits de Ruined Downtown, la mesure des semelles a moins de 42 mm du plan de l'acteur releve un deplacement horizontal RMS d'environ 79 mm a gauche et 77 mm a droite par intervalle avec fondu. Le filtrage retient des echantillons distincts selon les variantes. Le tir du meme candidat passe Shoot, Hit et retour Idle (30 a 23 PV). La capture montre un eclair au niveau du torse pendant que le Commander tient sa lame. Le rendu de l'attaque reste a raccorder avant integration.

Quatre cadences de Walk ont ete comparees sur le meme virage de Ruined Downtown. La distance de 1,4 case par cycle donne 72/70 mm RMS gauche/droite parmi les intervalles ou les semelles sont proches du plan, contre 79/77 a 1,0. A 0,6 et 0,8 case, les mesures augmentent. Les quatre variantes arrivent, reviennent a Idle et restent au-dessus du terrain aux points mesures. La cadence a 1,4 reste une valeur d'essai : le glissement demeure visible a cette amplitude et les intervalles retenus varient selon le cycle.

L'essai de foulee allongee par cinematique inverse augmente la course avant-arriere des chevilles de 92/89 a 145/141 mm. A cadence identique, la variante augmente toutefois le deplacement RMS des semelles a 84/81 mm sur les intervalles retenus et touche le terrain sur 6 des 106 poses mesurees. Elle est ecartee. L'analyse de phase situe les premiers appuis a examiner entre 0,40 et 0,65 du cycle a gauche, et entre 0,90 et 0,15 en franchissant le raccord a droite.

La correction de trajectoire limitee aux fenetres d'appui, a 1,4 case par cycle, reduit le deplacement RMS des semelles sur les memes intervalles de 52 a 38 mm a gauche (14 intervalles) et de 51 a 29 mm a droite (12 intervalles). Sur l'ensemble des intervalles proches du sol communs, le bilan passe de 72 a 75 mm a gauche et de 70 a 67 mm a droite. Le trajet Godot passe, avec une pose a -0,6 mm au point le plus bas sous terrain. La correction ciblee reste un candidat d'essai.

Avec un raccord d'appui plus progressif et un recalage de la marche a 5 mm au-dessus du plan nominal, le candidat Commander garde au moins 2,95 mm au point skinned le plus bas sur 106 poses de Ruined Downtown. Les gains dans les memes fenetres d'appui sont conserves (38/29 mm RMS), mais le bilan gauche sur tous les intervalles communs reste superieur a la reference (75 contre 72 mm). Pour le tir, les images 48 a 55 de l'atlas 2D existant montrent un fusil en main et la lame rangee dans le dos. Cette reference fixe les deux attaches et l'origine du tir a reproduire en 3D.

Le candidat Commander equipe reprend le fusil du catalogue et le fixe a RightHand avec WeaponMuzzle. Le test Godot a Ruined Downtown exige la presence du point de tir et la visibilite du fusil pendant Shoot. Il passe avec Hit, 7 degats et retour Idle. La capture montre l'eclair a l'avant du fusil. La lame encore fusionnee au corps demeure visible dans la main, donc la pose equipee attend sa separation et son rangement dorsal.

La segmentation de la lame du Commander isole 925 faces autour d'une boucle unique de 71 aretes au niveau de la main. Le GLB de revue ajoute 142 faces pour fermer les deux cotes. Apres soudure de controle, le corps et la lame forment deux composantes fermees de 23 144 et 996 triangles, hors fusil. Godot importe le resultat avec ses sept clips. La fermeture en eventail et la jonction doivent encore etre inspectees apres deplacement de la lame au dos.

La lame separee du Commander dispose d'une attache a RightHand et d'une attache a Spine2. Le test d'attaque sur Ruined Downtown exige la lame en main au repos, la lame au dos et le fusil visible pendant Shoot, puis la lame de nouveau en main au retour Idle. Godot code 0, Hit cible et 7 degats. La capture montre le fusil et la lame dans le dos. Verifier encore la prise de la seconde main et les intersections avec l'armure.

La pose Shoot du Commander a ete rapprochee de la prise a deux mains par cinematique inverse, sur les pistes de rotation des bras. Le poignet gauche reste au maximum a 29,41 mm de sa cible de support en visee. Le tir Godot passe toujours avec changement des accessoires, Hit cible et 7 degats. L'audit BVH Blender de la lame dorsale contre le corps skine releve zero intersection sur 17 poses reparties dans Shoot.

La prise retouchee du Commander atteint les deux cibles de poignet du solveur en visee et passe trois tests natifs sur le meme GLB final de revue : tir (7 degats), marche avec virage (106 poses), et chute (291 poses). Les minima du corps au-dessus du terrain sont 2,66 et 1,12 mm en marche et chute. Pour la lame tenue, 93 positions de marche et 291 de chute ont un terrain mesurable et aucune penetration. Treize rayons de marche sans surface restent non verifies.

L'audit BVH des poses enregistrees en mission separe l'extremite de la lame de la garde. Cette extremite ne croise pas le corps sur les 106 poses de marche. Pendant Death, elle le croise sur 45 des 291 poses, entre 0,225 et 1,075 s, avec un pic de 149 paires a 0,40 s. L'audit de l'arme entiere trouve egalement des contacts autour de la garde, a revoir separement du mouvement de chute.

Un balayage de corrections locales du poignet a retenu une rotation de 42 degres pendant Death. Sur les 291 poses en mission, la pointe croise encore le corps sur 17 poses contre 45, avec un pic de 47 paires contre 149 et un cumul de 449 contre 3 827. Les minima terrain du corps et de la lame sont 1,12 et 144,95 mm. La correction est fondue avant et apres la phase de contact.

Deux corrections locales supplementaires dans Death (8 degres sur X et 20 sur Z) reduisent les intersections de la pointe a 2 poses sur 291, contre 17 avant, pour 15 paires cumulees contre 449. Le test Godot passe sur Ruined Downtown et les minima terrain restent a 1,12 mm pour le corps et 144,95 mm pour la lame. Le GIF de 72 images se trouve dans `mission-commander-death-window/commander-death.gif`.

La derniere correction de Death porte la seconde rotation locale a 26 degres. L'audit sur les 291 poses Godot de Ruined Downtown ne releve plus d'intersection entre la pointe controlee et le corps. Le terrain reste a au moins 1,12 mm du corps et 144,95 mm de la lame aux points mesures. La comparaison binaire avec le candidat deja teste en marche et en tir confirme que seule la piste de rotation RightHand de Death differe. Le candidat de revue et le GIF sont dans `mission-commander-death-final`.

### Commandant Corp 37

L'export Tripo archive est reduit de 4 991 800 a 24 000 triangles. Les trois textures sont identiques octet pour octet par role apres reduction. Le controle du maillage soude trouve un seul composant sans bord ouvert, branche ni face degeneree. Godot 4.6.3 charge et capture le GLB statique des deux cotes. La silhouette conserve le manteau et la casquette; les armes visibles dans la reference 2D devront etre montees lors du rig. Preuves dans `work/tripo-enemies/import-review/corp37-commander`.

Le rig Corp 37 comporte 20 os, dont deux pour les pans du manteau, et 16 460 sommets ponderes. Les poids des pans ont ete ajustes sur 2 806 sommets. Les sept clips du commandant actif sont transferes, avec un mouvement des pans derive des cuisses. Godot 4.6.3 importe le GLB et echantillonne 17 poses finies par clip, avec sept captures. Les contacts fins manteau/jambes, les appuis et les armes restent a valider.

Le candidat Corp 37 augmente le suivi des cuisses par les pans de 40 % a 85 % dans CoverStudy et Death. Sur 61 poses par clip, le cumul des intersections controlees passe de 22 765 a 2 671 en couverture et de 3 347 a 1 635 en chute. Les cinq autres clips restent sans intersection dans ces zones. Walk, Death et CoverStudy sont recales a 0,5 mm au-dessus du plan de repos hors moteur. Godot lit les sept clips avec 119 poses finies. Les contacts residuels et le terrain en mission restent a verifier.

Le commandant Corp 37 a ete remis a la taille du modele actif (1,791 m) et charge sous son identifiant sur Ruined Downtown. CoverStudy reste a 25,76 mm ou plus du terrain sur 174 poses. La chute initiale descend a -110 mm; la correction progressive du bassin donne une garde minimale de 6 mm sur les 291 poses du second test. Les contacts manteau/jambes restent a corriger, sur 174 poses de couverture et 171 de chute dans les zones auditees.

En couverture, la correction Corp 37 combine un ecartement de 14 degres et une rotation longitudinale de -12 degres. Sur les 174 poses de Ruined Downtown, le cumul des intersections manteau/jambes passe de 7 613 a 3 101 et le pic de 47 a 20 paires. Le terrain reste a au moins 25,76 mm du maillage au point controle. Les rotations essayees sur Death ont augmente les contacts et la chute conserve ses pistes precedentes.

La planche Fire de l'atlas Corp 37 montre une arme longue tenue a deux mains. Le candidat reprend un fusil deja disponible dans le catalogue et le fixe a RightHand avec WeaponMuzzle. Le solveur atteint les deux cibles de poignet pendant la visee stabilisee. Sur Ruined Downtown le test exige le fusil visible et le point de tir charge : Shoot, Hit (30 a 23 PV) et retour Idle passent dans Godot. La silhouette exacte et le contact des doigts restent a examiner.

Le meme Corp 37 equipe passe le tir, la marche de six cases avec virage et la chute dans Godot sur Ruined Downtown. Les minima terrain mesures sont 7,45 mm en marche et 6 mm en chute. Sur ce trajet, le marqueur optionnel `Corp37CommanderWalkBlend` active un fondu de 160 ms et ramene le plus grand saut initial du poignet de 247 a 21 mm, avec 1,66 mm de garde terrain minimale. La capture secondaire de tir reste masquee par l'angle et l'unite adjacente au niveau des doigts.

La revue en gros plan du Corp 37 isole le personnage sous trois angles a 0,22 s de Shoot et reinitialise les os avant lecture pour eliminer l'empreinte d'un clip precedent. L'essai avance la prise devant le torse, mais laisse un ecart de 17,2 mm au poignet de soutien dans le solveur. Les vues rapproches revelent aussi des fragments du fusil recupere. La variante reste experimentale et la prise et la geometrie du fusil sont a reprendre ensemble.

Deux fusils donneurs ont ete compares sous trois angles dans le visualiseur. Le fusil Corporate du sniper presente des fragments visibles. Le fusil rigide du Dreadlock donne un rendu continu et reste candidat pour le Corp 37. Son implantation actuelle est trop haute pour le contact des gants. Il faut ajuster la translation du maillage et du point de tir avec la prise, puis rejouer Shoot en mission.

Le fusil rigide du Corp 37 est translate de concert avec WeaponMuzzle pour placer la poignee dans le gant droit. La main de soutien est rapprochee du dessous du fusil, avec un residu maximal de 12,93 mm dans le solveur stabilise. Le GLB de revue passe le test natif Shoot sur Ruined Downtown avec fusil visible, Hit cible (7 degats) et retour Idle. Le contact fin des doigts reste a revoir.

Avec le fusil rigide ajuste, le Corp 37 repasse Walk (106 poses, min terrain 1,66 mm) et Death (291 poses, min 6 mm) sur Ruined Downtown. Sur cinq poses stabilisees de Shoot, le maillage des gants compte 34 sommets a moins de 2 mm du fusil a droite et six a gauche. Le dixieme centile de distance vaut 2,44 mm a droite et 27,67 mm a gauche. Cette mesure de proximite montre un appui gauche plus localise et ne valide pas la fermeture des doigts.

Une rotation locale de 36 degres du poignet gauche dans Shoot rapproche le gant du fusil rigide. Sur les cinq poses de visee controlees, le nombre de sommets a moins de 2 mm passe de 6 a 25 et le 10e centile de 27,67 a 3,29 mm. La prise droite reste identique. Les gros plans et le test natif d'attaque (7 degats, retour Idle) sont dans `mission-dreadlock-wrist-fit`.

En chute, un deplacement progressif des deux pans de 20 mm dans le repere du bassin reduit les intersections auditees de 7 849 a 6 652 paires sur 291 poses natives. Le pic passe de 93 a 81 paires, tandis que le nombre de poses touchees passe de 171 a 176. Le corps reste a au moins 6 mm du terrain mesure sur Ruined Downtown. Les essais dans l'autre sens ont augmente les intersections. La variante est conservee pour comparaison visuelle.

Le comparatif anime `corp37-death-comparison.gif` assemble 72 images par variante de la chute du commandant Corp 37, a camera identique sur Ruined Downtown. Les deux tests natifs passent. Les differences entre les pans restent discretes a distance de jeu. Le registre local `work/tripo-enemies/import-review/selected-candidates.csv` conserve les empreintes des quatre candidats de revue et les points encore ouverts.

L'elite Corp 37 archive a ete reduit de 4 998 708 a 23 998 triangles et affiche dans Godot sous deux angles. Ses trois images integrees restent identiques. L'audit de topologie trouve cinq composantes, quatre bords ouverts et trois aretes branchees. Preuves dans `work/tripo-enemies/import-review/corp37-elite`.

La correction de l'elite Corp 37 retire six faces microscopiques a l'epaule en modifiant seulement les indices. Le maillage conserve 23 992 triangles et deux composantes fermees. Le controle apres soudure trouve zero bord ouvert, branche ou face degeneree. Les trois images integrees ont les memes empreintes et Godot charge le resultat avec une capture du profil.

La seconde composante de l'elite Corp 37 est la plaque dorsale de 232 faces. Le rig de 18 os affecte rigidement cette plaque a Spine2 et les 193 sommets du canon selectionne a RightHand. Les sept clips du donneur actif sont transferes et Godot en lit 119 poses finies avec capture. Le poids du reste de l'arme fusionnee, les contacts de l'armure et le sol restent a verifier.

Sur les sept clips de l'elite Corp 37, la zone du canon selectionnee reste rigide sur les 427 poses hors moteur. La zone plus large autour de l'arme et du gant se deforme jusqu'a 131 mm pendant Death. Le bassin est recale pour Walk et Death au plan nominal. A taille de catalogue sur Ruined Downtown, le tir fatal et la lecture Death passent, mais l'audit releve 162 poses sous le terrain sur 291, jusqu'a 94,79 mm de penetration.

A taille catalogue, la chute de l'elite Corp 37 est recalee par une levee progressive du bassin, jusqu'a 100,79 mm sur la carte. Deux emplacements de Ruined Downtown passent la resolution du tir fatal et la lecture Death. Pour chacun, 291 poses mesurees restent a 6 mm ou plus du terrain au point skinned le plus bas. La projection texturee `weapon-rest-map.png` localise le canon et la jonction du gant en preparation de la separation.

La portion de fusil de l'elite Corp 37 fusionnee au gant est delimitee par une boucle de 31 aretes. Le candidat ferme les deux cotes avec 62 triangles et lie rigidement 388 sommets de l'arme a RightHand. Le controle trouve trois composantes fermees et aucun bord ouvert, branche ou face degeneree. WeaponMuzzle est attache au canon. Le test Godot Shoot sur Ruined Downtown exige sa presence et confirme Hit (7 degats) et retour Idle. La jonction reste a inspecter en gros plan et pendant la chute.

Avec le fusil separe, l'elite Corp 37 passe la marche de six cases avec virage et la chute dans Godot. Le point controle le plus bas reste a au moins 4,52 mm et 6 mm du terrain respectivement. L'audit BVH de la partie distale du canon releve zero intersection sur 106 poses de marche et 78 sur 291 poses de chute. Le saut initial de poignet en marche vaut 177 mm et reste a lisser.

Le marqueur `Corp37EliteWalkBlend` active le fondu de marche de 160 ms pour le candidat equipe. Sur la meme route native, le saut initial du poignet passe de 177,12 a 13,23 mm. Le trajet et le retour Idle passent, avec 4,48 mm de garde terrain minimale sur 106 poses. Pendant Death, les contacts de canon culminent a 1,058 s. Un essai geometrique de poignet a -18 degres reduit le cumul simule mais augmente le pic, et reste a comparer au rendu natif.

Sous Windows, Open-ModelViewer.ps1 privilegie Godot 4.8 stable si disponible et affiche le chemin du journal. -Godot permet de choisir un autre executable.

### Corp 37 elite rifle clearance in Death

Two wrist adjustments were tested in native Godot on Ruined Downtown. Both runs completed 291 poses with a minimum 6 mm terrain clearance. The baseline rifle barrel accumulated 4011 triangle overlaps with a peak of 122. The -18 degree local X adjustment reduced the total to 1771 and raised the peak to 148. The -42 degree local Y adjustment reduced the total to 2132 and the peak to 90, with 65 affected poses. Use the Y adjustment as the review candidate. Remaining overlaps and another spawn position still need review.

Local evidence and generation script are in work/tripo-enemies/import-review/corp37-elite/{fit-elite-death-wrist.py,mission-death-wrist-x,mission-death-wrist-y}. Each mission folder contains the model, death traces, screenshots, and terrain and overlap logs.


The exact -42 degree candidate also passed Death on a second cell at 6 mm minimum terrain clearance. The six-cell walking route reached Idle with 4.48 mm terrain clearance, but the barrel overlap audit found 13 affected poses during the two blends. Shoot with the native Rail Sniper fixture dealt 7 HP damage and played the target Hit clip. Evidence and the reviewed candidate are under work/tripo-enemies/import-review/corp37-elite/mission-death-wrist-y-cell1. Its SHA-256 is $hash.


A 34 degree local wrist rotation on Idle and Walk eliminated distal barrel overlaps on the same 106-pose route with the 160 ms blend. The whole rifle audit, which includes the grip seam, fell from 24187 to 5731 overlaps. Walk, Death and Shoot passed in Godot, with the Death barrel audit still at 65 affected poses. Shorter blends increased barrel overlaps. Review files are under work/tripo-enemies/import-review/corp37-elite/mission-walk-wrist-y. GLB SHA-256 $hash.


The full rifle audit attributes the 5731 walking overlaps to the dominant skin bone of each body triangle. It identifies 1978 rifle closure-face overlaps and 3753 rifle surface overlaps, including 2412 at the right forearm and 1341 across the hips and upper legs. A phased Death wrist adjustment passed on both cells at 6 mm minimum clearance and reduced barrel overlaps from 2132 to 774. Whole rifle overlaps increased from 17319 to 20653, so the existing review candidate was retained. Contact-region logs are in work/tripo-enemies/import-review/corp37-elite/{mission-walk-wrist-y,mission-death-phases-0}.


The full-rifle sweep tested 36 Death wrist offsets. The retained local rotation vector (18, -55, 18) degrees reduced native full-rifle overlap totals from 17319 to 12410 and barrel totals from 2132 to 375. Both Ruined Downtown cells ran 291 poses at 6 mm minimum terrain clearance. The six other clips and embedded images compare byte-for-byte at the accessor and image level. Walking forearm contacts cluster at the seam, with 2255 of 2412 surface pairs within 20 model millimetres by the intersecting rifle triangle's closest vertex. The candidate remains under review at work/tripo-enemies/import-review/corp37-elite/mission-death-full-rifle-0/actors_3d/individual/enemy_corp_37_elite.glb, SHA-256 $hash.


Godot 4.8 generated 15 close views of the reviewed elite GLB: Idle, Shoot at 0.22 seconds and three peak Death poses, from three angles each. The combined pose and contact traces place the main early overlap at the left thigh (0.042 s), then the left arm (0.767 s), and the pelvis and left thigh (0.942 s). The left arm overlap is visible in the close views. See work/tripo-enemies/import-review/corp37-elite/mission-death-full-rifle-0/detail-contact-regions.log and the adjacent captures.


Three local RightForeArm adjustments in Death reduced whole-rifle overlap totals from 12410 to 5725 and barrel overlaps from 375 to zero, on each of two native mission runs. Both runs retained 6 mm minimum terrain clearance across 291 poses. At 0.767 s the left-arm overlap dropped from 245 to 42 pairs. At 0.942 s thigh intersections cleared and torso contacts increased. Godot 4.8 close views and both mission traces are in work/tripo-enemies/import-review/corp37-elite/mission-death-forearm-{0,1}. Review GLB SHA-256 $hash.


Godot 4.8 rendered a side-by-side Death comparison at 30 fps for 2.4 seconds, with the old pose on the left and the revised forearm on the right. FFmpeg decoded all 72 frames. The exact revised GLB also passed the six-cell Walk and Shoot/Hit/Idle tests, with 4.48 mm minimum terrain clearance and 7 HP damage. The 106 Walk bone matrices per bone match the previous run. Remaining torso overlaps span 26 sampled poses from 0.767 to 0.975 seconds. Video: work/tripo-enemies/import-review/corp37-elite/death-forearm-comparison/chute-comparatif.mp4.


A 24 degree local RightArm adjustment in Death reduced whole-rifle overlap totals from 5725 to 2217 and torso overlap totals from 2486 to 23, on two poses instead of 26. The barrel stayed clear and both Godot mission runs retained 6 mm minimum terrain clearance across 291 poses. Only the Death RightArm rotation track changed. Godot 4.8 close views and native mission traces are in work/tripo-enemies/import-review/corp37-elite/mission-death-torso-{0,1}. Review GLB SHA-256 $hash.


The exact elite delivery candidate passed Godot 4.8 import with 24054 triangles, 18 bones and WeaponMuzzle, and 175 sampled poses across seven clips. Godot 4.6.3 passed six-cell Walk, outgoing Shoot, incoming Hit and Death in Ruined Downtown. Melee and CoverStudy were exercised in the viewer. CoverStudy still shows a small apparently floating piece near the shoulder. The separate 232-face Spine2 component has a nearest-vertex gap of 13.2 mm in that pose. Its visual identity needs confirmation before promotion. Logs and captures are in work/tripo-enemies/import-review/corp37-elite/mission-death-torso-0.


A diagnostic material isolated the loose 232-face dorsal plate in CoverStudy. Translating just that component by 32 model millimetres reduced the maximum nearest-vertex gap in CoverStudy from 20.18 to 5.70 mm. Melee still reaches 40.49 mm. The edited model passed topology, seven native viewer clips with 175 sampled poses, and a 291-pose Death run with 6 mm terrain clearance. The diagnostic and edited model evidence are in work/tripo-enemies/import-review/corp37-elite/{cover-component-review,seated-dorsal-review}. Review GLB SHA-256 $hash.


Rebinding the 232-face plate to RightArm and adjusting its local position reduced the largest sampled Melee gap from 40.49 to 3.29 mm. CoverStudy reached 2.60 mm and no clip exceeded 3.36 mm across 175 samples. The exact model passed Blender topology and native Walk, Shoot and Death checks. No distal barrel overlaps were found in the 106 Walk or 291 Death poses. The model stays staged for final review at work/tripo-enemies/import-review/corp37-elite/rebound-dorsal-review/actors_3d/individual/enemy_corp_37_elite.glb, SHA-256 $hash.


Three archived Corp 37 models passed native static import after local reduction and topology repair. Grunt has 23988 triangles, Heavy has 23984 and Sniper has 24000. All three are closed with no non-manifold branches. Their nine embedded image hashes match the respective Tripo archives. The source views show the Grunt foot-level artifact and the crouched Sniper with merged weapon geometry before reduction. Exact model hashes, source comparisons and Godot logs are in work/tripo-enemies/import-review/corp37-lineup.


A local cut and cap removed the Corp 37 Grunt boot artifact, leaving 23656 triangles. Blender's topology check found no open, branching or degenerate geometry. The three embedded textures still match the archive, and Godot 4.8 loaded the exact mesh for front and rear captures. The reduced Corp 37 Sniper has one welded component, so isolating its rifle requires a targeted mesh cut. Evidence and the static Grunt GLB are under $out. Grunt GLB SHA-256 $hash.


The repaired Corp 37 Grunt now has an 18-bone rig and seven clips. Godot 4.8 sampled 175 poses, and the 1196 selected distal-rifle vertices remained rigid in the offline check. The initial Death run penetrated the Ruined Downtown terrain by up to 40.81 mm. After correcting the root height, the same native test passed all 291 poses with a 6 mm minimum clearance. Rifle junction, aiming and coat contacts remain open. Evidence is under $out. Mission candidate SHA-256 $hash.


The Corp 37 Grunt rifle was segmented over a 73-edge seam, capped on both sides and weighted rigidly to RightHand. WeaponMuzzle is present and the adjusted Shoot track aligns the barrel with the nominal local aim direction at 0.22 seconds. The candidate passed native Walk, Shoot and Death on Ruined Downtown, with 4 damage on Shoot and minimum terrain clearance of 25.05 mm on Walk and 6 mm on Death. The initial Walk wrist jump and the rifle's remaining thigh and torso contacts need review. Evidence is under $out. GLB SHA-256 $hash.


A 160 ms blend is available for a Corp 37 Grunt GLB carrying the Corp37GruntWalkBlend marker. It reduced the initial right-wrist step from 241.20 to 27.28 mm on the same six-cell route, with 25.05 mm minimum terrain clearance. The rifle traded right thigh contacts for 7257 torso surface overlaps, so this GLB remains an experimental candidate. Native aim markers measured 90.03 degrees of 3D error to the target pelvis at 0.225 seconds, despite successful damage resolution. Evidence is under $out/{walk-blend,live-aim-audit}.


The PreserveRestAnimationTracks marker keeps immutable animation tracks in native battlefield imports. In the Grunt diagnostic it restores the authored Shoot poses of the spine, forearm and wrist after Idle. On the first firing cell the horizontal barrel error fell from 56.01 to 2.51 degrees and 3D error from 90.03 to 33.39 degrees. The second cell measured 23.30 degrees horizontal and 38.65 degrees in 3D. Both hits dealt 4 damage. The marked GLB passed Walk and Death, but the Death pose finished 72.27 mm above the terrain and needs refitting. Evidence is under $out/rest-tracks.


With rest tracks preserved, a signed Death root-height refit restored 6 mm minimum and final clearance on both tested Ruined Downtown cells. A 6 degree RightArm adjustment on Idle and Walk then reduced rifle-to-torso surface intersections from 7579 to 168 on the same six-cell route, with a 15.42 mm initial wrist step. The exact combined GLB passed Walk, Shoot and Death. Native bounds measure this candidate at 1.000 m tall versus 1.791 m for the current catalogue Grunt, so scale and live aim require another pass. Evidence is under $out. Diagnostic GLB SHA-256 $hash.


The Corp 37 Grunt candidate was scaled to the current catalogue height of 1.790846 m. It passed the six-cell Walk with 19.39 mm minimum terrain clearance. The scaled Death clip required a new root-height fit and then passed on both tested cells at 5.96 mm minimum and 6 mm final clearance. Fitting the Shoot arm to native targets reduced 3D aim error to 1.01 degrees at two cells and 1.36 degrees at three cells. Point-blank aim remains open at 49.67 degrees with the muzzle 11.4 cm from the target pelvis. All three shots dealt 4 damage. Evidence is under $out. Diagnostic GLB SHA-256 $hash.


Models with a ShootClose clip can use it for adjacent native shots. The Corp 37 Grunt probe measured 10.65 and 9.40 degrees of 3D aim error on opposite adjacent cells, versus 49.67 and 63.15 degrees with the ranged pose. Two- and three-cell shots retained Shoot at 1.01 and 1.36 degrees. All four dealt 4 damage. The native selection regression also passes without ShootClose. Close-pose torso intersections remain open, with 1618 rifle surface pairs across 22 of 41 samples. Evidence is under $out. Diagnostic GLB SHA-256 $hash.


A 20 degree shoulder adjustment with wrist counter-rotation reduced the Grunt close-shot rifle surface intersections against the torso from 1618 to 1151 across 41 sampled poses. Affected poses fell from 22 to 18. Native adjacent shots still dealt 4 damage, with 15.58 and 9.91 degrees of aim error. Keep both close poses for review because the lower-contact variant trades some aiming accuracy on the first cell. Evidence is under $out. Diagnostic GLB SHA-256 $hash.


The archived Corp 37 Sniper used a crouched CoverStudy screenshot as its Tripo source. Four uncropped transparent bind-pose reference views were captured from the exact local catalogue model for a future generation batch. The Corp 37 Heavy now has 18 bones and seven clips verified in Godot 4.8. The 1.799 m candidate passed native Death in two locations with 5.99 mm minimum terrain clearance. At a separate map-edge cell, a lowest vertex exited the terrain bounds by 2.99 mm and the clearance audit could not cover that pose. Evidence is under $r/{sniper-geometry,heavy-rig}. Heavy review GLB SHA-256 $hash.


The Corp 37 Heavy rifle is now a closed rigid component on RightHand. The ranged calibration reduced native aim errors to 1.75 and 2.70 degrees at two and three cells, with 9 damage in each test. The calibrated GLB passed Death with 5.99 mm minimum terrain clearance. A test-fixture-only 160 ms Walk blend reduced initial wrist displacement from 297.23 to 19.76 mm but moved the major rifle contact from the right thigh to the left thigh. Evidence is under $out/{rifle-fit,range-calibrated,walk-blend-probe}. Review GLB SHA-256 $hash.


The Corp 37 Heavy walk-fit candidate carries the Corp37HeavyWalkBlend marker for a 160 ms blend. A 12 degree RightArm adjustment on Idle and Walk removed the measured rifle-to-thigh and rifle-to-torso intersections across the 106-pose native route. Minimum terrain clearance was 19.80 mm and the initial wrist step was 20.14 mm. The exact model passed native Death and the two-cell shot, but at one cell the rifle muzzle reaches past the target and aim error is 143.87 degrees. Evidence is under $out/walk-arm-fit. Review GLB SHA-256 $hash.


The Heavy now has ShootClose. Godot measured 9.35 and 13.57 degrees of error on opposite adjacent cells, versus 143.87 and 124.06 degrees before, with 9 damage per shot. Two- and three-cell shots retained Shoot at 1.75 and 2.70 degrees. The 41-sample close-shot audit detected no rifle surface intersections with the torso or thighs. A separate Death shoulder adjustment reduced left-forearm surface overlaps from 4583 to 367 and increased torso overlaps from 4622 to 5716. The native Death run passed all 291 poses at 1.77 mm minimum terrain clearance. Evidence is under $out/{close-and-range,close-and-death}. Review GLB SHA-256 $hash.


A second Heavy Death shoulder adjustment reduced torso surface intersections from 5716 to 1124 and left forearm intersections from 367 to 14. Left thigh intersections increased from 777 to 3434. The interior-cell run passed 291 poses with 5.99 mm minimum terrain clearance. At the edge cell, 280 poses overhung the terrain rectangle. The partial in-bounds audit found 5.99 mm minimum clearance. The Heavy remains in review under $out.

The archived Corp 37 power-armour commander was reduced from 4965752 to 24000 triangles. Blender topology passed, all three embedded texture hashes match the archive, and Godot imported the static mesh for front and rear views. Evidence and rig projections are under $armor.

### Corp 37 Armored Commander

The local candidate in `work/tripo-enemies/import-review/corp37-lineup/armored-commander/interior-grounded` carries seven clips on an 18-bone rig. The catalogue-scale baseline is 2.4 m tall. Godot completed six tactical walking tiles and returned to Idle. A 160 ms blend in the test harness reduced the initial right-wrist displacement from 60.55 mm to 8.28 mm. The runtime default is unchanged.

The recalibrated Death clip cleared interior terrain by at least 6 mm over 291 poses. The adjacent `clip-equivalence.log` records a comparison against the baseline. Only the Death hips translation changed. The earlier edge trace extends outside measurable terrain. Rifle separation, aim and artistic review remain open.

The commander rifle segmentation under armored-commander/rifle-fit isolates 1,250 triangles from the 24,000-triangle candidate. The selected rifle and remaining body each form one connected surface. Every vertex on the 54-edge cut has degree two. This mask is an intermediate result. A closed export, grip inspection and native animation checks are still required.

The closed commander export, `commander-separated-muzzle.glb`, has separate body and rifle meshes. The rifle is weighted to RightHand and includes a WeaponMuzzle socket. Blender found zero open edges, non-manifold branches or degenerate faces on both meshes. Godot loaded the socket and sampled all seven clips. The seven animation sample buffers and three embedded textures match the input. Tactical aim and terrain measurements are pending for this export.

With the tactical aim adjustment, the commander rifle points within 3.46 degrees of the target pelvis at two tiles and 4.72 degrees at three tiles in Ruined Downtown. Both shots deal nine damage and return to Idle. At one tile the measured angular error is 55.32 degrees. The close shot and terrain checks on the separated export remain open.

The commander ShootClose candidate was selected at one tile in two opposite directions. The measured angular errors dropped from 55.32 and 58.09 degrees to 8.08 and 7.87 degrees. The standard Shoot clip still loaded at two and three tiles with the prior measured accuracy. All four tactical checks dealt nine damage and returned to Idle. Close-contact geometry and the separated export's fall remain open.

The commander export with ShootClose completed a six-tile walk plus interior and edge falls in Godot 4.6.3. The audit included both skinned meshes. All 291 interior fall poses stayed over the terrain rectangle with at least 6 mm of clearance. Covered vertices in the edge fall and walk also cleared the terrain, with minima of 6 mm and 25 mm respectively. The edge fall overhangs the map in 195 poses and the walk in 18, so the out-of-bounds vertices remain unverified.

The commander rifle contact review sampled 41 poses per clip in Blender. The standard shot and walk had no measured rifle intersections at the hips, torso or neck. ShootClose accumulated 761 hip and 446 lower-torso triangle pairs, peaking at 140 pairs outside the grip and closure around the shot. Death accumulated 1,204 neck triangle pairs and peaked at 650 pairs outside the grip and closure at 0.967 s. These counts locate intersecting surfaces and do not measure penetration depth.

A right upper-arm rotation applied only to Death cleared all measured rifle intersections at the neck and upper torso across 41 sampled poses. The peak outside-grip contact dropped from 650 to 102 pairs, with remaining contacts at the right forearm. The exact adjusted export preserved 6 mm minimum terrain clearance over 291 interior fall poses in Godot.

A compensated shoulder offset on ShootClose cleared the rifle from the hips and lower torso across 41 sampled poses. The peak outside the grip and closure fell from 140 to 34 intersecting pairs. Two adjacent Godot shots still dealt nine damage, with angular errors of 7.90 and 16.97 degrees. The second direction requires further aim calibration.

The commander close shot wrist correction balanced the two adjacent directions at 9.72 and 10.15 degrees of measured error. Both Godot shots dealt nine damage. The 41-pose Blender audit still found zero rifle intersections at the hips and torso, and right-forearm pairs decreased from 976 to 921. Artistic review of the grip and map-edge fall remains open.

The recentered commander export completed a 291-pose edge fall in Godot 4.6.3. The covered vertices retained 6 mm minimum clearance, but the mesh extended up to 1.102 m past the negative-Z map boundary over 195 poses. The captured frame confirms visible overhang. Edge-aware fall orientation remains to be tested before promotion.

On the same edge cell, a test-only -75 degree heading eased in over 180 ms kept all 291 native fall poses over the map, with minimum and final clearance of 6 mm. The probe did not change production behavior. Selection for other map edges and corners remains open.

The commander heading selector prototype uses the projected envelope of all 291 native fall poses, including the eased turn. It reproduces the tested edge heading and leaves the center heading neutral. Across 128 projected perimeter cases per inset, it found full rectangular coverage for 128 at 1 m, 28 at 0.75 m and none at 0.5 m. The closest cases require a different fall pose or displacement. These perimeter projections have not been tested as mission spawns.

The existing Corp 37 power armor Elite, Grunt, Heavy and Psi exports were reviewed as a batch. All four corrected GLBs loaded a mesh in Godot 4.8. The four original captures recorded tangent errors, while the corrected-only pass had none. The eight-view comparison shows distinct armor silhouettes and no visible texture loss at the preview angle. These four imports remain static.

All six existing Corp Samurai power armor exports loaded as static meshes after tangent correction in Godot 4.8. The comparison captures show the Sniper in lighter clothing. This matches the archived game reference recorded in the Tripo queue for that exact identifier. Its armor design requires review before adaptation.

The six standard Corp Samurai exports loaded as static meshes after tangent correction in Godot 4.8. The Psi and Sniper silhouettes retain the folded poses visible in their archived CoverStudy references, so they require neutral source views before adaptation. The standard and power armor Snipers have distinct recorded references and Tripo jobs.

The corrected Raider 02, 03, 04, 06, 07 and 08 exports loaded one static mesh each in Godot 4.8. The comparison shows the equipment silhouettes in both versions and an apparent detached fragment beside Shield Brawler in both captures. Inspect the fragment during geometry preparation.

Raider 09 through 14 loaded one static mesh each in Godot 4.8 after tangent correction. Drone Scavenger, Nailgunner and Armored Queen show small pieces away from the core silhouette in both versions. Shield Brawler's lateral fragment is geometrically separate, with 16,596 triangles beyond a gap on X and zero triangles bridging that gap.

The six existing Novatek Hybrid exports each loaded one static mesh in Godot 4.8 after tangent correction. The portrait comparison covers Commander, Elite, Grunt, Heavy, Psi and Sniper against their recorded Tripo inputs. A front view of Heavy's shield is still needed during adaptation.

Mutant humanoids 01 through 12 each loaded a static mesh in Godot 4.8 with twelve rendered previews. Four Arm Brawler visibly retains four arms. The Acid Psychic effect is present in its exported silhouette, and isolated pieces beside Crystal Growth and Toxin Carrier require geometry review during adaptation.

Godot rendered all twelve remaining available mutant humanoid exports, bringing the static preview coverage for this group to 24 of 24. Scrap Shield, Crawler, Blind Sonar and Hive Scarred show isolated geometry that should be reviewed against their references during adaptation.

Godot rendered all twenty available mutant animal exports after tangent correction. The preview sheet flags isolated pieces around Two Head Hound, Rat King, Vulture Raptor, Cave Gorilla and Mandible Horse. The second head, wings and Acid Lizard effect are visible and require dedicated handling during adaptation.

The static enemy review now indexes one corrected-GLB preview and SHA256 for each of the 93 archived IDs in the 127-entry inventory. The other 34 IDs have no archive in that inventory. The final comparison flags the folded Corp 37 Psi and Sniper silhouettes and a side-on view of the armored Sniper. Rig, tactical and artistic evidence is tracked separately.

The moved-download manifest lists 198 files on E:. Exact size and SHA256 comparison matched 93 entries to the 93 known enemy archives. None of the 34 pending enemy IDs has an exact-name moved export or a recorded Tripo job. All 34 have local artwork and a valid GLB 2.0 reference in the active catalogue. Generic named exports remain unassigned without provenance.

Two transparent Godot bind-pose reference views at 0 and 45 degrees are available for each of the 34 pending enemy IDs. All 68 captures passed framing checks. The review sheets compare the catalogue poses with the original illustrations, including the intentional low stance of Starver Crawler. These views support later source selection.

The pending enemy source manifest records a primary image, a secondary image and a front bind-pose view for all 34 IDs. It uses illustrations as the primary source for 32 entries. Raider Commander and Frostbitten use full-body catalogue views for framing, with the original illustrations retained for identity and finish. The manifest includes per-character pose and equipment notes.

A Godot 4.8 audit loaded 13 distinct animated enemy candidates and sampled 873 animation poses across 97 clips. All candidates had a linked skin and finite bone transforms at each sample. Six previously recorded candidate hashes were reconfirmed. Clip coverage and artistic acceptance still depend on the individual role and tactical checks.

The tactical role recheck confirms the Skull Helm Heavy candidate deals damage as a Raider but has no matching Shoot presentation. The same candidate plays Melee under the melee diagnostic theme. The active Novatek Heavy and the forward-gait candidate have identical hashes, and the native ranged test selected Shoot, dealt nine damage and measured 6.39 degrees of aim error.

The exact Sawblade Marauder candidate selected Shoot as a Raider and dealt four damage, with Hit and Idle observed. The model exposes no native muzzle attachment. The Raider art manifests list melee for all 20 numbered variants and fire for six, so the presentation and gameplay action still need to be reconciled per variant.

The robot inventory audit confirms 45 active Arcade recruitment portraits and 38 tactical robot IDs with distinct catalogue GLB hashes. The identifier sets do not overlap. Neither ledger records a verified Tripo association for these IDs. Catalogue GLBs are existing game references.

Eight moved exports with robot, mecha, cyborg or mechanical filenames were resolved by provenance. Seven match existing enemy archives and one matches the Chrome Medic humanoid agent. None contributes a verified new robot model.

All 198 moved exports were reconciled against the known source hashes. The manifest contains 100 agent sources, 93 enemy archives and five unattributed files. The five remaining files were hash-checked and rendered in Godot, and all depict humanoids. Two show visually similar black and yellow soldiers.

Component fingerprints matched the animated futuristic soldier (1) export to the Arcade M21 Longcoat Gunner source. The positions, indices and three embedded images are identical, so this is another export of the same model. The other four unattributed humanoid exports had no component match in the moved-file set.

Godot verified the alternate M21 export's climb, run and walk clips across 27 samples. The reviewed M21 candidate sampled 108 poses across 12 clips, including its combat actions. The alternate's only additional clip name is climb, which remains a reference rather than a tactical integration.

The vehicle ledger contains 61 distinct catalogue IDs: 21 ground vehicles including Bike Scout, 20 active aircraft, and 20 paired wrecks. All 61 current catalogue GLBs and illustrations are present. No active aircraft and wreck pair has identical GLB hashes. The ledger records no verified Tripo export for these IDs.

The twenty aircraft and wreck pairs were rendered in Godot 4.8. No pair shares an exact position accessor, index accessor or embedded image. The Air Taxi and Aero Limo retain recognizable proportions across the two states, while the News Drone Van and Attack Hover Drone change more substantially. Sixteen active catalogue aircraft expose Rotor_Spin and four expose Idle and Walk. All wrecks are static.

Godot rendered all 21 ground catalogue vehicles. Nineteen expose moving rotation pivots in Wheel_Roll. Command Halftrack and Mine Clearer require the native tread player, so the rotation-only probe reports no movement for those two. The tracked-vehicle regression passed for both, including distance-driven track advancement and steady phase when idle.

The native portable actor regression passed for all 61 vehicle IDs. The 16 rotorcraft each showed a moving rotation pivot and passed the looping test in the rotor-only fixture. The four thruster aircraft selected Idle and Walk, and the 20 wrecks remained static. These checks cover the existing game catalogue.

The tactical equipment audit enumerates 42 item IDs across weapons, armor, utility, psi focus and special gear. The active individual catalogue contains no standalone GLB with one of those item IDs. It does contain 167 matching attachment nodes across 54 actors, including repeated pistol subparts. These nodes require item mapping before they can count as reusable equipment assets.

Six embedded equipment candidates are now indexed with source GLB hashes and gameplay logs. Four match catalogue action names: combat shotgun, shock pistol, pulse rifle and katana. The medical case and holographic tablet are visual references only. Standalone export and item-specific appearance review remain open.

Six embedded equipment props were exported as standalone review GLBs and rendered from two angles in Godot 4.8. The shotgun and pulse rifle appear nearly identical in the contact sheet even though their vertex fingerprints differ. Distinct item silhouettes and the two utility-item mappings still require review.

The exact Neon Blade, Street Medic and Psi Doctor Arcade candidates were replayed in Convoy Crossing. Godot selected Melee for Katana Slash, MedicalAid for First Aid and PsiCast for Mind Spike. Each action cost one AP and returned to Idle. The three source hashes matched the existing reviewed candidates.

The three named Arcade agents now have portrait comparisons and 36 hand close-ups sampled during their role actions. The red collar, medical cross and violet hair remain visible in the corresponding models. The katana, medical case and Psi Doctor's left-hand gesture read in the sampled views. Finger contact along the action trajectories remains open.

Across 41 sampled poses, Neon Blade's katana blade recorded no edge crossings with the body. The finish intersects the carrying-hand region only. Street Medic's case handle crossed body faces outside the carrying-hand region in 13 poses and the case itself in 18. The audit measures edge intersections, not penetration depth or finger closure.

Street Medic's medical case and handle crossings outside the carrying-hand region are all on faces dominated by the right thigh. Contacts cluster near the beginning and return to rest, with a shorter case-only contact around 3.4 s. This isolates the timing and body region for the later fit pass.

A 20-degree right-arm correction in Street Medic's MedicalAid clip eliminated the measured handle crossings outside the carrying hand. Case crossings fell from 3,616 to 1,632, with the same hand-region counts. The exact candidate still passed the native First Aid check. Residual case contact and action transitions remain under review.

The 40-degree Street Medic candidate with an earlier return correction produced zero measured body crossings outside the carrying-hand region for the case and handle over 81 poses. The native First Aid test still passed. Shoulder transitions and the other case subparts remain open for review.

The corrected Street Medic case lid, latches and latch rings recorded zero crossings outside the carrying-hand region across 81 poses each. Both native action comparisons passed, but the largest interval between world-space wrist samples increased from 231 mm to 321 mm. A root-relative transition trace is needed before accepting motion quality.

The root-relative Street Medic trace locates the wrist jump at the first MedicalAid sample, with 231 mm on the original and 321 mm on the corrected candidate. Once the clip plays, peak sample displacement is 9.14 and 8.64 mm respectively. Both native action checks passed. The entry transition still needs a blend and contact check.

A Godot AnimationPlayer probe reduced Street Medic's peak wrist step from 321.23 mm without blending to 25.88, 16.65 and 12.27 mm with 120, 180 and 240 ms blends. These measurements cover the same candidate and initial Idle pose. Case clearance during blending and mission integration remain to be tested.

Sampling the actual Godot-deformed meshes showed no outside-hand case crossings in the no-blend entry, but the 240 ms blend produced crossings on all five case pieces. The last observed contact was frame 12 at 100 ms. The blend needs an equipment reveal delay or a revised path before tactical use.

A tactical Street Medic probe used a 240 ms entry blend and kept the case hidden until the 125 ms threshold. The case became visible at 133.33 ms and First Aid still passed. The first attempt exposed the case during actor synchronization; the probe now applies the visibility override after that sync. Other initial Idle phases still need collision checks.

Eight initial Idle phases were sampled with the Street Medic 240 ms entry blend. Across 392 native poses, no case part crossed the body outside the carrying-hand region at or after the tested 133.33 ms reveal. The last observed contact was at 100 ms. Entry from movement and cover remains unverified.

The delayed case reveal also cleared the sampled Walk and CoverStudy entry blends. Four initial phases per clip produced 392 native poses. The last outside-hand crossing occurred at 75 ms for both sources, before the tested 133.33 ms reveal. These are isolated AnimationPlayer checks.

The Street Medic mission probe also passed with the entry blend initialized from Walk at 0.604 s and CoverStudy at 1.458 s. Each run hid the case for 16 frames, revealed it at 133.33 ms, healed two HP for one AP, and returned to Idle. The probe initializes the starting clip explicitly.

Neon Blade's five fingertips already approach the katana handle surface on the original candidate. A finger-curl variant reduced several minimum distances but increased finish-to-hand edge crossings from 12,596 to 17,940 across 41 poses. It was rejected. The original remains the review candidate.

Neon Blade's -30 degree katana twist reduced finish-to-hand edge crossings from 12,596 to 11,860 across 41 sampled poses. The blade had no measured body crossings, and the exact candidate passed Katana Slash in Godot. This is a review candidate pending close-up hand inspection.

Twenty-four Godot close-ups compare the original Neon Blade grip with the -30 degree twist. The guard orientation visibly changes. The nearest thumb-to-handle distance rises from 0.05 to 1.00 mm while the index, middle and little finger distances decrease. The candidate remains under review.

The original and -30 degree Neon Blade grips both passed Katana Slash in Convoy Crossing. Three matching tactical phases per candidate show that the guard rotation is difficult to distinguish at gameplay distance, although visible in close-up. The reduced-intersection variant remains available for review.

The current Arcade audit verified all 100 humanoid GLB hashes against the reviewed manifest. It also checked the 170 active portrait files. One of 25 armor portraits has an existing catalogue alias, and its GLB passed 108 pose samples across 12 clips. The other 24 armor portraits and 45 robot portraits have no verified export in this audit.

Four playable armor catalogue GLBs were captured in Godot and compared with the 25 Arcade armor portraits. The Arcade alias matches portrait 01's blue plates and green visor. The other catalogue armor models have closed helmets and do not establish an exact match for portraits 02 through 25, several of which expose distinctive faces.

Arcade Power Armor 01 (arcade_tripo_power_armor) is covered by the tactical
portable catalogue regression. Godot 4.6.3 and 4.8 loaded the exact model and
selected all seven expected action clips, including Melee for Servo Punch.
A full mission action and visual review remain open.

The native Convoy Crossing Servo Punch scenario now covers Arcade Power Armor
01. Pass --arcade-armor after the catalogue and evidence directory arguments
to res://tests/native_servo_punch.gd in the combat_missions_ui project.
Godot 4.6.3 confirmed one hit at 0.633 s in Melee for one action point.

Arcade Power Armor 01 also passed the rendered Convoy Crossing movement and
fire checks in Godot 4.6.3. Walk interpolated over two cells for 2 AP.
Rifle Burst used Shoot and dealt 7 damage for 1 AP. See
work/arcade-armor-move-fire for the run log and captures.

The Arcade armor portable regression also requires a native firing socket.
The GLB parents the Rook mesh and WeaponMuzzle marker to its right hand.
Finger contact still needs a tight shot.

Arcade Armor 01 firing grip review found a visible alignment issue.
Six Godot 4.8 close-ups at 20, 50 and 80 percent of Shoot show the closed
hand beside the bulky Rook mesh. The contact is unclear from both angles.
See work/arcade-armor-grip/comparison.jpg. The production GLB is unchanged.

The previous gunmetal Rook candidate and the Arcade armor GLB have identical
SHA-256 hashes. The exported muzzle marker is 18.77 mm from the nearest
weapon triangle in hand space. This distance alone does not locate the barrel
opening. Audit evidence is in work/arcade-armor-grip/muzzle-audit.log.

Four isolated Godot 4.8 views of the Arcade Rook show the muzzle marker on
the forward dark lobe. The rendered mesh gives no clear barrel opening to
align against. Review image: work/arcade-armor-grip/rook-isolated.jpg.

An Arcade Armor 01 trial transferred the M42 Pulse Rifle and muzzle marker
to the right hand. Godot 4.8 rendered six Shoot close-ups. The rifle
silhouette reads more clearly, while the grip still needs alignment.
The trial and captures are in work/arcade-armor-pulse-trial.

The Pulse Rifle trial also passed rendered Convoy Crossing on Godot 4.6.3.
Walk covered two cells for 2 AP. Rifle Burst used Shoot, dealt 7 damage for
1 AP, displayed the rifle mesh and returned a finite native muzzle position.
The VTOL used a sprite in the reduced test catalogue.

The off-catalogue Pulse Rifle offset trial moved the prop and muzzle
together by (+17.86, +10.32, -8.39) mm in right-hand space. Godot 4.8
rendered all six frames. The grip meets the upper glove in the midpoint
close-up, while visible finger closure remains unresolved.

Skinning samples from Godot 4.8 show that the offset trial creates thumb
and index intrusion into the grip block on 40 of 41 Shoot samples. The
middle finger already intrudes on 40 samples before the offset. The
translation is not retained. See work/arcade-armor-pulse-trial/contact-comparison.log.

A second Arcade Pulse Rifle fit rotated and translated the rifle and muzzle
together. On reimport, Godot 4.8 yielded 41 Shoot samples with no thumb,
index or middle finger vertices more than 0.1 mm inside the grip block.
This measures the grip block only. See work/arcade-armor-pulse-trial/grip-fit.

The full Pulse Rifle mesh check on the adjusted trial found left-hand
intrusion in 17 of 41 Shoot samples, confirmed against closed components.
The sampled right hand and forearms stayed clear at the 0.1 mm threshold.
The candidate remains outside the production catalogue.

The off-catalogue Arcade Pulse Rifle clearance trial moved the prop and
muzzle by (-4, -1, -4) mm. In 41 native Shoot samples, no sampled hand or
forearm vertex met the intrusion threshold. Convoy Crossing replayed Walk
and Rifle Burst successfully with a finite native muzzle position.

The Arcade Pulse Rifle mission probe matched all three Rifle Burst effect
origins to the projected native muzzle. Six Godot 4.8 close-ups show
that the left hand still does not visibly support the fore-end.
The trial remains outside the production catalogue.

A support-hand Shoot trial brought the left wrist toward the fore-end.
The Godot 4.8 mesh check found left-hand intrusion in 33 of 41 samples,
so the trial was rejected. Evidence is under
work/arcade-armor-pulse-trial/grip-fit/clearance-trial/support-hand.

Six alternative support wrist targets were checked on 41 Shoot samples each.
The best reduced left-hand intrusion from 33 to 9 poses, but still intersects
the rifle. Results are in the support-hand variant clearance logs.

The support-hand overlap clusters near clip entry and exit. On 41 native
poses, the 160 ms blend affected nine poses. Both 60 and 240 ms variants
affected ten. Timing changes alone left the approach and withdrawal paths
intersecting the rifle.

A 65 mm lateral wrist detour during the blend reduced the sampled left-hand
intrusion to one vertex in one of 41 poses, with the terminal target intact.
The detour remains an off-catalogue trial pending visual review.

A denser review of the 65 mm detour found left-hand contact on six of 161
Shoot samples, from 26.25 to 29.375 percent. The eight close-ups still show
the glove near the receiver without readable fore-end support.

A -25 degree local palm rotation cleared the sampled contacts across 161
Shoot poses. Its close-ups still show the support glove above the receiver.
The result is a clearance reference for the off-catalogue trial.

Lowering the support target by 40 or 70 mm kept both hands and forearms
clear on 161 sampled poses per trial. Close-ups still place the glove
behind the fore-end, so the support pose remains unresolved.

The support wrist is already at full extension across the middle 60 percent
of Shoot. The tested targets are 112 to 146 mm beyond its reach. The next
candidate needs a closer rifle placement and a coordinated two-arm pose.

The first coordinated two-arm trial let the support glove reach the rifle's
front. It put the stock through the helmet and created left-hand intrusion
on 140 of 161 native poses, so this trial was rejected.

The lateral two-arm trial with a lower support target cleared sampled head,
hand and forearm vertices on 161 native poses. Close-ups place the glove
under the rifle, while finger closure still needs review. The trial remains
outside the catalogue.

Reducing the lower support offset to 85 mm preserved clearance but left
an 86 mm median gap to the sampled fore-end section. At 75 mm, the glove
intruded in 41 of 161 native poses. The tested wrist lift cannot close
the support gap by itself.

A 35 percent axial compression trial shortened the rifle and moved its
muzzle marker with the mesh. The helmet and right hand stayed clear, but
the left glove intersected the compact rifle on six of 161 native poses.

The compact rifle touched the left glove on samples 27 through 32 of 161.
An entry-only wrist dip cleared the sampled contacts across all 161 poses
on reimport. The trial still needs rendered transition and in-mission review.

The compact entry-clearance candidate passed the rendered Convoy Crossing
replay. All three effects used the new native muzzle projection. Eight
close-ups still show a visible gap at entry and an unclear support grip.

Synchronized skinning and weapon transforms confirmed zero sampled
intrusions. The closest glove-to-rifle gap over the middle of Shoot ranges
from 4.55 to 9.42 mm, with a 5.61 mm median. The visual support grip remains
open for review.

A 4 mm wrist lift reduced the median front-piece gap to 3.03 mm without
sampled intrusion. A 7 mm lift produced left-hand intrusion in 36 of 161
poses. The 4 mm variant remains an off-catalogue candidate.

The 4 mm support-lift candidate passed rendered Convoy Crossing checks
for Walk, Rifle Burst with three native muzzle effects, and Servo Punch.
The melee contact event fired once at 0.633 s in Melee. Visual contact
review remains open.

A side view at the Arcade Servo Punch gameplay contact shows a visible
gap between the fist and the target. Three native viewport captures around
0.633 s confirm a visual contact issue for the tested actor pair.

In the Servo Punch test, the Arcade armor mesh bounds are 0.888 units high
and the enemy bounds are 1.800. At the 0.633 s contact event the wrist is
0.228 units from even the target bounding box.

The tactical references are 2.240 to 2.400 units high versus 0.888 for
Arcade 01. A fixture-only 2.524 scale put the wrist inside the target box
at Servo Punch contact. The actual mesh-to-mesh contact remains unverified.

The scaled Servo Punch fixture still leaves a 0.072-unit gap at contact
between sampled glove vertices and the deformed enemy surface. The earlier
bounding-box overlap did not establish fist-to-target contact.

The sampled Servo Punch fist misses mainly sideways at its impact time.
A straight step widened the surface gap. A lateral and upward glove
offset reduced the sampled gap to 0.00161 units without internal vertices.
This measurement used exported native poses and has not been animated.

An experimental two-link arm correction reduced the Servo Punch impact
gap from 0.072 to 0.040 units with no sampled glove vertices inside the
target. The correction was applied to review poses only.

An eight-degree torso turn brought Servo Punch into the target mesh but
produced 19 internal glove vertices at impact and 96 in the following
sample. This off-catalogue pose trial was rejected.

Waiting for the render update synchronized the Servo Punch mesh capture
with the corrected pose. The three-degree torso trial left a 0.001473-unit
impact gap and no internal sampled glove vertices across three poses.
The continuous transition has still to be checked.

Nine samples across the Servo Punch impact window exposed two poses with
glove penetration in the smooth three-degree correction. The transition
trial remains rejected pending a revised curve.

Reducing the Servo Punch curve to 60 percent and shortening its withdrawal
reduced the internal glove vertex counts, but two of nine poses still
intersected the target. The adjusted curve remains experimental.

The synchronized nine-pose Servo Punch baseline at Aegis scale has no
internal glove vertices. The measured impact gap is 0.039534 units.
The tested correction introduced the two observed penetrating poses.

A right-arm-only correction based on the synchronized reference reduced
the Servo Punch gap to 0.003957 units at impact. No sampled glove vertex
entered the target in the nine-pose window. The correction is still a
review fixture, pending export and full animation validation.

The off-catalogue GLB now carries the Servo Punch correction in three
Melee rotation tracks. Godot 4.6.3 replayed it without a fixture bone
override and reproduced the 0.003957-unit gap and zero sampled intrusions
at the fixture's Aegis scale.

In the headless Convoy Crossing fixture, the exported Melee candidate
completed Servo Punch and returned to Idle for all four adjacent target
directions. The directional surface contact still needs rendered checks.

Rendered cardinal Servo Punch tests found two target directions with a
surface gap and two with glove intrusion at impact. The exported clip
passes the action checks but is not approved for directional visual contact.

When the fixture faces the defender toward the attacker, all four
directions give the same 0.0274-unit Servo Punch gap with no sampled
intrusion. Free target orientation still requires visual contact work.

A straight reach sweep on the native contact meshes resolved one target
orientation. It left a gap in another and could not clear either of the
two initially penetrating poses within the tested range.

The exact 100 Arcade humanoid review GLBs passed the Godot 4.8 tactical
loader after SHA-256 verification. All 900 expected action selections
resolved to native clips. The audit used review paths and did not update
production catalogue bindings.

Of 100 Arcade humanoid portraits, seven explicit tactical bindings match
the review GLB hash, 24 point to another existing GLB, and 69 have no
explicit tactical alias. These counts describe the portrait map, before
any role fallback. The per-portrait audit is in work/arcade-100-runtime-import.

Of 24 nonmatching Arcade production GLBs, eight share the exact main
skinned POSITION buffer with their review candidate. Sixteen differ.
The result distinguishes body position data only and does not establish
visual identity, rig or material equivalence.

Twelve Godot 4.8 views compared the exact production and review exports
of Neon Blade, Street Medic and Psi Doctor. Each pair depicts the same
character at this framing despite different body position buffers. The
comparison does not select an animation or geometry revision.

Godot rendered 26 GLBs for the remaining 13 Arcade body comparisons.
Nine pairs share a recognizable appearance. M14, M16, M49 and F06
show distinct models between their current role-gated binding and
review candidate. Both exports are recorded for integration review.

The eight same-body Arcade pairs also share the main mesh attribute and
index buffers, embedded images and animation samples. The mesh changes
are on pistols or katanas in seven pairs and the Chrome Medic case or
lid in one pair. Transforms and material settings were outside this check.

The six exact Neon Blade, Street Medic and Psi Doctor exports passed all
54 native tactical clip selections. Their embedded images match in each
pair, while all 12 animation data sets differ. Playback comparison is
still needed to distinguish visual changes from encoding differences.

Both exact revisions of Neon Blade, Street Medic and Psi Doctor passed
their signature actions in rendered Convoy Crossing. Each returned to
Idle, and midpoint captures show no obvious tactical-scale difference.
The close-up grip and artistic acceptance remain open.

The existing tactical reference GLBs for the 34 enemy slots without
Tripo archives passed 34 native imports and 170 action selections in
Godot 4.8. The Tripo archive count remains 93 of 127.

The remaining 93 enemy catalogue references passed native import and
465 action selections in Godot 4.8. All 93 differ by SHA-256 from their
raw Tripo archives. Together the two reference batches cover 127 imports
and 635 action selections.

The 93 enemy review GLBs match their recorded preview hashes and all 93
preview files are present. Each review GLB differs from its raw Tripo
archive and catalogue reference. See work/enemy-reference-93-native/review-lineage.csv.

The 93 enemy preview GLBs are the static review set. None has a
skinned mesh linked to a rig. Separate animated candidates require
their own coverage inventory.

All 13 files of the historical animated enemy audit still match their
recorded hashes. Twelve join the static review inventory by exact ID.
The differently named armored commander candidate needs provenance review.

The recentered armored commander matches the mission fixture GLB named
enemy_corp_37_power_armor_commander by SHA-256. All 13 audited animated
candidates are now linked to their catalogue IDs.

The local enemy scan checked 923 GLBs. Of these, 653 paths contain
animation and skinning, including variants and copies. None of the
animated paths matches the 80 outstanding IDs by name.

Exact identifier searches found no references to the remaining 80 enemy
IDs in the checked review scenario JSON or scripts. Historical log matches
are retained separately for provenance checks.

The remaining 80 static enemy review exports share no exact packed
POSITION buffer or embedded image with the 653 scanned animated paths.
Geometry or texture changes can prevent a byte-for-byte match.

The tactical regression expects Idle, Walk, Hit and Death for each of
the 80 unmatched enemy review IDs, plus 53 Shoot, seven PsiCast and
20 Melee clips across those IDs. This is the test contract for rig work.

All 80 static enemy sources in the pending rig set have embedded images
and a declared base-color texture on every primitive. The material
inventory is under work/enemy-reference-93-native.

Five Corp 37 armored enemy review GLBs passed native Godot 4.8
albedo texture checks on all five imported surfaces. The remaining
75 source GLBs have only the structural material audit so far.

All 80 pending rig source GLBs now pass the Godot 4.8 native albedo
import check, covering 80 surfaces. Rigged exports and visual material
acceptance remain separate checks.

The consolidated enemy register joins 127 catalogue IDs with their
references and available review evidence. It records 13 animated
candidates, 80 static sources with native albedo checks and expected
clips, and 34 pending Tripo exports.

Twelve of the 13 audited animated enemy GLBs contain every clip named
by the tactical regression. Skull Helm Heavy is missing Shoot. Its
Melee clip was previously exercised in a melee fixture.

Skull Helm Heavy is selected for the Raider heavy role in the encounter
generator. The current mission rules use ranged attacks for that role,
so its review GLB still needs a Shoot clip.

Eight of the 11 animated enemy firing candidates declare a muzzle
node. Novatek Hybrid Elite, Sawblade Marauder and Skull Helm Heavy
have no named muzzle node in their audited GLBs.

The Godot 4.8 tactical loader recognized all eight declared muzzle
markers across the 13 hash-verified enemy candidates. The three
firing candidates without a marker still need an attachment.

The tactical regression resolved 64 of 65 expected actions across the
13 exact animated enemy candidates. Its single failure is Skull Helm
Heavy fire, which stays on Idle until the Shoot clip is supplied.

The 24 Arcade armor portraits without a confirmed export all decode
and have distinct hashes. The reference sheet captures differences
in helmets, faces and finishes. Most portraits show the upper body.

The local reference search found no exact full-body illustration for
Arcade armor slots 02 through 25. Standard, Heavy and Aegis full-body
views are available as proportion references.

The pending Arcade armor portrait notes record face visibility, colors
and lighting for each of the 24 slots. The notes preserve the input
portrait hashes and flag the lower body as outside the reference frame.

Arcade armor 02 has a full-body 2D front A-pose reference derived from
its portrait. The lower-body design is extrapolated. It is a reference
for a future model generation run.

### Windows viewer startup

Use `Open-ModelViewer.ps1` to launch the viewer. It selects Godot 4.8 when available and passes an explicit log file. In the December 29 startup test, Godot 4.6.3 exited with 0xC0000005 after failing to open the default log. With an explicit writable log, both 4.6.3 and 4.8 ran for 120 graphical frames with the same GLB argument and exited successfully. Prefer 4.8 for this viewer because 4.6.3 also logged shader initialization errors during that run.

Arcade armor entries 02 through 04 have front-facing 2D reference sheets in A-pose. The 03 and 04 sheets were decoded at 1024 x 1536 and visually checked for distinct helmet silhouettes and full framing. The source portraits and reference hashes are recorded in work/tripo-agents/reference-audit/arcade-coverage-current/full-body. The lower-body designs are extrapolated from the portraits.

Arcade armor entries 05 through 07 add three full-body references. The 1024 x 1536 PNGs decoded successfully. The review sheet pairs each reference with its portrait and shows distinct cyan visor, open-face helmet and amber visor designs. See power_armor_05-07-review.jpg and the individual hash records in the full-body directory.

Arcade armor entries 08 through 10 add three full-body A-pose references. All three PNGs decoded at 1024 x 1536. The review sheet pairs each with its source portrait and shows distinct gray/yellow, orange/cyan, and green armor cues. See power_armor_08-10-review.jpg and the individual hash records in the full-body directory.

Arcade armor entries 11 through 13 add three full-body A-pose references. All three PNGs decoded at 1024 x 1536. The review sheet shows the exposed bald head, amber visor and open blue-gray helmet alongside the corresponding Arcade portraits. See power_armor_11-13-review.jpg and the individual hash records in the full-body directory.

Arcade armor entries 14 through 17 add four full-body A-pose references. All four PNGs decoded at 1024 x 1536. The review sheet pairs each reference with its portrait to check contrasting armor colors and visor visibility. See power_armor_14-17-review.jpg and the individual hash records in the full-body directory.

Arcade armor entries 18 through 21 add four full-body A-pose references decoded at 1024 x 1536. The review sheet pairs each reference with its portrait to verify face visibility, helmet details and lighting colors. Lower-body parts are extrapolated. See power_armor_18-21-review.jpg and the individual hash records in the full-body directory.

Arcade armor entries 22 through 25 complete the 2D reference set for entries 02 through 25. All 24 references decoded at 1024 x 1536 and have distinct file hashes. The local full-body directory contains reference-inventory.csv pairing each reference with its original portrait and power_armor_22-25-review.jpg showing the final four comparisons. The 3D exports and native Godot checks for these entries remain pending.

The viewer smoke test passed in Godot 4.6.3 and 4.8 using a static GLB from the E: library and the SHA-256-verified Arcade Armor 01 production alias. It checked orbit, playback, pause, seeking and retention of the loaded model after an invalid path. Logs and input hashes are under work/arcade-armor-viewer-smoke. Both runs reported a Windows certificate-store warning and exited successfully.

The current Arcade review inventory was rechecked with Godot 4.8. All 100 source hashes matched. The tactical loader resolved 100 exact aliases with animation and selected all 900 expected action clips. No mesh was missing the actor lighting layer. See work/arcade-100-runtime-import/recheck for the input hashes and native test log.

Godot 4.8 rechecked the 31 production aliases explicitly mapped to the audited Arcade portraits. All 31 files matched their recorded production hashes and loaded by exact alias. The tactical loader selected 279 expected action clips, with no meshes missing the actor lighting layer. See work/arcade-100-runtime-import/production-recheck. The test did not simulate portrait selection or role-dependent fallback.

The Python combat handoff resolved the expected explicit alias in 500 cases across 100 Arcade portraits and five roles. The check injected each portrait path at the resolver boundary. The combat bridge suite passed all 31 tests and 13 subtests after rerunning with access to Windows temporary directories. See work/arcade-100-runtime-import/portrait-resolution.

Godot 4.8 passed the cycle test on all 27 Arcade Tripo production agent aliases using hash-verified input copies. The test sampled 5,508 poses across 324 clips and checked finite transforms, movement in non-idle clips and finite transforms on available Equipment nodes. The four legacy aliases have a different clip inventory. See work/arcade-100-runtime-import/production-cycles.

The four legacy production aliases passed the same sampling checks on their own animation inventories. Godot 4.8 tested 37 clips and 629 poses, completing sampled cycle coverage for all 31 explicit production aliases. The legacy run found 12 Equipment nodes on Samurai and none on the other three. See work/arcade-100-runtime-import/legacy-cycles for the exact input hashes and clip results.

A rendered Convoy Crossing deployment loaded the four legacy production aliases and captured the group and individual actors in Godot 4.8. The overlapping-unit picking assertion failed in the standard capture script despite its final pass marker. A local visual-only copy omitted the picking check and produced the inspected screenshots. See work/arcade-100-runtime-import/legacy-tactical-visual.

The overlapping-unit capture check now uses Defend while testing picking, then restores the selected action. In Move, the same click targets a highlighted destination by design. Godot 4.8 passed the depth-picking assertions and loaded all four exact legacy aliases on Convoy Crossing. See work/arcade-100-runtime-import/legacy-tactical-visual/picking/final/run.log.

Godot 4.8 rendered Walk, CoverStudy, Shoot and Melee at 40 percent of each clip for all four legacy production agents on Convoy Crossing. All 16 expected clip selections passed. The tactical framing shows the action silhouettes. Finger and grip contact need closer views. See work/arcade-100-runtime-import/legacy-tactical-visual/actions.

The exact production Samurai GLB was rendered in the viewer at nine times per Shoot and Melee clip from two right-hand views. The close-ups show apparent finger overlap in Shoot and a pistol-shaped object beside the katana grip in Melee under viewer visibility settings. Verify active props in the tactical scene before attributing the latter to the model. See work/arcade-100-runtime-import/legacy-tactical-visual/samurai-grip.

On Convoy Crossing, the exact production Samurai showed nine named pistol parts during Shoot and hid all nine during Melee. The katana showed only during Melee. The carbine and knife were hidden in both sampled poses. All 24 named-prop observations matched the expected visibility at 40 percent of each clip. See work/arcade-100-runtime-import/legacy-tactical-visual/samurai-grip/mission.

The first production Tripo squad rendered on Convoy Crossing in Godot 4.8. Cyber Doc, Veteran Inquisitor, Heavy Breacher and Psi loaded by exact alias and passed Walk, CoverStudy, Shoot and Melee selection. All 16 tactical PNGs decoded at 1920 x 1080. The comparison and exact input hashes are under work/arcade-100-runtime-import/tripo-tactical-visual/batch-01.

All 27 Arcade Tripo production aliases now have Convoy Crossing captures in Godot 4.8. Seven groups passed depth picking and produced 108 decoded tactical captures of Walk, CoverStudy, Shoot and Melee at 40 percent of each clip. See work/arcade-100-runtime-import/tripo-tactical-visual/capture-index.csv and the per-group comparison sheets. Hand contacts and role-specific effects require separate checks.

Godot 4.8 rechecked the current production aliases for Neon Blade, Street Medic and Psi Doctor on Convoy Crossing. Katana Slash and Mind Spike each dealt seven damage. First Aid restored two HP and cleared bleeding. All three actions cost one AP, played their intended non-looping clip and returned to Idle. The katana and medical case were visible during their respective actions and hidden on return. See work/arcade-100-runtime-import/named-comparison/current-role-actions.

Godot 4.8 captured 54 hand close-ups on the same three production GLBs across their role clips. Neon Blade's katana handle follows the glove, Street Medic's case follows the right hand with fingers partly open in some views, and Psi Doctor's left hand opens and curls through the gesture. These visual observations do not measure hand-to-prop contact. See work/arcade-100-runtime-import/named-comparison/current-role-actions/grips/review.jpg.

On the exact production Neon Blade GLB, the closest sampled vertices of the five finger groups were 0.013 to 0.278 mm from the katana handle, depending on the finger. No sampled finger vertex was inside the closed guard across 49 poses. Handle distances are unsigned and do not rule out handle intersections. See work/arcade-100-runtime-import/named-comparison/current-role-actions/grips/contact.

On the exact production GLBs, Neon Blade's katana fittings crossed right-hand-weighted faces in 41 of 41 samples. No blade edge crossed the body in this assay. Street Medic's case handle crossed body faces in nine of nine sampled poses, including faces outside the hand region at 0, 87.5 and 100 percent. The latch also crossed outside the hand region at 87.5 percent. See the logs under work/arcade-100-runtime-import/named-comparison/current-role-actions/grips/contact.

Street Medic's production case intersections outside the carrying-hand region all hit faces dominated by the right thigh bone in the 41-pose audit. The handle hit in 13 poses, latch in four, lid in 13 and case body in 18. The check used the first primitive of each named part and omitted the latch rings. See the medic-regions log in the production grip contact evidence.

Street Medic's production latch rings also crossed right-thigh-weighted faces outside the carrying-hand region in four of 41 sampled poses (104 edge intersections). The five named case parts now have local baseline logs for the adaptation pass.

The production attachment inventory verified the hashes of all 27 Arcade Tripo agent GLBs. Ten contain named Equipment nodes, with 73 of 91 nodes descending from a hand bone in glTF. The other 17 have no matching node name. See work/arcade-100-runtime-import/production-attachments for the per-alias inventory.

Godot 4.8 resolved all 91 named Equipment nodes under BoneAttachment3D through the tactical loader. The resolved bones were right hand (72), left hand (one) and hips (18). All 27 exact aliases loaded and selected 243 action clips. See work/arcade-100-runtime-import/production-attachments/native.csv and native.log.

The tactical loader recorded 819 distinct visibility states across 91 named Equipment nodes and nine actions. Heal and melee nodes were visible only during their corresponding sampled actions. These states were sampled at clip selection in Godot 4.8. See work/arcade-100-runtime-import/production-attachments/visibility.csv.

After a forced return to Idle from 90 percent of Shoot, Melee and MedicalAid, all 273 equipment visibility states matched the initial Idle state. Godot 4.8 loaded all 27 aliases and selected all 243 expected clips. This headless check does not exercise the combat timer. See work/arcade-100-runtime-import/production-attachments/transitions.csv.

On Convoy Crossing in Godot 4.8, the exact production Chrome Medic used First Aid for two HP and cleared bleeding. Hooded Psion dealt seven damage with Mind Spike. Both spent one AP and returned automatically to Idle. Chrome Medic showed and then hid the medical kit. See work/arcade-100-runtime-import/extra-role-actions.

On Convoy Crossing, Veteran Inquisitor, Red Enforcer, Yellow Strike and Redline Runner passed Pistol Shot with their exact production models in Godot 4.8. Each shot spent one AP and dealt four damage. The drawn equipment appeared during Shoot and hid on automatic return to Idle. See work/arcade-100-runtime-import/production-attachments/mission-fire.

The remaining three production Arcade Tripo aliases with drawn pistol nodes also passed Pistol Shot on Convoy Crossing. Psi, Samurai and Twin Blade Adept spent one AP and dealt four damage each. Their pistols showed in Shoot and hid at automatic Idle. Coverage is seven of seven aliases in the named drawn-pistol inventory. See work/arcade-100-runtime-import/production-attachments/mission-fire/remaining.

Six more production Tripo aliases with named melee equipment passed Katana Slash on Convoy Crossing in Godot 4.8. Each spent one AP and dealt seven damage. All sampled melee props appeared during the action and hid on automatic Idle. With Neon Blade, the named melee inventory now has seven of seven mission checks. See work/arcade-100-runtime-import/production-attachments/mission-melee.

Godot 4.8 captured 36 right-hand close-ups across six exact production melee models. The comparison shows visibly open grips in several Samurai, Redline Runner and Twin Blade Adept views. Red Enforcer's fingers appear more closed around the handle. The images do not measure contact and cover only the right hand. See work/arcade-100-runtime-import/production-attachments/mission-melee/grips/review.jpg.

The production Twin Blade Adept left-hand review added six Godot views and measured the five finger groups against the left katana grip. The nearest index sample was 8.665 mm from the handle, the largest finger gap. No sampled finger vertex was inside the closed guard. Handle distances are unsigned. See work/arcade-100-runtime-import/production-attachments/mission-melee/grips/twin-left.

Both Twin Blade Adept production grips now have matching 49-pose audits. The closest right index sample was 7.352 mm from its handle, compared with 8.665 mm on the left. Both index gaps are larger than the other finger gaps on their respective hands. No sampled finger vertex was inside either closed guard. See the twin-left and twin-right grip evidence.

All seven production Tripo pistol aliases now have 42 viewer close-ups across three Shoot phases and two angles. The comparison shows open or displaced fingers in several poses, notably on Redline Runner and Twin Blade Adept. Psi's handle is partially cropped. See work/arcade-100-runtime-import/production-attachments/mission-fire/grips/review.jpg.

The seven production pistol models were sampled at nine Shoot phases for unsigned distances to the EquipmentDrawn_Pistol frame mesh. Twin Blade Adept's four non-thumb groups remained 32.93 to 42.42 mm from the frame, and Veteran Inquisitor's little finger reached only 45.79 mm. Two other aliases had no majority-weight little-finger vertex group. See the per-agent distances.csv files under mission-fire/grips.

All 63 sampled Shoot poses across the seven production pistol models had frame-edge intersections with hand-weighted faces. None hit faces outside the hand region. Peak counts ranged from 30 to 180 per pose. The check covered the most-indexed primitive of the pistol frame. See work/arcade-100-runtime-import/production-attachments/mission-fire/grips/summary.csv.

Godot 4.8 sampled all 12 expected clips on each of the 100 hash-verified Arcade review GLBs. The test passed 1,200 clips and 20,400 poses with finite bone and attachment transforms and motion in non-idle clips. See work/arcade-100-runtime-import/review-cycles for exact model paths and results.

The first four Arcade review agents loaded by exact alias on Convoy Crossing and produced 16 action captures in Godot 4.8. The initial isolated catalogue lacked the deployment VTOL and enemy grunt. Restoring those production dependencies let the original capture script pass, including depth picking. See work/arcade-100-runtime-import/review-tactical/batch-01.

Three more Arcade review squads loaded by exact alias on Convoy Crossing. Agents 05 through 16 produced 48 decoded action frames at 1920 x 1080 in Godot 4.8. The review set now has tactical captures for 16 of 100 agents. See work/arcade-100-runtime-import/review-tactical/batch-02-04-review.jpg.

Arcade review agents 17 through 40 loaded by exact alias on Convoy Crossing and produced 96 decoded action frames across six squads. The review set now has 160 tactical captures for 40 of 100 agents. See work/arcade-100-runtime-import/review-tactical/batch-05-10-review.jpg.

The next six Arcade review squads covered male entries 41 through 50 and female entries 01 through 14. They loaded by exact alias and produced 96 decoded action frames on Convoy Crossing in Godot 4.8. Coverage reached 64 of 100 review agents with 256 tactical captures. See work/arcade-100-runtime-import/review-tactical/batch-11-16-review.jpg.

All 100 Arcade review agents now have Convoy Crossing captures. The audit verified 100 distinct exact aliases, 25 depth-picking passes, and 400 decoded 1920 x 1080 frames for Walk, CoverStudy, Shoot and Melee at 40 percent of each clip. See work/arcade-100-runtime-import/review-tactical/capture-index.csv and batch-17-25-review.jpg.

The local Arcade playable-model evidence register joins 125 entries by ID and hash. It links the 100 humanoid review GLBs to their sampled cycles and tactical captures, records the Armor 01 production alias and identifies the 24 armor references still awaiting export. Artistic acceptance remains unverified. See work/arcade-100-runtime-import/arcade-agent-evidence.csv.

The 100 exact Arcade review models now have two Idle views paired with their source portraits in ten comparison sheets. The first ten were inspected. The red collar on entry 05 and red hair and violet accents on 09 remain readable; the cyan lighting around entry 07 is muted on the gray model. See work/arcade-100-runtime-import/portrait-visual-audit/idle.

All ten portrait comparison sheets were visually inspected. Twelve follow-up observations are indexed, including the obscured face on male entry 42 and weapons or medical cases visible in viewer Idle on several entries. Those prop observations need to be checked against tactical visibility on the exact review GLBs. See the observations.csv beside the comparison sheets.

The tactical loader resolved all eight review GLBs flagged for viewer Idle equipment. Seven named blades and two medical cases were hidden in Idle and visible only in their corresponding sampled action. All 81 visibility observations matched in Godot 4.8. See work/arcade-100-runtime-import/portrait-visual-audit/tactical-props.

Ten close-up Idle views document five flagged review models. Male 42 retains his glasses and collar, with the head angled downward. Male 15 has orange hair where the portrait shows dark hair. See work/arcade-100-runtime-import/portrait-visual-audit/head-review/review.jpg.

On review agent 42, the head bone's local up axis was about 25 degrees from vertical in Idle and nearly vertical in Walk. Sampled CoverStudy and Shoot poses had different angles. See the 16 captures and pose log under work/arcade-100-runtime-import/portrait-visual-audit/head-review/pose-42.

All 100 review agents showed a head-up-axis angle more than 15 degrees larger in Idle than in Walk at both sampled times. Godot 4.8 also passed all 1,200 clip checks. See work/arcade-100-runtime-import/review-cycles/head-orientation/angles.csv.

The same Idle versus Walk head-angle difference was measured on all 27 exact production Tripo models. The Idle angle exceeded Walk by more than 15 degrees at both sampled times. Godot 4.8 passed all 324 clip checks. See work/arcade-100-runtime-import/production-cycles/head-orientation/angles.csv.

The head and neck rotation track audit covers Idle and Walk across 127 hash-verified review and production GLBs. The largest identical Idle Head track groups cover 41 of 100 review agents and 10 of 27 production aliases. Different hashes can still produce equivalent poses. See head-track-hashes.csv in the review-cycles/head-orientation evidence directory.

Joining Idle angles with Head and Neck track hashes produced 42 distinct track pairs across 127 review and production GLBs. Six pairs occur in both inventories. Within each pair, the measured angles differed by less than 0.01 degrees at the two sampled times. The per-group examples are in idle-track-coverage.csv under the head-orientation evidence directory.

A filename audit found no GLB named for Arcade armor entries 02 through 25 among 198 runtime and 4,304 agent review paths. The preserved library path was absent. This does not identify exports stored under unrelated filenames. See work/arcade-100-runtime-import/armor-export-recheck/run.log.

The 198 GLBs in the local downloads-import library were checked for Arcade armor IDs in their JSON metadata. No match for armor entries 02 through 25 was found. Generic filenames and metadata still require provenance or visual comparison. See armor-export-recheck/download-metadata.csv.

Joining the download transfer hashes with the catalogue and review provenance registers matched 34 of 198 paths to at least one known ID. The other 164 remain unresolved, and none matched armor entries 02 through 25. This join used recorded transfer hashes. See armor-export-recheck/provenance.csv.

The 24 smallest unresolved downloads loaded in Godot 4.8 and produced 48 views. The sheet shows humanoid silhouettes without visible textures and no confirmed match to Arcade armor entries 02 through 25. See armor-export-recheck/visual-01/review.jpg and its path index.

Of the 164 unresolved downloads, 91 declare a base-color texture. The 73 without that declaration include the 24 already rendered. The triage file records image, skin and animation counts to support comparison with the missing Arcade armor exports. See armor-export-recheck/texture-triage.csv.

The first 24 textured unresolved downloads produced two Godot views each. Several armored silhouettes warrant closer comparison, but none has confirmed Arcade armor provenance. The run logged 20 invalid-tangent messages. See armor-export-recheck/visual-02/review.jpg and its path index.

The three armored leads from visual-02 shared no exact vertex position buffer with any of 284 production actor GLBs. Retopology or encoding differences can prevent a match. See visual-02/geometry-scan.log.

The second textured download group yielded 48 Godot views for 24 GLBs. Four armored silhouettes warrant comparison against the Arcade references. No exact armor identity was established, and the log contains 23 invalid-tangent messages. See armor-export-recheck/visual-03/review.jpg.

The third textured download group yielded 48 Godot views for 24 GLBs. Five armored silhouettes are flagged for comparison, with no confirmed Arcade armor identity. The log contains 24 invalid-tangent messages. See armor-export-recheck/visual-04/review.jpg.

Arcade Armor 02 was generated, retopologized and rigged in Tripo for 140 credits total. The 2K GLB imported in Godot 4.8 with one skinned mesh and 25,929 triangles. The export contains no animation clips. See work/tripo-agents/power-armor-02 for the hash, native import log and screenshot.

Arcade Armor 02 now has twelve CyberCity clips transferred from the Rigify action library. Godot 4.8 loaded all twelve and rendered 108 samples. See work/tripo-agents/power-armor-02 for the animated GLB and native logs.

Arcade Armor 02 was inspected across 30 animation poses. The isolated tactical import loaded the exact candidate and selected seven armor actions, but failed the firing socket requirement. See work/tripo-agents/power-armor-02/sequence/review.jpg and tactical/run.log.

The Arcade Armor 02 review GLB now carries the existing Vanguard long prop and WeaponMuzzle on its right hand. Godot 4.8 resolved the socket and all seven tactical action mappings. Mission aim and grip alignment remain to be checked. See work/tripo-agents/power-armor-02/tactical/equipped.log.

The equipped Arcade Armor 02 candidate walked two cells for two AP and fired Rifle Burst for seven damage at one AP on Convoy Crossing in Godot 4.8. The shot trace was visible. The test handoff used a fallback HUD portrait and does not verify hand contact. See work/tripo-agents/power-armor-02/mission.

### Vérification en mission de l’armure 02

La mission Convoy Crossing a chargé le GLB équipé et affiché le portrait Arcade `power_armor_02.png`. Walk coûte 2 PA et Rifle Burst coûte 1 PA pour 7 dégâts dans cet essai. Les captures locales `work/tripo-agents/power-armor-02/grip/review.jpg` couvrent trois instants de Shoot vus sous deux angles. La prise de la main d’appui et des pouces reste à valider avant intégration.

The support-hand IK trial passed the native Convoy Crossing check in Godot 4.8. Walk covered two tiles for 2 AP, Rifle Burst played Shoot and dealt 7 damage for 1 AP, and Servo Punch played Melee and dealt 9 damage for 1 AP. The tested GLB remained under an isolated alias with matching SHA-256. Review captures cover three phases per clip from two angles. Thumb contact remains unverified. Evidence is under `work/tripo-agents/power-armor-02/grip`.

The thumb review captured both hands in Shoot and Melee at three phases and two angles in Godot 4.8. Each thumb has weighted geometry on its three articulated joints. The terminal joints have no mesh weights. The melee views show a closed fist where visible. The shooting views still show an incomplete support-hand wrap around the fore-end. See `work/tripo-agents/power-armor-02/grip/thumbs/review.jpg`.

A separate Shoot trial rolled the left wrist by up to 43 degrees while preserving the endpoint poses. Six Godot 4.8 views still show a gap between the support fingers and the fore-end, so the trial was set aside. The before/after sheet is in `work/tripo-agents/power-armor-02/grip/wrist/review.jpg`.

Two revised fore-end targets were rendered under Godot 4.8. The more advanced target brings the fingers closer to the prop, with a residual wrist error of 21 to 36 mm. The intermediate target reduces that residual to 6 to 21 mm across the same three phases. Captures and fit logs are under `work/tripo-agents/power-armor-02/grip/contact` and `contact-mid`.

The intermediate fore-end target passed Convoy Crossing in Godot 4.8 using the exact candidate under an isolated alias. Walk covered two tiles for 2 AP, Rifle Burst dealt 7 damage for 1 AP, and Servo Punch dealt 9 damage for 1 AP. The comparison shows the support fingers close to the fore-end, with thumb contact obscured in some views. See `work/tripo-agents/power-armor-02/grip/contact-mid`.

Six oblique close-ups of the intermediate grip reveal that the left thumb does not fully close around the fore-end. The candidate remains available for tactical review under its isolated alias. See `work/tripo-agents/power-armor-02/grip/contact-mid/oblique/review.jpg`.

A nine-phase edge intersection audit over two rifle primitives measured 532 and 110 crossings with the left hand for the initial IK trial, compared with 676 and 276 for the intermediate target. Thumb-region crossings increased from zero to eight on one phase. The initial IK trial is the basis for further tuning. The counts measure crossings, without penetration depth. Evidence is under `work/tripo-agents/power-armor-02/grip/contact-audit`.

Across nine Shoot phases, all eleven rifle primitives produced zero edge crossings outside the hand-weighted faces for both IK trials. Finger-region crossings remain subject to adjustment. See `work/tripo-agents/power-armor-02/grip/contact-audit/body.log`.

The two exact armor 02 IK candidates passed the Godot 4.8 catalogue cycle test with 24 clips and 408 sampled poses. Skeleton and attachment transforms were finite. The test evidence and the candidate hashes are under `work/tripo-agents/power-armor-02/grip/full-cycle`.

Godot 4.8 loaded the three archived Tripo deliveries (Street Medic, Neon Blade, Psi Doctor) and their three tactical counterparts (F21, F20, F43). Each had one skeleton, one bound mesh and all twelve expected clips. Nine samples per clip yielded 648 finite poses across the six files. Input checksums and test evidence are under `work/tripo-agents/reference-audit/named-originals-current`.

Two-angle Godot captures of the six exact files show consistent character silhouettes and palettes within each pair. The tactical Street Medic adds the green medical kit and the tactical Neon Blade adds the cyan blade. The Psi Doctor pair appears consistent across both views. The sheet is under `work/tripo-agents/reference-audit/named-originals-current/visual/review.jpg`.

The three tactical candidates from the six-file comparison passed their role actions in Godot 4.8 on Convoy Crossing. Katana Slash and Mind Spike dealt 7 damage each. First Aid restored 2 HP and cleared bleeding. Each consumed 1 AP and returned to Idle. The mission test checks mounted equipment visibility for the blade and kit. Logs and captures are under `work/tripo-agents/reference-audit/named-originals-current/mission`.

The pending Arcade armor batch has 23 unique references (03 through 25), each with a matching source checksum and a decodable PNG. At the observed armor 02 rates, one generation, retopology and rig pass per model would total 3,220 Tripo credits. The checked queue is under `work/tripo-agents/reference-audit/armor-generation-queue`.

### Arcade Power Armor 03

Tripo job `3c62fa78-1811-4f21-9cf8-a871776d517a` completed H3.5 generation with 1,333,394 triangle faces and then quad retopology with a 10,000 polygon target. The visual check against the loaded full-body reference covered the open helmet, cyan plates and warm accents. Mixamo humanoid rigging remains in progress in Tripo. The observed balance moved from 14,796 to 14,656 credits across the three operations. GLB export and Godot checks are pending.

The agent production inventory contains 127 identities: 100 Arcade humanoids, 25 Arcade armor entries, and the separate Aegis and Heavy variants. The 28 catalogue aliases linked to Arcade entries count once. All 127 reference paths were checked. See `work/tripo-agents/reference-audit/agent-identities.csv`.

The production inventory has 398 distinct entries across four families: 127 agents, 127 non-robotic enemies, 83 robots, and 61 vehicles. The robot scope includes 45 Arcade recruits and 38 combat catalogue identities. The vehicle scope includes 21 ground vehicles, 20 active aircraft, and 20 aircraft wreck variants. The joined inventory and reference-path checks are under `work/tripo-agents/reference-audit/production-catalogue.csv`.

Armor 03 finished Mixamo rigging at 14,363 reported quad faces and 12,879 vertices. A 2K GLB export with the skeleton enabled was submitted and remains in Tripo's export queue. The credit balance stayed at 14,656.

The armor 03 export downloaded successfully. The archived 7,687,012-byte GLB matches the downloaded file by SHA-256. Godot 4.8 loaded one skinned mesh with 25,381 triangles and zero authored clips. The native capture and log are under `work/tripo-agents/power-armor-03`.

The source archive check matched recorded SHA-256 values for 105 of 127 agent identities. The remaining 22 have no recorded Tripo export in the joined manifests. These counts track source availability. See `work/tripo-agents/reference-audit/agent-generation-provenance.csv`.

Chrome DevTools MCP uploaded the checked Arcade references for Armor 04 and Armor 05. Armor 04 finished generation and entered the quad retopology queue. Armor 05 generation is active in a separate tab. Both retain Tripo's Partage uniquement setting. The observed balance is 14,476 credits after 120 credits for Armor 04 and 60 for Armor 05. Rigging and exports are pending.

Armor 04 completed quad retopology and Mixamo rigging. The 2K GLB export with the skeleton is pending download. Armor 05 completed generation and quad retopology, and its Mixamo rig is active. The observed balance is 14,376 credits after 140 credits per model.

Armor 04 and Armor 05 downloaded as 2K GLBs with Mixamo skeletons. The archived copies match the download hashes. Both passed Godot 4.8 import with one skinned mesh and zero clips, at 24,496 and 23,998 triangles respectively. Armor 06 generation is active. The observed balance is 14,316 credits.

Armor 06 and Armor 07 completed H3.5 generation and entered quad retopology with a 10,000 polygon target. Both remain in Tripo's Partage uniquement mode. The observed balance is 14,136 credits after 120 credits per model. The two rigs and GLB exports are pending.

Armor 08 generation is active in Tripo with the verified reference and Partage uniquement. Armor 06 and Armor 07 retopology jobs remain active at the latest observation. The balance is 14,076 credits.

Armor 06 completed Mixamo rigging and its 2K GLB export with the skeleton is pending download. The Armor 07 quad retopology remains at 99 percent. Armor 08 finished generation and entered quad retopology. The observed balance is 13,996 credits.

Armor 06 passed Godot 4.8 native import from its exact archived Tripo GLB, with one skinned mesh and 26,114 triangles. Armor 07 remains in quad retopology. Armor 08 entered Mixamo rigging, and Armor 09 generation is active. The observed balance is 13,916 credits.

Armor 08 passed Godot 4.8 import of the exact 2K Tripo GLB, with one skinned mesh and 24,169 triangles. Armor 07 remains in retopology and Armor 09 generation reached 99 percent. Armor 10 generation was submitted. The observed balance is 13,856 credits.

Armor 07 finished retopology and Mixamo rigging. Its exact archived Tripo GLB passed Godot 4.8 import with one skinned mesh and 23,734 triangles. Armor 09 through 11 completed generation and entered quad retopology. The observed balance is 13,596 credits.

Armor 09 and Armor 10 completed Mixamo rigging and their 2K GLB exports with skeletons are active. Armor 11 entered Mixamo rigging and Armor 12 generation is active. The observed balance is 13,476 credits.

Armor 09, 10 and 11 passed Godot 4.8 import of their exact 2K Tripo exports. Each has one skinned mesh and no clips. Triangle counts are 24,768, 23,874 and 23,507. Armor 12 entered quad retopology and Armor 13 generation is active. The observed balance is 13,356 credits.

Armor 12 completed quad retopology and entered humanoid Mixamo rigging. Armor 13 generation is still active and Armor 14 generation was submitted with its verified reference in Partage uniquement. The observed balance is 13,276 credits.

Armor 12 completed Mixamo rigging and its 2K GLB export with the skeleton is active. Armor 13 and 14 entered quad retopology. Armor 15 generation was submitted with its verified reference in Partage uniquement. The observed balance is 13,096 credits.

Armor 12 passed Godot 4.8 import of the exact 2K Tripo export with one skinned mesh and 24,791 triangles. Armor 13 completed retopology and Tripo requested a pose review before humanoid auto-rigging. Armor 14 started its rigged GLB export, Armor 15 entered retopology, and Armor 16 generation is active. The observed balance is 12,956 credits.

Armor 14 passed Godot 4.8 import of its exact 2K Tripo export with one skinned mesh and 24,635 triangles. Armor 13 and 15 have humanoid pose warnings before rigging. Armor 16 is in quad retopology and Armor 17 generation is active. The observed balance is 12,836 credits.

Armor 16 completed Mixamo and its 2K GLB export with the skeleton is active. Armor 17 entered quad retopology and Armor 18 generation was submitted. Armor 13 and 15 retain pending pose checks. The observed balance is 12,696 credits.

Armor 16 passed Godot 4.8 import of the exact 2K Tripo export with one skinned mesh and 24,227 triangles. Armor 19 generation was submitted. Armor 13's checked reference is loaded in the Tripo T-pose form, with image generation pending. The observed balance is 12,636 credits.

Armor 17 retopology remains active. Armor 18 and 19 completed generation and entered quad retopology. Armor 20 generation was submitted with the verified reference in Partage uniquement. The observed balance is 12,456 credits.

Armor 17 completed its Mixamo rig and started a 2K GLB export with the skeleton. Armor 18 and 19 completed retopology and require pose review before rigging. Armor 20 completed generation and is in quad retopology. The observed balance is 12,376 credits.

Armor 17 passed Godot 4.8 import of the exact 2K Tripo export with one skinned mesh and 23,849 triangles. Armor 20 entered Mixamo rigging and Armor 21 generation was submitted. The observed balance is 12,296 credits.

Armor 22 generation is active in Tripo with the verified reference and Partage uniquement. Armor 20 rigging and Armor 21 generation remain queued. The observed balance is 12,236 credits.

Armor 20 completed its Mixamo rig and submitted a skeleton-enabled 2K GLB export. Armor 21 generation remains active. Armor 22 entered quad retopology and Armor 23 generation was submitted. The observed balance is 12,116 credits.

Armor 20 passed Godot 4.8 import of the exact 2K Tripo export with one skinned mesh and 23,887 triangles. Armor 21 entered quad retopology and Armor 22 entered Mixamo rigging. Armor 23 and 24 generation jobs are active. The observed balance is 11,976 credits.

Armor 24 completed H3.5 generation and entered quad retopology. Armor 25 generation was submitted with its verified reference in Partage uniquement, bringing all Arcade armor variants 02 through 25 to at least a submitted generation. The observed balance is 11,856 credits. Rigs, exports and runtime checks remain open for the outstanding models.

Armor 22 completed Mixamo and started a skeleton-enabled 2K GLB export. Armor 23 and 25 completed generation and entered quad retopology. All Arcade armor variants 02 through 25 now have a completed generation. The observed balance is 11,736 credits.

Armor 22 passed Godot 4.8 native import of its exact 2K Tripo GLB, with one skinned mesh and 25,305 triangles. Armor 21, 23 and 25 submitted their 2K GLB exports with skeletons. Armor 24 entered Mixamo rigging. The observed balance is 11,656 credits.

Armors 21, 24 and 25 passed native Godot 4.8 import of their exact Tripo 2K GLBs, each with one skinned mesh and no embedded clips. Triangle counts are 25,268, 24,334 and 24,379 respectively. Armor 23 still shows Exportation in Tripo. A revised T-pose reference is ready for Armor 13. The observed balance remains 11,656 credits.

Armor 13 entered H3.5 generation with the revised T-pose reference in Partage uniquement. Tripo reported job 16b577a6-4843-4e8b-bac8-7f9d3fd15b3d at 2 percent. The observed balance is 11,596 credits.

Armor 23 passed native Godot 4.8 import of the archived Tripo GLB, with one skinned mesh, 24,862 triangles and zero embedded clips.

Armor 13 completed generation from the revised T-pose reference and entered quad retopology with a target of 10,000 faces.

Armor 13 completed quad retopology with 14,565 faces and 12,702 vertices. Tripo accepted the humanoid Mixamo rig on the corrected model. The observed balance is 11,516 credits.

Armor 13 passed native Godot 4.8 import of the exact 2K Tripo export from the corrected T-pose reference. It has one skinned mesh, 24,819 triangles and zero embedded clips.

Armor 15 entered H3.5 generation in Partage uniquement using a revised T-pose reference that preserves its teal armor and amber visor. The observed balance is 11,456 credits.

Armor 15 completed generation from the revised T-pose reference and entered quad retopology with a target of 10,000 faces. The observed balance is 11,396 credits.

Armor 15 completed quad retopology with 14,896 faces and 13,204 vertices. Tripo accepted the humanoid Mixamo rig and queued it. The observed balance is 11,376 credits.

Armor 15 passed native Godot 4.8 import of the exact 2K Tripo export from the corrected T-pose reference. It has one skinned mesh, 25,684 triangles and zero embedded clips.

Armor 18 entered H3.5 generation in Partage uniquement using a revised T-pose reference that preserves its open helmet, face and ivory armor with orange accents. The observed balance is 11,316 credits.

Armor 18 completed corrected T-pose generation and entered quad retopology with a target of 10,000 faces. Armor 19 entered H3.5 generation in Partage uniquement from its revised T-pose reference. The observed balance is 11,196 credits.

Armor 18 passed native Godot 4.8 import of its exact 2K Tripo GLB, with one skinned mesh, 24,502 triangles and zero embedded clips. Armor 19 completed generation and entered quad retopology with a target of 10,000 faces. The observed balance is 11,116 credits.

Armor 19 passed native Godot 4.8 import of its exact 2K Tripo GLB, with one skinned mesh, 25,049 triangles and zero embedded clips. The observed balance is 11,096 credits.

The current provenance audit matched all 127 agent source archives to their recorded SHA-256 hashes and found native import evidence for all 24 Arcade armor exports numbered 02 through 25. Motion and tactical visual review remain open.

Armor 03, 04 and 05 each imported and passed the native Godot 4.8 test for all twelve transferred CyberCity clips. The per-clip captures support pose review. Equipment attachments and tactical motion review remain open.

Armor 06 through 25 passed the native Godot 4.8 test for all twelve transferred clips per GLB. The review now has twelve captured poses for each armor numbered 03 through 25. Equipment attachments and tactical motion review remain open.

Armor 03 passed the Convoy Crossing review scenario with its mounted rifle and native muzzle socket, using Walk and Shoot. The capture shows the muzzle flash. Close-range grip and the exact Arcade HUD portrait remain open.

Armor 03 left-hand Shoot IK reduced the maximum sampled wrist-target error from 61.9 mm to 2.0 mm. Godot 4.8 passed all twelve clips on the trial GLB. Finger contacts and tactical review of this exact GLB remain open.

Armor 03 left-hand IK passed Walk and Shoot in Convoy Crossing, but the nine-phase rifle geometry audit found more crossings than the original mount. The IK trial remains under review.

Armor 03 wrist-target sweeps evaluated eight placements across nine Shoot phases. The lowest trial count was 736 hand crossings and zero body crossings. The original mount remains the tactical review candidate.

Armor 03 wrist-roll trials isolated the left and right hand crossings across nine Shoot phases. The best roll reduced the adjusted left-hand count from 322 to 266. The original mount measured 250 left-hand and 414 right-hand crossings. The right-hand mount requires review.

Armor 03 rifle mount review tested twelve local translations of the rifle and muzzle together. The best sampled placement reduced hand crossings from 664 to 268 with zero body crossings. Godot rendered six close views. Tactical validation of the exact candidate remains open.

Armor 03 revised rifle mount passed the native muzzle and seven-action checks and the Convoy Crossing Walk and Shoot scenario with the exact audited GLB. Fine finger contact and the exact Arcade HUD portrait remain open.

Armor 04 through 08 each passed the native muzzle and seven-action checks and the Convoy Crossing Walk and Shoot scenario with the selected rifle mount. Per-model geometry audits found fewer sampled hand crossings and zero body crossings. Fine finger contact remains open.

Armor 09 through 13 each passed the native muzzle and seven-action checks and the Convoy Crossing Walk and Shoot scenario with the selected rifle mount. The per-model audits measured fewer total hand crossings and zero body crossings. Fine finger contact remains open.

Armor 14 through 25 passed native muzzle and seven-action checks and the Convoy Crossing Walk and Shoot scenario. The selected mounts reduced sampled hand crossings on all twelve models. Armor 15 and 18 retain body crossings and need another fit pass.

Armor 15 and 18 candidates with a 36 mm local X offset had zero sampled rifle crossings and passed the portable checks and Convoy Crossing mission. The supporting hand contact still needs visual and distance checks.

Palm-to-rifle measurements show that the 36 mm offset on Armor 15 and 18 increases palm clearance at the middle of Shoot. The candidates remain trials. Armor 23 also needs a left-hand support adjustment.

Armor 23 support-arm IK reduced the minimum sampled mid-shot palm gap from 19.8 mm to 7.9 mm without adding left-hand or body crossings. Godot 4.8 passed all twelve clips and rendered six close views. Tactical review remains open.

Armor 23 with the adjusted support hand passed the Convoy Crossing Walk and Shoot scenario. Applying the same approach on Armor 15 and 18 reduced mid-shot palm clearance. Godot 4.8 passed all twelve clips on each trial.

Armor 15 and 18 support-hand trials each passed the portable checks and Convoy Crossing Walk and Shoot with matching GLB hashes. Tactical views show the muzzle flash and tracer. Fine finger contact and exact Arcade HUD portraits remain open.

Armor 15, 18 and 23 tactical review handoffs supply their exact Arcade portraits. Godot checks the loaded HUD texture against the corresponding PNG pixels in both Walk and Shoot scenarios.

Armor 03 through 25 passed 46 exact Arcade HUD portrait pixel comparisons across the Godot Walk and Shoot review missions. The review handoffs do not establish production catalogue integration.

Armor 03 through 25 passed the Servo Punch mission check in Convoy Crossing with native Melee playback, one action point spent and nine damage on every model. Visual strike contact remains open.

Armor 03 through 25 passed the mission review for Defend, Hit, return to cover, exit to Idle and the terminal Death pose. The review injects deterministic impacts to exercise presentation and saves three captures per model.

The tactical capture review covered all 23 armors in guard, hit and death poses. The HUD shows DOWNED and zero HP. The death captures retain the earlier injected damage label, and the framing does not resolve foot or ground contact.

Armor 03 through 25 passed seeded enemy phases in Convoy Crossing. Each played Hit after losing three HP under guard and returned to the next player turn. A second phase with one HP set by the test exercised the native lethal attack and Death clip.

The geometry review sampled 3,128 poses from the exact Armor 03 through 25 review GLBs. CoverStudy consistently places the lowest skinned vertex below the rest-pose baseline. Grounding in the mission and the terminal Death poses need follow-up.

Native Convoy Crossing mesh sampling confirmed that both CoverStudy and terminal Death dip below the tactical ground plane on Armor 03, 09, 19 and 24. The 272 native measurements were captured after frame rendering so the skin cache reflects the sampled pose.

Armor 03, 09, 19 and 24 grounding trials adjust the hips translation in CoverStudy and Death. All 48 clips passed Godot 4.8 validation. The terminal poses are within 0.7 mm of the tactical ground plane. Transition and visual contact review remain open.

The four grounding trials passed the seeded enemy phase with native guard, hit and death transitions on the exact corrected GLBs. The defeat panel partly covers the fall capture. Side views are needed for visible ground contact.

All 23 Armor 03 through 25 grounding candidates passed the 12-clip test. Native tactical sampling covered 782 CoverStudy and Death poses. The terminal poses are within 1 mm of the ground plane after a separate Armor 13 adjustment. Transition and side-view review remain open for the expanded batch.

All 23 grounded Arcade armor candidates passed the enemy-phase review. The owner capped Tripo robot production at 40 models across all factions and prioritized the outstanding generation queue before further adaptations.

The remaining enemy generation queue has 34 unique catalogue identifiers with decoded and hashed source illustrations. The Harpoon Gunner T-pose reference is ready. Tripo currently presents a human verification page before submission.

Tripo generation resumed in Partage uniquement. Harpoon Gunner completed generation and Cyber Jaw entered generation from its new T-pose reference. The observed balance is 10,976 credits.

Cyber Jaw completed Tripo generation. Banner Carrier entered H3.5 generation in Partage uniquement using its new T-pose reference. The banner will be attached separately. The observed balance is 10,916 credits.

Banner Carrier completed Tripo generation. Oil Mechanic entered H3.5 generation in Partage uniquement from its T-pose reference. The observed balance is 10,856 credits.

Oil Mechanic completed Tripo generation. Twin Axe entered H3.5 generation in Partage uniquement from its T-pose reference. The observed balance is 10,796 credits.

Raider Commander entered H3.5 generation in Partage uniquement. Twin Axe remained queued on its existing job. The observed balance is 10,736 credits.

Raider Commander completed Tripo generation. Raider Elite entered H3.5 generation in Partage uniquement, and Twin Axe was observed at 99 percent. The observed balance is 10,676 credits.

Twin Axe and Raider Elite completed Tripo generation. Raider Grunt entered H3.5 generation in Partage uniquement. The observed balance is 10,616 credits.

Raider Grunt completed Tripo generation. Raider Heavy entered H3.5 generation in Partage uniquement. The observed balance is 10,556 credits.

Raider Heavy completed Tripo generation. Sniper entered H3.5 generation in Partage uniquement from its gold-and-black T-pose reference. The observed balance is 10,496 credits.

Sniper completed Tripo generation. Starver Crawler entered H3.5 generation in Partage uniquement from its four-point crawling pose reference. The observed balance is 10,436 credits.

Starver Hooded Knife entered H3.5 generation in Partage uniquement. Starver Crawler remained queued on the existing job. The observed balance is 10,376 credits.

Hooded Knife completed Tripo generation. Hospital Gown entered H3.5 generation in Partage uniquement, and Crawler was observed at 99 percent. The observed balance is 10,316 credits.

Hospital Gown completed Tripo generation. Ash Burned entered H3.5 generation in Partage uniquement. Crawler remained at 99 percent. The observed balance is 10,256 credits.

Crawler and Ash Burned completed Tripo generation. Riot Armor entered H3.5 generation in Partage uniquement. The observed balance is 10,196 credits.

Riot Armor completed Tripo generation. Pack Leader entered H3.5 generation in Partage uniquement. The observed balance is 10,136 credits.

Gasmask entered H3.5 generation in Partage uniquement. Pack Leader remained queued on the existing job. The observed balance is 10,076 credits.

Famine Bloater entered H3.5 generation in Partage uniquement. Pack Leader and Gasmask remained queued on their existing jobs. The observed balance is 10,016 credits.

Bone Sprinter entered H3.5 generation in Partage uniquement. Pack Leader and Gasmask reached 99 percent, and Famine Bloater remained queued. The observed balance is 9,956 credits.

Pack Leader, Gasmask and Bone Sprinter completed Tripo generation. Chained entered generation in Partage uniquement. Famine Bloater remained at 99 percent. The observed balance is 9,896 credits.

Chained and Famine Bloater completed Tripo generation. Sewer Wretch entered generation in Partage uniquement from its crouching pose reference. The observed balance is 9,836 credits.

Pale Blind entered H3.5 generation in Partage uniquement. Sewer Wretch reached 71 percent. The observed balance is 9,776 credits.

Pale Blind completed Tripo generation. Burned Welder entered H3.5 generation in Partage uniquement. Sewer Wretch remained at 99 percent. The observed balance is 9,716 credits.

Sewer Wretch and Burned Welder completed Tripo generation. Tech Worker entered H3.5 generation in Partage uniquement. The observed balance is 9,656 credits.

Tech Worker generation finished in Tripo. Ruined Priest entered the H3.5 generation queue with a verified T-pose reference and a 60-credit debit.

Ruined Priest finished generation in Tripo. Frostbitten entered the H3.5 queue with an archived T-pose reference and a verified 60-credit debit.

Split Jaw entered the Tripo H3.5 queue with an archived T-pose reference and a verified 60-credit debit. Frostbitten was still at 99 percent at the last check.

Frostbitten finished generation in Tripo. Cyber Junk entered the H3.5 queue with an archived T-pose reference and a verified 60-credit debit.

Corpse Soldier entered the Tripo H3.5 queue with an archived T-pose reference and a verified 60-credit debit. Cyber Junk and Split Jaw were still pending at the last check.

Cyber Junk and Split Jaw finished generation in Tripo. Long Claw entered H3.5 generation with an archived T-pose reference and a verified 60-credit debit.

Long Claw finished generation in Tripo. Starver Commander entered the H3.5 queue with an archived T-pose reference and a verified 60-credit debit.

Corpse Soldier finished generation in Tripo. Starver Elite entered the H3.5 queue with an archived T-pose reference and a verified 60-credit debit.

Starver Commander finished generation in Tripo. Starver Grunt entered the H3.5 queue with an archived T-pose reference and a verified 60-credit debit.

Starver Elite finished generation in Tripo. Starver Heavy, the last unsubmitted enemy, entered the H3.5 queue with an archived T-pose reference and a verified 60-credit debit.

The Tripo robot generation queue is fixed at 40 entries in tripo_robot_queue.csv. It retains all 38 combat catalogue robots and includes robot_01 and robot_02 from Arcade recruitment. All 40 source paths were verified.

Starver Grunt finished generation in Tripo. The Corp 37 Commander robot reference was prepared in an A-pose with visible mechanical joints and archived with a verified SHA-256.

The robot queue reserves 24 of 40 entries for giant combat mechs with cockpits and human pilots. The queue flags the 20 giant combat catalogue entries and four designs to adapt as pilotable giant variants.

Agent acceptance resumed in catalogue order. The six archived and tactical GLBs for Street Medic, Neon Blade, and Psi Doctor match the hashes of the recorded native import and pose test. Artistic acceptance remains open, including Street Medic's case contact during motion.

Street Medic's tactical GLB and the archived case-clearance candidate both loaded in Godot 4.8 with a bound mesh and a skeleton. Across both files, 24 clips and 216 sampled poses passed the native load check. Gameplay transition review is pending.

Street Medic's case-clearance candidate passed First Aid in the native Convoy Crossing scene after the workspace move. The headless run verified the healing effect, equipment visibility, action-point cost and return to Idle. Visual transition review is pending.

The Tripo vehicle production queue is capped at 35 entries in tripo_vehicle_queue.csv: 21 ground vehicles and 14 active aircraft, split evenly between civilian and military designs. Existing in-game assets remain available.

Street Medic's prototype transitions from Walk and CoverStudy to MedicalAid both passed in the rendered Convoy Crossing test. Case visibility, healing, action-point cost and return to Idle were checked. Production integration remains pending.

Corp 37 Elite has a verified A-pose submission reference with its white and yellow armor, amber optics and visible mechanical joints. The reference is archived in tripo-robots/generation under the work directory.

Corp 37 Grunt has an archived, hash-verified A-pose reference for the Tripo queue.

Corp 37 Heavy has an archived A-pose reference for the piloted giant mech queue. The cockpit and seated pilot are visible in the reference.

Corp 37 Psi has an archived, hash-verified A-pose submission reference based on its in-game appearance.

Corp 37 Sniper has an archived, hash-verified A-pose submission reference based on its in-game appearance. All six Corp 37 robot references are ready.

Corp Samurai Commander and Elite have archived, hash-verified A-pose submission references. Eight of the forty robot references are ready.

Corp Samurai Grunt and the human-piloted Heavy have archived, hash-verified A-pose references. Ten robot references are ready for Tripo submission.

Corp Samurai Psi and Sniper have archived A-pose submission references. All six Corp Samurai robot references are now ready.

Corp Samurai Heavy now uses a steel-and-blue palette, Psi uses teal and cyan, and Sniper uses olive and amber. The Assault Mech and Quadruped Siege pilot references are also archived. Fourteen robot references are ready for Tripo submission.

Missile Artillery and Riot Walker have archived, hash-verified human-piloted mech submission references. Sixteen robot references are ready.

Corp 37 Commander entered Tripo H3.5 generation in sharing-only mode. Job 6d11a3d3-0b94-432a-8d15-8cfb0be97177 was verified with a 60-credit debit.

Corp 37 Elite entered sharing-only Tripo H3.5 generation. Job cfdfd3be-d115-454c-b9a8-835a1a13b1e5 and its 60-credit debit were verified.

Corp 37 Commander finished generation. Corp 37 Grunt entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

The piloted Corp 37 Heavy entered sharing-only Tripo H3.5 generation. The 60-credit debit and job ID were verified.

Corp 37 Elite and Grunt finished generation. Corp 37 Psi entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

All six Corp 37 robots have been submitted. Corp 37 Sniper entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

Corp 37 Heavy finished generation. Corp Samurai Commander entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

All six Corp 37 robots finished generation. Corp Samurai Elite entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

Corp Samurai Grunt entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

Corp Samurai Commander finished generation. The steel-and-blue piloted Corp Samurai Heavy entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

Corp Samurai Elite finished generation. The teal-and-cyan Corp Samurai Psi entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

Corp Samurai Grunt finished generation. The olive-and-amber Corp Samurai Sniper entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

Corp Samurai Heavy and Psi finished generation. The piloted Assault Mech entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

The piloted Quadruped Siege entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

The piloted Missile Artillery entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

All six Corp Samurai robots finished generation. The piloted Riot Walker entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

The piloted Railgun Sniper reference was archived and its sharing-only Tripo H3.5 generation was submitted with a verified 60-credit debit.

Assault Mech finished generation. The piloted Flame Unit reference was archived and its sharing-only Tripo H3.5 generation was submitted with a verified 60-credit debit.

Four more giant mechs finished generation. The piloted Drone Carrier entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

The piloted Claw Demolisher reference was archived and its sharing-only Tripo H3.5 generation was submitted with a verified 60-credit debit.

Flame Unit finished generation. The piloted Spider Tank entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

The piloted Pacification Titan reference was archived and its sharing-only Tripo H3.5 generation was submitted with a verified 60-credit debit.

Drone Carrier and Claw Demolisher finished generation. The piloted Samurai Warbot entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

The piloted Corp Security entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

Spider Tank and Pacification Titan finished generation. The piloted Salvage Warbot entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

Samurai Warbot finished generation. The piloted Killer Medic entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

Corp Security finished generation. The piloted Stealth Mech entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

Salvage Warbot finished generation. The piloted Twin Cannon entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

Killer Medic and Stealth Mech finished generation. The piloted Blade Hunter entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

The piloted Anti-Air reference was archived and its sharing-only Tripo H3.5 generation was submitted with a verified 60-credit debit.

Twin Cannon and Blade Hunter finished generation. The piloted Mining Combat mech entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

The piloted Command Titan entered sharing-only Tripo H3.5 generation with a verified 60-credit debit. All twenty dedicated giant mech designs have now been submitted.

Anti-Air finished generation. The piloted Robot Combat entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

Mining Combat finished generation. The quadruped K9 Breacher entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

Command Titan and Robot Combat finished generation. Robot Recruit Assault entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

K9 Breacher finished generation. Robot Recruit Sentinel entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

Robot Recruit Assault finished generation. The quadruped Robot Support entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

Robot Recruit Sentinel finished generation. The piloted Titan Combat entered sharing-only Tripo H3.5 generation with a verified 60-credit debit. All 24 planned piloted mech references have been submitted.

Robot Support finished generation. Arcade robot 01 entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

Titan Combat finished generation. The turquoise Arcade robot 02 entered sharing-only Tripo H3.5 generation with a verified 60-credit debit. All forty robot references have been submitted.

The Raider Scout motorcycle reference is archived on E: with an empty seat so the rider can be animated independently.

Arcade robot 02 finished generation, completing the robot generation stage. The Raider Scout motorcycle entered sharing-only Tripo H3.5 generation with a verified 60-credit debit.

The Raider Scout motorcycle was resubmitted using a single three-quarter view. The earlier multi-view input is excluded from selection. Neon Taxi was also submitted and is in progress.

The side-view contact sheet for Tripo armor 03, 09, 19, and 24 is at `E:/CyberCity2085-work/tripo-agents/reference-audit/armor-ground-side-review-03-09-19-24.jpg`. It shows the 50% and 100% frames of CoverStudy and Death in Godot. All 23 corrected armors (03 through 25) have now been reviewed for those two clips at the same two sample times. The five contact sheets and capture manifest with GLB SHA-256 hashes are in `E:/CyberCity2085-work/tripo-agents/reference-audit/armor-ground-side-review/`.

Godot 4.8 sampled Idle, Walk, and Run on the 23 corrected armors in Convoy Crossing. All 1,173 samples are in `E:/CyberCity2085-work/tripo-agents/reference-audit/armor-locomotion-ground/` with the tested GLB hashes. The lowest skinned vertex reached 30.0 mm below the actor plane during Walk and 44.7 mm below it during Run. Planting and sliding still need motion-level review.

The armor 04 Walk candidate reduced the lowest sampled vertex from 29.975 mm below the actor plane to 0.525 mm below it. The original and candidate both passed a two-tile Move in Convoy Crossing at a cost of two AP. See `E:/CyberCity2085-work/tripo-agents/power-armor-04/mission-ground-corrected/locomotion-walk-pilot/` for the source and candidate hashes, Godot logs and tactical captures. The candidate remains under review for foot sliding.

The armor 04 comparison also logged 14 paired frames on the same Convoy Crossing route. The horizontal positions of both foot and both toe joints matched in all 56 pairs at the precision logged by Godot. This checks the effect of the vertical adjustment on horizontal joint trajectories. Sole contact remains open. See baseline/foot-route.log and corrected/foot-route.log in the Walk pilot folder.

On the armor 04 route, Godot baked 61 paired frames and sampled 38 left and 40 right sole vertices. The lowest sole vertex went from 32.267 mm to 0.509 mm below the actor plane. At least one sole was within 5 mm of the plane on every corrected frame. The sole-center horizontal paths matched, and horizontal motion near the plane remains visible in the measurements. The paired data are in sole-comparison.csv under the Walk pilot folder.

The Walk clearance correction was applied to all 23 armor review candidates. Godot 4.8 passed 1,173 samples. The worst Walk penetration dropped from 29.975 mm to 1.016 mm across the lot, and all 782 Idle and Run measurements matched the baseline. The candidate hashes and per-armor ranges are in `E:/CyberCity2085-work/tripo-agents/reference-audit/armor-locomotion-ground/walk-candidates.csv`. Route-level sliding and visual review remain open for the new batch.

All 23 Walk candidates passed the two-tile Convoy Crossing route in Godot 4.8 for two AP, including a Walk loop and a return to Idle. The 69 tactical captures were reviewed for silhouette visibility. See `E:/CyberCity2085-work/tripo-agents/reference-audit/armor-locomotion-ground/walk-route-review/` for the sheets and the candidate hashes. Sole sliding remains a close-up check.

Nine armor 04 stride distances were tested on the same Convoy Crossing route. The 1.10 setting reduced the RMS near-floor motion proxy slightly for both feet but raised the right-foot median from 11.516 to 21.752 mm. No tested cadence resolved both feet consistently. See stride-comparison.csv in the Walk pilot folder.

The armor 04 right-foot IK pilot passed the same native route. For the targeted 0.79 to 1.09 second window, median near-ground right sole displacement fell from 9.628 to 1.097 mm on 14 paired steps. The full-cycle peak remains 75.925 mm. See right-foot-ik/comparison.csv in the Walk pilot folder.

The armor 04 touchdown pilot advanced the right foot during swing. Its worst sampled near-floor sole-center movement fell from 75.925 to 49.509 mm on the same Convoy Crossing route. The eight side-view frames and comparative measurements are in right-foot-touchdown under the Walk pilot folder. Residual movement remains under review.

Godot 4.8 verified Run clearance on 23 Walk-plus-Run candidates. Worst measured penetration fell from 44.724 to 6.837 mm, the 165.938 mm airborne peak was preserved, and all 782 Idle and Walk measurements matched. Four armors were reviewed from the side with Run played directly in Convoy Crossing. See walk-run-candidates.csv and run-side-review.jpg under the armor locomotion audit.

The refined Run landing candidates passed 2,231 native Godot samples. The worst clearance in the late landing window was 0.408 mm below the plane, and the airborne peak still reached 165.938 mm. Dense sampling identified earlier contact residuals on 14 armors. Candidate hashes, phase values and logs are indexed in run-landing-candidates.csv under the armor locomotion audit.

The refined Run candidates passed 2,231 Godot samples, with no sample deeper than 1 mm below the actor plane. All 92 side views were reviewed for the 23 models. The hashes and exact candidate paths are in `E:/CyberCity2085-work/tripo-agents/reference-audit/armor-locomotion-ground/run-final-review/candidates.csv`. The test played the clip in the mission scene without a running route.

Aegis passed Move and Shield Bash with the exact mount-50 shield in Convoy Crossing. A three-mount geometric comparison found no forearm penetration above 1 mm at either offset, but both had hand and body intersections. The Heavy exposure candidate passed 102 socket checks and both offensive actions on the same map. Visible Heavy equipment and a dedicated Rocket clip remain open. See the Aegis contact-audit and Heavy exposure-review/native-recheck folders under the Tripo armor references.

The Heavy equipment candidate adds two visible meshes on the existing forearm and shoulder mounts. Godot passed the 102 attachment checks and both offensive actions on Convoy Crossing with the equipped GLB. The candidate, build script and native captures are in the Heavy exposure-review/equipment-candidate folder. Close-clearance measurements and a dedicated MissileSalvo clip remain open.

Rocket Volley now selects the native MissileSalvo clip when the actor provides it. The equipped Heavy review GLB includes a 1.08-second one-shot with matching start and end poses. Convoy Crossing verified selection and return to Idle, and confirmed the same 10 damage for two AP on the previous and dedicated-clip GLBs. Evidence is under the Heavy equipment-candidate/missile-salvo folder.

The 40 generated Tripo robots and the corrected Raider Scout motorcycle were downloaded through one Tripo tab. All 41 GLBs have embedded textures and verified SHA-256 hashes. The catalogue-to-file mapping is in `E:/CyberCity2085-work/tripo-studio-source-exports/catalogue-downloads.csv`. The tab was closed after validation. These are source exports for the remaining retopology and rig work.

The refined Heavy equipment candidate passed 13 native clips and both offensive actions. A 102-pose audit found no body vertices more than 1 mm inside either visible prop outside the intended mounting regions. The fitted GLB, hashes, reports and captures are under the Heavy MissileSalvo equipment-clearance/compact-fit/fitted folder.

The 35 vehicle source GLBs are archived on E:. The 33 remaining vehicles were generated in Tripo and exported from one tab. All 35 files were checked for embedded textures and matched to their catalogue IDs. See `E:/CyberCity2085-work/tripo-vehicles/catalogue-35-exports.csv`. Retopology, articulation and native validation remain open.

The 42 equipment catalogue source GLBs were generated and exported using the same Tripo tab as the vehicles. Embedded textures and SHA-256 hashes were checked on E:. The inventory mapping is in `E:/CyberCity2085-work/tripo-equipment/catalogue-downloads.csv`. The final Tripo balance was 1,976 credits. Attachment, retopology and native validation remain open.

The Aegis shield fit at -25/0/+65 mm cleared the hand and forearm in all 25 sampled Melee poses. Body intersections persist in 15 poses. This exact candidate passed Move and Shield Bash in Convoy Crossing. See the refined-mounts folder under the Aegis shield repair for the geometry and Godot logs.

Joint-weight classification localized the Aegis shield intersections to the shoulders, upper arm, head, neck and upper torso. An arm IK candidate was rejected because it introduced hand penetration in 21 of 25 Melee poses. The joint and candidate measurements are in refined-mounts/contact-audit.

The Aegis diagonal shoulder-rotation candidate kept the hand and forearm clear across 25 samples and passed Move and Shield Bash in Convoy Crossing. Body intersections persisted in 13 poses, so it remains a review candidate. Evidence is under refined-mounts/diagonal22 and refined-mounts/contact-audit.

At 68% shield size, the worst sampled Aegis body penetration fell from 15.514 mm to 9.655 mm. The exact candidate passed Move and Shield Bash in Convoy Crossing. Intersections remain in 12 poses. See refined-mounts/contact-audit/shell-clearance.csv.

The Aegis shield normal-offset sweep found body intersections at all four offsets. Contact points cluster along the middle of the long axis and span most of the width. The measured shell coordinates and sweep results are in refined-mounts/contact-audit.

The centered thickness adjustment preserved the 82% Aegis shield's face dimensions and reduced measured body penetration from 11.667 to 4.618 mm. The tested shell is closed and the candidate passed Move and Shield Bash. Body intersections persist in 13 of 25 poses. See refined-mounts/thin-center.

The thinned Aegis shield cleared the hand and forearm in 78 samples across six clips, but body intersections also occurred outside Melee. None of five additional mount offsets removed all sampled Melee intersections. See refined-mounts/contact-audit for the clip and offset results.

The current agent delivery audit matched all 127 Tripo source hashes and all 127 review candidate hashes. Godot 4.8 passed 1,524 native clip checks at 17 samples each. Per-agent results and the engine log are under E:/CyberCity2085-work/tripo-agents/reference-audit/agent-delivery-audit/. This covers scene loading and finite animation poses; artistic acceptance remains open.

The tactical review indexes 400 Convoy Crossing captures from 100 humanoid agents across Walk, CoverStudy, Shoot and Melee. Each historical capture was matched to the current review GLB by SHA-256. Ten contact sheets and capture-match.csv are under E:/CyberCity2085-work/tripo-agents/reference-audit/agent-delivery-audit/tactical-review/. These images document four sampled poses at tactical distance. The remaining 27 candidates are outside this capture set.

The armor Run review matches 56 native Godot captures at four phases for 14 exact current candidates using the archived model hashes and mission logs. The match index and three contact sheets are under E:/CyberCity2085-work/tripo-agents/reference-audit/agent-delivery-audit/armor-run-review/. Thirteen armor candidates still lack equivalent exact-hash Run captures in this index.

The remaining 13 exact armor candidates were rendered in Convoy Crossing in Godot 4.8, with four Run captures and 97 native skin samples each. The combined evidence covers 108 captures across 27 armors. Of the 13 newly measured candidates, nine stayed within 1 mm of the actor plane. Heavy, Aegis, 01 and 02 reached 68.884, 51.069, 32.376 and 30.480 mm below it, respectively. Aegis and Heavy were rendered without the exact portrait assertion. See armor-run-review/new-native-floor-summary.csv and new-native-capture-match.csv.

Four armor Run candidates now stay within 1 mm of the actor plane across 97 Godot 4.8 samples each on Convoy Crossing. Minimum offsets in mm: 01 -0.559, 02 -0.249, Aegis -0.905, Heavy -0.905. The fit changes Run hip translation using the measured native residual, and its generation script, hashes, logs and 16 captures are under agent-delivery-audit/armor-run-repair/. These candidates are pending gait review and catalogue promotion.

The four corrected armor GLBs passed 48 native Godot clips and 816 sampled poses. A structural and binary audit confirmed that only Run hip translation changed. The added vertical offset has a continuous loop seam, but changes by up to 16.756 mm between 120 Hz samples on Heavy. Static ground clearance and loop continuity therefore leave the moving gait review open. Evidence: armor-run-repair/{run-change-audit.log,native-fit-cycles.log,run-translation-review.csv}.

Two periodic Run smoothing variants per Aegis and Heavy passed 97 native ground samples each on Convoy Crossing. With the wider filter, peak added height steps at 120 Hz fell from 13.790 to 10.941 mm on Aegis and 16.756 to 13.442 mm on Heavy. However, median mesh clearance grew from 5.153 to 11.397 mm and 3.271 to 11.251 mm, respectively, and time sampled within 5 mm of the plane fell. Both smoothed variants remain experiments. The original ground-corrected candidates remain selected for dynamic review. See armor-run-repair/run-smoothing-comparison.csv and the smooth-3 and smooth-6 logs and captures.

The Aegis shield orientation and mount sweep used the ground-corrected Run GLB. The best dense trial uses local XY angles 50/65 degrees and translation +30/+20/+30 mm. At 25 phases in each of 12 clips, hand and forearm stayed clear of the shield by the sampled vertex test. Body intrusion over 1 mm remained in two MedicalAid phases, with a maximum of 4.574 mm. Exact GLB loaded on Convoy Crossing and produced four Run captures. This remains a geometry candidate pending grip, silhouette and MedicalAid correction. Evidence: agent-delivery-audit/aegis-shield-orientation/mixed/dense/.

The nearest refined Aegis fit at +55/+15/+40 mm was down to one residual MedicalAid pose over 1 mm in 1,164 sampled poses (3.273 mm, phase 23/96). Move and Shield Bash passed on Convoy Crossing. Nine Godot close-ups confirmed a visible gap between shield and forearm in Melee, so this mount is rejected for promotion. An actual bracket or redesigned mounting geometry is needed. Evidence: agent-delivery-audit/aegis-shield-orientation/fine/0.055,0.015,0.04/grip-review.jpg and poses.csv.

Aegis now has a visible graphite mounting strut bridging about 105 mm from the right forearm to the shield. The 26 mm local-width trial keeps the intended forearm contact and had zero sampled hand or other body vertices deeper than 1 mm in the strut across 1,164 poses. The shield shell retains the single MedicalAid body intrusion from its parent candidate. Godot 4.8 passed Move and Shield Bash, and nine close-ups show the connected silhouette. Evidence: agent-delivery-audit/aegis-shield-orientation/bracket/single-026/.

The Aegis bracket candidate at +59/+12/+40 mm clears the former MedicalAid contact. The shell check found no body vertices more than 1 mm inside across 1,164 sampled poses. A separate 1,164-pose check found only the intended forearm engagement on the rebuilt bracket. Godot 4.8 passed 12 clips and 204 poses plus Move and Shield Bash on Convoy Crossing. Three close-ups of the former MedicalAid contact show the shield connected to its bracket. The exact candidate SHA-256 starts 72478587A31957BF. Evidence: agent-delivery-audit/aegis-shield-orientation/medical-clearance/0.059,0.012,0.04/. Catalogue promotion and exact Arcade portrait verification remain open.

The normal Python mission payload selects the distinct Aegis GLB for both the catalogue ID and numbered instances. Portraits use the shared ID-based armor pool: cat_armor_aegis selects power_armor_13.png and cat_armor_aegis_014 selects power_armor_01.png. The Aegis review GLB now preserves the expected AegisShield name and adds the WeaponMuzzle socket on the left forearm. The existing native_recon_feedback.gd Aegis test passed Plasma Shot and Shield Bash with the native enemy Grunt in an isolated catalogue. Visual cannon geometry and an identity-specific portrait remain open. Evidence: agent-delivery-audit/aegis-shield-orientation/runtime-contract/.

The Aegis candidate now includes a visible left-forearm plasma housing and a muzzle socket at its opening. The final rear-mounted fit had no sampled body vertex deeper than 1 mm in the housing across 1,164 poses. Shoot close-ups show the housing with its visible mount and cyan detail. The exact GLB passed 12 clips and 204 poses and the existing Godot 4.8 Plasma Shot and Shield Bash regression in an isolated catalogue. Evidence: agent-delivery-audit/aegis-shield-orientation/plasma-housing/rear-0.155/.

The dedicated illustrated Aegis portrait now resolves for cat_armor_aegis and its numbered instances. Godot 4.8 matched the 248 px portrait pixel for pixel in the tactical HUD with the latest Aegis candidate and passed Move and Shield Bash. The 31 Python combat bridge tests passed. Evidence: agent-delivery-audit/aegis-shield-orientation/plasma-housing/rear-0.155/portrait.log.

The verified Aegis GLB is active in E:/CyberCity2085/3D/current-catalogue/actors_3d/individual. The original GLB is archived with its hash alongside catalogue-promotion.csv. Godot 4.8 loaded the active path and passed Plasma Shot, Shield Bash, the two-cell Move and exact HUD portrait checks. Four targeted Python tests passed for separate arm attachments, the retopologized shield color and chassis reshaping on the Tripo rig. Evidence: agent-delivery-audit/aegis-shield-orientation/plasma-housing/rear-0.155/catalogue-*.

The active catalogue versions of Neon Blade, Street Medic and Psi Doctor passed their role actions on Convoy Crossing with exact Arcade portrait pixels. Katana Slash and Mind Spike did 7 damage each, First Aid restored 2 HP and cleared bleeding, and each action cost 1 AP and returned to Idle. The live binding audit found explicit Tripo aliases with files for 27 of 100 humanoid portraits. Seven active files match the review candidates byte for byte. The remaining 73 portraits lack an explicit Tripo alias in the mission bridge. Evidence: agent-delivery-audit/named-active/{results.csv,arcade-binding-audit.csv}.

The 73 reviewed humanoid GLBs awaiting an explicit portrait binding are now installed under distinct arcade_tripo_agent_* aliases in the active catalogue. All files match their reviewed hashes. Godot 4.8 passed 876 clips and 14,892 sampled poses, then loaded 73 exact active aliases and selected all 657 expected tactical clips. Mission handoff portrait routing and portable package registration still need to be updated. Evidence: agent-delivery-audit/arcade-binding-stage/.

The mission bridge and Windows portable actor list share 69 portrait-specific recruit aliases. The 27 named Tripo bindings and four story models retain their existing appearances. A per-portrait audit verified 100 handoff selections and their exact portable file paths, with the 69 new hashes matching their active review models. All 31 bridge tests and the portable coverage test passed. The portable input check found 357 actor exports. The full Windows executable was not rebuilt. Evidence: agent-delivery-audit/arcade-binding-stage/mission-and-portable-routing.csv.

The real mission handoff revealed that a Studio profile could override a reviewed recruit GLB at native load time. The tactical loader now keeps an available explicit Arcade Tripo agent GLB, using the existing Studio resolution when that GLB is absent. On Convoy Crossing, 18 squads from actual Python recruit payloads loaded all 69 exact active GLBs, matched all 69 portrait images pixel for pixel in Godot and produced 276 decoded Walk, CoverStudy, Shoot and Melee frames. Evidence: agent-delivery-audit/arcade-binding-stage/active-missions/capture-index.csv.

The 25 numbered Arcade power armor portraits now select their matching active GLBs. Armor 02 uses its ground-corrected Run candidate; 01 keeps the prior active model. The distribution list includes all 25 aliases. Godot 4.8 verified 168 tactical clip selections on the 24 additions, then exercised two-cell Move and Rifle Burst for all 25 exact mission payloads on Convoy Crossing with HUD portrait pixel matches and 75 decoded captures. The 31 bridge and three targeted catalogue tests passed. Evidence: agent-delivery-audit/armor-catalogue/mission-results.csv. This pass did not exercise Missile Salvo or revise the Heavy variant.

The ground-corrected Tripo Heavy GLB is active at power_armor_heavy.glb with a rollback copy of its predecessor. The Titan catalogue item and numbered instances use the existing illustrated Heavy pilot portrait. On Convoy Crossing, Godot 4.8 matched those portrait pixels and both mounted props, passed the 13 clips, two-cell Move for 2 AP, Minigun Spray for 9 damage and 2 AP, and Rocket Volley for 10 damage and 2 AP with MissileSalvo and return to Idle. All 31 bridge tests passed. Evidence: agent-delivery-audit/heavy-active-review/.

The 25 numbered active Arcade armors each passed two Missile Salvo actions on Convoy Crossing using their normal mission payloads. Godot checked the exact GLB, 2 AP and one missile per salvo, damage 10/9/8/0 by distance, the native muzzle origin, the Shoot fallback clip and refusal after stock exhaustion. There are 25 decoded 1920x1080 captures. This confirms the existing Shoot and muzzle fallback; these GLBs have no dedicated MissileSalvo animation or missile hardpoint. Evidence: agent-delivery-audit/armor-catalogue/salvo/salvo-results.csv.

The Armor 01 salvo prototype adds a shoulder-mounted fictional launcher, dedicated MissileSalvo clip and separate MissileMuzzle. The high-offset housing passed 1,261 sampled poses with no body vertices deeper than 1 mm in the housing and rings; the mounting bracket is outside that measurement. Godot 4.8 passed all 13 clips and showed two salvos originating at the dedicated socket, distinct from the rifle. The active Armor 02 still passed both salvos with the existing Shoot fallback. The prototype is isolated. Evidence: agent-delivery-audit/armor-catalogue/salvo-pilot/high-offset/.

The Armor 01 salvo launcher is active with a narrower angled bracket. In 1,261 sampled poses, no tested body vertex exceeded 1 mm of bracket intrusion, and 97 nominal launch rays during MissileSalvo did not hit the body mesh. Close-ups confirm the visible bracket and the real Convoy Crossing payload passed both salvos from the separate native emitter. A hash-verified copy of the prior GLB is retained. The other numbered variants still use the Shoot fallback. Evidence: agent-delivery-audit/armor-catalogue/salvo-pilot/angled-brace/.

The remaining 24 numbered Arcade armors now have active dedicated salvo housings, mounts, MissileMuzzle nodes and MissileSalvo clips. Fits were checked at 1,261 poses each, with 97 nominal launch rays per model. The checked housings and non-mount body regions stayed below the 1 mm intrusion threshold, and the sampled rays were clear. Godot 4.8 passed 312 clips and 48 salvos from the separate emitter on the actual active GLBs. Every previous GLB is archived and hash-checked. Together with Armor 01, 25 of 25 numbered armors now use dedicated salvos. Evidence: agent-delivery-audit/armor-catalogue/salvo-adaptation/active-results.csv.

The exact active GLBs were audited for all 127 agent-family identities. Seventeen had 56 degenerate skinned-body triangles in total. Those faces were removed through index-only edits, the previous binaries are archived, and the 17 exact active files passed 204 Godot clips, 3,468 sampled poses and 135 tactical animation selections. The repeat audit found zero degenerate triangles at the stated threshold and no unweighted body vertices. Boundary and branching edges on the remaining flagged bodies and four story models with legacy clip sets still require review. Evidence: agent-delivery-audit/active-geometry/active-body-after-repair.csv and degenerate-repair/promotion.csv.

Five modular Tripo props were generated in sharing-only mode and exported through tab 56 to E:/CyberCity2085-work/tripo-map-props. Concrete barrier, crate stack, tall metal barricade, security terminal and backup generator passed textured GLB validation and four Godot preview views each. Cost 325 credits, balance 1511. The source props still need retopology and placement or collision tests on maps. Native comparison previews identify the Rusted Trainyard freight wagon and Wrecked Highway stripped truck as the first replacement candidates. The Convoy Crossing cargo truck reads clearly at the sampled angle. Existing maps were not changed.

Missing-model priority: 34 enemy jobs were already marked complete in Tripo but had no verified source GLB in the local archive. Recovery is using the existing jobs at zero additional credits in tab 57, with files written directly to E:/CyberCity2085-work/tripo-enemies/generation/recovered-34/. Checkpoint: 11/34 archived with verified hashes, embedded textures and successful Godot 4.8 native import. The one-tab download process is active. Retopology, rigs and tactical validation remain pending.

Missing enemy export recovery checkpoint: 21/34 exact source GLBs archived on E:, hash-checked and loaded as textured meshes in Godot 4.8. The first ten, comprising the nine raiders and sniper, were rendered and inspected front and side in preview/raiders-and-sniper.jpg. The same-tab export process remains active. All reviewed files are raw geometry and require reduction or retopology and rigging before tactical use. No new Tripo debit.

Starver animation acceptance: use animal-like locomotion tailored to each silhouette. Check low weight transfer, planted contacts, short acceleration bursts and directional changes in native Godot at tactical distance. Use hand contacts where the silhouette supports them. Preserve distinct movement for crawlers, sprinters and heavier variants. Verify idle, movement and attack transitions for each Starver before acceptance.

The first 30 recovered enemy GLBs passed source geometry, embedded texture and SHA-256 checks and native Godot 4.8 loading. Evidence: recovered-34/verified-geometry.csv and recovered-34/native-30.log under E:/CyberCity2085-work/tripo-enemies/generation/. The same-tab export is active for the remaining sources. Retopology, rigs, locomotion clips and tactical visual review are still pending.

All 34 previously missing enemy sources were exported from existing Tripo jobs through tab 57, with zero new generation spend. Source IDs and Tripo IDs match the queue. All 34 GLBs passed SHA-256, embedded texture and Godot 4.8 native import checks. Evidence: E:/CyberCity2085-work/tripo-enemies/generation/recovered-34/native-34.log and verified-geometry.csv. Retopology, rigs, movement and tactical visual review remain open.

Godot measured the four story Tripo candidates at 1.000 m and their legacy donor meshes at 1.772 to 1.843 m. Four scaled candidates now import at the corresponding donor height, with ground at 0.000 m and all 12 standard clips listed. Evidence is under agent-delivery-audit/story-tripo-review/measure.log and scaled/measure.log. These are bind bounds. Posed measurements, mission and cinematic checks remain open before promotion.

The four rescaled story Tripo candidates passed exact identity and depth picking on Convoy Crossing in Godot 4.8. The tactical harness selected and captured Walk, CoverStudy, Shoot and Melee for each model, for 16 action captures. Evidence: agent-delivery-audit/story-tripo-review/scaled/mission.log and PNG captures. The staging handoff had empty weapon visual fields, and the reviewed Longshot shot does not show a readable rifle. Repeat with the actual role loadouts and verify attachments, posed ground contact and cinematics before promotion.

The four scaled story Tripo candidates passed tactical capture again using the real loadout from slot_1: Rook plasma_carbine, Oracle and Longshot pulse_rifle, Null monoblade, each with shock_pistol. Evidence: story-tripo-review/scaled-equipped/mission.log and handoff.json. All four GLBs have left/right hand bones and WeaponMuzzle. The current native battlefield skips StudioBattleCast.install for explicit Arcade Tripo models. StudioBattleCast owns the loadout prop binding, so the populated handoff alone does not attach it. The next acceptance step is a prop binding on the Tripo hand rig with an equipped native test.

The isolated story Tripo grip prototype attached the configured primary prop in 16 Godot action captures. Aiming both hands along the existing motion gives wrist separations from 4.4 cm on Longshot Shoot to 71.6 cm in CoverStudy. The Longshot shot still does not read as a correctly aimed rifle. Evidence: story-tripo-review/grip-review/mission.log and captures. The poses need a weapon-specific hand target and frame before production binding.

The isolated two-arm aim trial improved Longshot hand spacing from 44 mm to 221 mm at the sampled Shoot frame. The support wrist was 5.3 mm from its target for Longshot and 30.2 mm for Rook. The 16-frame action capture completed in Godot 4.8. Evidence: story-tripo-review/grip-two-arm-review/mission.log. Full clip contact, weapon geometry fit, transitions and production integration remain open.

In a native Godot 4.8 mission prototype, 25 uniformly spaced Shoot samples each for Rook, Oracle and Longshot verified that the two-arm correction reaches its support wrist target. A 70 mm rearward adjustment reduced the worst sampled target error from 37.6 mm to under 0.01 mm for the three candidates. The reviewed Longshot frame now shows the rifle. These are wrist targets on a test prop, not finger contact or transition validation. Evidence: story-tripo-review/grip-full-clip-review and grip-reach-review.

In the isolated Godot 4.8 story grip trial, 312 terminal thumb/index bone distances to the actual test prop triangles were measured. Maximum support index distance: Rook 5.1 mm, Oracle 4.0 mm, Longshot 1.8 mm. Maximum firing-hand thumb distance: Rook 65.3 mm, Oracle 61.7 mm, Longshot 31.3 mm. Evidence: story-tripo-review/grip-finger-review/mission.log. The wrist solve is insufficient at the trigger hand. The next fit must rotate the hand around its wrist and check mesh contact and finger penetration before integration.

The isolated Godot 4.8 trigger-hand trial aligned wrist rotation to the rifle geometry while keeping the two-arm support solve. Across 26 poses per rifle user, maximum firing thumb/index errors were 1.9/8.6 mm for Rook, 1.2/7.4 mm for Oracle and 4.2/2.0 mm for Longshot. Evidence: story-tripo-review/grip-trigger-review/mission.log. These are bone-tip to triangle distances. Skin penetration, wrist roll through transitions, other weapons and production attachment remain open.

The isolated Godot 4.8 story grip prototype now blends arm and trigger wrist corrections over the first and last 20% of Shoot. Across 25 samples per rifle user the correction weight returned to zero at both endpoints and reached full weight for 15 sampled phases. Evidence: story-tripo-review/grip-transition-review/mission.log. Blend weights were verified. Continuous gameplay transitions, actual release-frame alignment, skin contact and production integration remain open.

The isolated Godot 4.8 mission prototype advanced each of the three rifle Shoot clips in 48 consecutive intervals through its full 0.625 s duration. Verified the player position on every pre-completion step and exactly one Shoot completion signal for each agent. Evidence: story-tripo-review/grip-playback-review/verified.log. This stepped run verifies clip playback under the grip correction. Actual combat transitions between different clips and final weapon binding remain open.

All 127 archived agent GLBs match the recorded SHA-256 and identify Tripo as their exporter. Of these exact archives, 51 contain an embedded base-color map referenced by a material and 76 do not. This does not inventory alternative exports or certify material quality. Rook, Oracle, Longshot and Null are among the 76. Evidence: E:/CyberCity2085-work/tripo-agents/reference-audit/agent-delivery-audit/source-texture-audit.csv.

Rook (agent_male_14, Tripo job fad565e5-2cb1-4929-925c-e45eb4f64521) was textured in 2K, exported to E:, hash checked and rendered in four native Godot 4.8 views. The reviewed side view is clean at gameplay distance. Debit 10 credits, balance 1501 after Rook. Oracle was subsequently submitted at the same price. The one-tab worker is processing the story group. Evidence: agent-delivery-audit/native-textures/verified.csv and agent_male_14-preview.log. Rig and clip checks remain pending.

Rook, Oracle and Null have native 2K Tripo exports, hash checked and rendered in Godot 4.8. Total cost 30 credits, balance 1481 after Null. The native Longshot model matched all 3714 body vertices to the bound candidate within 1 micrometre, without ambiguous skin weights. The transfer preserved native UVs and 12 clips. The 3 s Godot close-up shows improved face and garment textures with minor geometry artifacts in the hair. Evidence: agent-delivery-audit/native-textures and story-tripo-review/native-texture-rig. Full motion and catalogue promotion remain open. The next 72-agent queue has started in the same tab.

All four native-texture story candidates now retain their tested rig and 12 clip set. Rook, Oracle and Longshot weights were transferred at exact positions. Null had 3422 exact vertices and three surface interpolations within 3 mm. On Convoy Crossing, four exact identities, 16 action captures, 16 holstered pistol tests, three rifle muzzle tests and four Null monoblade tests passed. Evidence: story-tripo-review/native-texture-rig/mission.log. Remaining checks include full movement and camera review, tactical catalogue promotion and cinematic close-up validation beyond the reviewed Longshot shot. Sequential texture production continues separately.

The four native-texture story rigs and two additional Arcade agents (agent_female_01 and agent_female_02) passed 72 native Godot 4.8 clips at 17 sampled poses each (1224 poses), with a 65-bone skeleton and nine equipment nodes per model. The two new transfers matched 3614 and 3464 vertices exactly. Evidence: agent-delivery-audit/native-texture-cycles/cycles.log. Review of animated deformation and native mission checks for those two agents remain open.

Arcade F01 through F04 retained their native 2K textures and 12 clips each after exact-position weights transfer. Godot 4.8 passed 816 sampled poses and 16 Convoy Crossing action captures with all four exact assets selected after the staging catalogue is loaded. Equipment handoff was blank for this check. The four silhouettes remain near 1 m under inherited scale and need comparison against the 1.8 m story cast before promotion. Evidence: agent-delivery-audit/native-texture-review-01/cycles.log, mission.log and close.png.

F01 through F04 were staged at a common 1.80 m reference height for comparison with the story cast, retaining native 2K textures and clips. Godot 4.8 again passed 48 clips, 816 sampled poses and 16 tactical captures. The same-camera close.png comparison shows improved silhouette size on Convoy Crossing. Evidence: agent-delivery-audit/native-texture-review-01/scaled. Role loadouts, movement distance calibration and promotion remain open.

Arcade F07 and F08 retained native 2K textures and passed 24 clips and 408 sampled poses at 1.80 m in Godot 4.8. F08 transferred 3672 exact vertices. F07 transferred 3511 exact vertices and assigned the single unmatched vertex the identical weights of the other two vertices on its only incident face. F07 needs close visual inspection of that region in motion before promotion. Evidence: agent-delivery-audit/native-texture-review-02/scaled/cycles.log.

Arcade F07 to F10 with native 2K textures and staged 1.80 m scale passed 48 clips and 816 sampled poses in Godot 4.8. F09 used 3939 exact vertices. F10 used 3694 exact vertices and one surface interpolation under 5 mm. Convoy Crossing passed 12 action captures for F07, F08 and F09. F10 still needs mission and close visual movement review. Evidence: agent-delivery-audit/native-texture-review-03/scaled/cycles-all.log and mission.log.

Arcade F10, F11 and F13 with native 2K textures and staged 1.80 m scale passed 36 clips, 612 sampled poses and 12 native Convoy Crossing action captures. F11 and F13 transferred 3726 and 3530 skin weights at exact vertex positions. The three silhouettes were reviewed in the close camera. Equipment-specific tests remain open. Evidence: agent-delivery-audit/native-texture-review-04/scaled.

Arcade F14 and F15 at 1.80 m retained native 2K textures and passed 24 clips, 408 sampled poses and eight Convoy Crossing action captures. F14 transferred 3656 exact vertices and one surface interpolation under 3 mm. F15 transferred 3710 exact vertices and three surface interpolations under 3 mm. Evidence: agent-delivery-audit/native-texture-review-05/scaled. A reusable staged review runner checks source hashes, transfers rigs and produces cycle and mission proof. Equipment-specific checks and promotion remain open.

Arcade F16 and F17 with native 2K textures and staged 1.80 m scale passed 24 clips, 408 sampled poses and eight native Convoy Crossing action captures. F16 transferred 3752 exact weights; F17 transferred 3677 exact weights with one surface interpolation under 3 mm. The independent review queue now consumes verified Tripo exports, checks rig files in Godot, and records exceptions without using the browser tab. Evidence: native-texture-review-06/scaled and native-textures/reviewed-batches.csv. Equipment checks and promotion remain open.

The 1.80 m Arcade F01 to F04 variants with native 2K textures each completed a two-cell Convoy Crossing movement through the real Move action. The 3D actor interpolated from its start while playing Walk and the tactical unit reached its target for two action points. Evidence: native-texture-review-01/scaled/route/movement.log and four movement captures. Foot planting and turn continuity are separate checks still open.

The 1.80 m Arcade F01 through F04 variants completed a Convoy Crossing route with a 90-degree turn. The four exact GLBs faced both movement segments with sampled directional dot products above 0.9999. Logs and captures: native-texture-review-01/scaled/turn-route. F19 passed 12 clips and 204 poses after 3703 exact weights and three local surface interpolations within 7 mm. Evidence: native-texture-review-f19-repair/scaled/cycles.log. Foot contact and F19 close visual movement review remain open.

The native 2K rig transfer now handles GLBs with no explicit texture sampler. F22 passed exact transfer for 3518 vertices, 12 clips and four tactical action captures. F23 passed 12 clips after 3962 exact transfers and two local surface interpolations within 12 mm. Its mission and close motion review remain open. On the F01 through F04 straight-route test, lower toe planar motion often met or exceeded root motion, so the current sampling does not establish planted contacts. Evidence: native-texture-review-f22-repair, native-texture-review-f23-repair/scaled/cycles.log and native-texture-review-01/scaled/toe-route/movement.log.

Arcade F01 through F04 lower-foot anatomical direction aligned with the actual route in 36 consecutive-sample comparisons (minimum horizontal dot product 0.965). This rules out a sideways foot axis in the sampled straight route. The lower toe still slides in many frames and contact timing needs further work. Evidence: native-texture-review-01/scaled/foot-axis/movement.log. F23 was recovered with 3962 exact weights and two local surface interpolations within 12 mm, then passed all 12 clips in Godot. F26 donor geometry differs throughout and F27 has five unmatched seam vertices, requiring separate review.

Arcade F26 and F27 with native 2K textures and staged 1.80 m scale passed 24 clips and 408 sampled poses in Godot 4.8 after surface-based weight transfer. F26 projected 3643 vertices, with median 0.448 mm, p95 2.144 mm and maximum 28.403 mm to the donor surface. F27 matched 3822 exact positions and projected five vertices, maximum 11.946 mm. These candidates require close visual deformation review before catalogue promotion. Evidence: native-texture-review-f26-f27-repair/scaled/cycles.log. The regular queue separately confirmed F29 and F31 in mission.

The 2K textured rigs F19, F23, F26 and F27 passed 16 Convoy Crossing action captures. F34 retained 3681 exact weights and received two local interpolations within 8.403 mm. It passed 12 clips, 204 poses and four action captures. Evidence: native-texture-review-surface-group and native-texture-review-f34-repair/scaled. Capture review showed no major silhouette failure in the sampled F26 shooting pose. Close deformation over the full clips and gear validation remain open.

The 127 active agent identities were compared against their audited Tripo archives by decoded base-color image pixels on skinned body meshes. All 51 original Tripo exports with embedded color retained that color texture in their active rig. At the audit snapshot, 29 other identities had fresh native Tripo textures staged on E:, with no matching color map in the active rig. For 47 identities no native color map existed in the audited exports. This is pixel lineage, not animation or artistic acceptance. Evidence: agent-delivery-audit/active-native-texture-lineage.csv.

The four native-texture story rigs passed Convoy Crossing with a handoff built by the production Python agent serializer from actual save data. Only the staged visual alias was overridden. The actual actions include Plasma Burst for Rook, Rifle Burst for Oracle and Longshot, Blade Strike for Null and Pistol Shot for all four. Exact models, 16 action captures and staged weapon placement passed. This capture harness selects base animation actions and does not prove that the real Pistol Shot dispatch draws the sidearm. That check remains open before promotion. Evidence: story-tripo-review/native-texture-real-loadout.
