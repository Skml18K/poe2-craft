#!/usr/bin/env python3
"""Overlay de craft PoE2 — fenêtre toujours au-dessus du jeu.

Interface par sections (demande de Sebastien, 29 décembre 2026) :
intuitive et fluide, pas une seule page qu'on scroll sans fin.
Le verdict reste TOUJOURS visible en haut, peu importe la section
ouverte. Sections :
  1. Mon craft    : build + pièce choisis, mods cibles, étapes + pourquoi
  2. Revente      : les 28 cibles à crafter pour revendre
  3. Uniques      : les uniques recherchés (gros prix) et les communs
  4. Items blancs : quoi faire d'une base Normal ramassée par le loot filter
  5. Matériaux    : orbs, Essences, omens, runes... et pourquoi chacun
  6. Idols        : bientôt — quelle map faire pour tel Idol

Usage (voir LISEZ-MOI.txt) :
  1. Lance ce fichier (double-clic sur LANCER.bat, ou : python overlay.py)
  2. Dans le jeu : souris sur l'item, Ctrl+C (le jeu copie le texte)
  3. Appuie sur Insert : l'overlay lit le presse-papiers UNE fois, à ta
     demande, affiche le verdict en haut et ouvre la section qui correspond.
     (F10 et le 0 du pavé numérique font la même chose.)
  4. Appuie sur Home pour cacher l'overlay, Home encore pour le ramener.
     (F11 et le . du pavé numérique aussi.) Insert pendant qu'il est
     caché le ramène avec le verdict.
     Pas F8/F9 : sur le clavier de Sebastien ce sont des touches média
     (Fn+F8 part la musique), constaté le 29 décembre 2026.

Lecture seule : aucune action envoyée au jeu, aucune automatisation,
aucune surveillance continue du presse-papiers. Conforme au design décrit
dans PLAN.md (règles GGG : une lecture par touche manuelle).
Le jeu de Sebastien est en FRANÇAIS (découvert le 29 décembre 2026
23 h 34 : « Rareté: Normal / Espadon ») : l'analyse comprend le texte
copié en français ET en anglais, mais l'affichage des noms d'items,
de mods et de matériaux reste en ANGLAIS, comme il l'a demandé
(« les noms, tu restes en anglais »). Explications en français.

Code couleur (MK2, demande de Sebastien le 29 décembre 2026 23 h 29) :
ROUGE = obligatoire / essentiel à ne pas manquer ;
BLEU PÂLE = bonus, agréable à avoir mais pas obligatoire.
La légende reste visible sous la box verdict, dans toutes les sections.

Diagnostic (MK3, panne du 29 décembre 2026 23 h 32 : même le bouton
« Lire l'item copié » ne donnait rien de visible chez Sebastien) :
une lecture qui échoue ne se tait plus jamais. La box verdict dit
clairement si le presse-papiers est VIDE, s'il contient autre chose
qu'un item PoE2 (avec longueur + aperçu tronqué du contenu réel),
ou si l'analyse a planté (erreur affichée en rouge).

Prix connecté (MK4, demandes de Sebastien le 29 décembre 2026
23 h 55-23 h 58) : le panneau Prix sous le verdict affiche le prix
estimé depuis les annonces réelles en ligne de PoE Trade (site
officiel, lecture seule, voir prix.py).
MK5 (30 décembre 2026, retour de Sebastien : « quand je fais voir
les prix, ça m'envoie sur PoE direct. Il y a pas moyen de faire
comme l'autre application là de trade là qui donne les prix
directement sur l'application? ») : comme Awakened PoE Trade, le
price-check part TOUT SEUL dès la lecture de n'importe quel item
(rare, magique, unique, blanc — peu importe le verdict ; MK4 ne le
lançait que pour certains verdicts, d'où le bouton navigateur seul
visible chez lui) et les annonces comparables détaillées (prix,
vendeur, mods clés) s'affichent DANS le panneau Prix de l'overlay.
Le navigateur n'est plus qu'un petit repli secondaire. Indicateur permanent
« ● Connecté à PoE Trade » (vert) / « ● Hors ligne » (rouge),
vérifié légèrement toutes les 60 s. Le prix affiché se rafraîchit
tout seul toutes les 3 minutes tant que l'item reste à l'écran
(arrêt et message clair si l'API dit 429). Si l'item est déjà bon
mais incomplet, l'application montre aussi le prix estimé une fois
fini (recherche avec le mod manquant), les étapes de craft précises,
le coût approximatif des matériaux, et si c'est un pari ou une
amélioration ciblée. Jamais de prix inventé.

MK7 (30 décembre 2026) : Sebastien en jeu, verdict CONTINUER qui
disait seulement « Exalted Orb : il reste 2 place(s)... l'omen
force le bon côté », sans dire QUEL omen ni la marche à suivre.
Depuis MK7, tout CONTINUER/CRAFTER donne la marche à suivre
complète et numérotée dans la boîte de verdict (omen exact par son
nom anglais, ordre d'activation, orb, mod espéré en rouge/bleu
pâle, relecture Ctrl+C + Insert, critères d'arrêt), les places
libres sont comptées par côté (prefix/suffix) quand les mods sont
reconnus — et dites inconnues sinon — et un frein économique
empêche le CONTINUER automatique sur un item dont les mods actuels
ne sont pas les mods cibles (son quarterstaff : VENDRE TEL QUEL,
avec la marche quand même donnée s'il tient à essayer).
MK6 (30 décembre 2026) : capture de Sebastien, panneau Prix vide
(« 12332 annonce(s)... aucun prix comparable propre ») et fenêtre
maximisée plein écran ultrawide, texte minuscule. Recherche de prix
maintenant étroite d'abord (base + mods) avec élargissement par
étapes dit dans le panneau, toutes les devises affichées telles
qu'annoncées (jamais de panneau vide s'il existe des annonces), et
la fenêtre refusait la maximisation pour garder le texte lisible.
MK8 (30 décembre 2026) : Sebastien a choisi « Remets le plein
écran, mais avec le texte qui grossit pour rester lisible ». La
maximisation est donc de nouveau permise (bouton et double-clic sur
la barre de titre), et toutes les polices grossissent en douceur
avec la fenêtre au-delà de la taille de base 640x900, échelle
bornée : en plein écran ultrawide le texte est nettement plus gros
qu'en MK5 maximisé, sans devenir géant. À la taille de base, les
tailles approuvées par Sebastien ne changent pas. Home ramène la
fenêtre dans l'état où elle était, maximisée si elle l'était.

MK9 (30 décembre 2026) : refonte esthétique demandée après
comparaison côte à côte avec l'overlay Mobalytics, dont Sebastien
aime le rendu : fenêtre sombre bleutée semi-transparente, cartes
douces aux coins arrondis, texte blanc cassé, espacements qui
respirent, et un curseur de transparence directement dans
l'overlay (opacité réglable de 70 à 100 %, défaut 94 %, choix
mémorisé dans reglages.json). Contenu et comportement inchangés :
mêmes verdicts, même marche à suivre, mêmes prix, mêmes touches,
même plein écran avec texte qui grossit, même rouge obligatoire /
bleu pâle bonus. Les boîtes verdict et Prix ajustent leur hauteur
au contenu pour ne plus laisser de gros blocs vides.

MK10 (30 décembre 2026) : en essayant MK8 puis MK9, Sebastien a
vérifié plusieurs items d'affilée, l'indicateur a affiché « Hors
ligne (PoE Trade) » et le panneau « trop de demandes... 297
secondes » : il a cru l'application déconnectée. C'était la limite
API (429). Maintenant : un seul travailleur, une file d'attente de
vérification affichée dans le panneau Prix (en cours, en attente,
prêts, avec « mets-le de côté dans ton stash » pour continuer de
vider sa sacoche), rythme prudent sous les limites (rafale de 4,
puis 1 recherche toutes les 12 s), cache avant toute recherche,
rafraîchissement seulement si file vide et quota disponible, et
en limite quand même : indicateur « Limite PoE Trade atteinte,
reprise dans X min Y s » avec compte à rebours et reprise
automatique dans l'ordre. « Hors ligne » = vraie absence de
connexion seulement. Le verdict local reste immédiat, sans API.

MK11 (30 décembre 2026) : Sebastien ne pouvait pas être sûr que le
résultat de la file correspondait au bon item de son stash, parce
que le nom lu restait en français dans l'application alors qu'il
cherche le nom anglais dans son jeu. Partout où un item est nommé
(verdict, file en cours et en attente, résultats prêts, panneau
Prix), l'identification est maintenant : numéro stable de session,
nom anglais d'abord, nom français lu entre parenthèses quand il
diffère, rareté, ilvl et deux mods repères dans la file et le prix.
Exemple : « #1 · Vortex Crusher —
Rare, ilvl 77 ». Si le nom anglais complet n'est pas connu, la base
anglaise reconnue passe en premier avec le nom lu, sinon l'inconnu
est dit franchement ; aucune traduction n'est inventée. Les mods du
verdict sont en anglais d'abord, français lu en secondaire.

MK12 (30 décembre 2026) : Sebastien ne voyait plus la troisième
zone, ses sections avec Mon craft (quelle arme, quels gants...),
parce que verdict + file bilingue + panneau Prix réclamaient trop
de hauteur à 640x900 et écrasaient le bas. Mise en page en grille
à hauteurs bornées : verdict en haut, prix et file au milieu,
sections en bas avec hauteur minimale garantie, boutons du bas
toujours visibles. Quand un texte dépasse sa boîte bornée, il
défile dans sa boîte avec une barre de défilement propre, au lieu
de pousser les sections hors fenêtre. Le texte garde ses tailles
approuvées : c'est la répartition qui change, pas la lisibilité.

Sans fenêtre (test) :  python overlay.py --test exemples/epee-bonne.txt epee-2m
"""
import json, math, re, sys, traceback
from pathlib import Path

ICI = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))  # données, exe ou source
sys.path.insert(0, str(ICI))
from moteur import (parser_item, evaluer_complet, analyser,  # noqa: E402
                    cibles_revente, correspond, sert_au_build,
                    identification_item, ligne_mod_affichee, stats_item)
import prix as module_prix  # noqa: E402
import partage  # noqa: E402  magasin partagé avec l'application complète

# --- Touches (faciles à changer ici, en haut du fichier) ---
# Chaque action a PLUSIEURS touches équivalentes : si le clavier ou un
# autre programme en intercepte une, les autres marchent encore.
# Format : (nom affiché, code Windows VK, nom tkinter pour le repli local)
# Pourquoi pas F8/F9 : sur le clavier de Sebastien, ce sont des touches
# média/fonction (F8 tout court ne fait rien, Fn+F8 part la musique,
# constaté le 29 décembre 2026). Insert/Home ne sont ni média, ni
# utilisées par PoE2, et se pèsent d'un doigt, sans Shift/Alt/Fn.
TOUCHES_LIRE = [("Insert", 0x2D, "Insert"),        # touche principale
                ("F10", 0x79, "F10"),
                ("Pavé num. 0", 0x60, "KP_0")]
TOUCHES_CACHER = [("Home", 0x24, "Home"),          # touche principale
                  ("F11", 0x7A, "F11"),
                  ("Pavé num. .", 0x6E, "KP_Decimal")]
TOUCHE = TOUCHES_LIRE[0][0]          # nom affiché : lire l'item copié
TOUCHE_CACHER = TOUCHES_CACHER[0][0]  # nom affiché : cacher / ramener
# --- Transparence réglable dans l'overlay (MK9, demande de
# Sebastien le 30 décembre 2026 après comparaison avec Mobalytics :
# monter ou descendre la transparence directement dans l'overlay).
# Curseur en pourcentage d'opacité : 100 = opaque, minimum 70 pour
# que le texte blanc reste lisible même par-dessus une map claire
# (en dessous, le fond du jeu traverse trop et le texte se perd).
# Défaut 94 : presque opaque, juste assez doux. Le choix est
# mémorisé dans reglages.json, à côté de l'application.
OPACITE_DEFAUT = 94
OPACITE_MIN = 70
OPACITE_MAX = 100
FICHIER_REGLAGES = (Path(sys.executable).parent if getattr(sys, "frozen", False) else ICI) / "reglages.json"


def borner_opacite(valeur):
    """Opacité en pourcentage, bornée [70, 100] (testable sans fenêtre)."""
    try:
        valeur = float(valeur)
    except (TypeError, ValueError):
        return OPACITE_DEFAUT
    return max(OPACITE_MIN, min(OPACITE_MAX, round(valeur)))


def lire_opacite():
    """Opacité mémorisée au dernier réglage, sinon le défaut."""
    try:
        donnees = json.loads(FICHIER_REGLAGES.read_text(encoding="utf-8"))
        return borner_opacite(donnees.get("opacite"))
    except Exception:
        return OPACITE_DEFAUT


def sauver_opacite(pourcentage):
    """Mémorise le choix ; un échec d'écriture ne casse rien."""
    try:
        FICHIER_REGLAGES.write_text(
            json.dumps({"opacite": borner_opacite(pourcentage)}),
            encoding="utf-8")
    except Exception:
        pass


VERSION = "MK31"       # affichée dans le titre : on sait quelle copie roule

# --- Prix connecté PoE Trade (MK4, panneau intégré MK5) ---
# League pour les prix : changer ici si Sebastien change de league
# (ex. "Standard", "HC Conquerors of Wraeclast").
LIGUE_PRIX = "Conquerors of Wraeclast"
PRIX_RAFRAICHIR_SECONDES = 180   # le prix affiché se rafraîchit seul
CONNEXION_VERIFIER_SECONDES = 60  # indicateur connecté / hors ligne
# MK5 : plus de liste de verdicts qui déclenchent le prix. Tout item
# lu (rare, magique, unique, blanc, peu importe le verdict) lance le
# price-check automatique dans le panneau Prix, comme Awakened PoE
# Trade. MK4 excluait CONTINUER / VENDRE AU VENDEUR / UNIQUE COMMUN /
# GARDER POUR CRAFT : Sebastien ne voyait alors que le bouton
# navigateur, sans prix dans l'application.

# --- Tailles d'écriture (demande de Sebastien, 29 décembre 2026 23 h 26 :
# « agrandisses un peu l'écriture dans les pages, dans la box
# commentaires, quand tu ecris pourquoi, comment, les effets »).
# Lecture confortable en jeu, sans coller son nez à l'écran :
# textes courants 10 -> 13, verdict encore plus gros et gras.
# Pour ajuster : changer ces chiffres ici, tout suit.
POLICE = "Segoe UI"
TAILLE_BANDEAU = 15     # VERDICT : ... en haut, gras
TAILLE_VERDICT = 13     # box verdict + pourquoi, toujours visible
TAILLE_TEXTE = 13       # box commentaires : pourquoi/comment/effets
TAILLE_LISTE = 12       # listes de choix (cibles, uniques, matériaux)
TAILLE_BOUTON = 12      # boutons de sections et du bas
TAILLE_INTRO = 12       # petites phrases d'intro des sections
TAILLE_PRIX_GROS = 17   # prix suggéré en gros dans le panneau Prix
TAILLE_PETIT_BOUTON = 10  # petit bouton secondaire « PoE Trade ↗ »

# --- Plein écran + texte qui grossit (MK8, choix de Sebastien le
# 30 décembre 2026 : « Remets le plein écran, mais avec le texte qui
# grossit pour rester lisible »). MK6 bloquait la maximisation parce
# que sur son ultrawide 3440x1392 le texte MK5 restait minuscule.
# Maintenant : maximisation permise, et au-delà de la taille de base
# 640x900 toutes les polices grossissent en douceur avec la fenêtre.
# Échelle = 1 + 0,55 x (racine carrée du rapport des surfaces - 1),
# bornée entre 1,0 et 1,75 : douce en redimensionnement modéré,
# nettement plus gros en plein écran ultrawide, jamais géant absurde.
# À 640x900 ou plus petit : échelle 1, tailles MK7 approuvées intactes.
LARGEUR_BASE = 640
HAUTEUR_BASE = 900
ECHELLE_POLICE_MAX = 1.75
ECHELLE_POLICE_DOUCEUR = 0.55


