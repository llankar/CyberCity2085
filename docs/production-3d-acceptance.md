# Catalogue 3D de production et combat tactique

**CHANTIER GLOBAL INCOMPLET**

Package Windows de référence sur `E:/CyberCity2085-builds/cybercity-build-4e6225d24fac4b81971ad597c7161a70/dist/CyberCity2085`. Par rapport au candidat audité précédent, seuls trois GLB d’intérieurs changent parmi 346, et leurs six identifiants passent l’import natif dans le nouveau package.

| Exigence | Preuve et portée | Reste |
|---|---|---|
| Cartes 3D et géométrie tactique | 122 identifiants importés depuis 92 GLB avec le Godot du package. Les 122 PNG source et distribués concordent avec les SHA-256 des relevés. Les tests de catalogue couvrent les variantes partagées et des changements ciblés de géométrie et d’occultation. | La concordance des PNG établit leur intégrité. La jouabilité des relevés est vérifiée par échantillon de combats et de cartes. |
| Finition des cartes | 122 cadrages initiaux natifs Full HD répertoriés. Des comparaisons rapprochées existent pour les retouches de matériaux, ponts, rails, pièces intérieures et Wasteland. | Nombre de cartes artistiquement finalisées sur toute leur surface et aux différents angles : NOT VERIFIED. Revoir d’abord les sommets de murs et le mobilier des intérieurs les plus répétitifs. |
| Identités et animations | 250 modèles exacts importés, dont 230 avec des animations et 20 épaves aériennes statiques. Les tests natifs couvrent les actions des agents et ennemis et la sélection des véhicules. Les 20 animaux mutants ont une revue de silhouette par identifiant sur deux terrains. | Nombre de silhouettes artistiquement finalisées : NOT VERIFIED. Le contraste de deux animaux a été ajusté sur le catalogue actif. Ces textures sont postérieures au package de référence. |
| Combat et performances | Les combats isolés du lot couvrent la cadence, le mouvement, les impacts, les soins, le soutien PSI, le repérage allié et les phases denses. Factory Floor atteint 8,48 à 8,98 ms au p95 sur trois phases avec cinq alliés et neuf ennemis, sur RTX 5070 Ti. Les variantes fusil et soutien gagnent aux tours 6 et 7 sur Factory Floor et aux tours 3 et 4 sur Convoy Crossing. | Les 30 simulations Python couvrent cinq compositions. Les deux comparaisons Godot isolent le remplacement d’un membre face à trois ennemis. Convoy utilise les PV d’un déploiement de niveau 4 et du drone du catalogue. Les autres paramètres restent contrôlés par le scénario. |
| Distribution | EXE autonome vérifié avec un PATH système et un profil utilisateur isolé. Le catalogue livré comprend 346 GLB. Les deux exports biologiques retouchés concordent avec les modèles approuvés et passent dans des tours ennemis. | Refaire les contrôles du contenu et du lancement après les prochaines modifications distribuées. |

Preuves du nouveau package et de la comparaison fusil et soutien sur `E:/CyberCity2085-3d-lab/outputs/factory-composition-comparison`. L’audit exhaustif du candidat précédent figure dans `outputs/current-portable-acceptance`. Les rapports de cadrage initiaux sont dans `outputs/dec03-map-tactical-review`.

Commande des tests ciblés depuis la racine du dépôt

```powershell
python -m pytest experiments/2d_to_3d/test_preproduction_catalog.py experiments/2d_to_3d/test_actor_catalogue_textures.py tests/test_mixed_squad_balance.py -q --junitxml=E:/CyberCity2085-3d-lab/outputs/current-portable-acceptance/targeted.xml
```

Le registre de ce lot compte trois contrôles effectués sur trois, avec les imports natifs, l’intégrité des cartes et le lancement isolé. Les 133 tests ciblés passent. L’ensemble du jeu et les scènes de campagne restent hors de ce relevé.
