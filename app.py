#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Application complète PoE2 pour PC (MK14) — deuxième porte, jeu fermé.

Une maison, deux portes : l'overlay (overlay.py) sert en jeu, cette
application sert jeu fermé, présentée pleine fenêtre comme l'espace.
Même moteur (moteur.py), mêmes données JSON, mêmes prix (prix.py),
même panneau Prix partagé (overlay.segments_prix_partage) : rien ne
diverge entre les deux portes.

Présentation MK14 basée sur son espace « Overlay PoE2 Crafting »
(« visuellement ça claque, c'est beau, c'est le fun à regarder ») :
cartes arrondies, images d'items partout, menu latéral, table des
matières toujours visible dans un build, esthétique douce bleu-gris
plus riche que l'overlay. Textes originaux, noms en anglais. Notre
différence : le cœur crafting, chaque pièce reliée au verdict, à la
marche à suivre et aux prix PoE Trade.

File d'attente des prix comme dans l'overlay : items collés ou lus un
après l'autre, vérification en arrière-plan au rythme permis,
identification bilingue numéro stable, compte à rebours honnête si la
limite tombe, jamais de faux hors ligne, annonces dans leur devise,
aucun prix inventé. Chaque item vérifié est enregistré dans
historique.json à côté de l'application (identification, verdict,
prix suggéré, date), consultable après fermeture, marquable vendu,
en vente ou gardé, historique vidable.