def echelle_police(largeur, hauteur):
    """Facteur d'agrandissement des polices pour une taille de fenêtre.
    640x900 (base) ou plus petit -> 1,0 (tailles approuvées).
    Plus grand -> grossit en douceur, borné à ECHELLE_POLICE_MAX."""
    if largeur <= 0 or hauteur <= 0:
        return 1.0
    rapport_surface = (largeur / LARGEUR_BASE) * (hauteur / HAUTEUR_BASE)
    if rapport_surface <= 1.0:
        return 1.0
    echelle = 1.0 + ECHELLE_POLICE_DOUCEUR * (math.sqrt(rapport_surface) - 1.0)
    return min(ECHELLE_POLICE_MAX, echelle)


def taille_echellee(taille_base, echelle):
    """Taille de police arrondie, jamais sous la taille de base."""
    return max(taille_base, round(taille_base * echelle))


def tailles_police(largeur, hauteur):
    """Toutes les tailles affichées pour une fenêtre donnée (testable
    sans fenêtre : c'est ce qui est rapporté pour 640x900 vs ultrawide)."""
    e = echelle_police(largeur, hauteur)
    return {"echelle": round(e, 3),
            "bandeau": taille_echellee(TAILLE_BANDEAU, e),
            "verdict": taille_echellee(TAILLE_VERDICT, e),
            "texte": taille_echellee(TAILLE_TEXTE, e),
            "liste": taille_echellee(TAILLE_LISTE, e),
            "bouton": taille_echellee(TAILLE_BOUTON, e),
            "intro": taille_echellee(TAILLE_INTRO, e),
            "prix_gros": taille_echellee(TAILLE_PRIX_GROS, e),
            "petit_bouton": taille_echellee(TAILLE_PETIT_BOUTON, e)}

def plafonds_hauteur(largeur, hauteur):
    """MK12 : lignes maximales des boîtes verdict/file/prix et
    hauteur minimale garantie de la zone des sections.

    Le calcul se fait en hauteur « de base » (hauteur réelle divisée
    par l'échelle des polices) : en plein écran ultrawide, les
    polices sont plus grosses mais la fenêtre est aussi beaucoup
    plus large, donc les textes se replient sur moins de lignes.
    À 640x900 : verdict 6 lignes, file 4, prix 5, sections au
    moins 205 px. Au-delà, le surplus va d'abord aux sections,
    puis un peu aux boîtes. En fenêtre réduite, les boîtes se
    bornent plus fort et défilent en interne : rien n'est coupé.
    """
    echelle = echelle_police(largeur, hauteur)
    hauteur_base = hauteur / echelle if echelle else hauteur
    if hauteur_base >= 1000:
        verdict, fichier, prix, contenu = 7, 5, 6, 230
    elif hauteur_base >= 850:
        verdict, fichier, prix, contenu = 6, 4, 5, 205
    else:
        verdict, fichier, prix, contenu = 4, 2, 3, 175
    return {"verdict": verdict, "file": fichier, "prix": prix,
            "contenu_min": round(contenu * echelle)}


SECTIONS = ["Mon craft", "Revente", "Uniques",
            "Items blancs", "Matériaux", "Astuces ligues",
            "Idols (bientôt)"]

COULEURS = {"REUSSI": "#3ddc84", "CONTINUER": "#ffd54f", "VENDRE": "#ff6b6b",
            "GARDER POUR CRAFT": "#3ddc84", "VENDRE AU VENDEUR": "#aaaaaa",
            "CRAFTER POUR REVENDRE": "#4fc3f7", "VENDRE TEL QUEL": "#ffb74d",
            "UNIQUE RECHERCHE": "#e040fb", "UNIQUE COMMUN": "#aaaaaa",
            "UNIQUE A VERIFIER": "#ffd54f"}

# --- Code couleur MK2 (Sebastien, 29 décembre 2026 23 h 29 :
# « je veux qu'obligatoire soit en rouge » + « bonus en bleu pâle »).
# Rouge lisible sur fond sombre, bleu pâle bien distinct du blanc.
ROUGE_OBLIGATOIRE = "#ff5252"
BLEU_PALE_BONUS = "#a8d8ff"

# --- Palette MK9 (refonte esthétique, 30 décembre 2026) ---
# Rendu doux façon Mobalytics, à notre façon : fond bleu-gris très
# foncé, cartes légèrement plus claires aux coins arrondis, bordures
# discrètes, texte blanc cassé, accents sobres. Le rouge obligatoire
# et le bleu pâle bonus ci-dessus ne changent pas d'un poil.
FOND = "#161a23"            # fond de la fenêtre, bleu-gris très foncé
CARTE = "#202634"           # cartes (verdict, sections, listes)
CARTE_CLAIRE = "#2a3247"    # survol, sélection, piste du curseur
BORDURE = "#343e55"         # bordure discrète des cartes
TEXTE = "#f2f4f8"           # blanc cassé
TEXTE_DOUX = "#aeb9cc"      # texte secondaire, intros, vendeur
ACCENT = "#7cc7ff"          # accent sobre (bouton actif, curseur)
ACCENT_FOND = "#2c4a6b"     # fond du bouton de section actif
BOUTON_FOND = "#232b3d"     # bouton au repos
BOUTON_SURVOL = "#2e3850"   # bouton sous la souris
PRIX_FOND = "#182720"       # carte Prix, vert très foncé adouci
PRIX_BORDURE = "#2e4a3a"
PRIX_TITRE = "#a7e8c3"
PRIX_GROS = "#69f0ae"
ALERTE_FOND = "#45222b"
ALERTE_TEXTE = "#ffd9de"

# Mentions à colorer dans les textes libres (verdict, uniques,
# matériaux...). Volontairement ciblé : on ne peint pas tout en rouge,
# seulement l'obligatoire et les avertissements à ne pas manquer.
# L'ordre compte : les motifs longs/généraux passent avant les mots seuls.
MOTIFS_SURLIGNAGE = [
    # Lignes de mods cibles déjà marquées (repli si texte libre)
    (r"^[^\n]*\(OBLIGATOIRE\)$", "obligatoire"),
    (r"^[^\n]*\(bonus\)$", "bonus"),
    # Avertissements critiques, phrases entières
    (r"Ne le vends surtout pas au vendeur\.?", "obligatoire"),
    (r"Ne (?:le|la|les) corromps pas[^.]*\.", "obligatoire"),
    (r"Ne mets (?:pas|aucun)[^.]*\.", "obligatoire"),
    (r"Ne craft pas dessus au hasard", "obligatoire"),
    (r"Ne dépense aucun orb dessus\.?", "obligatoire"),
    (r"Arrête de dépenser des orbs", "obligatoire"),
    (r"Arrêter dès que les mods obligatoires sont là", "obligatoire"),
    (r"Avant de vendre\s*:", "obligatoire"),
    (r"Rolls qui comptent sur TA copie\s*:", "obligatoire"),
    (r"Attention\s*:", "obligatoire"),
    (r"IMPORTANT\s*:", "obligatoire"),
    # Le mot clé lui-même, partout où il apparaît
    (r"mods?\(s\) obligatoire\(s\)", "obligatoire"),
    (r"mods? obligatoires?", "obligatoire"),
    (r"OBLIGATOIRE", "obligatoire"),
    # Bonus : le mot seul, en bleu pâle
    (r"(?i:\bbonus\b)", "bonus"),
]


def decouper_surlignage(texte):
    """Découpe un texte libre en segments (texte, tag|None) selon
    MOTIFS_SURLIGNAGE. Sans chevauchement : le premier motif qui
    couvre un passage gagne."""
    trouvailles = []
    for priorite, (motif, tag) in enumerate(MOTIFS_SURLIGNAGE):
        for m in re.finditer(motif, texte, flags=re.MULTILINE):
            trouvailles.append((m.start(), priorite, m.end(), tag))
    trouvailles.sort()
    segments, pos = [], 0
    for debut, _prio, fin, tag in trouvailles:
        if debut < pos:      # déjà couvert par un motif prioritaire
            continue
        if debut > pos:
            segments.append((texte[pos:debut], None))
        segments.append((texte[debut:fin], tag))
        pos = fin
    if pos < len(texte):
        segments.append((texte[pos:], None))
    return segments


def configurer_tags(zone, taille):
    """Tags rouge/bleu pâle d'une boîte de texte, même taille que le
    reste (Sebastien : « le texte c'est parfait comme ça »), en gras
    pour ressortir."""
    zone.tag_configure("obligatoire", foreground=ROUGE_OBLIGATOIRE,
                       font=(POLICE, taille, "bold"))
    zone.tag_configure("bonus", foreground=BLEU_PALE_BONUS,
                       font=(POLICE, taille, "bold"))


def inserer_texte(zone, contenu):
    """Insère du texte dans une boîte tkinter avec le code couleur.
    `contenu` : chaîne libre (surlignage par motifs) ou liste de
    segments (texte, tag|None) déjà marqués (mods cibles)."""
    if isinstance(contenu, str):
        segments = decouper_surlignage(contenu)
    else:
        segments = []
        for texte, tag in contenu:
            if tag:
                segments.append((texte, tag))
            else:
                segments.extend(decouper_surlignage(texte))
    for texte, tag in segments:
        if tag:
            zone.insert("end", texte, tag)
        else:
            zone.insert("end", texte)


def charger_json(nom):
    return json.loads((ICI / nom).read_text(encoding="utf-8"))


def charger_builds():
    return charger_json("builds.json")["builds"]


# ---------- File de vérification des prix (MK10) ----------
# Vidage de sacoche : chaque item lu part en file, le verdict local
# s'affiche tout de suite (il ne dépend pas de l'API), et un seul
# travailleur vérifie les prix au rythme permis. Ces helpers sont
# testables sans fenêtre.

def cle_item_prix(item, potentiel=None):
    """Identité d'un item pour fusionner les doublons dans la file
    et retrouver son résultat. Même item relu = même clé, donc pas
    de deuxième recherche pour rien."""
    manquants = []
    if potentiel:
        manquants = [m.get("libelle", "")
                     for m in potentiel.get("manquants") or []]
    return json.dumps({
        "nom": item.get("nom"), "base": item.get("base"),
        "classe": item.get("classe"), "rarete": item.get("rarete"),
        "ilvl": item.get("ilvl"), "qualite": item.get("qualite"),
        "sockets": item.get("sockets"),
        "corrupted": bool(item.get("corrupted")),
        "mods": item.get("mods_en") or item.get("mods") or [],
        "manquants": manquants,
    }, sort_keys=True, ensure_ascii=False)


def nom_court_item(item, numero=None):
    """Identification affichée dans la file et les résultats :
    numéro stable, nom en anglais seulement (MK24), rareté, ilvl
    et deux mods repères en anglais."""
    return identification_item(item, numero=numero, avec_mods=True)


def detail_historique(item, verdict, contenu_verdict, pot=None):
    """Stats + marche à suivre à stocker avec l'item (MK29).

    Sebastien : dans l'Historique, les stats sous le nom avaient
    disparu pour certains items, et la marche à suivre d'un verdict
    CONTINUER n'y était pas. On stocke donc, dès la lecture : les
    stats en anglais (moteur.stats_item) et la marche complète
    numérotée telle qu'affichée dans le verdict (avec l'omen exact).
    À défaut de marche dans le verdict, le potentiel de craft
    numéroté sert de marche. Rien n'est reconstruit de mémoire."""
    stats = stats_item(item) if item else []
    marche = ""
    texte = contenu_verdict if isinstance(contenu_verdict, str) else ""
    if "MARCHE À SUIVRE" in texte:
        marche = texte.split("MARCHE À SUIVRE", 1)[1].strip()
        marche = "MARCHE À SUIVRE" + marche
        # La note prix n'est pas une étape de craft.
        marche = marche.split("\nCôté prix :")[0].strip()
    if not marche and pot:
        marche = texte_potentiel(pot).strip()
    return {"stats": stats, "marche": marche}


def resume_prix(verdict, tel_quel):
    """Résumé d'une ligne pour la liste des résultats prêts :
    verdict + prix suggéré réel, ou l'état honnête sans chiffre."""
    if tel_quel.get("suggere_ex") is not None:
        prix = module_prix.formater_montant(
            tel_quel["suggere_ex"], tel_quel.get("taux") or {})
        return f"{verdict} · environ {prix}"
    if tel_quel.get("annonces"):
        premier = tel_quel["annonces"][0].get("prix_affiche", "?")
        return f"{verdict} · annonces dès {premier}"
    genre = tel_quel.get("genre")
    if genre == "limite":
        return f"{verdict} · prix en attente (limite PoE Trade)"
    if genre == "hors-ligne":
        return f"{verdict} · prix inconnu (hors ligne)"
    return f"{verdict} · prix inconnu"


def verdict_texte(texte_item, build, piece, numero=None):
    item = parser_item(texte_item)
    verdict, raison = evaluer_complet(item, piece)
    # MK24 : noms et mods en anglais seulement à l'affichage
    # (demande de Sebastien), explications en français. Le parsing
    # français reste en arrière-plan.
    lignes = [identification_item(item, numero=numero)]
    lignes += [
        "  - " + affiche
        for affiche in (ligne_mod_affichee(m, m_en, item.get("langue"))
                        for m, m_en in zip(item["mods"],
                                           item.get("mods_en", item["mods"])))
        if affiche]
    lignes += ["", f"VERDICT : {verdict}", raison]
    return verdict, "\n".join(lignes)


# ---------- Diagnostic de lecture (MK3) ----------
# Panne du 29 décembre 2026 23 h 32 : Home marchait, mais Ctrl+C +
# Insert/F10 ET le bouton « Lire l'item copié » ne donnaient rien de
# visible (« Il y a rien qui sort »). Deux silences possibles :
# l'ancien message « pas d'item » ne montrait pas ce que le
# presse-papiers contenait vraiment, et une exception dans
# verdict_texte/evaluer_complet partait dans la console du .bat,
# invisible en jeu. Ici, chaque échec produit un titre clair +
# un contenu affichable, testable sans fenêtre.

def apercu_contenu(texte, max_lignes=6, max_car_ligne=110):
    """Longueur + premières lignes tronquées d'un contenu lu, pour
    voir si le Ctrl+C du jeu a copié quelque chose, et quoi."""
    texte = texte or ""
    lignes = texte.splitlines()
    apercu = []
    for ligne in lignes[:max_lignes]:
        ligne = ligne.rstrip()
        if len(ligne) > max_car_ligne:
            ligne = ligne[:max_car_ligne] + "…"
        apercu.append("  | " + (ligne if ligne else "(ligne vide)"))
    if len(lignes) > max_lignes:
        apercu.append(f"  | … (+{len(lignes) - max_lignes} lignes de plus)")
    return (f"Contenu lu : {len(texte)} caractères, "
            f"{len(lignes)} ligne(s).\n" + "\n".join(apercu))


