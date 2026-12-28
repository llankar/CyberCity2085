# Médias du jeu hors GitHub LFS

Le dossier Synology voisin `CyberCity2085-RuntimeAssets` contient des instantanés
identifiés par le SHA du commit. Chaque instantané contient les fichiers ordinaires
sous `files/` aux chemins du dépôt et un `manifest.json` avec leurs tailles et
empreintes SHA-256. Le catalogue 3D utilisé sur ce poste reste sur
`E:/CyberCity2085-3d-runtime`.

Depuis un checkout propre et matérialisé, créer un instantané avec Python 3.11+
et Git LFS installé :

```powershell
python tools/export_lfs_snapshot.py ../CyberCity2085-RuntimeAssets
```

Un dossier portant le SHA complet est publié après validation de chaque fichier.
Un dossier `.partial` signale un export interrompu ou invalide.

Pour repartir de cet instantané sur une autre machine, attendre que Synology
Drive ait téléchargé tous les fichiers. Puis, dans un **nouveau dossier de
travail**, cloner avec `GIT_LFS_SKIP_SMUDGE=1`, extraire le commit identifié
par le dossier de l'instantané, ou un commit possédant le même jeu de médias.
Depuis la racine du clone, exécuter les commandes suivantes. La première
vérifie le miroir seul. La deuxième remplace les pointeurs et protège les
fichiers locaux qui diffèrent du commit.

```powershell
python -m tools.restore_lfs_snapshot $snapshot --check
python -m tools.restore_lfs_snapshot $snapshot
```

`$snapshot` désigne le dossier Synology contenant `manifest.json` et `files/`.
Ce procédé évite de télécharger les médias de cette révision depuis GitHub LFS.

Les nouveaux médias restent soumis aux règles `.gitattributes` actuelles.
L'instantané ne modifie ni l'historique ni le quota distant.

Le 28 décembre 2026, le miroir `b611896632cf00230a592c6cdaedfec48fccf8d6`
correspondait toujours à l'inventaire des médias du checkout principal.
La vérification intégrale a couvert 2 061 fichiers (6 522 657 541 octets).
La procédure de restauration a également contrôlé les fichiers déjà présents
sur ce poste. Les tests couvrent le remplacement des pointeurs et la protection
des modifications locales. La synchronisation sur un autre poste reste à vérifier.