Lancement : double-clic LANCER-APP.bat (ou python app.py).
Test sans fenêtre : python app.py --test
"""
import json, os, queue, re, sys, threading, time, unicodedata
from datetime import datetime
from pathlib import Path

ICI = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))  # données, exe ou source
sys.path.insert(0, str(ICI))
import overlay as ov                      # helpers partagés, palette, version
import partage                            # magasin partagé des deux portes
import maj                                # mise à jour automatique
import prix as module_prix
from moteur import (identification_item, nettoyer_identification,
                    separer_identification)

VERSION = ov.VERSION
LIGUE_PRIX = ov.LIGUE_PRIX
FICHIER_HISTORIQUE = ICI / "historique.json"
HISTORIQUE_MAX = 500

SECTIONS_APP = ["Analyser un item", "Mon craft / Build", "Revente",
                "Uniques", "Items blancs", "Matériaux", "Astuces",
                "Ligue", "Historique", "Idols (bientôt)"]


# Historique : magasin partagé avec l'overlay (partage.py). Ce qui est
# vérifié dans l'overlay en jeu apparaît ici, et l'inverse.
charger_historique = partage.charger_historique
sauver_historique = partage.sauver_historique
FICHIER_HISTORIQUE = partage.FICHIER_HISTORIQUE


def slug_icone(nom):
    texte = unicodedata.normalize("NFKD", nom or "")
    texte = "".join(c for c in texte if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", texte.lower()).strip("-")


def texte_astuces():
    """Astuces : fiches vidéo existantes + principes de base."""
    fiches = []
    dossier = ICI / "astuces"
    if dossier.exists():
        for f in sorted(dossier.glob("*.md")):
            brut = f.read_text(encoding="utf-8")
            titre = brut.splitlines()[0].lstrip("# ").strip()
            corps = re.sub(r"^#.*$", "", brut, flags=re.M)
            corps = corps.replace("**", "").replace("## ", "\n")
            fiches.append((titre, corps.strip()))
    principes = [
        ("Item level d'abord",
         "Avant tout orb, regarde l'item level : il décide des tiers de "
         "mods qui peuvent rouler. Armes et armures endgame : ilvl 82+. "
         "Anneaux et amulettes : ilvl 75+. Crafter une base trop basse, "
         "c'est plafonner l'item dès le départ."),
        ("Tester pas cher, un orb à la fois",
         "Transmutation et Augmentation coûtent presque rien : c'est là "
         "que tu testes. Après chaque orb, relis l'item (Ctrl+C, puis "
         "Insert dans l'overlay, ou colle-le ici) et réévalue avant de "
         "dépenser plus."),
        ("Essence plutôt que Regal Orb",
         "Un Regal Orb ajoute un mod aléatoire. Une Essence garantit le "
         "mod visé en passant Magic à Rare. Quand le mod manquant existe "
         "en Essence, c'est presque toujours le meilleur choix."),
        ("Sinistral = prefix, Dextral = suffix",
         "Omen of Sinistral Exaltation force le prochain Exalted Orb du "
         "côté prefix, Omen of Dextral Exaltation du côté suffix. "
         "Active l'omen (clic droit dans l'inventaire) AVANT l'orb. "
         "L'omen garantit le côté, pas le mod exact."),
        ("Whittling pour corriger un item plein",
         "Chaos Orb + Omen of Whittling enlève le mod de plus bas "
         "niveau au lieu d'un mod au hasard. C'est l'outil de "
         "correction quand l'item est plein, mais ça reste un pari : "
         "compare au prix tel quel dans le panneau Prix avant."),
        ("Divine Orb à la fin, Vaal Orb en pari final",
         "Le Divine Orb reroll les valeurs des mods déjà là : il sert "
         "quand les bons mods sont présents mais mal roulés, jamais "
         "pour chercher un mod. Le Vaal Orb corrompt : pari final "
         "seulement, quand tu acceptes de perdre l'item."),
        ("« Assez bon » vendu vaut mieux que parfait trop cher",
         "Si les mods obligatoires sont là et que le panneau Prix dit "
         "que le gain possible ne dépasse pas le coût orb + omen, vends. "
         "Le frein économique de l'application te le dira honnêtement."),
        ("Garder les bonnes bases blanches",
         "Gold / Solar / Stellar Amulet, Gold / Prismatic Ring, bases "
         "ilvl 82+ : les crafteurs les achètent telles quelles. "
         "L'onglet Items blancs liste les bases recherchées."),
        ("Uniques communs : vendeur ou disenchant",
         "Un unique commun ne vaut pas un stash tab. Un unique "
         "recherché, jamais au vendeur : vérifie son prix d'abord. "
         "En cas de doute, colle-le dans Analyser."),
        ("Finitions en dernier",
         "Qualité, sockets, runes et catalysts : après les mods. "
         "Finir un item dont les mods ne sont pas là, c'est payer "
         "pour décorer un échec."),
    ]
    return fiches + principes


def mode_test():
    builds = ov.charger_builds()
    build = builds[0]
    piece = build["pieces"][0]
    genre, titre, contenu, verdict, item = ov.evaluer_avec_diagnostic(
        (ICI / "exemples" / "ecraseur-tourbillonnant-fr.txt")
        .read_text(encoding="utf-8"), build, piece, source="texte collé")
    print(titre)
    print(contenu if isinstance(contenu, str) else "".join(t for t, _ in contenu))
    ligue = ov.charger_json("ligue.json")
    print(f"\nLigue : {ligue['ligue']} ({len(ligue['sections'])} rubriques, "
          f"vérifiée {ligue['verifie_le']})")
    mecs = ligue.get("mecaniques", [])
    assert len(mecs) == 9, [m["nom"] for m in mecs]
    for m in mecs:
        assert "MARCHE À SUIVRE" in m["texte"] or "MARCHE À SUIVRE" in m["texte"].upper(), m["nom"]
        assert m["uniques"] and m["monnaies"], m["nom"]
    print("Astuces ligues :", len(mecs), "mécaniques,",
          sum(len(m["uniques"]) for m in mecs), "uniques,",
          sum(len(m["monnaies"]) for m in mecs), "orbs/monnaies")
    # MK31 : prix par unité, pas par pile (bug stackSize)
    import prix as _prix
    class _FauxClient:
        def reste_limite(self): return 0
        def rechercher(self, q):
            ann = lambda amt, cur, pile: {"listing": {"price": {"amount": amt, "currency": cur}}, "item": {"stackSize": pile}}
            if q.get("type") == "Divine Orb":
                return "x", 3, [ann(600, "exalted", 5), ann(610, "exalted", 3), ann(590, "exalted", 1)]
            if q.get("type") == "Orb of Extraction":
                return "x", 3, [ann(1, "divine", 3), ann(1, "divine", 1), ann(2, "divine", 2)]
            return "x", 0, []
    _prix._cache_prix.clear(); _prix._taux_cache.update(quand=0.0, valeurs={})
    taux = _prix.taux_change(_FauxClient(), devises={"divine"})
    assert taux["divine"] == 600, taux
    cout = _prix.cout_materiau(_FauxClient(), "Orb of Extraction")
    assert cout == 600, cout
    print("Prix MK31 par unité : Divine =", taux["divine"],
          "Exalted, Orb of Extraction =", cout, "Exalted")
    cyclone = ov.charger_json("build_cyclone.json")
    print("Build :", ", ".join(r["titre"] for r in cyclone["rubriques"]))
    # MK32 : le build affiché est la variante Speed (NO JEWEL).
    assert build["id"] == "cyclone-duelist-speed-no-jewel-ronarray", build["id"]
    assert "Speed (NO JEWEL)" in build["nom"], build["nom"]
    texte_build = json.dumps(build, ensure_ascii=False) + \
        json.dumps(cyclone, ensure_ascii=False)
    for requis in ("Constricting Command", "4 fewer enemies",
                   "The Fallen Formation", "Enduring Legacy",
                   "Bat Idol", "Sevira's Devotion", "Ryslatha's Coil",
                   "Greentusk", "Blood Magic", "Surrounded",
                   "700+ PDPS", "Pale Sovereign's Demand",
                   "Medved's Felling", "Vorana's Siege",
                   "Defiance Banner", "War Banner", "niveau 98"):
        assert requis in texte_build, requis
    assert "Blood Price (Blood Magic)" not in texte_build
    assert "Berek's Grip" not in texte_build
    print("Build MK32 Speed (NO JEWEL) :", build["nom"],
          "| pièces :", len(build["pieces"]),
          "| rubriques :", len(cyclone["rubriques"]))
    print(f"Astuces : {len(texte_astuces())} fiches")
    detail = ov.detail_historique(item, verdict, contenu, None)
    assert detail["stats"], "stats vides"
    assert "MARCHE À SUIVRE" in detail["marche"], detail["marche"][:80]
    assert "1." in detail["marche"]
    print("Historique test stats :", " · ".join(detail["stats"]))
    partage.enregistrer_verification(
        "#1 · Vortex Crusher — Rare, ilvl 77 · repères : "
        "+92 to maximum Life ; 85% increased Physical Damage",
        "CONTINUER", "CONTINUER · environ 12 Exalted Orbs", "overlay",
        chemin=ICI / "historique-test.json", quand="2026-12-30 17:45",
        stats=detail["stats"], marche=detail["marche"])
    titre_h, stats_h = separer_identification(
        "#1 · Vortex Crusher — Rare, ilvl 77 · repères : "
        "+92 to maximum Life ; 85% increased Physical Damage")
    assert stats_h == ["+92 to maximum Life",
                       "85% increased Physical Damage"], stats_h
    print("Historique test repères anglais gardés :", stats_h)
    relu = charger_historique(ICI / "historique-test.json")
    print("Historique test :", relu[0]["identification"], "|",
          relu[0]["resume"], "|", relu[0]["date"])
    partage.marquer_etat(relu[0], "en vente",
                         chemin=ICI / "historique-test.json")
    relu = charger_historique(ICI / "historique-test.json")
    assert relu[0]["etat"] == "en vente", relu[0]
    assert relu[0]["stats"] == detail["stats"]
    assert "MARCHE À SUIVRE" in relu[0]["marche"]
    print("Historique test état :", relu[0]["etat"].upper(),
          "| marche stockée :", len(relu[0]["marche"]), "caractères")
    (ICI / "historique-test.json").unlink(missing_ok=True)
    print(f"Application complète {VERSION} : test OK")


def mode_fenetre():
    """MK18 : vraie application bureau, navigation moderne.

    Retour de Sebastien sur MK17 installé : l'application complète
    ressemblait encore à l'overlay, les onglets sur le côté faisaient
    basic, pas moderne, et le visuel ne ressemblait pas à son espace
    « Overlay PoE2 Crafting » qui « claque ». MK18 : barre supérieure
    avec navigation en pilules (icône d'item + libellé, actif
    illuminé, survol), héros de page, contenu centré à largeur
    maximale sur ultrawide, texte à taille d'application (pas le zoom
    overlay), cartes arrondies respirantes, icônes partout, barres de
    défilement masquées (molette). Overlay inchangé, toutes les
    fonctions gardées. Textes originaux, art © GGG via poe2db.tw.
    """
    import tkinter as tk
    from tkinter import ttk, messagebox

    # Palette de l'espace « Overlay PoE2 Crafting » reprise telle
    # quelle (inspection du 30 décembre 2026) : noir-brun, panneaux
    # bruns, filets bruns, crème, or. Aucun gris neutre.
    FOND = "#0c0a08"
    MENU_FOND = "#14100c"
    CARTE = "#1a1510"
    CARTE_HAUTE = "#211a13"
    CARTE_BASSE = "#14100c"
    BORDURE = "#54432e"
    BORDURE_DOUCE = "#3a2f22"
    TEXTE = "#f2e7d0"
    DOUX = "#c9b797"
    DISCRET = "#ab9571"
    ACCENT = "#eecf85"
    ACCENT_FOND = "#2e2415"
    OR = "#d4af5a"
    VERT = "#8fbf7a"
    BLEU = "#8fd3ff"          # badge EN VENTE
    PRIX_FOND = "#171a10"
    PRIX_BORDURE = "#3f5a34"
    POLICE_TITRE = "Georgia"   # repli local de Cinzel (espace)
    POLICE = ov.POLICE         # Segoe UI, repli Source Sans 3

    fen = tk.Tk()
    fen.title(f"PoE2 Craft — Application — {VERSION}")
    fen.geometry(os.environ.get("POE2_APP_TAILLE", "1600x1000") + "+0+0")
    fen.minsize(1150, 760)
    fen.configure(bg=FOND)
    # MK20 : application externe opaque à 100 % (demande de
    # Sebastien). Aucun attribut -alpha ici ; la transparence
    # réglable reste seulement dans l'overlay en jeu.

    style = ttk.Style(fen)
    try:
        style.theme_use("clam")
    except Exception:
        pass
    style.configure("TCombobox", fieldbackground=CARTE_HAUTE,
                    background=CARTE_HAUTE, foreground=TEXTE,
                    arrowcolor=TEXTE, bordercolor=BORDURE)
    style.map("TCombobox", fieldbackground=[("readonly", CARTE_HAUTE)],
              foreground=[("readonly", TEXTE)],
              selectbackground=[("readonly", CARTE_HAUTE)],
              selectforeground=[("readonly", TEXTE)])
    style.configure("Vertical.TScrollbar", background=CARTE_HAUTE,
                    troughcolor=FOND, arrowcolor=DOUX,
                    bordercolor=FOND)

    # ---------- Icônes ----------
    icones = {}
    slugs_icones = sorted(p.stem for p in (ICI / "icones").glob("*.png")) \
        if (ICI / "icones").exists() else []

    def icone(nom, facteur=2, zoom=1):
        """Icône d'item par nom anglais ; facteur 1 = pleine taille,
        zoom > 1 = agrandie (fiche personnage du build, MK19)."""
        if not nom:
            return None
        slug = slug_icone(nom)
        cle = (slug, facteur, zoom)
        if cle not in icones:
            chemin = ICI / "icones" / (slug + ".png")
            try:
                img = tk.PhotoImage(file=str(chemin)) \
                    if chemin.exists() else None
                if img is not None and zoom > 1:
                    img = img.zoom(zoom, zoom)
                elif img is not None and facteur > 1:
                    img = img.subsample(facteur, facteur)
                icones[cle] = img
            except Exception:
                icones[cle] = None
        return icones[cle]

    MOTS_ICONE = [
        ("two hand sword", "vampiric-longsword"), ("sword", "vampiric-longsword"),
        ("quarterstaff", "slicing-quarterstaff"), ("staff", "druidic-staff"),
        ("sceptre", "rattling-sceptre"), ("wand", "withered-wand"),
        ("crossbow", "engraved-crossbow"), ("bow", "obliterator-bow"),
        ("mace", "tawhoan-greatclub"), ("boots", "blacksteel-sabatons"),
        ("gloves", "embroidered-gloves"), ("helmet", "gladiatorial-helm"),
        ("tiara", "kamasan-tiara"), ("body armour", "gladiator-armour"),
        ("armour", "gladiator-armour"), ("robe", "vile-robe"),
        ("shield", "blacksteel-tower-shield"), ("amulet", "stellar-amulet"),
        ("ring", "iron-ring"), ("belt", "heavy-belt"),
        ("quiver", "primed-quiver"), ("focus", "tasalian-focus"),
        ("idol", "bat-idol"), ("simulacrum", "simulacrum"),
        ("divine", "divine-orb"), ("chaos", "chaos-orb"),
        ("exalted", "exalted-orb"), ("essence", "essence-of-the-body"),
        ("omen", "omen-of-whittling"), ("rune", "iron-rune"),
        ("catalyst", "flesh-catalyst"), ("vaal", "vaal-orb"),
    ]

    def icone_pour(texte, facteur=2):
        """Meilleure icône pour un libellé libre, ou None, sans inventer
        d'image : correspondance exacte d'abord, mot-clé ensuite."""
        if not texte:
            return None
        img = icone(texte, facteur)
        if img is not None:
            return img
        slug = slug_icone(texte)
        for s in slugs_icones:
            if s and s in slug:
                return icone(s, facteur)
        bas = texte.lower()
        for mot, nom in MOTS_ICONE:
            if mot in bas:
                return icone(nom, facteur)
        return None

    # ---------- Défilement à la molette, partout (MK22) ----------
    # Retour Sebastien MK21 : la table des matières défilait, mais
    # pas le reste de l'application. Cause : la molette n'était
    # branchée que sur les listes et les zones de texte ; sur les
    # cartes, les titres et les fonds, elle ne faisait rien, et le
    # détail du build était écrasé sous la grille d'équipement.
    # Correctif : un seul routeur global. La molette défile la zone
    # défilante sous le pointeur (texte, liste, colonne du build),
    # enchaîne à la zone parente rendue au bout, et sinon défile la
    # zone principale de la page affichée. Barres fines visibles.
    _defilables = {}       # str(widget) -> widget (Text ou Canvas)
    _defil_principal = {}  # str(page) -> widget principal de la page

    def enregistrer_defilable(widget):
        if isinstance(widget, tk.Canvas):
            # unité = 1 pixel, sinon un cran de molette saute au bout
            widget.configure(yscrollincrement=1)
        _defilables[str(widget)] = widget
        return widget

    def _peut_defiler(widget, sens):
        try:
            debut, fin = widget.yview()
        except Exception:
            return False
        if fin - debut >= 0.999:
            return False
        return debut > 0.0005 if sens < 0 else fin < 0.9995

    def _defiler(widget, sens):
        # Canvas : unités de scrollregion (pixels) ; Text : lignes.
        pas = 3 if isinstance(widget, tk.Text) else 48
        widget.yview_scroll(sens * pas, "units")

    def _routeur_molette(evenement, sens=None):
        if sens is None:
            delta = getattr(evenement, "delta", 0)
            if not delta:
                return None
            sens = -1 if delta > 0 else 1
        try:
            widget = fen.winfo_containing(evenement.x_root,
                                          evenement.y_root)
        except Exception:
            widget = None
        chaine = []
        courant = widget
        while courant is not None:
            chaine.append(courant)
            courant = getattr(courant, "master", None)
        for courant in chaine:
            if courant.winfo_class() in ("TCombobox", "Listbox"):
                return None  # laisser le menu déroulant tranquille
        for courant in chaine:
            cible = _defilables.get(str(courant))
            if cible is not None and _peut_defiler(cible, sens):
                _defiler(cible, sens)
                return "break"
        for courant in chaine:
            cible = _defil_principal.get(str(courant))
            if cible is not None and _peut_defiler(cible, sens):
                _defiler(cible, sens)
                return "break"
        return "break"

    fen.bind_all("<MouseWheel>", _routeur_molette)
    fen.bind_all("<Button-4>", lambda e: _routeur_molette(e, -1))
    fen.bind_all("<Button-5>", lambda e: _routeur_molette(e, 1))

    def barre_defilement(parent, widget):
        barre = ttk.Scrollbar(parent, orient="vertical",
                              command=widget.yview)
        widget.configure(yscrollcommand=barre.set)
        return barre

    # ---------- Primitives visuelles ----------
    def rect_arrondi(canvas, x1, y1, x2, y2, rayon, **kw):
        points = [x1 + rayon, y1, x2 - rayon, y1, x2, y1, x2, y1 + rayon,
                  x2, y2 - rayon, x2, y2, x2 - rayon, y2, x1 + rayon, y2,
                  x1, y2, x1, y2 - rayon, x1, y1 + rayon, x1, y1]
        return canvas.create_polygon(points, smooth=True, **kw)

    def carte(parent, fond=CARTE, bordure=BORDURE_DOUCE, rayon=16,
              marge=14):
        """Carte arrondie qui respire ; retourne (canvas, intérieur)."""
        canvas = tk.Canvas(parent, bg=FOND, highlightthickness=0)
        interieur = tk.Frame(canvas, bg=fond)
        fenetre = canvas.create_window(marge, marge, anchor="nw",
                                       window=interieur)

        def redessiner(_=None):
            larg, haut = canvas.winfo_width(), canvas.winfo_height()
            if larg < 4 or haut < 4:
                return
            canvas.delete("fond")
            rect_arrondi(canvas, 1, 1, larg - 2, haut - 2, rayon,
                         fill=fond, outline=bordure, width=1, tags="fond")
            canvas.tag_lower("fond")
            canvas.coords(fenetre, marge, marge)
            canvas.itemconfigure(fenetre, width=larg - 2 * marge,
                                 height=haut - 2 * marge)
        canvas.bind("<Configure>", redessiner)
        return canvas, interieur

    def bouton(parent, texte, commande, actif=False, primaire=False,
               hauteur=40, taille=11, symbole=""):
        """Bouton arrondi avec survol ; .definir_actif pour le menu."""
        canvas = tk.Canvas(parent, bg=parent.cget("bg"),
                           highlightthickness=0, height=hauteur,
                           width=34 + 8 * len(texte) + (22 if symbole else 0),
                           cursor="hand2")
        etat = {"actif": actif, "survol": False, "texte": texte}

        def dessiner(_=None):
            larg = canvas.winfo_width()
            if larg < 4:
                return
            canvas.delete("all")
            if primaire:
                fond = OR if not etat["survol"] else ACCENT
                bord = ACCENT
            elif etat["actif"]:
                fond = ACCENT_FOND if not etat["survol"] else "#3a2c18"
                bord = OR
            elif etat["survol"]:
                fond, bord = CARTE_HAUTE, BORDURE
            else:
                fond, bord = CARTE_BASSE, BORDURE_DOUCE
            rect_arrondi(canvas, 1, 1, larg - 2, hauteur - 2, 11,
                         fill=fond, outline=bord, width=1)
            if etat["actif"]:
                canvas.create_rectangle(1, 9, 5, hauteur - 9,
                                        fill=ACCENT, outline="")
            libelle = (symbole + "  " if symbole else "") + etat["texte"]
            canvas.create_text(16, hauteur // 2, text=libelle, anchor="w",
                               fill="#1a130a" if primaire else TEXTE,
                               font=(ov.POLICE, taille,
                                     "bold" if etat["actif"] or primaire
                                     else "normal"))
        canvas.bind("<Configure>", dessiner)
        canvas.bind("<Enter>", lambda _: (etat.update(survol=True),
                                          dessiner()))
        canvas.bind("<Leave>", lambda _: (etat.update(survol=False),
                                          dessiner()))
        canvas.bind("<Button-1>", lambda _: commande())
        canvas.definir_actif = lambda v: (etat.update(actif=v), dessiner())
        canvas.definir_texte = lambda t: (etat.update(texte=t), dessiner())
        return canvas

    def entete(parent, titre, sous_titre="", eyebrow="POE2 CRAFT"):
        """Héros de page façon espace : petit libellé or, grand titre,
        sous-titre doux, filet dégradé sous l'ensemble."""
        cadre = tk.Frame(parent, bg=FOND)
        tk.Label(cadre, text=eyebrow, bg=FOND, fg=OR, anchor="w",
                 font=(ov.POLICE, 10, "bold")).pack(anchor="w")
        tk.Label(cadre, text=titre, bg=FOND, fg=TEXTE, anchor="w",
                 font=(POLICE_TITRE, 27, "bold")).pack(anchor="w",
                                                    pady=(1, 0))
        if sous_titre:
            tk.Label(cadre, text=sous_titre, bg=FOND, fg=DOUX,
                     anchor="w", font=(ov.POLICE, 12),
                     wraplength=1250, justify="left").pack(anchor="w",
                                                           pady=(3, 0))
        filet = tk.Canvas(cadre, bg=FOND, highlightthickness=0, height=3)
        filet.pack(fill="x", pady=(12, 0))

        def dessiner_filet(_=None):
            larg = filet.winfo_width()
            if larg < 10:
                return
            filet.delete("all")
            for i, coul in enumerate(["#eecf85", "#d4af5a", "#a9823f",
                                      "#6e5527", "#3a2f22"]):
                filet.create_rectangle(i * larg // 5, 0,
                                       (i + 1) * larg // 5, 3,
                                       fill=coul, outline="")
        filet.bind("<Configure>", dessiner_filet)
        return cadre

    def zone_texte(parent, taille=11, fond=CARTE):
        """Texte d'application : 11 pt, marges respirantes, défilement
        à la molette partout (MK22), barre fine visible."""
        cadre = tk.Frame(parent, bg=fond)
        cadre.columnconfigure(0, weight=1)
        cadre.rowconfigure(0, weight=1)
        zone = tk.Text(cadre, wrap="word", bg=fond, fg=TEXTE,
                       font=(ov.POLICE, taille), relief="flat",
                       padx=14, pady=10, insertbackground=TEXTE,
                       spacing1=3, spacing3=6, borderwidth=0,
                       highlightthickness=0)
        zone.grid(row=0, column=0, sticky="nsew")
        barre_defilement(cadre, zone).grid(row=0, column=1,
                                           sticky="ns")
        enregistrer_defilable(zone)
        ov.configurer_tags(zone, taille)
        zone.tag_configure("prix_gros", foreground=VERT,
                           font=(ov.POLICE, 20, "bold"))
        zone.tag_configure("annonce", foreground="#a7e8c3",
                           font=(ov.POLICE, taille, "bold"))
        zone.tag_configure("vendeur", foreground=DOUX,
                           font=(ov.POLICE, taille))
        zone.tag_configure("titre", foreground=ACCENT,
                           font=(ov.POLICE, taille + 6, "bold"))
        zone.tag_configure("sous_titre", foreground=OR,
                           font=(ov.POLICE, taille + 1, "bold"))
        return cadre, zone

    def remplir(zone, contenu):
        zone.configure(state="normal")
        zone.delete("1.0", "end")
        ov.inserer_texte(zone, contenu)
        zone.configure(state="disabled")
        zone.see("1.0")

    def badge(parent, texte, couleur, fond_carte):
        return tk.Label(parent, text=" " + texte + " ", bg=fond_carte,
                        fg=couleur, font=(ov.POLICE, 10, "bold"),
                        highlightbackground=couleur, highlightthickness=1,
                        padx=4, pady=1)

    class ListeCartes:
        """Liste défilante de cartes cliquables avec icône, titre,
        sous-titre et badge. Remplace les Listbox plates du MK13."""

        def __init__(self, parent, fond=CARTE_BASSE, largeur_texte=330):
            self.largeur_texte = largeur_texte
            self.fond = fond
            self.cadre = tk.Frame(parent, bg=fond)
            self.cadre.columnconfigure(0, weight=1)
            self.cadre.rowconfigure(0, weight=1)
            self.canvas = tk.Canvas(self.cadre, bg=fond,
                                    highlightthickness=0)
            self.canvas.grid(row=0, column=0, sticky="nsew")
            barre_defilement(self.cadre, self.canvas).grid(
                row=0, column=1, sticky="ns")
            enregistrer_defilable(self.canvas)
            self.interieur = tk.Frame(self.canvas, bg=fond)
            self.fenetre = self.canvas.create_window(
                0, 0, anchor="nw", window=self.interieur)
            self.interieur.bind(
                "<Configure>",
                lambda _: self.canvas.configure(
                    scrollregion=self.canvas.bbox("all")))
            self.canvas.bind(
                "<Configure>",
                lambda e: self.canvas.itemconfigure(self.fenetre,
                                                    width=e.width))
            self.lignes = []
            self.selection = None
            self.sur_choix = None
            self.details = {}       # i -> (label, texte, indice)
            self.deroules = set()   # clés des cartes déroulées (MK29)
            self._molette(self.canvas)

        def _molette(self, widget):
            pass  # MK22 : le routeur global s'en occupe, partout

        def remplir(self, entrees, sur_choix=None, garder=False):
            ancien = self.selection if garder else None
            if not garder:
                self.deroules = set()
            for ligne in self.lignes:
                ligne.destroy()
            self.lignes = []
            self.details = {}
            self.sur_choix = sur_choix
            for i, e in enumerate(entrees):
                ligne = tk.Frame(self.interieur, bg=CARTE,
                                 highlightbackground=BORDURE_DOUCE,
                                 highlightthickness=1, cursor="hand2")
                ligne.pack(fill="x", padx=2, pady=3)
                ligne.columnconfigure(1, weight=1)
                img = e.get("image")
                boite = tk.Frame(ligne, bg="#171208", width=48, height=48,
                                 highlightbackground=BORDURE_DOUCE,
                                 highlightthickness=1)
                boite.grid(row=0, column=0, rowspan=3, padx=8, pady=8)
                boite.pack_propagate(False)
                boite.grid_propagate(False)
                if img is not None:
                    tk.Label(boite, image=img, bg="#171208").pack(
                        expand=True)
                else:
                    tk.Label(boite, text=e.get("symbole", "◆"),
                             bg="#171208", fg=ACCENT,
                             font=(ov.POLICE, 16, "bold")).pack(
                                 expand=True)
                tk.Label(ligne, text=e["titre"], bg=CARTE, fg=TEXTE,
                         anchor="w", font=(ov.POLICE, 11, "bold"),
                         wraplength=self.largeur_texte, justify="left").grid(
                             row=0, column=1, sticky="ew", pady=(8, 0))
                if e.get("sous"):
                    tk.Label(ligne, text=e["sous"], bg=CARTE, fg=DOUX,
                             anchor="w", font=(ov.POLICE, 10),
                             wraplength=self.largeur_texte, justify="left").grid(
                                 row=1, column=1, sticky="ew",
                                 pady=(1, 8))
                if e.get("detail"):
                    cle_d = e.get("cle_detail") or e["titre"]
                    ouvert = cle_d in self.deroules
                    indice = e.get("detail_indice",
                                   "Marche à suivre")
                    lab_detail = tk.Label(
                        ligne,
                        text=(f"▾ {indice}\n{e['detail']}" if ouvert
                              else f"▸ {indice} — clique la carte "
                                   "pour dérouler"),
                        bg=CARTE, fg=DOUX, anchor="w",
                        font=(ov.POLICE, 10),
                        wraplength=self.largeur_texte, justify="left")
                    lab_detail.grid(row=2, column=1, sticky="ew",
                                    pady=(0, 8))
                    self.details[i] = (lab_detail, e["detail"],
                                       indice, cle_d)
                if e.get("badge"):
                    badge(ligne, e["badge"],
                          e.get("couleur_badge", ACCENT), CARTE).grid(
                              row=0, column=2, rowspan=3, padx=8)
                for w in [ligne] + ligne.winfo_children():
                    w.bind("<Button-1>",
                           lambda _, i=i: self._clic(i))
                    self._molette(w)
                self.lignes.append(ligne)
            self.selection = None
            if entrees:
                self.choisir(min(ancien, len(entrees) - 1)
                             if ancien is not None else 0,
                             notifier=ancien is None)

        def _clic(self, i):
            deja = self.selection == i
            self.choisir(i)
            if i not in self.details:
                return
            lab, texte, indice, cle_d = self.details[i]
            if cle_d in self.deroules and deja:
                self.deroules.discard(cle_d)
                lab.configure(
                    text=f"▸ {indice} — clique la carte pour dérouler")
            elif cle_d not in self.deroules:
                self.deroules.add(cle_d)
                lab.configure(text=f"▾ {indice}\n{texte}")

        def choisir(self, i, notifier=True):
            if not (0 <= i < len(self.lignes)):
                return
            self.selection = i
            for j, ligne in enumerate(self.lignes):
                fond = ACCENT_FOND if j == i else CARTE
                ligne.configure(
                    bg=fond,
                    highlightbackground=ACCENT if j == i
                    else BORDURE_DOUCE,
                    highlightthickness=2 if j == i else 1)
                for w in ligne.winfo_children():
                    if isinstance(w, tk.Label):
                        w.configure(bg=fond)
            if notifier and self.sur_choix:
                self.sur_choix(i)

    # ---------- Cadre général : en-tête + onglets-cartes ----------
    # Navigation moderne façon espace : barre supérieure, onglets-
    # cartes avec libellé + sous-libellé, actif dégradé brun bordure
    # or. Fini la liste latérale basique (retour Sebastien MK17).
    ONGLETS = [
        ("Analyser un item", "Analyser", "verdict + prix", "Divine Orb"),
        ("Mon craft / Build", "Mon craft", "Cyclone Duelist",
         "Vampiric Longsword"),
        ("Revente", "Revente", "28 cibles", "Chaos Orb"),
        ("Uniques", "Uniques", "30 recherchés", "Headhunter"),
        ("Items blancs", "Items blancs", "bases Normal", "Stellar Amulet"),
        ("Matériaux", "Matériaux", "orbs, essences…", "Exalted Orb"),
        ("Astuces", "Astuces", "craft & trade", "Simulacrum"),
        ("Ligue", "Ligues", "astuces + uniques", "Bat Idol"),
        ("Historique", "Historique", "items vérifiés", "Grand Mirror"),
        ("Idols (bientôt)", "Idols", "bientôt", "Rite of Passage"),
    ]
    fen.columnconfigure(0, weight=1)
    fen.rowconfigure(2, weight=1)

    # En-tête : logo, titre Cinzel (Georgia), pastilles d'état à droite
    entete_app = tk.Frame(fen, bg=MENU_FOND)
    entete_app.grid(row=0, column=0, sticky="ew")
    entete_app.columnconfigure(1, weight=1)
    bloc_logo = tk.Frame(entete_app, bg=MENU_FOND)
    bloc_logo.grid(row=0, column=0, padx=(22, 0), pady=12)
    img_logo = icone("Divine Orb", 1)
    if img_logo is not None:
        tk.Label(bloc_logo, image=img_logo, bg=MENU_FOND).pack(side="left")
    titres_app = tk.Frame(bloc_logo, bg=MENU_FOND)
    titres_app.pack(side="left", padx=(12, 0))
    tk.Label(titres_app, text="PoE2 Craft", bg=MENU_FOND, fg=ACCENT,
             font=(POLICE_TITRE, 22, "bold")).pack(anchor="w")
    tk.Label(titres_app,
             text=f"Application · {VERSION} · clé en main, jeu fermé",
             bg=MENU_FOND, fg=DISCRET,
             font=(POLICE, 10)).pack(anchor="w")
    bloc_etat = tk.Frame(entete_app, bg=MENU_FOND)
    bloc_etat.grid(row=0, column=2, padx=(0, 22), pady=12)
    indicateur = tk.Label(bloc_etat, text="● PoE Trade : vérification…",
                          bg=MENU_FOND, fg=DOUX, font=(POLICE, 10, "bold"),
                          anchor="e")
    indicateur.pack(anchor="e")
    etat_jeu = tk.Label(bloc_etat, text="Jeu : en surveillance…",
                        bg=MENU_FOND, fg=DISCRET, font=(POLICE, 10),
                        anchor="e", wraplength=430, justify="right")
    etat_jeu.pack(anchor="e", pady=(2, 6))
    ligne_etat = tk.Frame(bloc_etat, bg=MENU_FOND)
    ligne_etat.pack(anchor="e")
    tk.Label(ligne_etat, text="● obligatoire", bg=MENU_FOND,
             fg="#e0654f", font=(POLICE, 10, "bold")).pack(side="left")
    tk.Label(ligne_etat, text="  ● bonus   ", bg=MENU_FOND,
             fg="#7fb6d6", font=(POLICE, 10, "bold")).pack(side="left")
    bouton(ligne_etat, "Mises à jour", lambda: verifier_maj(manuel=True),
           symbole="↻", hauteur=34, taille=10).pack(side="left",
                                                    padx=(12, 0))
    bouton(ligne_etat, "Lancer l'overlay",
           lambda: partage.lancer_overlay(), symbole="▶",
           hauteur=34, taille=10).pack(side="left", padx=(12, 0))

    # Onglets-cartes, une rangée, comme l'espace
    barre_onglets = tk.Frame(fen, bg=MENU_FOND,
                             highlightbackground=BORDURE_DOUCE,
                             highlightthickness=1)
    barre_onglets.grid(row=1, column=0, sticky="ew")
    for c in range(len(ONGLETS)):
        barre_onglets.columnconfigure(c, weight=1)
    boutons_menu = {}

    def onglet(parent, libelle, sous, nom_icone, commande):
        canvas = tk.Canvas(parent, bg=MENU_FOND, highlightthickness=0,
                           height=58, cursor="hand2")
        etat = {"actif": False, "survol": False}
        img = icone(nom_icone, 2)

        def dessiner(_=None):
            larg = canvas.winfo_width()
            if larg < 20:
                return
            canvas.delete("all")
            if etat["actif"]:
                fond, bord, coul = ACCENT_FOND, OR, ACCENT
            elif etat["survol"]:
                fond, bord, coul = CARTE_HAUTE, BORDURE, TEXTE
            else:
                fond, bord, coul = CARTE, BORDURE_DOUCE, DOUX
            rect_arrondi(canvas, 2, 2, larg - 3, 55, 10,
                         fill=fond, outline=bord,
                         width=2 if etat["actif"] else 1)
            x = 12
            if img is not None:
                canvas.create_image(x, 29, image=img, anchor="w")
                x += 40
            canvas.create_text(x, 21, text=libelle, anchor="w", fill=coul,
                               font=(POLICE, 11, "bold"))
            canvas.create_text(x, 40, text=sous, anchor="w",
                               fill=DISCRET, font=(POLICE, 9))
        canvas.bind("<Configure>", dessiner)
        canvas.bind("<Enter>", lambda _: (etat.update(survol=True),
                                          dessiner()))
        canvas.bind("<Leave>", lambda _: (etat.update(survol=False),
                                          dessiner()))
        canvas.bind("<Button-1>", lambda _: commande())
        canvas.definir_actif = lambda v: (etat.update(actif=v),
                                          dessiner())
        return canvas

    # Contenu centré, largeur maximale façon espace, sur ultrawide
    zone_contenu = tk.Frame(fen, bg=FOND)
    zone_contenu.grid(row=2, column=0, sticky="nsew")
    zone_contenu.columnconfigure(0, weight=1)
    zone_contenu.rowconfigure(0, weight=1)
    contenu = tk.Frame(zone_contenu, bg=FOND)
    contenu.grid(row=0, column=0, sticky="nsew", padx=26, pady=(18, 8))
    contenu.rowconfigure(0, weight=1)
    contenu.columnconfigure(0, weight=1)

    def borner_largeur(_=None):
        larg = zone_contenu.winfo_width()
        if larg > 1700:
            marge = (larg - 1648) // 2
            contenu.grid_configure(padx=marge)
        elif larg > 100:
            contenu.grid_configure(padx=26)
    zone_contenu.bind("<Configure>", borner_largeur)

    pages = {}
    for nom in SECTIONS_APP:
        page = tk.Frame(contenu, bg=FOND)
        page.grid(row=0, column=0, sticky="nsew")
        pages[nom] = page

    def montrer(nom):
        pages[nom].tkraise()
        for n, b in boutons_menu.items():
            b.definir_actif(n == nom)

    for i, (nom, libelle, sous, nom_icone) in enumerate(ONGLETS):
        b = onglet(barre_onglets, libelle, sous, nom_icone,
                   lambda n=nom: montrer(n))
        b.grid(row=0, column=i, sticky="ew", padx=4, pady=8)
        boutons_menu[nom] = b

    tk.Label(fen, text="Art du jeu © Grinding Gear Games, via "
             "poe2db.tw. Application non affiliée à GGG.",
             bg=FOND, fg=DISCRET, font=(POLICE, 9)).grid(
                 row=3, column=0, pady=(2, 8))

    def verifier_maj(manuel=False):
        """Mise à jour automatique : vérifie en arrière-plan, propose
        avant tout téléchargement, n'installe jamais en silence.
        Hébergement pas encore choisi : le dit clairement."""
        def travail():
            etat_maj, infos = maj.verifier(VERSION)
            def afficher():
                if etat_maj == "non_configure":
                    if manuel:
                        messagebox.showinfo(
                            "Mises à jour",
                            "Le mécanisme de mise à jour automatique "
                            "est intégré, mais l'hébergement n'est pas "
                            "encore choisi : aucune adresse de version "
                            "n'est configurée dans maj.json, donc aucun "
                            "appel réseau n'est fait. Dès qu'une adresse "
                            "sera mise (ex. GitHub Releases), "
                            "l'application vérifiera toute seule au "
                            "lancement et te proposera la nouvelle "
                            "version, sans toucher ton historique.")
                elif etat_maj == "a_jour":
                    if manuel:
                        messagebox.showinfo(
                            "Mises à jour",
                            f"Tu es à jour : {VERSION} est la dernière "
                            "version publiée.")
                elif etat_maj == "erreur":
                    if manuel:
                        messagebox.showwarning(
                            "Mises à jour",
                            "Vérification impossible pour l'instant "
                            "(réseau ou adresse). L'application "
                            "continue normalement.")
                elif etat_maj == "disponible":
                    notes = infos.get("notes", "")
                    if messagebox.askyesno(
                            "Nouvelle version disponible",
                            f"La version {infos.get('version')} est "
                            f"disponible (tu as {VERSION})."
                            + (f"\n\n{notes}" if notes else "")
                            + "\n\nTélécharger et installer "
                              "maintenant ? Ton historique et tes "
                              "réglages restent intacts."):
                        def installer():
                            try:
                                maj.telecharger_et_lancer(
                                    infos["url_installateur"])
                                fen.after(0, fen.destroy)
                            except Exception:
                                fen.after(0, lambda: messagebox.showwarning(
                                    "Mises à jour",
                                    "Téléchargement impossible. "
                                    "Réessaie plus tard, rien n'a été "
                                    "modifié."))
                        threading.Thread(target=installer,
                                         daemon=True).start()
            fen.after(0, afficher)
        threading.Thread(target=travail, daemon=True).start()

    builds = ov.charger_builds()
    build = builds[0]

    # ---------- Analyser : verdict + file de prix + historique ----------
    page = pages["Analyser un item"]
    page.columnconfigure(0, weight=3)
    page.columnconfigure(1, weight=2)
    page.rowconfigure(1, weight=1)
    entete(page, "Analyser un item",
           "Verdict, marche à suivre complète avec l'omen exact, et prix "
           "PoE Trade — sans quitter l'application.").grid(
               row=0, column=0, columnspan=2, sticky="ew", pady=(0, 12))
    gauche = tk.Frame(page, bg=FOND)
    gauche.grid(row=1, column=0, sticky="nsew", padx=(0, 12))
    gauche.rowconfigure(1, weight=3)
    gauche.rowconfigure(3, weight=1)
    gauche.columnconfigure(0, weight=1)
    ligne_choix = tk.Frame(gauche, bg=FOND)
    ligne_choix.grid(row=0, column=0, sticky="ew", pady=(0, 8))
    tk.Label(ligne_choix, text="Pièce cible de ton build :", bg=FOND,
             fg=DOUX, font=(ov.POLICE, 12, "bold")).pack(side="left")
    choix_piece = ttk.Combobox(
        ligne_choix, state="readonly", width=26,
        values=[p["slot"] for p in build["pieces"]],
        font=(ov.POLICE, 12))
    choix_piece.current(0)
    choix_piece.pack(side="left", padx=8)
    carte_v, interieur_v = carte(gauche)
    carte_v.grid(row=1, column=0, sticky="nsew")
    interieur_v.rowconfigure(1, weight=1)
    interieur_v.columnconfigure(0, weight=1)
    bandeau = tk.Label(interieur_v, text="VERDICT — colle un item pour "
                       "commencer", bg=CARTE_HAUTE, fg=TEXTE, anchor="w",
                       font=(POLICE_TITRE, 15, "bold"), padx=16, pady=12)
    bandeau.grid(row=0, column=0, sticky="ew", pady=(0, 8))
    cadre_verdict, zone_verdict = zone_texte(interieur_v, 11)
    cadre_verdict.grid(row=1, column=0, sticky="nsew")
    remplir(zone_verdict,
            "Colle le texte d'un item (Ctrl+C dans le jeu, français ou "
            "anglais) dans la boîte du bas, ou clique « Lire le "
            "presse-papiers ».\n\nTu peux en enchaîner plusieurs : "
            "chaque item part dans la file de vérification à droite, "
            "le verdict s'affiche tout de suite, et les prix arrivent "
            "en arrière-plan au rythme permis par PoE Trade, sans te "
            "bloquer. Chaque item vérifié est enregistré dans "
            "l'onglet Historique.")
    tk.Label(gauche, text="Texte de l'item copié dans le jeu :", bg=FOND,
             fg=DOUX, font=(ov.POLICE, 12, "bold")).grid(
                 row=2, column=0, sticky="w", pady=(10, 5))
    carte_c, interieur_c = carte(gauche, fond=CARTE_BASSE)
    carte_c.grid(row=3, column=0, sticky="nsew")
    interieur_c.rowconfigure(0, weight=1)
    interieur_c.columnconfigure(0, weight=1)
    cadre_colle, zone_colle = zone_texte(interieur_c, 11, fond=CARTE_BASSE)
    cadre_colle.grid(row=0, column=0, sticky="nsew")
    zone_colle.configure(state="normal")
    boutons_analyser = tk.Frame(gauche, bg=FOND)
    boutons_analyser.grid(row=4, column=0, sticky="ew", pady=(10, 0))
    boutons_analyser.columnconfigure(0, weight=1)
    boutons_analyser.columnconfigure(1, weight=1)
    boutons_analyser.columnconfigure(2, weight=1)

    def effacer_texte_colle():
        # MK30 : vide la zone au complet, rien d'autre n'est touché
        # (verdict, file de prix et historique restent intacts).
        zone_colle.delete("1.0", "end")
        zone_colle.focus_set()

    bouton(boutons_analyser, "Analyser le texte collé",
           lambda: analyser(zone_colle.get("1.0", "end"), "texte collé"),
           primaire=True, symbole="◎").grid(row=0, column=0, sticky="ew",
                                            padx=(0, 6))
    bouton(boutons_analyser, "Lire le presse-papiers",
           lambda: analyser(lire_presse_papiers(), "presse-papiers"),
           symbole="▣").grid(row=0, column=1, sticky="ew", padx=(6, 6))
    bouton(boutons_analyser, "Effacer le texte",
           effacer_texte_colle,
           symbole="✕").grid(row=0, column=2, sticky="ew", padx=(6, 0))

    droite = tk.Frame(page, bg=FOND)
    droite.grid(row=1, column=1, sticky="nsew")
    droite.rowconfigure(1, weight=2)
    droite.rowconfigure(3, weight=3)
    droite.columnconfigure(0, weight=1)
    tk.Label(droite, text="File de vérification des prix", bg=FOND,
             fg=TEXTE, font=(POLICE_TITRE, 15, "bold")).grid(
                 row=0, column=0, sticky="w", pady=(0, 7))
    carte_f, interieur_f = carte(droite, fond=CARTE_BASSE)
    carte_f.grid(row=1, column=0, sticky="nsew")
    interieur_f.rowconfigure(0, weight=1)
    interieur_f.columnconfigure(0, weight=1)
    liste_file = ListeCartes(interieur_f)
    liste_file.cadre.grid(row=0, column=0, sticky="nsew")
    entete_prix = tk.Frame(droite, bg=FOND)
    entete_prix.grid(row=2, column=0, sticky="ew", pady=(12, 7))
    img_divine = icone("Divine Orb", 2)
    if img_divine is not None:
        tk.Label(entete_prix, image=img_divine, bg=FOND).pack(side="left")
    tk.Label(entete_prix, text="  Prix — PoE Trade",
             bg=FOND, fg="#a7d69a",
             font=(POLICE_TITRE, 15, "bold")).pack(side="left")
    carte_p, interieur_p = carte(droite, fond=PRIX_FOND,
                                 bordure=PRIX_BORDURE)
    carte_p.grid(row=3, column=0, sticky="nsew")
    interieur_p.rowconfigure(0, weight=1)
    interieur_p.columnconfigure(0, weight=1)
    cadre_prix, zone_prix = zone_texte(interieur_p, 11, fond=PRIX_FOND)
    cadre_prix.grid(row=0, column=0, sticky="nsew")
    _defil_principal[str(pages["Analyser un item"])] = zone_verdict
    remplir(zone_prix, "Le prix estimé depuis les annonces réelles "
            "s'affichera ici, annonces comparables dans leur devise, "
            "jamais un chiffre inventé.")

    client_trade = module_prix.ClientTrade(LIGUE_PRIX)
    file_prix = module_prix.FileVerification()
    file_evenements = queue.Queue()
    etat = {"numeros": {}, "prochain": 1, "cle_affichee": None}
    historique = charger_historique()

    def lire_presse_papiers():
        try:
            return fen.clipboard_get()
        except Exception:
            return ""

    def attribuer_numero(item, pot):
        cle = ov.cle_item_prix(item, pot)
        if cle not in etat["numeros"]:
            etat["numeros"][cle] = etat["prochain"]
            etat["prochain"] += 1
        return etat["numeros"][cle]

    def analyser(texte, source):
        piece = build["pieces"][choix_piece.current()]
        genre, titre, contenu_v, verdict, item = \
            ov.evaluer_avec_diagnostic(texte, build, piece, source=source)
        if genre != "ok":
            bandeau.configure(text="VERDICT — item non reconnu",
                              bg="#45222b", fg="#ffd9de")
            remplir(zone_verdict, contenu_v)
            return
        pot = ov.potentiel_craft(item, piece)
        numero = attribuer_numero(item, pot)
        _v, affiche = ov.verdict_texte(texte, build, piece, numero=numero)
        if pot:
            affiche += "\n" + ov.texte_potentiel(pot)
        couleur = ov.COULEURS.get(verdict, ACCENT)
        bandeau.configure(
            text=f"VERDICT : {verdict}   ·   "
                 f"{ov.nom_court_item(item, numero)}",
            bg=CARTE_HAUTE, fg=couleur)
        remplir(zone_verdict, affiche)
        lancer_prix(item, pot, verdict, numero,
                    detail=ov.detail_historique(item, verdict, affiche,
                                                pot))

    def lancer_prix(item, pot, verdict, numero, detail=None):
        cle = ov.cle_item_prix(item, pot)
        identification = ov.nom_court_item(item, numero)
        etat["cle_affichee"] = cle
        if detail is None:
            detail = ov.detail_historique(item, verdict, "", pot)
        tache, _creee, pleine = file_prix.ajouter(
            cle, {"phase": "principale", "item": item, "potentiel": pot,
                  "verdict": verdict, "nom": identification,
                  "numero": numero, "detail": detail, "forcer": False,
                  "icone": item.get("nom") or item.get("base") or
                  item.get("classe")}, priorite=2)
        afficher_file()
        if pleine:
            remplir(zone_prix, [(identification + "\n", "annonce"),
                    (f"File de vérification pleine "
                     f"({module_prix.FILE_VERIFICATION_MAX} items) : le "
                     "verdict reste valable, mais le prix de cet item "
                     "n'est pas en file. Mets-le de côté et relis-le "
                     "quand la file aura baissé.", "obligatoire")])
            return
        if tache["statut"] == "pret" and tache.get("resultat"):
            remplir(zone_prix, tache["resultat"])
            return
        reste = client_trade.reste_limite()
        if reste > 0:
            remplir(zone_prix, identification + "\nPrix en attente : "
                    "limite PoE Trade atteinte, reprise automatique "
                    "dans " + module_prix.formater_duree(reste) +
                    ". Ce n'est pas une déconnexion : la vérification "
                    "repartira toute seule, dans l'ordre.")
        elif tache["statut"] == "en_cours":
            remplir(zone_prix, identification + "\nPrix : vérification "
                    "en cours sur PoE Trade, au rythme permis. "
                    "Continue de coller tes items, les résultats "
                    "s'afficheront dans la file.")
        else:
            position = file_prix.position(cle)
            remplir(zone_prix, identification + "\nPrix : item mis en "
                    "file de vérification" +
                    (f" (position {position})" if position else "") +
                    ". Je vérifie en arrière-plan au rythme permis "
                    "par PoE Trade, sans te bloquer.")

    def afficher_file():
        toutes = file_prix.instantane()
        taches = [t for t in toutes if t.get("phase") == "principale"]
        complements = [t for t in toutes
                       if t.get("phase") == "complement"
                       and t["statut"] != "pret"]
        reste = client_trade.reste_limite()
        entrees = []
        if reste > 0:
            entrees.append({
                "titre": "Limite PoE Trade atteinte",
                "sous": "Reprise dans "
                        + module_prix.formater_duree(reste)
                        + ", toute seule et dans l'ordre. "
                          "Pas une déconnexion.",
                "badge": "PAUSE", "couleur_badge": "#ffb74d",
                "image": icone("Chaos Orb", 2)})
        for t in [t for t in taches if t["statut"] == "en_cours"]:
            entrees.append({"titre": t["nom"],
                            "sous": t["verdict"] + " · recherche en cours…",
                            "badge": "EN COURS", "couleur_badge": ACCENT,
                            "image": icone_pour(t.get("icone"))})
        for t in sorted((t for t in taches
                         if t["statut"] == "en_attente"),
                        key=lambda t: (-t["priorite"], t["sequence"])):
            entrees.append({"titre": t["nom"],
                            "sous": t["verdict"] + " · de côté dans le "
                                    "stash en attendant",
                            "badge": "EN ATTENTE",
                            "couleur_badge": "#ffb74d",
                            "image": icone_pour(t.get("icone"))})
        for t in complements:
            entrees.append({
                "titre": t["nom"],
                "sous": "Complément : prix une fois fini et matériaux",
                "badge": "EN COURS" if t["statut"] == "en_cours"
                         else "EN ATTENTE",
                "couleur_badge": ACCENT,
                "image": icone("Exalted Orb", 2)})
        for t in reversed([t for t in taches
                           if t["statut"] == "pret"][-8:]):
            entrees.append({"titre": t["nom"],
                            "sous": t.get("resume") or t["verdict"],
                            "badge": "PRÊT", "couleur_badge": VERT,
                            "image": icone_pour(t.get("icone"))})
        if not entrees:
            entrees = [{"titre": "File vide",
                        "sous": "Colle un item : il s'ajoute ici avec "
                                "son numéro stable, puis le résultat "
                                "arrive sans te bloquer.",
                        "image": icone("Divine Orb", 2)}]
        liste_file.remplir(entrees, garder=True)

    afficher_file()

    def travail_principale(tache):
        item, pot = tache["item"], tache.get("potentiel")
        tel_quel = module_prix.estimer(client_trade, item,
                                       forcer=bool(tache.get("forcer")))
        segments = ov.segments_prix_partage(tel_quel,
                                            identification=tache["nom"])
        resume = ov.resume_prix(tache["verdict"], tel_quel)
        if tel_quel.get("genre") == "limite" or \
                tel_quel.get("limite_partielle"):
            file_prix.terminer(tache["cle"], resultat=segments,
                               resume=resume, url=tel_quel.get("url"),
                               bloque_jusqua=client_trade.bloque_jusqua,
                               reessayer=True)
            file_evenements.put(("prix", tache["cle"]))
            return
        if pot and tel_quel.get("ok"):
            _t, _c, pleine = file_prix.ajouter(
                tache["cle"] + ":complement",
                {"phase": "complement", "cle_principale": tache["cle"],
                 "item": item, "potentiel": pot,
                 "verdict": tache["verdict"], "nom": tache["nom"],
                 "numero": tache.get("numero"), "tel_quel": tel_quel,
                 "segments_base": segments,
                 "forcer": bool(tache.get("forcer"))}, priorite=1)
            segments = segments + [(
                "\nPrix une fois fini : reporté, la file est pleine."
                if pleine else
                "\nPrix une fois fini et coût des matériaux : en file, "
                "juste après les nouveaux items…", None)]
        file_prix.terminer(tache["cle"], resultat=segments,
                           resume=resume, url=tel_quel.get("url"))
        detail = tache.get("detail") or {}
        partage.enregistrer_verification(
            tache["nom"], tache["verdict"], resume, "application",
            stats=detail.get("stats"), marche=detail.get("marche"))
        historique[:] = charger_historique()
        file_evenements.put(("prix", tache["cle"]))

    def travail_complement(tache):
        lignes, bloque = ov.calculer_complement_partage(
            client_trade, tache["item"], tache["potentiel"],
            tache["tel_quel"], forcer=bool(tache.get("forcer")))
        if bloque:
            file_prix.terminer(tache["cle"],
                               bloque_jusqua=client_trade.bloque_jusqua,
                               reessayer=True)
            file_evenements.put(("file", None))
            return
        segments = list(tache["segments_base"])
        if lignes:
            segments += [("\n\n" + "\n".join(lignes), None)]
        file_prix.maj_resultat(tache["cle_principale"], segments)
        file_prix.terminer(tache["cle"], resultat=segments)
        file_evenements.put(("prix", tache["cle_principale"]))

    def boucle_file():
        while True:
            tache = file_prix.prendre()
            file_evenements.put(("file", None))
            try:
                if tache.get("phase") == "complement":
                    travail_complement(tache)
                else:
                    travail_principale(tache)
            except Exception:
                segments = [(tache.get("nom", "Item") + "\n", "annonce"),
                            ("Prix inconnu : erreur inattendue pendant "
                             "la recherche PoE Trade. Le verdict reste "
                             "valable.", "obligatoire")]
                cle = tache.get("cle_principale") or tache["cle"]
                if tache.get("phase") == "complement":
                    file_prix.maj_resultat(cle, segments)
                file_prix.terminer(
                    tache["cle"], resultat=segments,
                    resume=f"{tache.get('verdict', '')} · prix inconnu")
                file_evenements.put(("prix", cle))
            file_evenements.put(("file", None))

    threading.Thread(target=boucle_file, daemon=True).start()

    def traiter_evenements():
        try:
            while True:
                genre, cle = file_evenements.get_nowait()
                afficher_file()
                if genre == "prix" and cle == etat["cle_affichee"]:
                    tache = file_prix.tache(cle)
                    if tache and tache.get("resultat"):
                        remplir(zone_prix, tache["resultat"])
                if genre == "prix":
                    rafraichir_historique()
        except queue.Empty:
            pass
        maj_indicateur()
        fen.after(500, traiter_evenements)

    def maj_indicateur():
        reste = client_trade.reste_limite()
        if reste > 0:
            indicateur.configure(
                text="● Limite PoE Trade : reprise "
                     + module_prix.formater_duree(reste), fg="#ffb74d")
        elif file_prix.a_du_travail():
            indicateur.configure(text="● PoE Trade : vérification en cours",
                                 fg=ACCENT)
        else:
            etat_c = client_trade.etat_connexion()
            if etat_c == "hors-ligne":
                indicateur.configure(text="● Hors ligne (PoE Trade)",
                                     fg="#ff6b6b")
            elif etat_c == "limite":
                indicateur.configure(text="● Limite PoE Trade",
                                     fg="#ffb74d")
            else:
                indicateur.configure(text="● Connecté à PoE Trade",
                                     fg=VERT)

    def verifier_connexion():
        if not file_prix.a_du_travail() and \
                client_trade.reste_limite() <= 0:
            threading.Thread(target=client_trade.verifier_connexion,
                             daemon=True).start()
        fen.after(60000, verifier_connexion)

    # ---------- Mon craft / Build : équipement visuel + matières ----------
    # MK32 : icônes des pièces speed quand on les a (The Fallen
    # Formation, Bat Idol), génériques du slot sinon.
    ICONES_SLOT = {"Weapon (set 1)": "Vampiric Longsword",
                   "Boots": "Bat Idol", "Ring": "Iron Ring",
                   "Gloves": "Embroidered Gloves",
                   "Helmet": "Gladiatorial Helm",
                   "Body Armour": "The Fallen Formation",
                   "Amulet": "Stellar Amulet", "Belt": "Heavy Belt"}
    page = pages["Mon craft / Build"]
    page.columnconfigure(0, weight=1)
    page.rowconfigure(2, weight=1)
    cyclone = ov.charger_json("build_cyclone.json")
    entete(page, f"{build['nom']}",
           f"{build.get('classe', '')} · {build.get('ascendance', '')} — "
           "ton équipement d'un coup d'œil, puis le détail en dessous.").grid(row=0, column=0, sticky="ew",
                                            pady=(0, 10))
    corps = tk.Frame(page, bg=FOND)
    corps.grid(row=2, column=0, sticky="nsew")
    corps.columnconfigure(0, weight=3)
    corps.columnconfigure(1, weight=1, minsize=315)
    corps.rowconfigure(0, weight=1)
    # MK22 : toute la colonne gauche défile (aperçu + détail),
    # la table des matières reste fixe à droite. Avant, le détail
    # était écrasé sous la grille et impossible à aller voir.
    cadre_gauche = tk.Frame(corps, bg=FOND)
    cadre_gauche.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
    cadre_gauche.columnconfigure(0, weight=1)
    cadre_gauche.rowconfigure(0, weight=1)
    toile_gauche = tk.Canvas(cadre_gauche, bg=FOND,
                             highlightthickness=0)
    toile_gauche.grid(row=0, column=0, sticky="nsew")
    barre_defilement(cadre_gauche, toile_gauche).grid(
        row=0, column=1, sticky="ns")
    enregistrer_defilable(toile_gauche)
    gauche_b = tk.Frame(toile_gauche, bg=FOND)
    fenetre_gauche = toile_gauche.create_window(
        0, 0, anchor="nw", window=gauche_b)
    gauche_b.bind("<Configure>", lambda _: toile_gauche.configure(
        scrollregion=toile_gauche.bbox("all")))
    toile_gauche.bind("<Configure>", lambda e: toile_gauche.itemconfigure(
        fenetre_gauche, width=e.width))
    gauche_b.columnconfigure(0, weight=1)
    _defil_principal[str(pages["Mon craft / Build"])] = toile_gauche
    # MK19 : aperçu = fiche personnage visuelle (inspiration
    # présentation des captures Mobalytics de Sebastien, contenu
    # original) : emplacements autour du corps, grandes icônes,
    # stats cibles lisibles d'un coup d'œil, pas un mur de texte.
    tk.Label(gauche_b, text="Aperçu du build — ton équipement",
             bg=FOND, fg=ACCENT, anchor="w",
             font=(POLICE_TITRE, 16, "bold")).grid(
                 row=0, column=0, sticky="w")
    tk.Label(gauche_b,
             text="Rouge = obligatoire · bleu pâle = bonus · "
                  "clique une pièce pour sa marche à suivre",
             bg=FOND, fg=DOUX, anchor="w",
             font=(ov.POLICE, 11)).grid(row=1, column=0, sticky="w",
                                        pady=(0, 6))
    grille = tk.Frame(gauche_b, bg=FOND)
    grille.grid(row=2, column=0, sticky="ew", pady=(0, 10))
    for c, poids in enumerate((1, 1, 1)):
        grille.columnconfigure(c, weight=poids, uniform="fiche")
    for r in range(3):
        grille.rowconfigure(r, minsize=188)
    # Emplacement anatomique : arme à gauche (haute), casque et
    # armure au centre, amulette/anneau à droite, gants, ceinture
    # et bottes en bas — comme une fiche personnage.
    EMPLACEMENTS = {"Weapon (set 1)": (0, 0, 2), "Helmet": (0, 1, 1),
                    "Amulet": (0, 2, 1), "Body Armour": (1, 1, 1),
                    "Ring": (1, 2, 1), "Gloves": (2, 0, 1),
                    "Belt": (2, 1, 1), "Boots": (2, 2, 1)}
    # MK32 : bases courtes de la variante Speed (NO JEWEL).
    BASES_COURTES = {"Weapon (set 1)": "Two Hand Sword · 700+ PDPS",
                     "Boots": "Rare Boots + Bat Idol",
                     "Ring": "Rare Ring · resistances / leech",
                     "Gloves": "Rare Gloves · +1 Melee",
                     "Helmet": "Constricting Command · roll 4",
                     "Body Armour": "The Fallen Formation · EL 18+",
                     "Amulet": "Rare Amulet · +levels / Spirit",
                     "Belt": "Ryslatha's Coil"}

    ABREGES = {"Résistances (Fire/Cold/Lightning)": "Resistances",
               "Résistances": "Resistances",
               "% increased Armour and Evasion": "Armour + Evasion",
               "Force/Dextérité/tous attributs": "Attributes",
               "Force/Dextérité": "Strength / Dexterity",
               "Adds # to # Physical Damage": "Flat Physical Damage",
               "Adds # to # Physical Damage to Attacks":
                   "Flat Physical to Attacks",
               "Flat damage to Attacks": "Flat Damage to Attacks",
               "% increased Critical Hit Chance": "Critical Hit Chance",
               "+# to Level of all Attack Skills": "+ Attack Skill Levels",
               "+# to Level of all Melee Skills": "+ Melee Skill Levels",
               "Armour": "Armour"}

    def stat_cible(mod):
        libelle = ABREGES.get(mod["libelle"], mod["libelle"])
        minimum = mod.get("min")
        if minimum is None:
            return libelle
        if libelle.startswith("%"):
            return f"{minimum}%+ {libelle[1:].strip()}"
        if libelle.startswith("+#"):
            return f"+{minimum}+ {libelle[2:].strip()}"
        return f"{libelle} (min {minimum})"

    cartes_pieces = {}
    pieces_triees = sorted(build["pieces"], key=lambda p: p["priorite"])
    for piece in pieces_triees:
        rangee, colonne, hauteur = EMPLACEMENTS.get(
            piece["slot"], (0, 0, 1))
        cadre_c, interieur_c = carte(grille, fond=CARTE, marge=10)
        cadre_c.grid(row=rangee, column=colonne, rowspan=hauteur,
                     sticky="nsew", padx=4, pady=4)
        cadre_c.configure(height=188 * hauteur)
        cadre_c.grid_propagate(False)
        interieur_c.columnconfigure(1, weight=1)
        interieur_c.rowconfigure(0, weight=1)
        boite_img = tk.Frame(interieur_c, bg="#171208", width=112,
                             highlightbackground=BORDURE,
                             highlightthickness=1)
        boite_img.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        boite_img.pack_propagate(False)
        boite_img.grid_propagate(False)
        img = icone(ICONES_SLOT.get(piece["slot"], piece["base"]),
                    1, zoom=2)
        if img is not None:
            tk.Label(boite_img, image=img, bg="#171208").pack(
                expand=True)
        texte_c = tk.Frame(interieur_c, bg=CARTE)
        texte_c.grid(row=0, column=1, sticky="nsew")
        haut = tk.Frame(texte_c, bg=CARTE)
        haut.pack(fill="x")
        tk.Label(haut, text=piece["slot"], bg=CARTE, fg=TEXTE,
                 anchor="w", font=(ov.POLICE, 13, "bold")).pack(
                     side="left")
        badge(haut, f"Priorité {piece['priorite']}", OR, CARTE).pack(
            side="right", anchor="n")
        tk.Label(texte_c, text=BASES_COURTES.get(piece["slot"], ""),
                 bg=CARTE, fg=ACCENT, anchor="w",
                 font=(ov.POLICE, 11, "bold")).pack(anchor="w",
                                                    pady=(1, 5))
        for mod in piece["mods_cibles"]:
            tk.Label(texte_c, text=("● " if mod["obligatoire"]
                                    else "○ ") + stat_cible(mod),
                     bg=CARTE,
                     fg="#ff6b6b" if mod["obligatoire"] else "#a8d8ff",
                     anchor="w", justify="left", wraplength=190,
                     font=(ov.POLICE, 10, "bold")).pack(anchor="w")
        cartes_pieces[piece["slot"]] = (cadre_c, interieur_c)

        def lier(widget, p=piece):
            widget.bind("<Button-1>", lambda _: montrer_piece(p))
            for enfant in widget.winfo_children():
                lier(enfant, p)
        lier(cadre_c)
    carte_b, interieur_b = carte(gauche_b)
    carte_b.grid(row=3, column=0, sticky="nsew")
    carte_b.configure(height=500)
    carte_b.grid_propagate(False)
    interieur_b.rowconfigure(0, weight=1)
    interieur_b.columnconfigure(0, weight=1)
    cadre_build, zone_build = zone_texte(interieur_b, 11)
    cadre_build.grid(row=0, column=0, sticky="nsew")
    carte_toc, interieur_toc = carte(corps, fond=CARTE_BASSE)
    carte_toc.grid(row=0, column=1, sticky="nsew")
    interieur_toc.rowconfigure(1, weight=1)
    interieur_toc.columnconfigure(0, weight=1)
    tk.Label(interieur_toc, text="Table des matières", bg=CARTE_BASSE,
             fg=ACCENT, font=(POLICE_TITRE, 14, "bold")).grid(
                 row=0, column=0, sticky="w", pady=(0, 8))
    liste_toc = ListeCartes(interieur_toc, largeur_texte=150)
    liste_toc.cadre.grid(row=1, column=0, sticky="nsew")
    entrees_toc = []
    for rub in cyclone["rubriques"]:
        entrees_toc.append(("rubrique", rub))
        if rub["id"] == "equipement":
            for piece in pieces_triees:
                entrees_toc.append(("piece", piece))
    entrees_toc.append(("suivant", None))

    def montrer_piece(piece):
        def recolorer(widget, fond):
            try:
                if widget.cget("bg") != "#171208":
                    widget.configure(bg=fond)
            except Exception:
                pass
            for enfant in widget.winfo_children():
                recolorer(enfant, fond)
        for slot, (_c, interieur_c) in cartes_pieces.items():
            fond = ACCENT_FOND if slot == piece["slot"] else CARTE
            recolorer(interieur_c, fond)
        remplir(zone_build,
                [(f"{piece['slot']} — priorité {piece['priorite']}\n\n",
                  "titre")] + ov.texte_piece(piece) +
                [("\n\nNotre différence : colle une pièce candidate "
                  "dans l'onglet Analyser pour le verdict, la marche "
                  "à suivre avec l'omen exact et le prix PoE Trade "
                  "avant de dépenser.", None)])

    def sur_toc(i):
        genre, donnee = entrees_toc[i]
        if genre == "rubrique":
            remplir(zone_build, [(donnee["titre"] + "\n\n", "titre"),
                                 (donnee["texte"], None)])
        elif genre == "piece":
            montrer_piece(donnee)
        else:
            lignes = ["Quoi faire ensuite, dans l'ordre de priorité :\n"]
            for piece in pieces_triees:
                oblig = [m["libelle"] for m in piece["mods_cibles"]
                         if m["obligatoire"]]
                lignes.append(f"{piece['priorite']}. {piece['slot']} — "
                              f"{piece['base']}\n   Obligatoire : "
                              + " ; ".join(oblig))
            lignes.append("\nLis ou colle chaque pièce candidate dans "
                          "Analyser : verdict, marche à suivre et prix "
                          "avant tout orb.")
            remplir(zone_build, [("Quoi faire ensuite\n\n", "titre"),
                                 ("\n".join(lignes[1:]), None)])

    liste_toc.remplir(
        [{"titre": (d["titre"] if g == "rubrique"
                    else f"{d['priorite']}. {d['slot']}" if g == "piece"
                    else "Quoi faire ensuite"),
          "sous": "",
          "image": icone(ICONES_SLOT.get(d["slot"]), 2)
                   if g == "piece" else None,
          "symbole": "⚔" if g == "rubrique" else "→"}
         for g, d in entrees_toc], sur_choix=sur_toc)

    # ---------- Pages liste de cartes + détail ----------
    def page_liste_detail(nom_page, titre, sous_titre, entrees):
        page = pages[nom_page]
        page.columnconfigure(0, weight=2)
        page.columnconfigure(1, weight=3)
        page.rowconfigure(1, weight=1)
        entete(page, titre, sous_titre).grid(
            row=0, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        carte_l, interieur_l = carte(page, fond=CARTE_BASSE)
        carte_l.grid(row=1, column=0, sticky="nsew", padx=(0, 12))
        interieur_l.rowconfigure(0, weight=1)
        interieur_l.columnconfigure(0, weight=1)
        liste_c = ListeCartes(interieur_l)
        liste_c.cadre.grid(row=0, column=0, sticky="nsew")
        carte_d, interieur_d = carte(page)
        carte_d.grid(row=1, column=1, sticky="nsew")
        interieur_d.rowconfigure(1, weight=1)
        interieur_d.columnconfigure(0, weight=1)
        haut_d = tk.Frame(interieur_d, bg=CARTE)
        haut_d.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        img_d = tk.Label(haut_d, bg="#171208",
                         highlightbackground=BORDURE_DOUCE,
                         highlightthickness=1, padx=8, pady=8)
        img_d.pack(side="left")
        titre_d = tk.Label(haut_d, text="", bg=CARTE, fg=TEXTE,
                           anchor="w", font=(POLICE_TITRE, 19, "bold"),
                           wraplength=620, justify="left")
        titre_d.pack(side="left", padx=(14, 0))
        cadre_d, zone_d = zone_texte(interieur_d, 11)
        cadre_d.grid(row=1, column=0, sticky="nsew")

        def sur_choix(i):
            e = entrees[i]
            titre_d.configure(text=e["titre"])
            img = e.get("image_grande") or e.get("image")
            if img is not None:
                img_d.configure(image=img, text="")
            else:
                img_d.configure(image="", text=e.get("symbole", "◆"),
                                fg=ACCENT, font=(ov.POLICE, 22, "bold"))
            remplir(zone_d, e["contenu"])

        liste_c.remplir(entrees, sur_choix=sur_choix)
        _defil_principal[str(page)] = zone_d
        return liste_c, zone_d

    def entree(titre, contenu, nom_icone=None, sous="", badge_texte="",
               couleur=ACCENT, symbole="◆"):
        return {"titre": titre, "contenu": contenu, "sous": sous,
                "badge": badge_texte, "couleur_badge": couleur,
                "image": icone_pour(nom_icone or titre, 2),
                "image_grande": icone_pour(nom_icone or titre, 1),
                "symbole": symbole}

    # Revente : 28 cibles
    entrees_revente = []
    for arch, piece in ov.cibles_revente():
        entrees_revente.append(entree(
            f"{piece['slot']} — {arch['nom']}",
            ov.texte_cible_revente(arch, piece),
            nom_icone=piece["base"], sous=piece["base"].split(",")[0],
            badge_texte="REVENTE", symbole="⇄"))
    page_liste_detail(
        "Revente", "Revente",
        f"{len(entrees_revente)} cibles à crafter pour d'autres joueurs, "
        "avec les mods qui font la valeur et les étapes.",
        entrees_revente)

    # Uniques : 30 recherchés + communs
    data_u = ov.charger_json("uniques.json")
    entrees_u = [entree(u["nom"], ov.texte_unique(u, data_u["paliers"]),
                        sous=u["base"], badge_texte="RECHERCHÉ",
                        couleur=OR, symbole="★")
                 for u in data_u["uniques_recherches"]]
    for u in data_u.get("uniques_communs_connus", []):
        nom = u["nom"] if isinstance(u, dict) else u
        stats = u.get("stats") if isinstance(u, dict) else None
        bloc_stats = ("\n\nStats et détails complets :\n"
                      + (f"  Requis : {u['requis']}\n"
                         if isinstance(u, dict) and u.get("requis")
                         else "")
                      + "\n".join(f"  • {st}" for st in stats)
                      if stats else
                      "\n\nStats complètes : pas encore vérifiées "
                      "pour cet item, rien d'inventé.")
        texte = (f"{nom}" + bloc_stats +
                 "\n\nUnique commun connu : vendeur ou disenchant, "
                 "sauf roll exceptionnel. En cas de doute, colle-le "
                 "dans Analyser avant de t'en débarrasser.")
        entrees_u.append(entree(nom, texte, badge_texte="COMMUN",
                                couleur=DOUX, symbole="★"))
    page_liste_detail(
        "Uniques", "Uniques",
        f"{len(data_u['uniques_recherches'])} recherchés qui se vendent "
        "cher, vérifiés le " + data_u.get("date_verification", "?")
        + ". Ne vends jamais un unique recherché au vendeur.",
        entrees_u)

    # Items blancs
    data_b = ov.charger_json("bases.json")
    entrees_b = [entree("Les 3 verdicts et les seuils",
                        ov.texte_items_blancs(), nom_icone="Stellar Amulet",
                        sous="Garder, vendre ou vendeur", symbole="▢")]
    for r in data_b["bases_recherchees"]:
        entrees_b.append(entree(
            r["base"], ov.texte_base_recherchee(r),
            sous=f"ilvl {r['ilvl_min']}+ visé", badge_texte="BASE",
            symbole="▢"))
    page_liste_detail("Items blancs", "Items blancs",
                      "Quoi faire des bases Normal que ton loot filter "
                      "te fait ramasser.", entrees_b)

    # Matériaux : crafting complet
    entrees_m = []
    for etiquette, cle in ov.CATEGORIES_MATERIAUX:
        for nom, texte in ov.materiaux_categorie(cle):
            entrees_m.append(entree(nom, texte, sous=etiquette,
                                    badge_texte=etiquette.upper()[:14],
                                    symbole="⬢"))
    page_liste_detail("Matériaux", "Matériaux",
                      "Le crafting complet, chaque matériau avec le "
                      "pourquoi en français simple.", entrees_m)

    # Astuces
    icones_astuces = ["Stellar Amulet", "Simulacrum", "Exalted Orb",
                      "Chaos Orb", "Essence of the Body",
                      "Omen of Sinistral / Dextral Exaltation",
                      "Omen of Whittling", "Divine Orb", "Gold Amulet",
                      "Headhunter", "Armourer's Scrap"]
    entrees_a = []
    for i, (t, c) in enumerate(texte_astuces()):
        entrees_a.append(entree(
            t, c, nom_icone=icones_astuces[i % len(icones_astuces)],
            sous="Fiche vidéo" if i < 2 else "Principe de base",
            badge_texte="VIDÉO" if i < 2 else "PRINCIPE",
            couleur=OR if i < 2 else ACCENT, symbole="✦"))
    page_liste_detail("Astuces", "Astuces",
                      "Envoie une vidéo, je te la transforme en astuce "
                      "claire ici, avec l'avertissement si elle n'est "
                      "plus valable dans la ligue.", entrees_a)

    # Astuces ligues (MK31) : toutes les mécaniques en vigueur,
    # chacune avec marche à suivre, uniques associés et
    # orbs/monnaies associés, en liste accessible au clic.
    ligue = ov.charger_json("ligue.json")
    stats_connues = {u["nom"]: u for u in data_u["uniques_recherches"]}
    entrees_l = [entree(
        "Choisis ta mécanique — les 7 en vigueur + 2 bonus",
        "ASTUCES LIGUES — TOUT CE QUI EST EN VIGUEUR\n\n"
        "Ligue actuelle : Conquerors of Wraeclast.\n"
        "6 mécaniques core avec Tablet : Breach, Delirium, Ritual, "
        "Expedition, Abyss, Incursion / Atziri's Temple.\n"
        "2 fiches bonus qui ne sont pas des ligues : Atlas / "
        "Precursor Fortress / Masters, et les Trials d'Ascendance.\n\n"
        "Pour chaque mécanique, dans la liste à gauche :\n"
        "1. La fiche complète : c'est quoi, débloquer, marche à "
        "suivre numérotée, récompenses, farm, pièges en rouge.\n"
        "2. ★ Ses uniques associés : où ils tombent, à quoi ils "
        "servent, stats min-max au clic quand elles sont vérifiées "
        "dans l'application.\n"
        "3. ◈ Ses orbs et monnaies : à quoi ça sert, où ça tombe, "
        "quand l'utiliser, le piège à éviter.\n\n"
        "Noms du jeu en anglais, explications en français. "
        "Aucun prix écrit ici : ils bougent chaque jour, vérifie "
        "avec Analyser / la file de prix.",
        nom_icone="Bat Idol", sous="7 mécaniques + 2 bonus",
        badge_texte="ASTUCES LIGUES", couleur=OR, symbole="♜")]
    for m in ligue.get("mecaniques", []):
        avant, sep, apres = m["texte"].partition("⚠")
        contenu_mec = [(m["nom"] + "\n\n", "titre"), (avant, None)]
        if sep:
            contenu_mec.append(("⚠" + apres, "obligatoire"))
        entrees_l.append(entree(
            m["nom"], contenu_mec,
            nom_icone=m.get("icone"), sous=m["resume"],
            badge_texte=m["badge"], couleur=OR, symbole="♜"))
        for u in m["uniques"]:
            connu = stats_connues.get(u["nom"])
            if connu:
                contenu_u = ov.texte_unique(connu, data_u["paliers"])
                contenu_u += (f"\n\nSource ({m['nom']}) : {u['source']}"
                              f"\n{u['note']}")
            else:
                contenu_u = (f"{u['nom']}\n\nMécanique : {m['nom']}\n"
                             f"Où ça tombe : {u['source']}\n\n{u['note']}"
                             "\n\nStats complètes min-max : pas encore "
                             "vérifiées dans l'application pour cet "
                             "unique, rien d'inventé. Colle-le dans "
                             "Analyser (Ctrl+C dans le jeu) pour le "
                             "verdict et le prix du jour.")
            entrees_l.append(entree(
                f"★ {u['nom']}", contenu_u, nom_icone=u["nom"],
                sous=f"Unique — {u['source']}",
                badge_texte="UNIQUE", couleur=OR, symbole="★"))
        for mo in m["monnaies"]:
            contenu_m = [(f"{mo['nom']}\n\n", "titre"),
                         (f"Mécanique : {m['nom']}\n\n"
                          f"À quoi ça sert : {mo['usage']}\n\n"
                          f"Où ça tombe : {mo['source']}\n\n", None),
                         (f"⚠ Piège : {mo['piege']}", "obligatoire")]
            entrees_l.append(entree(
                f"◈ {mo['nom']}", contenu_m,
                nom_icone=mo.get("icone") or mo["nom"],
                sous=f"Orb / monnaie — {m['nom'].split(' —')[0]}",
                badge_texte="ORB", symbole="◈"))
    icones_ligue = ["Rite of Passage", "Bat Idol", "Grand Mirror",
                    "Reforging (Forgemarks / Bloodvials)", "Chaos Orb",
                    "Divine Orb", "Omen of Whittling", "Exalted Orb"]
    for i, s in enumerate(ligue["sections"]):
        entrees_l.append(entree(
            "Conquerors — " + s["titre"],
            [(s["titre"] + "\n\n", "titre"), (s["texte"], None)],
            nom_icone=icones_ligue[i % len(icones_ligue)],
            sous=ligue["ligue"], badge_texte="LIGUE", couleur=OR,
            symbole="♜"))
    entrees_l.append(entree(
        "Sources et dates",
        "Vérifiée le " + ligue["verifie_le"] + ", patch "
        + ligue["patch"] + ".\n\n" + ligue["avertissement"]
        + "\n\nSources :\n- " + "\n- ".join(ligue["sources"]),
        nom_icone="Grand Mirror", symbole="♜"))
    page_liste_detail(
        "Ligue", "Astuces ligues — toutes les mécaniques en vigueur",
        "Conquerors of Wraeclast + Breach, Delirium, Ritual, "
        "Expedition, Abyss, Atziri's Temple : marche à suivre, "
        "uniques et orbs de chaque mécanique, au clic.",
        entrees_l)

    # Historique persistant, partagé avec l'overlay
    page = pages["Historique"]
    page.columnconfigure(0, weight=1)
    page.rowconfigure(1, weight=1)
    entete(page, "Historique",
           "Chaque item vérifié, prix et verdict, gardé après fermeture "
           "— alimenté par l'overlay en jeu et par cette application."
           ).grid(row=0, column=0, sticky="ew", pady=(0, 12))
    carte_h, interieur_h = carte(page, fond=CARTE_BASSE)
    carte_h.grid(row=1, column=0, sticky="nsew")
    interieur_h.rowconfigure(0, weight=1)
    interieur_h.columnconfigure(0, weight=1)
    liste_h = ListeCartes(interieur_h, largeur_texte=950)
    liste_h.cadre.grid(row=0, column=0, sticky="nsew")
    boutons_h = tk.Frame(page, bg=FOND)
    boutons_h.grid(row=2, column=0, sticky="ew", pady=(10, 0))
    for c in range(4):
        boutons_h.columnconfigure(c, weight=1)

    def rafraichir_historique():
        if not historique:
            liste_h.remplir([{"titre": "Aucun item vérifié pour "
                                       "l'instant",
                              "sous": "Analyse un item, ou lis-en un "
                                      "dans l'overlay en jeu : il "
                                      "restera ici.",
                              "image": icone("Divine Orb", 2)}])
            return
        entrees = []
        for e in reversed(historique):
            # MK29 : nom en titre, stats en anglais SOUS le nom
            # (stockées depuis MK29 ; pour les anciens items, les
            # repères déjà dans l'identification, restaurés par
            # nettoyer_identification), marche à suivre déroulable
            # au clic quand elle est stockée.
            titre, stats_reperes = separer_identification(
                e["identification"])
            stats = e.get("stats") or stats_reperes
            stats_txt = (" · ".join(stats) if stats else
                         "Stats non enregistrées pour cet ancien "
                         "item — relis-le (Ctrl+C + Insert) pour "
                         "les ajouter.")
            marche = (e.get("marche") or "").strip()
            if not marche and e.get("verdict") in (
                    "CONTINUER", "CRAFTER POUR REVENDRE",
                    "GARDER POUR CRAFT"):
                marche = (
                    "Marche à suivre non enregistrée pour cet "
                    "ancien item (elle est stockée automatiquement "
                    "depuis MK29). Pour la régénérer exactement :\n"
                    "1. Dans le jeu, souris sur l'item, Ctrl+C.\n"
                    "2. Insert dans l'overlay (ou colle-le dans "
                    "Analyser).\n"
                    "3. Le verdict CONTINUER réaffichera la marche "
                    "complète numérotée, avec l'omen exact, et "
                    "elle restera ici.")
            entrees.append({
                "titre": titre,
                "sous": stats_txt + f"\n{e['date']} · {e['resume']}"
                        + (f" · source {e['source']}"
                           if e.get("source") else ""),
                "detail": marche,
                "detail_indice": "Marche à suivre complète",
                "cle_detail": e["identification"] + "|" + e["date"],
                "badge": (e.get("etat") or e.get("verdict", "")).upper(),
                "couleur_badge": VERT if e.get("etat") == "vendu"
                                 else BLEU if e.get("etat") == "en vente"
                                 else OR if e.get("etat") == "gardé"
                                 else ACCENT,
                "image": icone_pour(titre, 2)})
        liste_h.remplir(entrees, garder=True)

    def marquer(etat_e):
        i = liste_h.selection
        if i is None or not historique:
            return
        entree_h = list(reversed(historique))[i]
        # Écriture dans le magasin partagé (rechargé avant d'écrire,
        # pour ne pas écraser ce que l'overlay vient d'y mettre).
        frais = partage.marquer_etat(entree_h, etat_e)
        if frais is not None:
            historique[:] = frais
        rafraichir_historique()

    def vider_historique():
        if messagebox.askyesno("Vider l'historique",
                               "Effacer tout l'historique des items "
                               "vérifiés ?"):
            historique.clear()
            sauver_historique(historique)
            rafraichir_historique()

    bouton(boutons_h, "Marquer vendu", lambda: marquer("vendu"),
           symbole="✓").grid(row=0, column=0, sticky="ew", padx=(0, 6))
    bouton(boutons_h, "Marquer en vente", lambda: marquer("en vente"),
           symbole="⚑").grid(row=0, column=1, sticky="ew", padx=6)
    bouton(boutons_h, "Marquer gardé", lambda: marquer("gardé"),
           symbole="▣").grid(row=0, column=2, sticky="ew", padx=6)
    bouton(boutons_h, "Vider l'historique", vider_historique,
           symbole="✕").grid(row=0, column=3, sticky="ew", padx=(6, 0))
    rafraichir_historique()
    _defil_principal[str(pages["Historique"])] = liste_h.canvas

    # Idols
    page = pages["Idols (bientôt)"]
    page.columnconfigure(0, weight=1)
    page.rowconfigure(1, weight=1)
    entete(page, "Idols — bientôt",
           "Quelle map, quelle mécanique, quoi chercher pour chaque "
           "Idol, sans tutoriel à aller voir.").grid(
               row=0, column=0, sticky="ew", pady=(0, 12))
    carte_i, interieur_i = carte(page)
    carte_i.grid(row=1, column=0, sticky="nsew")
    interieur_i.rowconfigure(1, weight=1)
    interieur_i.columnconfigure(0, weight=1)
    haut_i = tk.Frame(interieur_i, bg=CARTE)
    haut_i.grid(row=0, column=0, sticky="ew", pady=(0, 8))
    for nom_i in ["Bat Idol", "Rite of Passage", "Idols / Abyssal Eyes"]:
        img = icone(nom_i, 1)
        if img is not None:
            tk.Label(haut_i, image=img, bg=CARTE).pack(side="left",
                                                       padx=(0, 12))
    cadre_i, zone_i = zone_texte(interieur_i, 11)
    cadre_i.grid(row=1, column=0, sticky="nsew")
    remplir(zone_i, ov.texte_idols())
    _defil_principal[str(pages["Idols (bientôt)"])] = zone_i

    def surveiller_jeu():
        """Activation automatique façon Mobalytics : application
        ouverte + jeu démarré = overlay lancé tout seul, une fois.
        Détection par les titres de fenêtres Windows, lecture seule,
        aucune action dans le jeu."""
        try:
            if partage.jeu_detecte():
                if partage.overlay_deja_ouvert():
                    etat_jeu.configure(
                        text="Jeu détecté · overlay actif", fg=VERT)
                elif partage.lancer_overlay():
                    etat_jeu.configure(
                        text="Jeu détecté · overlay activé tout seul",
                        fg=VERT)
                else:
                    etat_jeu.configure(
                        text="Jeu détecté · overlay à lancer à la main "
                             "(bouton ci-dessus)", fg="#ffb74d")
            else:
                etat_jeu.configure(
                    text="Jeu fermé · l'overlay s'activera tout seul "
                         "quand tu lanceras le jeu", fg=DOUX)
            frais = charger_historique()
            if frais != historique:
                historique[:] = frais
                rafraichir_historique()
        except Exception:
            pass
        fen.after(3000, surveiller_jeu)

    montrer(os.environ.get("POE2_APP_SECTION", "Analyser un item")
            if os.environ.get("POE2_APP_SECTION") in pages
            else "Analyser un item")
    surveiller_jeu()
    verifier_maj()
    # MK25 : revérifier aux 10 minutes tant que l'application est
    # ouverte, pour proposer une version publiée entre-temps sans
    # exiger un redémarrage.
    def revérifier_maj():
        verifier_maj()
        fen.after(600000, revérifier_maj)
    fen.after(600000, revérifier_maj)
    traiter_evenements()
    verifier_connexion()
    fen.mainloop()


if __name__ == "__main__":
    if "--test" in sys.argv:
        mode_test()
    else:
        mode_fenetre()