def evaluer_avec_diagnostic(texte, build, piece, source="presse-papiers"):
    """Évalue un texte copié/collé, sans jamais échouer en silence.

    Retourne (genre, titre_bandeau, contenu, verdict, item) :
      genre "ok"       : verdict normal, contenu = texte du verdict
      genre "vide"     : rien (ou que des espaces) dans la source
      genre "non-item" : du contenu, mais pas un item PoE2 (ni
                         « Rarity: » ni « Rareté: ») ; aperçu inclus
      genre "erreur"   : exception pendant l'analyse ; erreur +
                         aperçu affichés au lieu de la console du .bat
    `contenu` est une chaîne (ok) ou des segments (texte, tag)
    prêts pour inserer_texte, rouge sur ce qui compte.
    """
    texte = texte or ""
    if not texte.strip():
        titre = (f"{source.upper()} VIDE" if source == "presse-papiers"
                 else "TEXTE COLLÉ VIDE")
        segments = [
            (f"Rien à analyser : le {source} est vide "
             f"({len(texte)} caractères).\n\n", "obligatoire"),
            ("Ça veut dire que le Ctrl+C du jeu n'a rien copié, ou "
             "que quelque chose a vidé le presse-papiers depuis.\n"
             "Refais-le dans cet ordre :\n"
             "1. Dans le jeu, souris SUR l'item (le tooltip doit "
             "être visible).\n"
             "2. Ctrl+C (sans cliquer l'item).\n"
             f"3. Tout de suite {TOUCHE} (ou F10), ou le bouton "
             "« Lire l'item copié ».\n\n"
             "Si ça reste vide, dis-le-moi : on vérifiera si le jeu "
             "copie bien (ex. coller dans le Bloc-notes avec Ctrl+V "
             "juste après le Ctrl+C).", None),
        ]
        return "vide", titre, segments, None, None
    if "Rarity:" not in texte and "Rareté:" not in texte:
        titre = (f"PAS UN ITEM PoE2 DANS LE {source.upper()}"
                 if source == "presse-papiers"
                 else "LE TEXTE COLLÉ N'EST PAS UN ITEM PoE2")
        segments = [
            (f"Le {source} contient quelque chose, mais ce n'est pas "
             "un item copié de PoE2 (aucune ligne « Rarity: » ni "
             "« Rareté: »).\n\n",
             "obligatoire"),
            (apercu_contenu(texte) + "\n\n", None),
            ("Si ce contenu ne vient pas du jeu, le Ctrl+C sur l'item "
             "n'a pas copié (souris bien sur l'item, tooltip visible, "
             f"puis Ctrl+C, puis {TOUCHE} tout de suite). "
             "Si ce contenu VIENT du jeu, envoie-moi une capture de "
             "cette box : c'est le format réel à analyser.", None),
        ]
        return "non-item", titre, segments, None, None
    item = None
    try:
        item = parser_item(texte)
        verdict, affiche = verdict_texte(texte, build, piece)
    except Exception:
        detail = traceback.format_exc(limit=3).strip()
        segments = [
            ("L'item a bien été copié, mais l'analyse a planté. "
             "Ce n'est pas toi, c'est un bug de l'application.\n\n",
             "obligatoire"),
            (detail + "\n\n", "obligatoire"),
            (apercu_contenu(texte) + "\n\n"
             "Envoie-moi une capture de cette box avec l'erreur : "
             "je corrige le moteur pour ce format d'item.", None),
        ]
        return "erreur", "ERREUR D'ANALYSE — capture cette box", segments, None, None
    return "ok", f"VERDICT : {verdict}", affiche, verdict, item


def section_pour_verdict(verdict, raison):
    """Quelle section ouvrir automatiquement après une lecture."""
    r = raison.lower()
    if verdict.startswith("UNIQUE"):
        return "Uniques"
    if verdict in ("CRAFTER POUR REVENDRE", "VENDRE TEL QUEL"):
        return "Revente"
    if verdict in ("GARDER POUR CRAFT", "VENDRE AU VENDEUR"):
        return "Items blancs"
    if verdict == "VENDRE" and "base recherchée" in r:
        return "Items blancs"
    if "revente" in r or "pas pour ton build" in r:
        return "Revente"
    return "Mon craft"


# ---------- Potentiel de craft (MK4) ----------
# Demande de Sebastien (29 décembre 2026, 23 h 58) : « si
# l'application se rend compte que j'ai un super bon item mais qui
# peut se vendre beaucoup plus cher si je le craft, il faut qu'il me
# dise qu'est-ce qu'il faut que je fasse. » Quand l'item est déjà bon
# mais incomplet (mod obligatoire/bonus manquant d'une cible, ou
# place libre pour une amélioration ciblée), on prépare : les étapes
# précises, les matériaux, et si c'est un pari ou ciblé. Les deux
# prix (tel quel / une fois fini) viennent de prix.py, en arrière-plan.

def potentiel_craft(item, piece):
    """None si pas de potentiel clair, sinon dict avec cible,
    manquants, étapes, matériaux, pari (bool) et avertissement."""
    if item["rarete"] not in ("Magic", "Rare"):
        return None
    # Cible : sa pièce de build si l'item y sert, sinon la meilleure
    # cible de revente où l'item a déjà au moins un mod obligatoire.
    candidats = []
    if sert_au_build(item, piece):
        trouves, manquants = analyser(item, piece)
        candidats.append((len([c for c, _ in trouves if c["obligatoire"]]),
                          f"ton build ({piece['slot']})", piece,
                          trouves, manquants))
    for arch, cible in cibles_revente():
        if not correspond(item, cible):
            continue
        trouves, manquants = analyser(item, cible)
        oblig = len([c for c, _ in trouves if c["obligatoire"]])
        if oblig >= 1:
            candidats.append((oblig, f"revente {cible['slot']} "
                              f"(build {arch['nom']})", cible,
                              trouves, manquants))
    if not candidats:
        return None
    candidats.sort(key=lambda c: -c[0])
    _score, nom_cible, cible, trouves, manquants = candidats[0]
    manquants_oblig = [c for c, _ in manquants if c["obligatoire"]]
    manquants_bonus = [c for c, _ in manquants if not c["obligatoire"]]
    if not manquants_oblig and not manquants_bonus:
        return None
    places = (2 if item["rarete"] == "Magic" else 6) - len(item["mods"])
    vise = manquants_oblig or manquants_bonus[:1]
    types = {c["type"] for c in vise}
    omen_cote = ""
    materiaux = []
    if item["rarete"] == "Magic" and places > 0:
        etapes = ["Orb of Augmentation pour le 2e mod Magic, puis "
                  "réévalue (Ctrl+C + Insert) avant de dépenser plus. "
                  "Pourquoi : presque gratuit, et le 2e mod décide si "
                  "l'item vaut le passage en Rare."]
        materiaux = ["Orb of Augmentation"]
        pari, avert = True, ("Pari léger : le 2e mod est aléatoire, "
                             "mais l'orb coûte presque rien et tu ne "
                             "risques pas les mods déjà là.")
    elif item["rarete"] == "Magic":
        etapes = [f"Passe Rare avec une Essence qui garantit « "
                  f"{vise[0]['libelle']} » si elle existe pour cette "
                  "pièce, sinon Regal Orb. Pourquoi : l'Essence "
                  "garantit le mod manquant au lieu de laisser le "
                  "hasard décider ; le Regal, lui, ajoute un mod "
                  "aléatoire."]
        materiaux = ["Regal Orb"]
        pari, avert = True, ("Ciblé SEULEMENT si une Essence donne le "
                             "mod manquant (résultat garanti, aucun "
                             "mod enlevé). Avec un Regal Orb, c'est un "
                             "pari : mod aléatoire, peut-être inutile.")
    elif places > 0:
        if types == {"prefix"}:
            omen_cote = " + Omen of Sinistral Exaltation (force un prefix)"
            materiaux = ["Exalted Orb", "Omen of Sinistral Exaltation"]
        elif types == {"suffix"}:
            omen_cote = " + Omen of Dextral Exaltation (force un suffix)"
            materiaux = ["Exalted Orb", "Omen of Dextral Exaltation"]
        else:
            materiaux = ["Exalted Orb"]
        etapes = [f"Exalted Orb{omen_cote}, UN seul, puis réévalue "
                  "(Ctrl+C + Insert). Pourquoi : il reste "
                  f"{places} place(s) libre(s)"
                  + (", et l'omen force le bon côté (prefix/suffix) "
                     "pour le mod manquant." if omen_cote else ".")]
        pari, avert = True, ("Pari : l'Exalted Orb ajoute un mod "
                             "aléatoire"
                             + (" du bon côté grâce à l'omen" if omen_cote
                                else "")
                             + ", mais pas forcément le mod visé. "
                             "Tes mods actuels ne risquent rien, seul "
                             "le prix de l'orb est en jeu.")
    else:
        etapes = ["Item plein : une Perfect Essence qui donne « "
                  f"{vise[0]['libelle']} » enlèverait un mod aléatoire "
                  "pour mettre le mod visé. Alternative : Chaos Orb + "
                  "Omen of Whittling (enlève le mod de plus bas "
                  "niveau), puis réévalue. Pourquoi : sans place "
                  "libre, il faut enlever quelque chose pour ajouter "
                  "le mod qui fait la valeur."]
        materiaux = ["Chaos Orb", "Omen of Whittling"]
        pari, avert = True, ("Pari RISQUÉ : l'item est plein, donc "
                             "améliorer veut dire enlever un mod au "
                             "hasard — ça peut détruire un bon mod et "
                             "la valeur actuelle. Souvent, vendre tel "
                             "quel est le meilleur choix.")
    return {"cible": nom_cible, "manquants": vise,
            "manquants_oblig": manquants_oblig, "places": places,
            "etapes": etapes, "materiaux": materiaux,
            "pari": pari, "avertissement": avert}


def texte_potentiel(pot):
    lignes = ["", f"POTENTIEL DE CRAFT — cible : {pot['cible']}",
              "Il manque : " + ", ".join(
                  f"{c['libelle']} ({'OBLIGATOIRE' if c['obligatoire'] else 'bonus'})"
                  for c in pot["manquants"])
              + f". Places libres : {pot['places']}.",
              "Quoi faire, dans l'ordre :"]
    lignes += [f"  {i}. {e}" for i, e in enumerate(pot["etapes"], 1)]
    lignes.append(pot["avertissement"])
    return "\n".join(lignes)


# ---------- Contenu des sections (texte court, lisible d'un coup d'œil) ----

def segments_mods_cibles(piece):
    """Lignes des mods cibles, colorées selon le drapeau des données :
    obligatoire -> rouge, bonus -> bleu pâle (code couleur MK2)."""
    segments = []
    for m in piece["mods_cibles"]:
        marque = "OBLIGATOIRE" if m["obligatoire"] else "bonus"
        tag = "obligatoire" if m["obligatoire"] else "bonus"
        segments.append((f"  [{m['type']}] {m['libelle']}  ({marque})\n", tag))
    return segments


def segments_etapes(piece):
    lignes = ["", "Étapes, dans l'ordre :"]
    for i, e in enumerate(piece["etapes"], 1):
        lignes.append(f"{i}. {e['action']}")
        lignes.append(f"   Pourquoi : {e['pourquoi']}")
    return [("\n".join(lignes), None)]


def texte_piece(piece):
    segments = [(f"Base visée : {piece['base']}\n\nMods cibles :\n", None)]
    segments += segments_mods_cibles(piece)
    segments += segments_etapes(piece)
    return segments


def texte_cible_revente(arch, piece):
    segments = [(f"{piece['slot']} — build {arch['nom']}\n"
                 f"Base visée : {piece['base']}\n\n"
                 f"Pourquoi ça se vend : {piece['pourquoi_vente']}\n\n"
                 "Mods qui font la valeur :\n", None)]
    segments += segments_mods_cibles(piece)
    segments += segments_etapes(piece)
    segments += [("\n\nPrix : quand tu lis un item à vendre, le prix estimé "
                  "depuis les annonces réelles de PoE Trade s'affiche sous "
                  "le verdict (connecté en permanence, MK5).", None)]
    return segments


def texte_unique(u, paliers):
    lignes = [f"{u['nom']}  ({u['base']})",
              f"Palier : {paliers[u['palier']]}", ""]
    if u.get("stats"):
        lignes.append("Stats et détails complets :")
        if u.get("requis"):
            lignes.append(f"  Requis : {u['requis']}")
        lignes += [f"  • {st}" for st in u["stats"]]
        lignes.append("")
    else:
        lignes += ["Stats complètes : pas encore vérifiées pour cet "
                   "item — je ne te donne que ce qui est confirmé "
                   "ci-dessous, rien d'inventé.", ""]
    lignes.append(f"Pourquoi il est recherché : {u['pourquoi']}")
    if u.get("rolls_a_verifier"):
        lignes += ["", "Rolls qui comptent sur TA copie :"]
        for r in u["rolls_a_verifier"]:
            lignes.append(f"  - {r['libelle']} : {r['bon_si']}")
    lignes += ["", f"Avant de vendre : {u['verifier_avant_vendre']}",
               "Ne le vends surtout pas au vendeur. Vérifie le prix sur le "
               "site de trade officiel, en comparant des copies aux mêmes rolls."]
    return "\n".join(lignes)


def texte_items_blancs():
    data = charger_json("bases.json")
    reg = data["reglages"]
    lignes = ["Ton loot filter te fait ramasser des items blancs (Normal) ?",
              f"Ctrl+C dessus, puis {TOUCHE} : l'application te dit quoi en faire.", "",
              "Les 3 verdicts possibles :",
              "  GARDER POUR CRAFT : bonne base pour ton build, item level "
              "assez haut. Première étape donnée, avec le pourquoi.",
              "  VENDRE : pas pour ton build, mais base recherchée par "
              "d'autres crafteurs. Mets-la en vente telle quelle.",
              "  VENDRE AU VENDEUR : sans valeur, ou item level trop bas "
              "pour les bons mods. Ne dépense aucun orb dessus.", "",
              f"Seuils (réglages ajustables dans bases.json) : item level "
              f"{reg['ilvl_min_craft_endgame']}+ pour armes/armures, "
              f"{reg['ilvl_min_bijou']}+ pour anneau/amulette, qualité "
              f"{reg['qualite_interessante']} % et + = bonus gratuit.", "",
              "Bases recherchées par d'autres builds (clique dans la liste) :"]
    return "\n".join(lignes)


def texte_base_recherchee(r):
    return (f"{r['base']}  (item level {r['ilvl_min']}+ visé)\n\n"
            f"Pourquoi elle est recherchée : {r['pourquoi']}\n\n"
            "Si ton item blanc est cette base avec un item level assez haut : "
            "mets-la en vente telle quelle, sans dépenser d'orb. "
            "Pourquoi : un crafteur paiera pour la base, toi tu récupères "
            "de la currency d'un item que ton loot filter t'a fait ramasser.")


CATEGORIES_MATERIAUX = [
    ("Orbs", "orbs"),
    ("Essences", "essences"),
    ("Omens", "omens"),
    ("Desecration (abyssal bones)", "desecration"),
    ("Runes et Soul Cores", "runes_soul_cores"),
    ("Qualité, sockets, catalysts", "qualite_sockets_catalysts"),
    ("Autres mécaniques", "autres_mecaniques"),
    ("Règles de base", "regles_de_base"),
]


def materiaux_categorie(cle):
    """Liste (nom, texte) des matériaux d'une catégorie de crafting.json."""
    data = charger_json("crafting.json")
    bloc = data.get(cle, [])
    entrees = []
    if isinstance(bloc, list):
        entrees = bloc
    elif isinstance(bloc, dict):
        for cle_sous, sous in bloc.items():
            if isinstance(sous, list):
                entrees += [e for e in sous if isinstance(e, dict) and "nom" in e]
            elif isinstance(sous, str):
                # principe / pourquoi / règle : une entrée lisible telle quelle
                titre = {"principe": "Principe",
                         "pourquoi_debutant": "Pourquoi (débutant)"}.get(
                             cle_sous, cle_sous.replace("_", " ").capitalize())
                entrees.append({"nom": titre, "effet": sous})
    resultat = []
    for e in entrees:
        lignes = [e["nom"]]
        for champ, titre in (("cible", "Sur quel item"), ("avec", "À utiliser avec"),
                             ("effet", "Effet"), ("garanti", "Mod garanti"),
                             ("pour", "Pour"), ("variantes", "Variantes"),
                             ("pourquoi_debutant", "Pourquoi")):
            if e.get(champ):
                lignes.append(f"{titre} : {e[champ]}")
        resultat.append((e["nom"], "\n".join(lignes)))
    return resultat


