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
