#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mise à jour automatique de l'application installée (MK18).

Demande de Sebastien : mettre à jour sans refaire un .exe à la main
chaque fois, produit public visé. Mécanisme complet, hébergement à
choisir : l'application lit maj.json (à côté de l'exécutable, ou
variable POE2_MAJ_URL) qui contient l'URL d'un petit fichier distant
version.json, par exemple hébergé sur GitHub Releases :

    {"version": "MK20",
     "url_installateur": "https://.../PoE2-Craft-Installation.exe",
     "notes": "Ce qui change, en français simple."}

Au lancement, si l'URL est configurée, vérification en arrière-plan :
si une version plus récente existe, l'application propose, télécharge
l'installateur dans le dossier temporaire, le lance et se ferme.
L'installateur Inno Setup (même AppId) remplace l'application sans
toucher historique.json ni reglages.json, qui vivent à côté de
l'exécutable et ne sont pas dans l'installateur.

Tant qu'aucune URL n'est configurée (hébergement pas encore choisi),
aucun appel réseau, et le bouton « Mises à jour » le dit clairement.
Aucune installation silencieuse : toujours la proposition d'abord.
"""
import json, os, re, subprocess, sys, tempfile, urllib.request
from pathlib import Path

ICI = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
DOSSIER_ECRITURE = Path(sys.executable).parent \
    if getattr(sys, "frozen", False) else ICI


def numero_version(version):
    m = re.search(r"(\d+)", version or "")
    return int(m.group(1)) if m else 0


def url_configuree():
    """URL du version.json distant : variable d'environnement d'abord,
    puis maj.json à côté de l'exécutable, puis celui livré."""
    url = os.environ.get("POE2_MAJ_URL", "").strip()
    if url:
        return url
    for chemin in (DOSSIER_ECRITURE / "maj.json", ICI / "maj.json"):
        try:
            donnees = json.loads(chemin.read_text(encoding="utf-8"))
            url = str(donnees.get("url_version", "")).strip()
            if url:
                return url
        except Exception:
            pass
    return ""


def verifier(version_actuelle, delai=8):
    """Retourne (etat, infos) : 'non_configure', 'a_jour',
    'disponible' ou 'erreur'. Aucun appel si non configuré."""
    url = url_configuree()
    if not url:
        return "non_configure", {}
    try:
        requete = urllib.request.Request(
            url, headers={"User-Agent": "PoE2-Craft"})
        with urllib.request.urlopen(requete, timeout=delai) as reponse:
            infos = json.loads(reponse.read().decode("utf-8"))
    except Exception as e:
        return "erreur", {"message": str(e)}
    if numero_version(infos.get("version")) > \
            numero_version(version_actuelle) and \
            infos.get("url_installateur"):
        return "disponible", infos
    return "a_jour", infos


def telecharger_et_lancer(url_installateur, delai=120):
    """Télécharge l'installateur puis le lance. Retourne le chemin.
    L'appelant ferme ensuite l'application pour laisser Inno Setup
    remplacer les fichiers ; historique et réglages restent intacts."""
    cible = Path(tempfile.gettempdir()) / "PoE2-Craft-Installation.exe"
    requete = urllib.request.Request(
        url_installateur, headers={"User-Agent": "PoE2-Craft"})
    with urllib.request.urlopen(requete, timeout=delai) as reponse, \
            open(cible, "wb") as f:
        while True:
            bloc = reponse.read(1 << 16)
            if not bloc:
                break
            f.write(bloc)
    if sys.platform.startswith("win"):
        subprocess.Popen([str(cible)], close_fds=True)
    return cible
