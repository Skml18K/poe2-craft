#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Magasin partagé overlay + application complète (MK13).

Une seule application, deux portes connectées, comme Sebastien l'a
précisé le 30 décembre 2026 : ce qui est entré ou vérifié dans
l'overlay est stocké au même endroit que l'application complète, et
visible dans les deux. Historique prix + verdict par item alimenté
par les deux portes, réglages partagés (reglages.json, déjà commun),
et activation automatique de l'overlay quand le jeu démarre pendant
que l'application complète est ouverte, comme Mobalytics.

Détection du jeu : lecture de la liste des fenêtres/processus Windows
seulement. Aucune injection, aucune action dans le jeu, lecture
seule, conforme aux règles GGG déjà documentées dans PLAN.md.
"""
import json, subprocess, sys
from datetime import datetime
from pathlib import Path

ICI = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))  # données, exe ou source
DOSSIER_ECRITURE = Path(sys.executable).parent if getattr(sys, "frozen", False) else ICI
FICHIER_HISTORIQUE = DOSSIER_ECRITURE / "historique.json"
HISTORIQUE_MAX = 500
MUTEX_OVERLAY = "Local\\OverlayCraftPoE2_Sebastien"
# Noms de processus/fenêtre du jeu cherchés pour l'activation auto.
MOTIFS_JEU = ("pathofexile", "path of exile")


# ---------- Historique partagé ----------
def charger_historique(chemin=FICHIER_HISTORIQUE):
    try:
        donnees = json.loads(Path(chemin).read_text(encoding="utf-8"))
        return donnees if isinstance(donnees, list) else []
    except Exception:
        return []


def sauver_historique(entrees, chemin=FICHIER_HISTORIQUE):
    try:
        Path(chemin).write_text(
            json.dumps(entrees[-HISTORIQUE_MAX:], ensure_ascii=False,
                       indent=1), encoding="utf-8")
        return True
    except Exception:
        return False


def marquer_etat(entree_ref, etat, chemin=FICHIER_HISTORIQUE):
    """Change l'état d'un item (vendu / en vente / gardé) dans
    l'historique partagé.

    Recharge le fichier avant d'écrire, comme
    enregistrer_verification : l'autre porte a pu écrire entre-temps,
    on ne doit pas écraser ses entrées avec une copie périmée.
    Retourne la liste à jour, ou None si l'entrée est introuvable."""
    entrees = charger_historique(chemin)
    cible = None
    for e in entrees:
        if (e.get("identification") == entree_ref.get("identification")
                and e.get("date") == entree_ref.get("date")):
            cible = e
            break
    if cible is None:
        for e in entrees:
            if e.get("identification") == entree_ref.get("identification"):
                cible = e
                break
    if cible is None:
        return None
    cible["etat"] = etat
    sauver_historique(entrees, chemin)
    return entrees


def enregistrer_verification(identification, verdict, resume, source,
                             chemin=FICHIER_HISTORIQUE, quand=None,
                             stats=None, marche=None):
    """Écrit une vérification dans le magasin partagé, quelle que
    soit la porte (overlay en jeu ou application jeu fermé).
    Recharge le fichier avant d'écrire : l'autre porte a pu écrire
    entre-temps, on n'écrase jamais ses entrées."""
    entrees = charger_historique(chemin)
    quand = quand or datetime.now().strftime("%Y-%m-%d %H:%M")
    for e in entrees:
        if e.get("identification") == identification:
            e.update(verdict=verdict, resume=resume, date=quand,
                     source=source)
            # MK29 : stats sous le nom + marche à suivre stockées
            # avec l'item. Une relecture sans détail ne doit pas
            # effacer le détail déjà là.
            if stats:
                e["stats"] = list(stats)
            if marche:
                e["marche"] = marche
            sauver_historique(entrees, chemin)
            return e
    entree = {"identification": identification, "verdict": verdict,
              "resume": resume, "date": quand, "etat": "",
              "source": source,
              "stats": list(stats or []), "marche": marche or ""}
    entrees.append(entree)
    sauver_historique(entrees, chemin)
    return entree


# ---------- Détection du jeu et activation de l'overlay ----------
def jeu_detecte(titres_fenetres=None):
    """True si une fenêtre du jeu est ouverte (Windows).

    `titres_fenetres` injectable pour les tests sans Windows."""
    if titres_fenetres is None:
        titres_fenetres = _titres_fenetres_windows()
    for titre in titres_fenetres or []:
        bas = (titre or "").lower()
        if any(m in bas for m in MOTIFS_JEU):
            return True
    return False


def _titres_fenetres_windows():
    try:
        import ctypes
        from ctypes import wintypes
        user32 = ctypes.WinDLL("user32", use_last_error=True)
        titres = []

        @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        def rappel(hwnd, _lparam):
            longueur = user32.GetWindowTextLengthW(hwnd)
            if longueur:
                tampon = ctypes.create_unicode_buffer(longueur + 1)
                user32.GetWindowTextW(hwnd, tampon, longueur + 1)
                titres.append(tampon.value)
            return True

        user32.EnumWindows(rappel, 0)
        return titres
    except Exception:
        return []


def overlay_deja_ouvert():
    """True si l'overlay roule déjà (mutex nommé de overlay.py)."""
    try:
        import ctypes
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        handle = kernel32.OpenMutexW(0x00100000, False, MUTEX_OVERLAY)
        if handle:
            kernel32.CloseHandle(handle)
            return True
        return False
    except Exception:
        return False


def lancer_overlay():
    """Démarre l'overlay comme processus frère, même Python, même
    dossier : c'est la même application, l'autre porte."""
    try:
        exe = DOSSIER_ECRITURE / "OverlayPoE2.exe"
        if getattr(sys, "frozen", False) and exe.exists():
            subprocess.Popen([str(exe)], cwd=str(DOSSIER_ECRITURE))
        else:
            subprocess.Popen([sys.executable, str(ICI / "overlay.py")],
                             cwd=str(ICI))
        return True
    except Exception:
        return False
