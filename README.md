# PoE2 Craft

Application d'aide au crafting pour Path of Exile 2 : application complète
sur PC + overlay en jeu, verdicts clé en main, prix PoE Trade, builds,
astuces. Noms du jeu en anglais, explications en français.

## Mises à jour automatiques

Plus aucune construction manuelle. À chaque poussée de code sur `main`
(nouvelle version `MKxx` dans `overlay.py`), GitHub Actions
(`.github/workflows/release.yml`) :

1. construit les exécutables avec PyInstaller sur un runner Windows ;
2. construit l'installateur avec Inno Setup ;
3. crée la Release `MKxx` avec `PoE2-Craft-Installation.exe` en pièce jointe ;
4. met à jour `version.json`, que l'application lit pour proposer la
   mise à jour. Rien ne s'installe sans confirmation.

Les icônes voyagent dans `icones.zip.b64` (texte) et sont décodées par le
workflow avant la construction.

Application non affiliée à Grinding Gear Games. Art des items © Grinding
Gear Games, via poe2db.tw.
