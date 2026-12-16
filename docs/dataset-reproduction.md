# Vérifier la livraison hors ligne

Depuis une copie du backend 76a6f60b2b71cc02fb94b985ca0359aedb1e9675 avec ses dépendances Python, Pillow, NumPy et requests, extraire Meknes-Audit.zip à la racine. Utiliser une copie dédiée. Exécuter dans PowerShell depuis la racine, avec les archives dans le répertoire indiqué.

```powershell
$lots = Read-Host "Répertoire des archives"
Get-Content (Join-Path $lots SHA256SUMS) | ForEach-Object {
  $hash, $name = $_ -split '  ', 2
  if ((Get-FileHash (Join-Path $lots $name)).Hash -ne $hash) { throw $name }
}
foreach ($lot in 'Strict','Reserve') {
  Expand-Archive (Join-Path $lots "Meknes-$lot.zip") "workspace-data/lots/$lot"
  New-Item -ItemType Directory -Force workspace-data/vision-final/images | Out-Null
  Copy-Item "workspace-data/lots/$lot/images/*.jpg" workspace-data/vision-final/images
}
python -m scripts.validate_dataset
python -m scripts.collect_gallery data/vision-final/manifest.json workspace-data/vision-final/images
python -m pytest -q tests/test_vision_dataset.py
python -m scripts.package_dataset workspace-data/export
```

Attendu pour ce gel, 349 JPEG vérifiés, 256 entrées strictes et similar vide. Les ZIP reconstruits peuvent varier avec les dates des fichiers. Comparer les SHA-256 des JPEG et du manifeste. Les poids ONNX ne sont pas nécessaires à la constitution des lots.

Dans le clone de collecte uniquement, le cache complet contient également les candidats rejetés. Pour rejouer le tri et la construction, lancer successivement les modules scripts.qara_entrance, scripts.audit_dataset --new-only --downloaded data/vision-final/pool.json, scripts.review_dataset, scripts.build_dataset, scripts.validate_dataset et scripts.register_dataset avec python -m. La revue est figée par empreinte. Tout nouveau fichier nécessite sa propre décision visuelle. Les requêtes web ont des résultats variables et ne font pas partie de la vérification hors ligne.
