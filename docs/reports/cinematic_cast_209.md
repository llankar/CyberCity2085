# Revue 209 des cinq agents

Dans `E:/CyberCity2085-3d-runtime/previews/longshot-closeup`, les montages
`cast209.mp4` (portraits, couleur et géométrie) et `cast-dialogue209.mp4`
(dialogue muet sous-titré) durent 35 secondes à 24 images/s en 1080p.
Le contrôle `hash209.py` a comparé les 840 images décodées du dialogue
aux cinq prises couleur. Voir `dialogue209-frames.csv`. Les échantillons
de la planche `cast209.png` sont aux images 25 et 109 de chaque prise.

| Début | Agent | Source couleur | À revoir |
| --- | --- | --- | --- |
| 00:00 | Longshot | longshot208chd-color | Arrondi du « ou », élévation de la coiffure et volume des sangles latérales. |
| 00:07 | Oracle | oracle198hd-color | Réduire le volume du col et comparer la hauteur de nuque à agent_male_16. |
| 00:14 | Null | null209chd-color | Raccourcir la mèche sur la joue et contrôler la jonction du col derrière les cheveux. |
| 00:21 | Wraith-7 | wraith205bhd-color | Largeur des épaules et profil des jambes en marche. |
| 00:28 | Rook | rook-v172b-hd | Reflets verts sur le cuir et ligne du col. |

## Null

Le regard converge à 1,48 m. Les six incisives s'assombrissent au repos.
Le contrôle des trois dialogues dans `studio_question.gd` vérifie maintenant
les yeux et l'exposition des dents de Null à chaque prise. Le premier essai
de doublure avait reçu le sergé sans le réglage de surface. Le second
atténuait trop les plis. Le contrôle GPU à 53/24 s mesure la variation du
canal bleu entre la boucle d'oreille et la plaque du col. L'écart type
atteint 11,7 sur 255 dans la capture finale `n209c.png`.

Les quatre filets dorés partagent les poids de la plaque. Le fichier
`Null.blend` rouvert avec Blender 4.5.9 contient les quatre pièces et
`null_face.png` intégré. Les GLB du dépôt et du rendu portent l'empreinte
`9592696f3681df1564e7defaab16e962e775cd731a5dcfaa77e2a886bd3abf3a`.
Les six paires de poses de `null209chd-color.png` et `null209chd-clay.png`
ont été examinées. La vidéo `null209-compare.mp4` place la version 187 à
gauche et la 209c à droite. Les autres prises de référence sont conservées.

Le retour tactique du parking a été rejoué après le dernier réglage de
brillance du sergé. Le chargement, le retour au plateau et les contrôles
de sélection et de déplacement passent dans `../arrival-null-209c/results.csv`.
La campagne empaquetée, la manette et la validation artistique globale
restent à vérifier.
