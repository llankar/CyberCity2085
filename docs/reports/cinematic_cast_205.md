# Revue des cinq agents et du reflet de Wraith-7

Les montages muets `cast205.mp4` et `cast-dialogue205.mp4` sont dans
`E:/CyberCity2085-3d-runtime/previews/longshot-closeup`. La comparaison
et le dialogue suivent désormais le même ordre. Les cinq prises couleur
occupent chacune 168 images. Les 840 images décodées du dialogue sont
identiques à celles des sources, selon `dialogue205-frames.csv`.

| Début | Agent | Portrait Arcade | Revue en cours |
| --- | --- | --- | --- |
| 00:00 | Longshot | agent_male_49 | Côtes du débardeur trop larges, pièces du harnais peu contrastées. |
| 00:07 | Oracle | agent_male_16 | Col très volumineux par rapport à la largeur du visage. |
| 00:14 | Null | agent_female_06 | Revoir la couleur de la doublure et les panneaux de la veste. |
| 00:21 | Wraith-7 | robot_66 | Épaulette encore plus large que sur le portrait. Vérifier la silhouette et les jambes en marche. |
| 00:28 | Rook | agent_male_14 | Revoir la forme du col et la brillance du blouson. |

Seul Wraith-7 a été rendu à nouveau pour cette comparaison. Les prises
humaines et leurs réserves de synchronisation des versions sans textures
sont celles de la [revue précédente](cinematic_cast_200.md).

## Comparaison de l'épaulette

Dans `shoulder205b-compare.mp4`, l'ancienne prise est à gauche et la
nouvelle à droite. Les deux cadrages sont centrés sur l'épaule. Dans
les films 1080p réduits à 480 × 270 avec FFmpeg, la fenêtre de 62 × 66
pixels en (372, 144) contient 1 666 pixels de rouge supérieur à 240 et
de vert supérieur à 210 à l'image 23 de la version 204. Il en reste un
dans la même zone de la version 205b. La première correction 205
aplatissait les reflets. La seconde conserve les rayures et le reflet
du métal. La lumière sur la poitrine suit les pulsations du réacteur.

Le test natif du laboratoire a initialement rejeté le palladium du
plastron comme doublon après la modification 204. Le contrôle vérifie
désormais les huit finitions de base, les deux variantes du plastron et
les cinq de l'épaulette. Chaque variante reste partagée entre les pièces
correspondantes. Voir `../arrival-wraith-205-guard/results.csv` depuis
le dossier des prises. La matrice historique des 122 cartes précède
ces modifications.

## Reproduction des montages

Dans le dossier des prises, avec les polices Segoe UI et FFmpeg,
utiliser un dossier de sortie libre pour chaque nouvelle révision.
Les scripts de cette révision sont conservés avec les films.

```powershell
python cast205.py "$repo/assets/ui/portraits"
ffmpeg -v error -f concat -safe 1 -i cast-dialogue205.txt -an -c:v copy -movflags +faststart cast-dialogue205.mp4
python hash205.py
```

| Fichier | SHA-256 |
| --- | --- |
| cast205.mp4 | 81c2dd1be1f80c8552a5fc0716b3e03d3d0fe897d9d9a151da5c9f06902d5de3 |
| cast-dialogue205.mp4 | 241761f191d25f812a4339c4182282f29df2c2a10b88289f4c337f437b0bf5c6 |
