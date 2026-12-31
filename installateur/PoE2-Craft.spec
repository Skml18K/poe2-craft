# PyInstaller : deux exécutables, une maison deux portes.
# Construire sous Windows avec construire-exe.bat (voir LISEZ-INSTALLATEUR.txt).
# MK15 : tous les chemins sont absolus, calculés depuis l'emplacement de ce
# fichier (SPECPATH). Avant, les données étaient cherchées dans installateur\
# alors qu'elles vivent un dossier plus haut : échec probable chez Sebastien.
import os
RACINE = os.path.abspath(os.path.join(SPECPATH, ".."))
def chemin(*parties):
    return os.path.join(RACINE, *parties)
datas = [(chemin(f), ".") for f in ["builds.json", "build_cyclone.json",
         "crafting.json", "bases.json", "noms_fr_en.json", "noms_rares_fr_en.json",
         "uniques.json", "ligue.json", "maj.json",
         "LISEZ-MOI.txt", "SOURCES.md"]]
datas += [(chemin("icones"), "icones"), (chemin("astuces"), "astuces"),
          (chemin("exemples"), "exemples")]
for source, _ in datas:
    if not os.path.exists(source):
        raise SystemExit("Donnee introuvable pour PyInstaller : " + source)
app_a = Analysis([chemin("app.py")], pathex=[RACINE], datas=datas,
                 hiddenimports=[])
app_pyz = PYZ(app_a.pure)
app_exe = EXE(app_pyz, app_a.scripts, [], exclude_binaries=True,
              name="PoE2-Craft", console=False)
ov_a = Analysis([chemin("overlay.py")], pathex=[RACINE], datas=datas,
                hiddenimports=[])
ov_pyz = PYZ(ov_a.pure)
ov_exe = EXE(ov_pyz, ov_a.scripts, [], exclude_binaries=True,
             name="OverlayPoE2", console=False)
coll = COLLECT(app_exe, app_a.binaries, app_a.datas,
               ov_exe, ov_a.binaries, ov_a.datas,
               name="PoE2-Craft")
