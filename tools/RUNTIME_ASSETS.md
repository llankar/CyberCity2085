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
par le dossier de l'instantané, puis recopier le contenu de `files/` à la
racine du clone en écrasant les pointeurs LFS. Ce procédé évite de télécharger
les médias de cette révision depuis GitHub LFS.

Les nouveaux médias restent soumis aux règles `.gitattributes` actuelles.
L'instantané ne modifie ni l'historique ni le quota distant.