def entrees_ligues():
    """MK31 : Astuces ligues dans l'overlay aussi — chaque mécanique
    en vigueur, marche à suivre, uniques et orbs associés."""
    ligue = charger_json("ligue.json")
    entrees = []
    for m in ligue.get("mecaniques", []):
        uniques = "\n".join(f"  ★ {u['nom']} — {u['source']}"
                            for u in m["uniques"])
        monnaies = "\n".join(
            f"  ◈ {mo['nom']} : {mo['usage']} "
            f"(où : {mo['source']}) ⚠ {mo['piege']}"
            for mo in m["monnaies"])
        entrees.append((m["nom"],
                        m["nom"] + "\n\n" + m["texte"]
                        + "\n\nUNIQUES ASSOCIÉS\n" + uniques
                        + "\n\nORBS ET MONNAIES ASSOCIÉS\n" + monnaies))
    return entrees


def texte_idols():
    return ("SECTION À VENIR — les Idols\n\n"
            "Les Idols sont des items de craft : ils se farm dans les maps "
            "comme le reste, mais certains Idols demandent des maps "
            "spécifiques, avec un certain nom ou un certain mod sur la map.\n\n"
            "Cette section dira, pour chaque Idol :\n"
            "  - quelle map faire pour le trouver, et quoi chercher dedans\n"
            "  - dans quelle pièce il se socket (Augment Socket) et pourquoi "
            "on le veut pour ton build\n\n"
            "But : plus besoin d'aller voir des tutoriels ou des vidéos "
            "YouTube pour savoir où aller — tout dans l'application, "
            "clé en main.\n\n"
            "Pistes déjà vérifiées : monstres Possessed (Azmeri Spirits), "
            "Ritual et le Queen's Ritual, Bat Idol dans les Hunting Grounds. "
            "On construit cette section après le crafting et le trade.")


# ---------- Panneau Prix partagé overlay + application complète (MK13) ----------
# Une seule implémentation pour les deux portes : l'overlay en jeu et
# l'application PC jeu fermé importent ces fonctions, jamais de copie.

def segments_prix_partage(tel_quel, identification=None):
    """Segments du panneau : identification MK11 de l'item,
    prix suggéré en gros, fourchette, puis annonces (MK5)."""
    entete = ([(identification + "\n", "annonce")]
              if identification else [])
    if not tel_quel.get("ok") and not tel_quel.get("annonces"):
        return entete + [(tel_quel["texte"], "obligatoire")]
    taux = tel_quel.get("taux") or {}
    if tel_quel.get("suggere_ex") is not None:
        segments = [
            ("Prix suggéré : environ "
             + module_prix.formater_montant(tel_quel["suggere_ex"], taux)
             + "\n", "prix_gros"),
            (f"Fourchette des comparables : "
             f"{module_prix.formater_montant(tel_quel['bas_ex'], taux)} à "
             f"{module_prix.formater_montant(tel_quel['haut_ex'], taux)}"
             f" — {tel_quel['total']} annonce(s) en ligne"
             + (f" — {tel_quel['description']}"
                if tel_quel.get("description") else "") + ".\n", None)]
    else:
        # MK6 : annonces réelles en devise sans taux (ex. Orbs of
        # Augmentation) : prix bruts affichés, rien d'inventé.
        segments = [(tel_quel["texte"] + "\n", None)]
    if tel_quel.get("ecartees"):
        segments.append(
            (f"{tel_quel['ecartees']} annonce(s) écartée(s) : prix "
             "aberrant ou devise farfelue (price-fixing).\n", None))
    annonces = tel_quel.get("annonces") or []
    if annonces:
        segments.append(("\nAnnonces comparables les moins "
                         "chères :\n", None))
        for i, a in enumerate(annonces, 1):
            segments.append((f"{i}. {a['prix_affiche']}", "annonce"))
            segments.append((f" — {a['vendeur']}", "vendeur"))
            if a.get("mods"):
                segments.append(
                    ("\n     " + " · ".join(a["mods"]), "vendeur"))
            segments.append(("\n", None))
    if tel_quel.get("suggere_ex") is not None:
        segments.append(
            ("\nMets-le en vente autour du prix suggéré ; si ça ne "
             "part pas en quelques heures, baisse un peu.", None))
    return entete + segments


def calculer_complement_partage(client_trade, item, pot, tel_quel, forcer=False):
    """Prix une fois fini + coût des matériaux (MK7), en tâche
    de file séparée et moins prioritaire que les nouveaux items
    (MK10) : vider sa sacoche passe avant le complément.
    Retourne (lignes, bloque_par_limite)."""
    lignes = []
    bloque = False
    filtre = module_prix.filtre_manquant(pot["manquants"][0])
    if filtre:
        fini = module_prix.estimer(
            client_trade, item, filtres_extra=[filtre],
            forcer=forcer)
        bloque = (fini.get("genre") == "limite"
                  or bool(fini.get("limite_partielle")))
        if (fini.get("ok") and tel_quel.get("ok")
                and fini.get("suggere_ex") is not None
                and tel_quel.get("suggere_ex") is not None):
            gain = fini["suggere_ex"] - tel_quel["suggere_ex"]
            lignes.append(
                "Une fois fini (avec "
                + pot["manquants"][0]["libelle"] + ") : environ "
                + module_prix.formater_montant(
                    fini["suggere_ex"], fini["taux"])
                + f" ({fini['total']} annonces comparables).")
            if gain <= max(1.0, 0.2 * tel_quel["suggere_ex"]):
                lignes.append(
                    "Honnêtement : le gain estimé est faible "
                    "ou incertain par rapport au prix tel "
                    "quel — vendre tel quel est probablement "
                    "le meilleur choix.")
        elif fini.get("ok") and fini.get("suggere_ex") is not None:
            lignes.append(
                "Une fois fini : environ "
                + module_prix.formater_montant(
                    fini["suggere_ex"], fini["taux"])
                + " (prix tel quel inconnu, comparaison "
                "impossible).")
        elif not bloque:
            lignes.append(
                "Prix une fois fini : pas fiable "
                f"({fini['texte']}) Je ne l'invente pas.")
    else:
        lignes.append(
            "Prix une fois fini : je ne sais pas chercher "
            "ce mod manquant sur PoE Trade, donc pas de "
            "chiffre inventé.")
    if bloque:
        return lignes, True
    # Coût approximatif des matériaux (annonces réelles)
    couts, cout_total = [], 0.0
    for nom in pot["materiaux"][:2]:
        if nom == "Exalted Orb":
            couts.append("Exalted Orb = 1 Exalted Orb")
            cout_total += 1.0
            continue
        cout = module_prix.cout_materiau(client_trade, nom)
        if cout is not None:
            taux = tel_quel.get("taux") or {"exalted": 1.0}
            couts.append(f"{nom} ≈ "
                         + module_prix.formater_montant(cout, taux))
            cout_total += cout
        elif client_trade.reste_limite() > 0:
            bloque = True
    if bloque:
        return lignes, True
    if couts:
        lignes.append("Coût approximatif des matériaux : "
                      + " ; ".join(couts) + ".")
    # MK7, honnêteté économique : si le gain estimé ne
    # couvre même pas les matériaux, le dire clairement.
    if cout_total > 0 and tel_quel.get("suggere_ex") is not None:
        lignes.append(
            "Compare avant de dépenser : ton item vaut "
            "environ " + module_prix.formater_montant(
                tel_quel["suggere_ex"],
                tel_quel.get("taux") or {"exalted": 1.0})
            + " tel quel, et un seul essai coûte environ "
            + module_prix.formater_montant(
                cout_total,
                tel_quel.get("taux") or {"exalted": 1.0})
            + " en matériaux, sans garantie que le mod "
            "visé tombe. Si le gain estimé ci-dessus ne "
            "dépasse pas ce coût, vends tel quel.")
    return lignes, False


def mode_test():
    texte = Path(sys.argv[2]).read_text(encoding="utf-8")
    piece_id = sys.argv[3]
    for build in charger_builds():
        for piece in build["pieces"]:
            if piece["id"] == piece_id:
                print(f"Build : {build['nom']}")
                print(f"Pièce cible : {piece['slot']} — {piece['base']}\n")
                verdict, affiche = verdict_texte(texte, build, piece)
                print(affiche)
                # MK7 : marche à suivre déjà dans le verdict affiché
                print(f"\nSection ouverte : {section_pour_verdict(verdict, affiche)}")
                return
    raise SystemExit(f"Pièce introuvable : {piece_id}")


