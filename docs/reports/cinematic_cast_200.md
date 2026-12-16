# Revue des cinq agents en mouvement

Les fichiers de travail se trouvent dans `E:/CyberCity2085-3d-runtime/previews/longshot-closeup`.
Le dialogue est un montage muet sous-titré des cinq prises Godot en plein cadre.
Dans la comparaison, les deux rendus sont recadrés au centre à côté du portrait Arcade.
Leurs noms de fichiers indiquent les révisions utilisées. Le rendu sans textures
de Longshot et de Null précède leur dernière retouche de surface.

| Début du dialogue | Agent | Référence Arcade | Point à revoir |
| --- | --- | --- | --- |
| 00:00 | Longshot | agent_male_49 | Varier les volumes du dessus de la coupe et comparer le grain du débardeur au portrait. |
| 00:07 | Oracle | agent_male_16 | Vérifier les brins isolés en contre-jour et la souplesse des lèvres. |
| 00:14 | Null | agent_female_06 | Comparer le drapé du col, le relief des plaques et la longueur de la mèche sur la joue. |
| 00:21 | Wraith-7 | robot_66 | Rapprocher la patine du plastron et la lumière du réacteur de la référence. |
| 00:28 | Rook | agent_male_14 | Revoir la hauteur du col, la brillance du blouson et les reflets dans les cheveux. |

## Vérification

- Les dix sources H.264 ont chacune 168 images en 1920 x 1080 à 24 images par seconde.
- Les deux montages ont chacun 840 images et durent 35 secondes. Les coupes du dialogue tombent aux images 168, 336, 504 et 672.
- Les images décodées du dialogue correspondent aux 840 images des sources couleur. Les empreintes des fichiers source et les bornes se trouvent dans `dialogue200-frames.csv`.
- Les planches `cast-dialogue200.png`, `cast200.png` et `caption200.png` montrent les coupes, les paires et les cinq sous-titres.
- Les dix prises sont des rendus de revue. Les comparaisons restent ouvertes. Aucun doublage ni montage en jeu ne sont validés par ces fichiers.

## Reproduction locale

Depuis le dossier des prises, avec FFmpeg et les polices Segoe UI de Windows, passer à `cast200.py` le chemin absolu de `assets/ui/portraits` dans le dépôt. La liste de concaténation et les scripts de revue ont été conservés avec les prises.

```powershell
python cast200.py "$repo/assets/ui/portraits"
ffmpeg -y -v error -f concat -safe 1 -i cast-dialogue200.txt -an -c:v copy -movflags +faststart cast-dialogue200.mp4
python hash200.py
```

## Empreintes SHA-256 des deux montages

- cast200.mp4 282d601721ddfa46b02310590982ab06bab6c68a6167bba3db24c55581b5636d
- cast-dialogue200.mp4 1e0b693bee5f60e70534f253e164122ef81951a0cf9f21320caf5bc480794653