def mode_fenetre():
    import tkinter as tk
    import tkinter.font as tkfont
    from tkinter import ttk

    builds = charger_builds()
    etat = {"build": builds[0], "piece": builds[0]["pieces"][0],
            "section": SECTIONS[0], "visible": True,
            "etat_avant_cacher": "normal", "echelle_police": 1.0,
            "zones_tags": []}  # boîtes de texte dont les tags suivent l'échelle

    fen = tk.Tk()
    fen.title(f"Overlay craft PoE2 — {VERSION}")
    fen.attributes("-topmost", True)
    etat["opacite"] = lire_opacite()
    try:
        fen.attributes("-alpha", etat["opacite"] / 100)
    except tk.TclError:
        pass
    fond = FOND
    fen.configure(bg=fond)
    # Listes déroulantes (build, pièce, catégorie) aussi grosses que
    # le reste, aux couleurs de la palette MK9 (thème clam : le seul
    # thème ttk qui laisse peindre fond et bordure partout).
    style = ttk.Style()
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    style.configure("TCombobox", font=(POLICE, TAILLE_LISTE),
                    fieldbackground=CARTE, background=BOUTON_FOND,
                    foreground=TEXTE, arrowcolor=TEXTE_DOUX,
                    bordercolor=BORDURE, lightcolor=CARTE,
                    darkcolor=CARTE, selectbackground=ACCENT_FOND,
                    selectforeground=TEXTE)
    style.map("TCombobox",
              fieldbackground=[("readonly", CARTE)],
              foreground=[("readonly", TEXTE)],
              selectbackground=[("readonly", ACCENT_FOND)],
              selectforeground=[("readonly", TEXTE)])
    fen.option_add("*TCombobox*Listbox.font", (POLICE, TAILLE_LISTE))
    fen.option_add("*TCombobox*Listbox.background", CARTE)
    fen.option_add("*TCombobox*Listbox.foreground", TEXTE)
    fen.option_add("*TCombobox*Listbox.selectBackground", ACCENT_FOND)
    fen.option_add("*TCombobox*Listbox.selectForeground", TEXTE)

    # --- Cartes et boutons arrondis (MK9) ---
    # tkinter ne sait pas arrondir les coins d'un Frame ou d'un
    # Button : on dessine donc le fond arrondi sur un Canvas, et le
    # contenu vit dans un Frame posé par-dessus. Le fond du contenu
    # est exactement celui de la carte, donc seuls les coins
    # arrondis et la bordure discrète se voient.
    def _rect_arrondi(canvas, x1, y1, x2, y2, rayon, **kw):
        points = [x1 + rayon, y1, x2 - rayon, y1, x2, y1, x2, y1 + rayon,
                  x2, y2 - rayon, x2, y2, x2 - rayon, y2, x1 + rayon, y2,
                  x1, y2, x1, y2 - rayon, x1, y1 + rayon, x1, y1]
        return canvas.create_polygon(points, smooth=True, **kw)

    cartes_suivies = []

    class Carte(tk.Canvas):
        """Carte douce aux coins arrondis ; le contenu va dans
        `carte.interieur`. La hauteur suit le contenu demandé."""

        def __init__(self, parent, remplissage=CARTE, bordure=BORDURE,
                     rayon=14, marge=4, suivre_hauteur=True):
            super().__init__(parent, bg=fond, highlightthickness=0,
                             borderwidth=0)
            self._remplissage = remplissage
            self._bordure = bordure
            self._rayon = rayon
            self._marge = marge
            self.interieur = tk.Frame(self, bg=remplissage)
            self.interieur.grid_rowconfigure(0, weight=1)
            self.interieur.grid_columnconfigure(0, weight=1)
            self._fenetre = self.create_window(
                marge, marge, anchor="nw", window=self.interieur)
            self.bind("<Configure>", self._redessiner)
            if suivre_hauteur:
                self.interieur.bind("<Configure>", self._suivre_hauteur)
                cartes_suivies.append(self)

        def _redessiner(self, _=None):
            largeur, hauteur = self.winfo_width(), self.winfo_height()
            if largeur < 10 or hauteur < 10:
                return
            self.delete("fond_carte")
            _rect_arrondi(self, 1, 1, largeur - 2, hauteur - 2,
                          self._rayon, fill=self._remplissage,
                          outline=self._bordure, width=1,
                          tags="fond_carte")
            self.tag_lower("fond_carte")
            self.itemconfigure(
                self._fenetre,
                width=max(largeur - 2 * self._marge, 10),
                height=max(hauteur - 2 * self._marge, 10))

        def _suivre_hauteur(self, _=None):
            # La carte prend la hauteur que son contenu demande
            # (boîte verdict/prix qui grandit ou rapetisse avec le
            # texte), sans boucle : on ne touche à rien si c'est égal.
            voulu = self.interieur.winfo_reqheight() + 2 * self._marge
            if voulu > 10 and abs(self.winfo_height() - voulu) > 1:
                self.configure(height=voulu)

    # Boutons arrondis dessinés sur Canvas, avec état actif/survol.
    # Ils sont inventoriés ici pour que leurs polices grossissent
    # avec la fenêtre comme le reste (MK8).
    boutons_arrondis = []

    class BoutonArrondi(tk.Canvas):
        def __init__(self, parent, texte, commande, taille=TAILLE_BOUTON,
                     gras=False, largeur=None, hauteur=40):
            # Largeur demandée minuscule par défaut : c'est la grille
            # (sticky="ew") qui donne la vraie largeur, sinon le
            # Canvas réclame 378 px et écrase les colonnes voisines.
            super().__init__(parent, bg=fond, highlightthickness=0,
                             borderwidth=0, cursor="hand2",
                             width=largeur or 10, height=hauteur)
            self._texte = texte
            self._commande = commande
            self._taille_base = taille
            self._gras = gras
            self._hauteur_base = hauteur
            self._largeur_base = largeur
            self._actif = False
            self._survol = False
            self._item_texte = self.create_text(
                0, 0, text=texte, fill=TEXTE_DOUX,
                font=(POLICE, taille, "bold" if gras else "normal"))
            self.bind("<Configure>", lambda _e: self._redessiner())
            self.bind("<Enter>", lambda _e: self._definir_survol(True))
            self.bind("<Leave>", lambda _e: self._definir_survol(False))
            self.bind("<Button-1>", lambda _e: self._commande())
            boutons_arrondis.append(self)

        def _couleurs(self):
            if self._actif:
                return ACCENT_FOND, ACCENT, TEXTE
            if self._survol:
                return BOUTON_SURVOL, BORDURE, TEXTE
            return BOUTON_FOND, BORDURE, TEXTE_DOUX

        def _redessiner(self):
            largeur, hauteur = self.winfo_width(), self.winfo_height()
            if largeur < 10 or hauteur < 10:
                return
            remplissage, bordure, couleur_texte = self._couleurs()
            self.delete("fond_bouton")
            _rect_arrondi(self, 1, 1, largeur - 2, hauteur - 2, 11,
                          fill=remplissage, outline=bordure, width=1,
                          tags="fond_bouton")
            self.tag_lower("fond_bouton")
            self.coords(self._item_texte, largeur / 2, hauteur / 2)
            self.itemconfigure(self._item_texte, fill=couleur_texte)

        def _definir_survol(self, survol):
            self._survol = survol
            self._redessiner()

        def definir_actif(self, actif):
            self._actif = actif
            self._redessiner()

        def appliquer_echelle(self, echelle):
            taille = taille_echellee(self._taille_base, echelle)
            self.itemconfigure(
                self._item_texte,
                font=(POLICE, taille,
                      "bold" if self._gras else "normal"))
            self.configure(
                height=round(self._hauteur_base * max(1.0, echelle)))
            if self._largeur_base:
                self.configure(
                    width=round(self._largeur_base * max(1.0, echelle)))
            self._redessiner()
    def rafraichir_hauteurs_cartes():
        # Après un changement de police ou de repli de ligne, la
        # hauteur demandée du contenu change sans que l'intérieur
        # des cartes soit redimensionné : on les refait suivre.
        fen.update_idletasks()
        for carte in cartes_suivies:
            carte._suivre_hauteur()

    def activer_molette(widget):
        """Molette dans une boîte bornée : le texte long défile
        dans sa boîte au lieu de pousser les sections (MK12)."""
        def _molette(evenement):
            pas = -1 if evenement.delta > 0 else 1
            widget.yview_scroll(pas, "units")
            return "break"
        widget.bind("<MouseWheel>", _molette)
        widget.bind("<Button-4>",
                    lambda _e: widget.yview_scroll(-1, "units"))
        widget.bind("<Button-5>",
                    lambda _e: widget.yview_scroll(1, "units"))

    def zone_defilante(parent, fond_zone, taille, hauteur=3,
                       pady_texte=6):
        """Text + barre de défilement verticale discrète, dans un
        conteneur. Retourne (conteneur, zone)."""
        conteneur = tk.Frame(parent, bg=fond_zone)
        conteneur.grid_rowconfigure(0, weight=1)
        conteneur.grid_columnconfigure(0, weight=1)
        zone = tk.Text(conteneur, height=hauteur, bg=fond_zone,
                       fg=TEXTE, wrap="word",
                       font=(POLICE, taille),
                       padx=12, pady=pady_texte, spacing1=2,
                       spacing3=2, relief="flat", borderwidth=0,
                       highlightthickness=0)
        barre_defil = ttk.Scrollbar(conteneur, orient="vertical",
                                    command=zone.yview)
        zone.configure(yscrollcommand=barre_defil.set)
        zone.grid(row=0, column=0, sticky="nsew")
        barre_defil.grid(row=0, column=1, sticky="ns")
        activer_molette(zone)
        return conteneur, zone

    # MK12 : grille racine à hauteurs bornées. Les trois zones
    # (verdict, prix/file, sections) et les boutons du bas sont
    # toujours atteignables : seule la rangée des sections absorbe
    # le surplus ou le manque, avec une hauteur minimale garantie.
    fen.grid_columnconfigure(0, weight=1)
    fen.grid_rowconfigure(7, weight=1, minsize=205)

    fen.geometry("640x900+40+40")
    fen.minsize(600, 820)
    # MK8 : plein écran de nouveau permis (bouton Maximiser et
    # double-clic sur la barre de titre). Plus de maxsize qui bloque,
    # plus de ramenée forcée à 640x900 : ce sont les polices qui
    # grossissent avec la fenêtre (voir appliquer_echelle_police).

    # --- Bandeau verdict : TOUJOURS visible, peu importe la section ---
    carte_bandeau = Carte(fen)
    carte_bandeau.grid(row=0, column=0, sticky="ew",
                       padx=12, pady=(12, 6))
    bandeau = tk.Label(carte_bandeau.interieur, bg=CARTE, fg=TEXTE_DOUX,
                       justify="left", anchor="w", wraplength=590,
                       font=(POLICE, TAILLE_BANDEAU, "bold"),
                       text=f"Ctrl+C sur l'item dans le jeu, puis {TOUCHE} "
                            f"(ou F10 / pavé num. 0). {TOUCHE_CACHER} "
                            "(ou F11 / pavé num. .) cache / ramène la fenêtre.")
    bandeau.pack(fill="x", padx=12, pady=8)

    # Le texte des labels se replie selon la vraie largeur de la fenêtre,
    # pour rester lisible si Sebastien la redimensionne.
    # (label, marge horizontale totale) : le repli tient compte des
    # cartes et espacements MK9, sinon le texte déborde à droite.
    labels_a_replier = [(bandeau, 60)]

    def replier_labels(evenement=None):
        if evenement is not None and evenement.widget is not fen:
            return
        # MK8 : maximisation permise, on ne ramène plus la fenêtre à
        # 640x900. Les labels se replient sur la vraie largeur, et
        # l'échelle des polices suit la taille (handler plus bas).
        for lab, marge in labels_a_replier:
            lab.configure(wraplength=max(fen.winfo_width() - marge, 300))
        rafraichir_hauteurs_cartes()
    fen.bind("<Configure>", replier_labels)

    # Alerte permanente (cachée tant que tout va bien) : si les touches ne
    # peuvent pas être enregistrés, ou si une autre copie de l'overlay
    # roule déjà, ça s'affiche ici en rouge et ça reste visible, au
    # lieu d'échouer en silence.
    carte_alerte = Carte(fen, remplissage=ALERTE_FOND,
                         bordure="#6e3542")
    # MK12 : alerte bornée à 2 lignes visibles, défilante. Même
    # quand elle s'affiche (copie en double, touches prises), elle
    # ne pousse plus les sections hors fenêtre.
    conteneur_alerte, alerte = zone_defilante(
        carte_alerte.interieur, ALERTE_FOND, TAILLE_LISTE,
        hauteur=2, pady_texte=6)
    alerte.configure(fg=ALERTE_TEXTE,
                     font=(POLICE, TAILLE_LISTE, "bold"))
    alerte.configure(state="disabled")
    conteneur_alerte.pack(fill="x")
    carte_alerte.grid(row=1, column=0, sticky="ew",
                      padx=12, pady=(0, 6))
    carte_alerte.grid_remove()

    def afficher_alerte(texte):
        if texte not in etat.setdefault("alertes", []):
            etat["alertes"].append(texte)
        alerte.configure(state="normal")
        alerte.delete("1.0", "end")
        alerte.insert("end", "\n".join(etat["alertes"]))
        alerte.configure(state="disabled")
        if not carte_alerte.winfo_ismapped():
            carte_alerte.grid()
            ajuster_hauteurs_zones()

    carte_verdict = Carte(fen)
    carte_verdict.grid(row=2, column=0, sticky="ew", padx=12)
    conteneur_verdict, zone_verdict = zone_defilante(
        carte_verdict.interieur, CARTE, TAILLE_VERDICT, hauteur=3)
    conteneur_verdict.pack(fill="x")
    configurer_tags(zone_verdict, TAILLE_VERDICT)
    etat["zones_tags"].append((zone_verdict, TAILLE_VERDICT))
    zone_verdict.insert("end", "Le verdict et le pourquoi s'afficheront ici, "
                               "et resteront visibles dans toutes les sections.")
    zone_verdict.configure(state="disabled")

    # Légende du code couleur MK2, toujours visible sous le verdict,
    # avec le curseur de transparence MK9 sur la même rangée discrète.
    legende = tk.Frame(fen, bg=fond)
    legende.grid(row=3, column=0, sticky="ew", padx=14, pady=(6, 0))
    tk.Label(legende, bg=fond, fg=TEXTE_DOUX, font=(POLICE, TAILLE_INTRO),
             text="Légende :  ").pack(side="left")
    tk.Label(legende, bg=fond, fg=ROUGE_OBLIGATOIRE,
             font=(POLICE, TAILLE_INTRO, "bold"),
             text="rouge = obligatoire").pack(side="left")
    tk.Label(legende, bg=fond, fg=TEXTE_DOUX, font=(POLICE, TAILLE_INTRO),
             text="   •   ").pack(side="left")
    tk.Label(legende, bg=fond, fg=BLEU_PALE_BONUS,
             font=(POLICE, TAILLE_INTRO, "bold"),
             text="bleu pâle = bonus").pack(side="left")
    # Curseur de transparence (MK9) : opacité de toute la fenêtre,
    # appliquée immédiatement, valeur affichée, choix mémorisé.
    # L'indicateur PoE Trade vit sur la même rangée, à droite, pour
    # ne pas écraser la légende.
    rang_transparence = tk.Frame(fen, bg=fond)
    rang_transparence.grid(row=4, column=0, sticky="ew", padx=14, pady=(2, 0))
    tk.Label(rang_transparence, bg=fond, fg=TEXTE_DOUX,
             font=(POLICE, TAILLE_INTRO),
             text="Transparence :").pack(side="left")
    # Indicateur permanent de connexion PoE Trade (MK4 : « connecté
    # tout le temps, en permanence »). Vert = connecté, rouge = hors
    # ligne, jaune = vérification en cours.
    indicateur = tk.Label(rang_transparence, bg=fond, fg="#ffd54f",
                          font=(POLICE, TAILLE_INTRO, "bold"),
                          text="● Vérification PoE Trade…")
    indicateur.pack(side="right")
    valeur_opacite = tk.Label(rang_transparence, bg=fond, fg=TEXTE,
                              font=(POLICE, TAILLE_INTRO, "bold"),
                              width=6, anchor="w",
                              text=f"{etat['opacite']} %")

    def appliquer_opacite(valeur):
        pourcentage = borner_opacite(valeur)
        etat["opacite"] = pourcentage
        valeur_opacite.configure(text=f"{pourcentage} %")
        try:
            fen.attributes("-alpha", pourcentage / 100)
        except tk.TclError:
            pass

    style.configure("Transparence.Horizontal.TScale", background=fond,
                    troughcolor=CARTE_CLAIRE, bordercolor=BORDURE,
                    lightcolor=ACCENT, darkcolor=ACCENT)
    curseur_opacite = ttk.Scale(
        rang_transparence, from_=OPACITE_MIN, to=OPACITE_MAX,
        orient="horizontal", length=150,
        style="Transparence.Horizontal.TScale",
        command=appliquer_opacite)
    curseur_opacite.set(etat["opacite"])
    curseur_opacite.pack(side="left", padx=(8, 6))
    valeur_opacite.pack(side="left")
    # Mémorisé au relâchement du curseur, pas à chaque pixel glissé.
    curseur_opacite.bind(
        "<ButtonRelease-1>",
        lambda _e: sauver_opacite(etat["opacite"]))

    # Panneau Prix (MK4, intégré façon Awakened PoE Trade en MK5) :
    # toujours sous le verdict, rempli en arrière-plan sans geler la
    # fenêtre. Prix suggéré en gros, fourchette, annonces comparables
    # détaillées (prix, vendeur, mods clés) — tout DANS l'overlay.
    cadre_prix = Carte(fen, remplissage=PRIX_FOND, bordure=PRIX_BORDURE)
    cadre_prix.grid(row=5, column=0, sticky="ew", padx=12, pady=(6, 0))
    entete_prix = tk.Frame(cadre_prix.interieur, bg=PRIX_FOND)
    entete_prix.pack(fill="x", padx=12, pady=(7, 0))
    tk.Label(entete_prix, bg=PRIX_FOND, fg=PRIX_TITRE,
             font=(POLICE, TAILLE_VERDICT, "bold"),
             text=f"PRIX — PoE Trade ({LIGUE_PRIX})").pack(side="left")
    # Petit repli secondaire seulement : le chemin principal, c'est
    # le panneau ci-dessous, pas le navigateur (MK5). La commande
    # est branchée plus bas, quand le client trade existe.
    bouton_prix = BoutonArrondi(entete_prix, "PoE Trade ↗", lambda: None,
                                taille=TAILLE_PETIT_BOUTON,
                                largeur=112, hauteur=28)
    bouton_prix.pack(side="right")
    # File de vérification (MK10) : en cours, en attente, prêts,
    # visible dans le panneau Prix pour vider sa sacoche sans être
    # bloqué item par item. Cachée quand il n'y a rien à montrer.
    # MK11 : identification bilingue complète. MK12 : hauteur
    # bornée (voir plafonds_hauteur) avec défilement interne, pour
    # que la file ne pousse jamais les sections hors fenêtre.
    conteneur_file, zone_file = zone_defilante(
        cadre_prix.interieur, PRIX_FOND, TAILLE_INTRO, hauteur=1,
        pady_texte=4)
    configurer_tags(zone_file, TAILLE_INTRO)
    etat["zones_tags"].append((zone_file, TAILLE_INTRO))
    zone_file.configure(state="disabled")
    conteneur_prix, zone_prix = zone_defilante(
        cadre_prix.interieur, PRIX_FOND, TAILLE_VERDICT, hauteur=3)
    conteneur_prix.pack(fill="x")
    configurer_tags(zone_prix, TAILLE_VERDICT)
    etat["zones_tags"].append((zone_prix, TAILLE_VERDICT))
    zone_prix.tag_configure("prix_gros", foreground=PRIX_GROS,
                            font=(POLICE, TAILLE_PRIX_GROS, "bold"))
    zone_prix.tag_configure("annonce", foreground=TEXTE,
                            font=(POLICE, TAILLE_VERDICT, "bold"))
    zone_prix.tag_configure("vendeur", foreground=TEXTE_DOUX,
                            font=(POLICE, TAILLE_INTRO))
    zone_prix.insert(
        "end", "Lis un item (Ctrl+C dans le jeu, puis Insert) : son "
        "prix réel PoE Trade et les annonces comparables "
        "s'afficheront ici, tout seuls, sans ouvrir le navigateur.")
    zone_prix.configure(state="disabled")

    def ajuster_hauteur_zone(zone, minimum, maximum):
        """MK9 : la boîte prend la hauteur de son contenu (lignes
        affichées, replis compris), bornée. Fini les gros blocs
        vides quand il n'y a que deux lignes à montrer ; la marche
        à suivre complète garde sa grande boîte, et la molette
        fait défiler si ça dépasse encore."""
        try:
            zone.update_idletasks()
            lignes = zone.count("1.0", "end-1c", "displaylines")
            nombre = lignes[0] if lignes else minimum
        except tk.TclError:
            nombre = minimum
        zone.configure(height=max(minimum, min(maximum, nombre)))

    def ajuster_hauteurs_zones():
        """MK12 : budget de hauteur mesuré en direct.

        On mesure ce qui est fixe (bandeau, alerte si affichée,
        légende, transparence, entête Prix, boutons de sections et
        du bas), on réserve la hauteur minimale des sections, et
        le reste est partagé en lignes entre verdict, file et prix,
        borné par plafonds_hauteur. Si la place manque (alerte
        affichée, fenêtre réduite, police plus haute que prévu),
        les boîtes montrent moins de lignes et défilent en interne
        plutôt que de pousser les sections hors fenêtre. Le texte
        garde ses tailles approuvées.
        """
        fen.update_idletasks()
        plafonds = plafonds_hauteur(fen.winfo_width(),
                                    fen.winfo_height())
        echelle = echelle_police(fen.winfo_width(),
                                 fen.winfo_height())
        contenu_min = plafonds["contenu_min"]

        def requis(widget):
            return widget.winfo_reqheight() if widget is not None else 0

        fixe = (requis(carte_bandeau) + requis(legende)
                + requis(rang_transparence) + requis(entete_prix)
                + requis(etat.get("barre_sections"))
                + requis(etat.get("barre_bas"))
                # Marges verticales de la grille et des cartes, plus
                # une réserve : les hauteurs demandées par tkinter
                # sous-estiment parfois le rendu réel de quelques px.
                + 70 + round(36 * echelle))
        if carte_alerte.winfo_ismapped():
            fixe += requis(carte_alerte) + 6
        file_visible = conteneur_file.winfo_ismapped()
        zones = [("verdict", zone_verdict, plafonds["verdict"], 12),
                 ("prix", zone_prix, plafonds["prix"], 12)]
        if file_visible:
            zones.append(("file", zone_file, plafonds["file"], 8))
        lignes = {}
        hauteurs_ligne = {}
        for nom, zone, _plafond, _pady in zones:
            try:
                police = tkfont.Font(font=zone.cget("font"))
                hauteurs_ligne[nom] = police.metrics("linespace") + 4
            except tk.TclError:
                hauteurs_ligne[nom] = round(24 * echelle)
        # Minimums d'abord ; si même eux ne tiennent pas avec les
        # sections garanties, on descend à 2 lignes verdict/prix
        # (défilement interne) avant de toucher aux sections.
        minimums = {"verdict": 3, "prix": 3, "file": 1}
        disponible = fen.winfo_height() - fixe - contenu_min
        cout_minimums = sum(
            minimums[nom] * hauteurs_ligne[nom] + pady
            for nom, _z, _p, pady in zones)
        if disponible < cout_minimums:
            minimums = {"verdict": 2, "prix": 2, "file": 1}
            cout_minimums = sum(
                minimums[nom] * hauteurs_ligne[nom] + pady
                for nom, _z, _p, pady in zones)
        if disponible < cout_minimums:
            # Dernier recours : sections un peu moins hautes, mais
            # toujours présentes et utilisables, jamais coupées.
            manque = cout_minimums - disponible
            contenu_min = max(round(160 * echelle),
                              contenu_min - manque)
            disponible = fen.winfo_height() - fixe - contenu_min
        for nom, _zone, plafond, _pady in zones:
            lignes[nom] = min(plafond, minimums[nom])
        reste = disponible - sum(
            lignes[nom] * hauteurs_ligne[nom] + pady
            for nom, _z, _p, pady in zones)
        # Surplus partagé en tourniquet, verdict et prix d'abord.
        ordre = ["verdict", "prix", "file", "verdict", "prix"]
        plafonds_par_nom = {nom: plafond
                            for nom, _z, plafond, _p in zones}
        progression = True
        while reste > 0 and progression:
            progression = False
            for nom in ordre:
                if nom not in lignes:
                    continue
                if (lignes[nom] < plafonds_par_nom[nom]
                        and reste >= hauteurs_ligne[nom]):
                    lignes[nom] += 1
                    reste -= hauteurs_ligne[nom]
                    progression = True
        for nom, zone, _plafond, _pady in zones:
            ajuster_hauteur_zone(zone, minimums[nom], lignes[nom])
        fen.grid_rowconfigure(7, minsize=contenu_min)
        rafraichir_hauteurs_cartes()

    def afficher_verdict(verdict, texte):
        bandeau.configure(fg=COULEURS.get(verdict, TEXTE_DOUX),
                          text=f"VERDICT : {verdict}")
        zone_verdict.configure(state="normal")
        zone_verdict.delete("1.0", "end")
        inserer_texte(zone_verdict, texte)
        zone_verdict.configure(state="disabled")
        ajuster_hauteurs_zones()

    def afficher_diagnostic(titre, contenu):
        """Échec de lecture (MK3) : bandeau rouge + box verdict,
        jamais de silence. `contenu` : segments (texte, tag)."""
        bandeau.configure(fg=ROUGE_OBLIGATOIRE, text=titre)
        zone_verdict.configure(state="normal")
        zone_verdict.delete("1.0", "end")
        inserer_texte(zone_verdict, contenu)
        zone_verdict.configure(state="disabled")
        ajuster_hauteurs_zones()

    # --- Barre de sections : 6 boutons arrondis, 3 par rangée ---
    barre = tk.Frame(fen, bg=fond)
    barre.grid(row=6, column=0, sticky="ew", padx=12, pady=(8, 4))
    etat["barre_sections"] = barre
    boutons = {}
    cadres = {}

    contenu = tk.Frame(fen, bg=fond)
    contenu.grid(row=7, column=0, sticky="nsew", padx=12)

    def ouvrir_section(nom):
        etat["section"] = nom
        for n, b in boutons.items():
            b.definir_actif(n == nom)
        cadres[nom].tkraise()

    for i, nom in enumerate(SECTIONS):
        b = BoutonArrondi(barre, nom,
                          lambda n=nom: ouvrir_section(n),
                          taille=TAILLE_BOUTON, gras=True, hauteur=40)
        b.grid(row=i // 3, column=i % 3, sticky="ew", padx=3, pady=3)
        barre.columnconfigure(i % 3, weight=1)
        boutons[nom] = b
        cadre = tk.Frame(contenu, bg=fond)
        cadre.place(relx=0, rely=0, relwidth=1, relheight=1)
        cadres[nom] = cadre

    def zone_texte(parent, hauteur, placer=True):
        # Détail de section dans une carte douce arrondie (MK9),
        # avec barre de défilement (MK12) : le détail long défile
        # dans sa carte, il ne coupe jamais le reste de la section.
        carte = Carte(parent, suivre_hauteur=False)
        if placer:
            carte.pack(fill="both", expand=True, pady=(6, 0))
        conteneur, z = zone_defilante(carte.interieur, CARTE,
                                      TAILLE_TEXTE, hauteur=hauteur,
                                      pady_texte=8)
        conteneur.pack(fill="both", expand=True)
        configurer_tags(z, TAILLE_TEXTE)
        etat["zones_tags"].append((z, TAILLE_TEXTE))
        z.carte = carte
        return z

    def liste_defilante(parent, hauteur=4):
        """Listbox courte + barre de défilement (MK12)."""
        conteneur = tk.Frame(parent, bg=fond)
        conteneur.grid_rowconfigure(0, weight=1)
        conteneur.grid_columnconfigure(0, weight=1)
        liste = tk.Listbox(conteneur, height=hauteur, bg=CARTE,
                           fg=TEXTE, selectbackground=ACCENT_FOND,
                           selectforeground=TEXTE, activestyle="none",
                           relief="flat", borderwidth=0,
                           highlightthickness=1,
                           highlightbackground=BORDURE,
                           highlightcolor=BORDURE,
                           font=(POLICE, TAILLE_LISTE),
                           exportselection=False)
        barre_defil = ttk.Scrollbar(conteneur, orient="vertical",
                                    command=liste.yview)
        liste.configure(yscrollcommand=barre_defil.set)
        liste.grid(row=0, column=0, sticky="nsew")
        barre_defil.grid(row=0, column=1, sticky="ns")
        activer_molette(liste)
        liste.conteneur = conteneur
        return liste

    def remplir(zone, texte):
        zone.configure(state="normal")
        zone.delete("1.0", "end")
        inserer_texte(zone, texte)
        zone.configure(state="disabled")

    def section_liste(nom_section, entrees, texte_intro=None):
        """Section = liste courte en haut, détail en bas. Pas de long scroll."""
        cadre = cadres[nom_section]
        cadre.grid_columnconfigure(0, weight=1)
        rang = 0
        if texte_intro:
            intro = tk.Label(cadre, bg=fond, fg=TEXTE_DOUX, justify="left",
                             anchor="w", wraplength=590,
                             font=(POLICE, TAILLE_INTRO), text=texte_intro)
            intro.grid(row=rang, column=0, sticky="ew")
            labels_a_replier.append((intro, 28))
            rang += 1
        liste = liste_defilante(cadre, hauteur=3)
        liste.conteneur.grid(row=rang, column=0, sticky="ew",
                             pady=(6, 0))
        rang += 1
        for titre, _ in entrees:
            liste.insert("end", titre)
        detail = zone_texte(cadre, 9, placer=False)
        cadre.grid_rowconfigure(rang, weight=1, minsize=48)
        detail.carte.grid(row=rang, column=0, sticky="nsew",
                          pady=(6, 0))
        if entrees:
            remplir(detail, entrees[0][1])
            liste.selection_set(0)

        def sur_choix(_=None):
            choix = liste.curselection()
            if choix:
                remplir(detail, entrees[choix[0]][1])
        liste.bind("<<ListboxSelect>>", sur_choix)
        return liste, detail

    # --- Section 1 : Mon craft ---
    cadre = cadres["Mon craft"]
    cadre.grid_columnconfigure(0, weight=1)
    cadre.grid_rowconfigure(1, weight=1, minsize=48)
    haut = tk.Frame(cadre, bg=fond)
    haut.grid(row=0, column=0, sticky="ew")
    choix_build = ttk.Combobox(haut, state="readonly", width=30,
                               font=(POLICE, TAILLE_LISTE),
                               values=[b["nom"] for b in builds])
    choix_build.current(0)
    choix_build.pack(side="left", padx=(0, 6))
    choix_piece = ttk.Combobox(haut, state="readonly", width=22,
                               font=(POLICE, TAILLE_LISTE))
    choix_piece.pack(side="left")
    detail_piece = zone_texte(cadre, 11, placer=False)
    detail_piece.carte.grid(row=1, column=0, sticky="nsew",
                            pady=(6, 0))

    def maj_piece():
        remplir(detail_piece, texte_piece(etat["piece"]))

    def remplir_pieces():
        choix_piece["values"] = [p["slot"] for p in etat["build"]["pieces"]]
        choix_piece.current(0)
        etat["piece"] = etat["build"]["pieces"][0]
        maj_piece()

    def sur_build(_=None):
        etat["build"] = builds[choix_build.current()]
        remplir_pieces()

    def sur_piece(_=None):
        etat["piece"] = etat["build"]["pieces"][choix_piece.current()]
        maj_piece()

    choix_build.bind("<<ComboboxSelected>>", sur_build)
    choix_piece.bind("<<ComboboxSelected>>", sur_piece)
    remplir_pieces()

    tk.Label(cadre, bg=fond, fg=TEXTE_DOUX, anchor="w",
             font=(POLICE, TAILLE_INTRO),
             text="Ou colle le texte de l'item ici, puis « Évaluer » :").grid(
                 row=2, column=0, sticky="ew", pady=(6, 0))
    zone_colle = tk.Text(cadre, height=2, bg=CARTE, fg=TEXTE,
                         insertbackground=TEXTE, wrap="word",
                         relief="flat", borderwidth=0,
                         highlightthickness=1,
                         highlightbackground=BORDURE,
                         highlightcolor=ACCENT,
                         font=(POLICE, TAILLE_TEXTE), padx=12, pady=6)
    zone_colle.grid(row=3, column=0, sticky="ew")
    activer_molette(zone_colle)

    # --- Section 2 : Revente ---
    data_builds = charger_json("builds.json")
    entrees_revente = []
    for arch in data_builds.get("cibles_revente", {}).get("archetypes", []):
        for piece in arch["pieces"]:
            entrees_revente.append(
                (f"{arch['nom']} — {piece['slot']}",
                 texte_cible_revente(arch, piece)))
    section_liste("Revente", entrees_revente,
                  f"{len(entrees_revente)} cibles à crafter pour revendre. "
                  "Clique une cible : mods qui font la valeur, étapes, pourquoi.")

    # --- Section 3 : Uniques ---
    data_uniques = charger_json("uniques.json")
    entrees_uniques = [
        (f"{u['nom']} ({u['base']})", texte_unique(u, data_uniques["paliers"]))
        for u in data_uniques["uniques_recherches"]]
    entrees_uniques += [
        (f"{c['nom']} — commun",
         f"{c['nom']} — unique commun\n\n{c['pourquoi']}\n\n"
         "Quelques Exalted Orbs, le vendeur, ou disenchant (1 Chance Shard).")
        for c in data_uniques["uniques_communs_connus"]]
    section_liste("Uniques", entrees_uniques,
                  "Uniques recherchés (gros prix) d'abord, communs connus ensuite. "
                  f"Ctrl+C + {TOUCHE} sur un unique te dit tout de suite lequel tu tiens.")

    # --- Section 4 : Items blancs ---
    data_bases = charger_json("bases.json")
    entrees_bases = [("Les 3 verdicts possibles", texte_items_blancs())]
    entrees_bases += [(r["base"], texte_base_recherchee(r))
                      for r in data_bases["bases_recherchees"]]
    section_liste("Items blancs", entrees_bases,
                  "Item blanc (Normal) ramassé par ton loot filter : "
                  f"Ctrl+C dessus, puis {TOUCHE}.")

    # --- Section 5 : Matériaux ---
    cadre = cadres["Matériaux"]
    cadre.grid_columnconfigure(0, weight=1)
    cadre.grid_rowconfigure(2, weight=1, minsize=48)
    choix_cat = ttk.Combobox(cadre, state="readonly", width=34,
                             font=(POLICE, TAILLE_LISTE),
                             values=[nom for nom, _ in CATEGORIES_MATERIAUX])
    choix_cat.current(0)
    choix_cat.grid(row=0, column=0, sticky="w")
    liste_mat = liste_defilante(cadre, hauteur=3)
    liste_mat.conteneur.grid(row=1, column=0, sticky="ew",
                             pady=(6, 0))
    detail_mat = zone_texte(cadre, 9, placer=False)
    detail_mat.carte.grid(row=2, column=0, sticky="nsew",
                          pady=(6, 0))
    etat_mat = {"entrees": []}

    def remplir_materiaux(_=None):
        cle = CATEGORIES_MATERIAUX[choix_cat.current()][1]
        etat_mat["entrees"] = materiaux_categorie(cle)
        liste_mat.delete(0, "end")
        for titre, _ in etat_mat["entrees"]:
            liste_mat.insert("end", titre)
        if etat_mat["entrees"]:
            liste_mat.selection_set(0)
            remplir(detail_mat, etat_mat["entrees"][0][1])

    def sur_materiau(_=None):
        choix = liste_mat.curselection()
        if choix:
            remplir(detail_mat, etat_mat["entrees"][choix[0]][1])

    choix_cat.bind("<<ComboboxSelected>>", remplir_materiaux)
    liste_mat.bind("<<ListboxSelect>>", sur_materiau)
    remplir_materiaux()

    # --- Section 6 : Astuces ligues (MK31) ---
    section_liste("Astuces ligues", entrees_ligues(),
                  "Toutes les mécaniques en vigueur : marche à suivre, "
                  "uniques et orbs de chacune.")

    # --- Section 7 : Idols (bientôt) ---
    remplir(zone_texte(cadres["Idols (bientôt)"], 14), texte_idols())

    # --- Prix connecté (MK4) + file de vérification (MK10) ---
    # Le réseau ne gèle jamais la fenêtre. MK10 : UN seul fil
    # travailleur traite la file de vérification dans l'ordre de
    # priorité (nouvel item > complément > rafraîchissement), au
    # rythme du limiteur de prix.py. Avant, chaque item lançait son
    # thread et les recherches soutenues frappaient la limite API.
    import threading as _threading
    client_trade = module_prix.ClientTrade(LIGUE_PRIX)
    file_prix = module_prix.FileVerification()
    etat_prix = {"cle_affichee": None, "item": None, "potentiel": None,
                 "verdict": None, "numero": None,
                 # MK11 : numéro stable par item pendant toute la
                 # session, même après résultat prêt ou rafraîchi.
                 "numeros": {}, "prochain_numero": 1,
                 "url": client_trade.url_recherche(),
                 "actif": False, "dernier_rafraichissement": 0.0}

    def attribuer_numero(item, pot):
        """Numéro stable de session pour cet item exact.

        Le même item relu garde son numéro ; un nouvel item prend le
        prochain. Le compteur ne recule jamais pendant la session."""
        cle = cle_item_prix(item, pot)
        if cle not in etat_prix["numeros"]:
            etat_prix["numeros"][cle] = etat_prix["prochain_numero"]
            etat_prix["prochain_numero"] += 1
        return etat_prix["numeros"][cle]

    def ouvrir_prix_navigateur():
        import webbrowser
        webbrowser.open(etat_prix["url"])
    bouton_prix._commande = ouvrir_prix_navigateur

    def afficher_prix(contenu):
        """Panneau Prix : chaîne libre ou segments (texte, tag)."""
        zone_prix.configure(state="normal")
        zone_prix.delete("1.0", "end")
        inserer_texte(zone_prix, contenu)
        zone_prix.configure(state="disabled")
        ajuster_hauteurs_zones()

    def afficher_file():
        """File de vérification MK10 dans le panneau Prix : en
        cours, en attente (de côté dans le stash), résultats prêts,
        et compte à rebours en limite. Cachée si rien à montrer."""
        toutes = file_prix.instantane()
        taches = [t for t in toutes if t.get("phase") == "principale"]
        complements = [t for t in toutes
                       if t.get("phase") == "complement"
                       and t["statut"] != "pret"]
        reste = client_trade.reste_limite()
        if not taches and reste <= 0:
            conteneur_file.pack_forget()
            return
        en_cours = [t for t in taches if t["statut"] == "en_cours"]
        attente = sorted(
            (t for t in taches if t["statut"] == "en_attente"),
            key=lambda t: (-t["priorite"], t["sequence"]))
        prets = [t for t in taches if t["statut"] == "pret"]
        lignes = []
        if reste > 0:
            lignes.append((
                "⏸ Limite PoE Trade atteinte — reprise dans "
                f"{module_prix.formater_duree(reste)}, toute seule "
                "et dans l'ordre. Pas une déconnexion : items en "
                "attente de côté dans ton stash.\n", "obligatoire"))
        if en_cours or attente or complements:
            lignes.append((
                "File de vérification — en attente : de côté dans "
                "ton stash, continue ta sacoche, je vérifie au "
                "rythme permis.\n", None))
        for t in en_cours:
            lignes.append((f"▶ En cours : {t['nom']} — {t['verdict']}"
                           " · recherche en cours…\n", None))
        for t in attente[:3]:
            # Pas de numéro de position changeant : t["nom"] porte
            # déjà le numéro stable MK11 de l'item (#1, #2...).
            lignes.append((f"⏳ En attente : {t['nom']} — "
                           f"{t['verdict']} · de côté dans le stash\n",
                           None))
        if len(attente) > 3:
            lignes.append((f"⏳ … et {len(attente) - 3} autre(s) "
                           "item(s) en attente dans le stash\n", None))
        for t in complements:
            etat_c = "en cours" if t["statut"] == "en_cours" else "en attente"
            lignes.append((f"▶ Complément {etat_c} : {t['nom']} — "
                           "prix une fois fini et matériaux\n", None))
        for t in prets[-2:]:
            lignes.append((f"✓ Prêt : {t['nom']} — "
                           f"{t.get('resume') or t['verdict']}\n", None))
        if not lignes:
            conteneur_file.pack_forget()
            return
        if not conteneur_file.winfo_ismapped():
            conteneur_file.pack(fill="x", before=conteneur_prix)
        zone_file.configure(state="normal")
        zone_file.delete("1.0", "end")
        inserer_texte(zone_file, lignes)
        zone_file.configure(state="disabled")
        ajuster_hauteurs_zones()

    def segments_prix(tel_quel, identification=None):
        return segments_prix_partage(tel_quel, identification)

    def calculer_complement(item, pot, tel_quel, forcer=False):
        return calculer_complement_partage(client_trade, item, pot,
                                           tel_quel, forcer)

    def travail_principale(tache):
        """Une vérification de prix tel quel, dans le fil unique."""
        item, pot = tache["item"], tache.get("potentiel")
        tel_quel = module_prix.estimer(
            client_trade, item, forcer=bool(tache.get("forcer")))
        segments = segments_prix(tel_quel, identification=tache["nom"])
        resume = resume_prix(tache["verdict"], tel_quel)
        if (tel_quel.get("genre") == "limite"
                or tel_quel.get("limite_partielle")):
            # Limite API : résultat partiel montré s'il existe,
            # tâche remise en tête de file, reprise automatique
            # à la fin du compte à rebours. Pas une déconnexion.
            file_prix.terminer(
                tache["cle"], resultat=segments, resume=resume,
                url=tel_quel.get("url"),
                bloque_jusqua=client_trade.bloque_jusqua,
                reessayer=True)
            file_evenements.put(("prix_resultat", tache["cle"]))
            return
        if pot and tel_quel.get("ok"):
            # Complément en tâche séparée, priorité plus basse que
            # les nouveaux items : la sacoche passe avant.
            _t, _c, pleine = file_prix.ajouter(
                tache["cle"] + ":complement",
                {"phase": "complement", "cle_principale": tache["cle"],
                 "item": item, "potentiel": pot,
                 "verdict": tache["verdict"], "nom": tache["nom"],
                 "numero": tache.get("numero"),
                 "tel_quel": tel_quel, "segments_base": segments,
                 "forcer": bool(tache.get("forcer"))},
                priorite=1)
            if pleine:
                segments = segments + [(
                    "\nPrix une fois fini : reporté, la file est "
                    "pleine. Relis l'item plus tard pour le "
                    "complément.", None)]
            else:
                segments = segments + [(
                    "\nPrix une fois fini et coût des matériaux : "
                    "en file, juste après les nouveaux items…",
                    None)]
        file_prix.terminer(tache["cle"], resultat=segments,
                           resume=resume, url=tel_quel.get("url"))
        # Magasin partagé MK13 : la vérification faite en jeu est
        # stockée au même endroit que l'application complète.
        detail = tache.get("detail") or {}
        partage.enregistrer_verification(
            tache["nom"], tache["verdict"], resume, "overlay",
            stats=detail.get("stats"), marche=detail.get("marche"))
        file_evenements.put(("prix_resultat", tache["cle"]))

    def travail_complement(tache):
        lignes, bloque = calculer_complement(
            tache["item"], tache["potentiel"], tache["tel_quel"],
            forcer=bool(tache.get("forcer")))
        if bloque:
            file_prix.terminer(
                tache["cle"], bloque_jusqua=client_trade.bloque_jusqua,
                reessayer=True)
            file_evenements.put(("prix_file", None))
            return
        segments = list(tache["segments_base"])
        if lignes:
            segments += [("\n\n" + "\n".join(lignes), None)]
        file_prix.maj_resultat(tache["cle_principale"], segments)
        file_prix.terminer(tache["cle"], resultat=segments)
        file_evenements.put(("prix_resultat", tache["cle_principale"]))

    def boucle_file_prix():
        """LE fil travailleur des prix (MK10) : un seul, il prend
        les tâches de la file une par une, au rythme du limiteur.
        Aucun autre thread ne lance de recherche."""
        while True:
            tache = file_prix.prendre()
            file_evenements.put(("prix_file", None))
            try:
                if tache.get("phase") == "complement":
                    travail_complement(tache)
                else:
                    travail_principale(tache)
            except Exception:
                # Erreur inattendue : résultat honnête dans la
                # file, jamais de silence, jamais de boucle de
                # réessai agressif.
                segments = [
                    (tache.get("nom", "Item") + "\n", "annonce"),
                    ("Prix inconnu : erreur inattendue pendant la "
                     "recherche PoE Trade. Le verdict reste valable.",
                     "obligatoire")]
                cle = tache.get("cle_principale") or tache["cle"]
                if tache.get("phase") == "complement":
                    file_prix.maj_resultat(cle, segments)
                file_prix.terminer(
                    tache["cle"], resultat=segments,
                    resume=f"{tache.get('verdict', '')} · prix inconnu")
                file_evenements.put(("prix_resultat", cle))
            file_evenements.put(("prix_file", None))

    def lancer_prix(item, pot, verdict, numero=None, detail=None):
        """Nouvel item lu : verdict déjà affiché, prix en file."""
        cle = cle_item_prix(item, pot)
        if numero is None:
            numero = attribuer_numero(item, pot)
        identification = nom_court_item(item, numero)
        if detail is None:
            detail = detail_historique(item, verdict, "", pot)
        etat_prix.update(cle_affichee=cle, item=item, potentiel=pot,
                         verdict=verdict, numero=numero, actif=True,
                         detail=detail)
        tache, _creee, pleine = file_prix.ajouter(
            cle, {"phase": "principale", "item": item,
                  "potentiel": pot, "verdict": verdict,
                  "nom": identification, "numero": numero,
                  "detail": detail, "forcer": False},
            priorite=2)
        afficher_file()
        if pleine:
            afficher_prix([
                (identification + "\n", "annonce"),
                (f"File de vérification pleine "
                 f"({module_prix.FILE_VERIFICATION_MAX} items) : "
                 "le verdict ci-dessus reste valable, mais le prix "
                 "de cet item n'est pas en file. Mets-le de côté "
                 "dans ton stash et relis-le quand la file aura "
                 "baissé.", "obligatoire")])
            return
        if tache["statut"] == "pret" and tache.get("resultat"):
            if tache.get("url"):
                etat_prix["url"] = tache["url"]
            afficher_prix(tache["resultat"])
            return
        reste = client_trade.reste_limite()
        if reste > 0:
            afficher_prix(
                identification + "\n"
                "Prix en attente : limite PoE Trade atteinte, "
                "reprise automatique dans "
                + module_prix.formater_duree(reste)
                + ". Mets cet item de côté dans ton stash et "
                "continue de vider ta sacoche ; ce n'est pas une "
                "déconnexion, la vérification repartira toute "
                "seule, dans l'ordre.")
        elif tache["statut"] == "en_cours":
            afficher_prix(
                identification + "\n"
                "Prix : vérification en cours sur PoE Trade, au "
                "rythme permis. Mets l'item de côté dans ton "
                "stash si tu continues de vider ta sacoche ; le "
                "résultat s'affichera ici et dans la file.")
        else:
            position = file_prix.position(cle)
            afficher_prix(
                identification + "\n"
                f"Prix : item mis en file de vérification"
                + (f" (position {position})" if position else "")
                + ". Mets-le de côté dans ton stash et continue "
                "de vider ta sacoche ; je vérifie en arrière-plan "
                "au rythme permis par PoE Trade, sans te bloquer.")

    def rafraichir_prix():
        """Toutes les 3 minutes : rafraîchir le prix affiché,
        SEULEMENT si la file est vide, pas de limite en cours et
        un jeton de recherche disponible (MK10). Le
        rafraîchissement ne vole jamais le quota d'un nouvel item :
        il part en file à la priorité la plus basse, et un nouvel
        item lu passe devant lui."""
        cle = etat_prix.get("cle_affichee")
        if (etat_prix["actif"] and cle and etat["visible"]
                and not file_prix.a_du_travail()
                and client_trade.reste_limite() <= 0
                and client_trade.limiteur.delai() <= 0):
            tache = file_prix.tache(cle)
            if tache and tache["statut"] == "pret":
                file_prix.ajouter(
                    cle, {"phase": "principale",
                          "item": etat_prix["item"],
                          "potentiel": etat_prix["potentiel"],
                          "verdict": etat_prix["verdict"],
                          "nom": nom_court_item(
                              etat_prix["item"], etat_prix.get("numero")),
                          "numero": etat_prix.get("numero"),
                          "detail": etat_prix.get("detail"),
                          "forcer": True},
                    priorite=0, forcer=True)
                afficher_file()
        fen.after(PRIX_RAFRAICHIR_SECONDES * 1000, rafraichir_prix)

    def verifier_connexion():
        """Indicateur permanent, contrôle léger toutes les 60 s.
        MK10 : aucun contrôle réseau pendant que la file travaille
        ou pendant une limite (le compte à rebours suffit), et un
        429 dit « limite », jamais « hors-ligne »."""
        if file_prix.a_du_travail() or client_trade.reste_limite() > 0:
            file_evenements.put(
                ("connexion", client_trade.etat_connexion()))
        else:
            def travail():
                file_evenements.put(
                    ("connexion", client_trade.verifier_connexion()))
            _threading.Thread(target=travail, daemon=True).start()
        fen.after(CONNEXION_VERIFIER_SECONDES * 1000, verifier_connexion)

    def maj_indicateur(etat_connexion):
        """Indicateur permanent MK10 : connecté (vert), limite avec
        compte à rebours (orange, jamais « Hors ligne »), hors
        ligne vrai (rouge), vérification/reprise (jaune)."""
        reste = client_trade.reste_limite()
        if reste > 0 or etat_connexion == "limite":
            indicateur.configure(
                fg="#ffb74d",
                text="   ● Limite PoE Trade : reprise "
                     + module_prix.formater_duree(reste))
        elif etat_connexion == "connecte":
            indicateur.configure(fg="#3ddc84",
                                 text="   ● Connecté à PoE Trade")
        elif etat_connexion == "hors-ligne":
            indicateur.configure(fg=ROUGE_OBLIGATOIRE,
                                 text="   ● Hors ligne (PoE Trade)")
        else:
            indicateur.configure(fg="#ffd54f",
                                 text="   ● Vérification PoE Trade…")

    def boucle_compte_a_rebours():
        """Chaque seconde : compte à rebours de limite dans
        l'indicateur et la file, reprise annoncée à zéro."""
        reste = client_trade.reste_limite()
        if reste > 0:
            etat_prix["limite_affichee"] = True
            maj_indicateur("limite")
            afficher_file()
        elif etat_prix.get("limite_affichee"):
            etat_prix["limite_affichee"] = False
            indicateur.configure(fg="#ffd54f",
                                 text="   ● Reprise PoE Trade…")
            afficher_file()
        fen.after(1000, boucle_compte_a_rebours)

    # --- Évaluation : verdict toujours visible + section correspondante ---
    # MK3 : aucun échec silencieux. Vide / non-item / erreur d'analyse
    # s'affichent en rouge dans la box verdict, avec l'aperçu du
    # contenu réel lu (voir evaluer_avec_diagnostic).
    def evaluer_texte(texte, source="presse-papiers"):
        try:
            genre, titre, contenu, verdict, item = evaluer_avec_diagnostic(
                texte, etat["build"], etat["piece"], source=source)
            if genre == "ok":
                pot = potentiel_craft(item, etat["piece"]) if item else None
                # MK11 : même numéro stable dans le verdict, la file,
                # le panneau Prix et le résultat prêt.
                numero = attribuer_numero(item, pot)
                lignes_verdict = contenu.splitlines()
                if lignes_verdict:
                    lignes_verdict[0] = (
                        f"#{numero} · " + lignes_verdict[0])
                    contenu = "\n".join(lignes_verdict)
                # MK7 : la marche à suivre complète est déjà dans le
                # verdict (moteur.marche_a_suivre) ; le potentiel ne
                # sert plus qu'au prix « une fois fini » du panneau
                # Prix, pour ne pas répéter ni contredire le verdict.
                afficher_verdict(verdict, contenu)
                ouvrir_section(section_pour_verdict(verdict, contenu))
                # MK5 : price-check automatique pour TOUT item lu,
                # peu importe le verdict (rare/magique/unique/blanc).
                # MK10 : il part en file de vérification, le verdict
                # ci-dessus est déjà là, sans attendre l'API.
                lancer_prix(item, pot, verdict, numero=numero,
                            detail=detail_historique(
                                item, verdict, contenu, pot))
            else:
                # Diagnostic : la file de vérification continue en
                # arrière-plan, on ne l'efface pas pour une lecture
                # ratée. Seul l'item affiché est débranché.
                etat_prix.update(actif=False, cle_affichee=None,
                                 item=None, potentiel=None)
                afficher_prix(
                    "Prix : aucun item lu pour l'instant. Ctrl+C sur "
                    f"un item dans le jeu, puis {TOUCHE} : le prix et "
                    "les annonces comparables s'afficheront ici. "
                    "La file de vérification ci-dessus continue en "
                    "arrière-plan.")
                afficher_file()
                afficher_diagnostic(titre, contenu)
        except Exception:
            # Dernier filet : même un bug du diagnostic s'affiche ici
            # au lieu de partir dans la console du .bat.
            try:
                afficher_diagnostic(
                    "ERREUR INATTENDUE — capture cette box",
                    [("Quelque chose a planté pendant la lecture.\n\n",
                      "obligatoire"),
                     (traceback.format_exc(limit=3).strip(), "obligatoire")])
            except Exception:
                pass

    # --- Cacher / ramener la fenêtre, sans fermer l'application ---
    def montrer_fenetre():
        etat["visible"] = True
        fen.deiconify()          # ramène la fenêtre si elle était cachée
        # MK8 : on ramène la fenêtre dans l'état où elle était avant
        # d'être cachée — maximisée plein écran si elle l'était,
        # taille normale sinon. Plus de ramenée forcée à 640x900.
        try:
            if etat.get("etat_avant_cacher") == "zoomed":
                fen.state("zoomed")
        except tk.TclError:
            pass    # « zoomed » existe sous Windows, pas partout
        fen.attributes("-topmost", True)
        fen.lift()

    def basculer_fenetre(_=None):
        if etat["visible"] and fen.state() in ("normal", "zoomed"):
            etat["etat_avant_cacher"] = fen.state()
            etat["visible"] = False
            fen.withdraw()       # cachée, mais l'application continue
        else:
            montrer_fenetre()

    def lire_presse_papiers(_=None):
        # La touche de lecture ramène toujours la fenêtre, même cachée,
        # pour que le verdict soit visible tout de suite.
        montrer_fenetre()
        try:
            texte = fen.clipboard_get()
        except tk.TclError as e:
            # Presse-papiers illisible en texte (vide, image, ou
            # détenu par un autre programme) : on le DIT, en rouge,
            # au lieu de faire semblant qu'il est simplement vide.
            afficher_diagnostic(
                "PRESSE-PAPIERS ILLISIBLE EN TEXTE",
                [("Impossible de lire du texte dans le "
                  "presse-papiers.\n\n", "obligatoire"),
                 (f"Détail : {e}\n\n"
                  "Ça arrive si le presse-papiers est vide, s'il "
                  "contient une image plutôt que du texte, ou si un "
                  "autre programme le détient. Refais Ctrl+C sur "
                  f"l'item dans le jeu, puis {TOUCHE} tout de suite. "
                  "Si ça persiste, envoie-moi une capture de cette "
                  "box.", None)])
            return
        evaluer_texte(texte or "", source="presse-papiers")

    bas = tk.Frame(fen, bg=fond)
    bas.grid(row=8, column=0, sticky="ew", padx=12, pady=(8, 12))
    etat["barre_bas"] = bas

    # Grille proportionnelle : les 4 boutons tiennent toujours dans
    # la largeur, quelle que soit la police, et s'étirent en plein
    # écran comme les boutons de sections.
    boutons_bas = [
        (f"Lire l'item copié ({TOUCHE})", lire_presse_papiers, True, 3),
        ("Évaluer le texte collé",
         lambda: evaluer_texte(zone_colle.get("1.0", "end"),
                               source="texte collé"), False, 3),
        ("Effacer le texte",
         lambda: (zone_colle.delete("1.0", "end"),
                  zone_colle.focus_set()), False, 2),
        (f"Cacher ({TOUCHE_CACHER})", basculer_fenetre, False, 2),
        ("Quitter", fen.destroy, False, 1),
    ]
    for colonne, (texte, commande, gras, poids) in enumerate(boutons_bas):
        BoutonArrondi(bas, texte, commande, taille=TAILLE_BOUTON,
                      gras=gras, hauteur=40).grid(
                          row=0, column=colonne, sticky="ew",
                          padx=(0 if colonne == 0 else 4, 0))
        bas.columnconfigure(colonne, weight=poids)

    # --- MK8 : les polices grossissent avec la fenêtre ---
    # Inventaire de tous les widgets qui portent une police (bandeau,
    # verdict, panneau Prix, légende, boutons de sections et du bas,
    # listes, intros, zones de texte...) avec leur taille de base
    # approuvée. Quand la fenêtre grandit au-delà de 640x900, chaque
    # taille est multipliée par l'échelle douce bornée
    # (echelle_police) ; à la taille de base, rien ne change.
    registre_polices = []

    def inventorier_polices(widget):
        for enfant in widget.winfo_children():
            inventorier_polices(enfant)
        try:
            police = widget.cget("font")
        except tk.TclError:
            return
        if not police:
            return
        try:
            description = tkfont.Font(font=police)
            taille = description.cget("size")
        except tk.TclError:
            return
        if taille and taille > 0:
            registre_polices.append(
                (widget, taille,
                 description.cget("weight") == "bold",
                 description.cget("slant") == "italic"))

    inventorier_polices(fen)

    def appliquer_echelle_police(largeur=None, hauteur=None):
        if largeur is None:
            largeur = fen.winfo_width()
        if hauteur is None:
            hauteur = fen.winfo_height()
        echelle = echelle_police(largeur, hauteur)
        if abs(echelle - etat["echelle_police"]) < 0.01:
            return
        etat["echelle_police"] = echelle
        for widget, taille_base, gras, italique in registre_polices:
            style = " ".join(s for s in ("bold" if gras else "",
                                          "italic" if italique else "") if s)
            police = (POLICE, taille_echellee(taille_base, echelle))
            if style:
                police = police + (style,)
            try:
                widget.configure(font=police)
            except tk.TclError:
                pass
        # Tags rouge obligatoire / bleu pâle bonus des boîtes de texte,
        # à la même taille échellee que leur boîte.
        for zone, taille_base in etat["zones_tags"]:
            configurer_tags(zone, taille_echellee(taille_base, echelle))
        # Tags spéciaux du panneau Prix (prix en gros, annonces, vendeur).
        zone_prix.tag_configure(
            "prix_gros", foreground=PRIX_GROS,
            font=(POLICE, taille_echellee(TAILLE_PRIX_GROS, echelle), "bold"))
        zone_prix.tag_configure(
            "annonce", foreground=TEXTE,
            font=(POLICE, taille_echellee(TAILLE_VERDICT, echelle), "bold"))
        zone_prix.tag_configure(
            "vendeur", foreground=TEXTE_DOUX,
            font=(POLICE, taille_echellee(TAILLE_INTRO, echelle)))
        # Listes déroulantes (build, pièce, catégorie) et leur menu.
        taille_liste = taille_echellee(TAILLE_LISTE, echelle)
        ttk.Style().configure("TCombobox", font=(POLICE, taille_liste))
        fen.option_add("*TCombobox*Listbox.font", (POLICE, taille_liste))
        # Boutons arrondis MK9 : texte et taille suivent l'échelle.
        for bouton in boutons_arrondis:
            bouton.appliquer_echelle(echelle)
        # Les replis de ligne changent avec la taille : les boîtes
        # reprennent leurs hauteurs bornées MK12.
        ajuster_hauteurs_zones()

    _redimensionnement = {"tache": None}

    def sur_redimensionnement(evenement=None):
        if evenement is not None and evenement.widget is not fen:
            return
        # Débounce : pendant un glisser ou une maximisation, Windows
        # envoie une rafale de Configure ; on applique une fois la
        # taille stabilisée, sans boucle de rétroaction.
        if _redimensionnement["tache"] is not None:
            fen.after_cancel(_redimensionnement["tache"])
        def _appliquer():
            appliquer_echelle_police()
            ajuster_hauteurs_zones()
        _redimensionnement["tache"] = fen.after(80, _appliquer)

    fen.bind("<Configure>", sur_redimensionnement, add="+")

    # Raccourcis globaux sous Windows, sans librairie externe (ctypes) :
    # Insert = lire l'item copié, Home = cacher / ramener la fenêtre
    # (plus les équivalents F10/F11 et pavé numérique, voir en haut).
    # F8/F9 abandonnées : touches média sur le clavier de Sebastien.
    #
    # Points de robustesse (panne du 29 décembre 2026 au soir : le
    # bouton « Cacher (F8) » cachait la fenêtre, mais F8 au clavier ne
    # la ramenait pas) :
    # 1. RegisterHotKey DOIT être appelé dans le même fil que la boucle
    #    GetMessageW : avec hWnd=None, Windows poste WM_HOTKEY dans la
    #    file de messages du fil qui a enregistré la touche. Enregistrer
    #    sur le fil principal et écouter dans un autre fil = touches
    #    perdues. L'enregistrement se fait donc DANS le fil d'écoute.
    # 2. Un échec d'enregistrement (touche déjà détenue par une autre
    #    copie de l'overlay ou un autre programme) s'affiche en rouge
    #    dans la fenêtre, avec quoi faire, au lieu de se taire.
    # 3. Pas de bind local tkinter en plus du raccourci global, sinon
    #    la touche fenêtre au premier plan basculerait deux fois (global +
    #    local) et donnerait l'impression de ne rien faire. Le bind
    #    local ne sert que de repli pour une touche dont
    #    l'enregistrement global a échoué.
    # 4. MOD_NOREPEAT : garder la touche enfoncée ne bascule pas en rafale.
    # 5. Les touches passent par une file lue par le fil principal
    #    (fen.after) : tkinter n'est jamais touché depuis l'autre fil.
    import queue
    file_evenements = queue.SimpleQueue()

    def verifier_copie_unique():
        """Mutex nommé : détecte une autre copie de l'overlay déjà ouverte."""
        try:
            import ctypes
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            # Le handle est gardé dans etat pour toute la vie du processus.
            etat["mutex"] = kernel32.CreateMutexW(
                None, False, "Local\\OverlayCraftPoE2_Sebastien")
            if ctypes.get_last_error() == 183:  # ERROR_ALREADY_EXISTS
                afficher_alerte(
                    "ATTENTION : une autre copie de l'overlay est déjà "
                    "ouverte (peut-être cachée). Les touches "
                    "appartiennent à cette autre copie. Ferme-la "
                    "(icône dans la barre des tâches, ou Gestionnaire "
                    "des tâches > python.exe), puis relance l'overlay "
                    "une seule fois.")
        except Exception:
            pass  # pas sous Windows : rien à vérifier

    # id RegisterHotKey -> action ; plusieurs touches par action.
    ACTIONS_TOUCHES = {}
    for _i in range(len(TOUCHES_LIRE)):
        ACTIONS_TOUCHES[1 + _i] = "lire"
    for _i in range(len(TOUCHES_CACHER)):
        ACTIONS_TOUCHES[11 + _i] = "cacher"

    def boucle_raccourcis():
        """Fil d'écoute : enregistre les touches ET écoute, même fil (voir 1)."""
        try:
            import ctypes
            from ctypes import wintypes
            user32 = ctypes.WinDLL("user32", use_last_error=True)
            MOD_NOREPEAT = 0x4000
            # On tente TOUTES les touches équivalentes, même si l'une
            # échoue (déjà prise) : une seule qui passe suffit.
            etat_touches = {"lire": [], "cacher": []}
            for ident, action in sorted(ACTIONS_TOUCHES.items()):
                touches = TOUCHES_LIRE if action == "lire" else TOUCHES_CACHER
                nom, vk, _bind = touches[ident - (1 if action == "lire" else 11)]
                ok = user32.RegisterHotKey(None, ident, MOD_NOREPEAT, vk)
                etat_touches[action].append((nom, bool(ok)))
            file_evenements.put(("etat_touches", etat_touches))
            if not any(ok for lst in etat_touches.values() for _n, ok in lst):
                return
            msg = wintypes.MSG()
            while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
                if msg.message == 0x0312:  # WM_HOTKEY, wParam = id
                    file_evenements.put(("touche", msg.wParam))
        except Exception:
            # Pas sous Windows, ou ctypes indisponible : on le signale
            # pour que l'interface active les replis (boutons + touches
            # quand la fenêtre a le focus) au lieu de se taire.
            file_evenements.put(("etat_touches", {
                "lire": [(n, False) for n, _v, _b in TOUCHES_LIRE],
                "cacher": [(n, False) for n, _v, _b in TOUCHES_CACHER]}))

    def sur_etat_touches(etat_touches):
        # Alerte rouge seulement si TOUTES les touches d'une action ont
        # échoué ; si un équivalent passe, pas d'alerte inutile.
        libelles = {"lire": f"lire l'item ({TOUCHE})",
                    "cacher": f"cacher/ramener ({TOUCHE_CACHER})"}
        echecs = [a for a, lst in etat_touches.items()
                  if not any(ok for _n, ok in lst)]
        if echecs:
            afficher_alerte(
                "ATTENTION : aucune touche pour "
                + " ni pour ".join(libelles[a] for a in echecs)
                + " ne répondra dans le jeu : elles sont déjà détenues "
                "par un autre programme, le plus souvent une autre "
                "copie de l'overlay encore ouverte (peut-être "
                "cachée). Ferme toute autre copie de l'overlay (icône "
                "dans la barre des tâches, ou Gestionnaire des tâches "
                "> python.exe), puis relance l'overlay une seule fois. "
                "En attendant, les boutons en bas de la fenêtre "
                "fonctionnent.")
            # Repli local : les touches marchent au moins quand la
            # fenêtre de l'overlay a le focus.
            if "lire" in echecs:
                for _n, _v, bind in TOUCHES_LIRE:
                    fen.bind(f"<{bind}>", lire_presse_papiers)
            if "cacher" in echecs:
                for _n, _v, bind in TOUCHES_CACHER:
                    fen.bind(f"<{bind}>", basculer_fenetre)

    def traiter_evenements():
        try:
            while True:
                genre, valeur = file_evenements.get_nowait()
                if genre == "touche":
                    if ACTIONS_TOUCHES.get(valeur) == "cacher":
                        basculer_fenetre()
                    else:
                        lire_presse_papiers()  # ramène aussi la fenêtre
                elif genre == "etat_touches":
                    sur_etat_touches(valeur)
                elif genre == "connexion":
                    # MK10 : « connecte » | « limite » | « hors-ligne »
                    # | « inconnu ». Une limite n'est jamais affichée
                    # comme une déconnexion.
                    maj_indicateur(valeur)
                elif genre == "prix_file":
                    afficher_file()
                elif genre == "prix_resultat":
                    # Un résultat de la file vient d'arriver (ou un
                    # résultat partiel en limite). La file l'affiche
                    # dans sa liste ; le panneau Prix ne change que
                    # si c'est l'item présentement affiché, pour ne
                    # jamais mélanger verdict et prix de deux items.
                    afficher_file()
                    tache = file_prix.tache(valeur)
                    if tache and valeur == etat_prix.get("cle_affichee"):
                        if tache.get("url"):
                            etat_prix["url"] = tache["url"]
                        if tache.get("resultat"):
                            afficher_prix(tache["resultat"])
                    if client_trade.reste_limite() > 0:
                        maj_indicateur("limite")
                    elif tache and "hors ligne" in (tache.get("resume")
                                                    or ""):
                        maj_indicateur("hors-ligne")
                    elif tache and tache["statut"] == "pret":
                        maj_indicateur("connecte")
        except queue.Empty:
            pass
        fen.after(50, traiter_evenements)

    verifier_copie_unique()
    import threading
    threading.Thread(target=boucle_raccourcis, daemon=True).start()
    # MK10 : le seul fil travailleur de la file de vérification.
    threading.Thread(target=boucle_file_prix, daemon=True).start()
    fen.after(50, traiter_evenements)
    fen.after(300, verifier_connexion)       # indicateur tout de suite
    fen.after(1000, boucle_compte_a_rebours)  # limite : compte à rebours
    fen.after(PRIX_RAFRAICHIR_SECONDES * 1000, rafraichir_prix)
    ouvrir_section("Mon craft")
    ajuster_hauteurs_zones()
    fen.mainloop()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        mode_test()
    else:
        mode_fenetre()
