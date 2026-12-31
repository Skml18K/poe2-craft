#!/usr/bin/env python3
"""Moteur de décision de craft PoE2 — prototype.

Lit le texte d'un item copié dans le jeu (Ctrl+C), en français OU en
anglais (le jeu de Sebastien est en français, découvert le 29 décembre
2026 à 23 h 34 : l'application cherchait « Rarity: » et rejetait tout),
le compare aux mods
cibles d'une pièce de build (builds.json) et rend un verdict :
  REUSSI    : les mods obligatoires sont là
  CONTINUER : prochaine étape précise (orb/essence/omen)
  VENDRE    : abandonner, investir davantage ne vaut pas la peine
  Item blanc (Normal) : GARDER POUR CRAFT / VENDRE (base recherchée
  par d'autres builds) / VENDRE AU VENDEUR — voir bases.json
  Unique : UNIQUE RECHERCHE / UNIQUE COMMUN / UNIQUE A VERIFIER
  (uniques.json : les uniques qui se vendent pour de gros prix, les
  rolls qui comptent, quoi vérifier avant de vendre)
  Revente : si l'item ne sert pas au build choisi mais correspond à une
  cible de revente (builds.json, cibles_revente : minion, chaos, arc,
  pièges), verdict CRAFTER POUR REVENDRE / VENDRE TEL QUEL, et pendant
  le craft de revente les mêmes CONTINUER / VENDRE / REUSSI s'appliquent
  à cette cible. Priorité au build de Sebastien quand l'item sert aux deux.

Usage :
  python3 moteur.py exemples/epee-bonne.txt epee-2m
  python3 moteur.py exemples/bottes-ratees.txt bottes
"""
import json, re, sys, unicodedata
from pathlib import Path

ICI = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))  # données, exe ou source

def charger_piece(piece_id, build_id="cyclone-duelist-fgkorbyn21"):
    data = json.loads((ICI / "builds.json").read_text(encoding="utf-8"))
    for build in data["builds"]:
        if build["id"] == build_id:
            for piece in build["pieces"]:
                if piece["id"] == piece_id:
                    return build, piece
    raise SystemExit(f"Pièce introuvable : {piece_id}")


# ---------- Analyse bilingue FR/EN (MK3) ----------
# Le jeu de Sebastien est en FRANÇAIS (découvert le 2026-12-29 23 h 34
# par son test de collage : « Classe d'objet: Épées à deux mains /
# Rareté: Normal / Espadon / Niveau de l'objet: 78 »). L'analyse
# comprend donc le français du jeu, mais l'AFFICHAGE des noms d'items,
# de mods et de matériaux reste en ANGLAIS (demande de Sebastien :
# « arrange ça mais c'est juste les noms. Les noms dans le fond que tu
# restes en anglais. »). On traduit donc en interne : étiquettes,
# raretés, classes, bases connues et lignes de mods principales vers
# les noms anglais des données (builds.json / bases.json / uniques.json).
# Formulations FR vérifiées le 2026-12-29 sur des données du client FR
# (poe2way / metabot, jeu 1.0) : « +(10-159) de Vie maximale »,
# « (10-35)% d'Augmentation de la Vitesse de déplacement »,
# « +% à la Résistance au feu / au froid / à la foudre / au chaos »,
# « Ajoute X à Y Dégâts Physiques », « % d'Augmentation des Dégâts
# Physiques », « +3 au Niveau de toutes les Aptitudes de Mêlée »,
# Amulette stellaire/solaire/en or/d'ambre, Armures de corps, Bâtons
# de combat. Le reste est mappé prudemment (voir PLAN.md, hypothèses).

def _norm(texte):
    """Minuscules, sans accents, apostrophes droites : pour comparer
    les étiquettes FR/EN sans se faire piéger par la casse."""
    t = unicodedata.normalize("NFKD", texte or "")
    t = "".join(c for c in t if not unicodedata.combining(c))
    return t.replace("\u2019", "'").replace("\u02bc", "'").lower().strip()

RARETES_FR_EN = {"normal": "Normal", "magique": "Magic", "magic": "Magic",
                 "rare": "Rare", "unique": "Unique"}

CLASSES_FR_EN = {
    "epees a deux mains": "Two Hand Swords",
    "epees a une main": "One Hand Swords",
    "masses a deux mains": "Two Hand Maces",
    "masses a une main": "One Hand Maces",
    "haches a deux mains": "Two Hand Axes",
    "haches a une main": "One Hand Axes",
    "batons de combat": "Quarterstaves",
    "batons": "Staves",
    "sceptres": "Sceptres",
    "baguettes": "Wands",
    "arbaletes": "Crossbows",
    "arcs": "Bows",
    "carquois": "Quivers",
    "dagues": "Daggers",
    "lances": "Spears",
    "griffes": "Claws",
    "fleaux d'armes": "Flails",
    "talismans": "Talismans",
    "bottes": "Boots",
    "gants": "Gloves",
    "casques": "Helmets",
    "armures de corps": "Body Armours",
    "armures": "Body Armours",
    "boucliers": "Shields",
    "bocles": "Bucklers",
    "focalisateurs": "Foci",
    "focus": "Foci",
    "anneaux": "Rings",
    "amulettes": "Amulets",
    "ceintures": "Belts",
    "pieges": "Traps",
    "outils de pieges": "Trap Tools",
    "joyaux": "Jewels",
    "flacons": "Flasks",
    "charmes": "Charms",
}

# Bases FR -> EN, seulement celles dont on est raisonnablement sûr
# (vérifiées ou traduction directe). Clés normalisées (_norm).
BASES_FR_EN = {
    "espadon": "Espadon",
    "amulette stellaire": "Stellar Amulet",
    "amulette solaire": "Solar Amulet",
    "amulette en or": "Gold Amulet",
    "amulette d'ambre": "Amber Amulet",
    "amulette azure": "Azure Amulet",
    "amulette de jade": "Jade Amulet",
    "amulette de lapis": "Lapis Amulet",
    "amulette nacree": "Pearlescent Amulet",
    "amulette lunaire": "Lunar Amulet",
    "amulette de pierre de sang": "Bloodstone Amulet",
    "anneau de fer": "Iron Ring",
    "bague en fer": "Iron Ring",
    "anneau en or": "Gold Ring",
    "bague en or": "Gold Ring",
    "anneau prismatique": "Prismatic Ring",
    "bague prismatique": "Prismatic Ring",
    "anneau de perle": "Pearl Ring",
    "bague de perle": "Pearl Ring",
    "ceinture lourde": "Heavy Belt",
    "ceinture en plaques": "Plate Belt",
    "ceinture de plaques": "Plate Belt",
    "ceinture a plaques": "Plate Belt",
    "ceinture ornee": "Ornate Belt",
    "ceinture utilitaire": "Utility Belt",
    # Vérifié le 30 déc. 2026 (poe2db.tw/fr/Arcane_Raiment) : sans
    # cette traduction, le price-check MK5 de Sebastien tombait en
    # recherche catégorie large (12 332 annonces, panneau vide).
    "vetement arcanique": "Arcane Raiment",
    "epee longue vampirique": "Vampiric Longsword",
    "epee longue arquée": "Arced Longsword",
    "epee longue arquee": "Arced Longsword",
}

# MK26 : table complète FR -> EN des bases et uniques, extraite des
# données françaises d'Exiled Exchange 2 (MIT, voir SOURCES.md) :
# 2 545 bases + 519 uniques, name FR -> refName EN. Les noms rares
# GÉNÉRÉS (« Veste de l'assaut »...) n'existent dans aucune source
# vérifiable consultée (Exiled Exchange, poe2db : bases/uniques/gems
# seulement) : on ne les invente pas, on affiche la base précise en
# anglais, jamais « Rare item » générique (reproche de Sebastien,
# 30 décembre 2026 au soir).
try:
    _noms_fr_en = json.loads((ICI / "noms_fr_en.json").read_text(
        encoding="utf-8"))
except Exception:
    _noms_fr_en = {}
for _cle, _valeur in (_noms_fr_en.get("bases") or {}).items():
    BASES_FR_EN.setdefault(_cle, _valeur)
_BASES_FR_TRIEES = sorted(BASES_FR_EN, key=len, reverse=True)

def _traduire_base(nom):
    """Nom de base FR -> EN si connu ; remplace aussi la base connue
    dans un nom Magic (« Anneau en or de l'Ours » -> « Gold Ring ... »)
    pour que la reconnaissance de base fonctionne. Sinon inchangé."""
    if not nom:
        return nom
    cle = _norm(nom)
    if cle in BASES_FR_EN:
        return BASES_FR_EN[cle]
    for fr in _BASES_FR_TRIEES:
        if cle.startswith(fr + " "):
            # Le reste français (affixes Magic) n'est pas affiché :
            # seule la base anglaise précise compte ici.
            return BASES_FR_EN[fr]
    return nom

# Uniques recherchés/communs : nom FR du client -> nom EN des données.
# Vérifiés le 2026-12-29 (loyd.gg/fr/poe2/uniques, noms officiels du
# site d'échange, données jeu 1.0). Ceux absents d'ici et traduits dans
# le jeu tomberont en « UNIQUE A VERIFIER », pas en faux verdict.
UNIQUES_FR_EN = {
    "la derniere flamme": "The Last Flame",
    "les voix": "Voices",
    "sang de mage": "Mageblood",
    "chasseur de tetes": "Headhunter",
    "appel du chercheur de runes": "Runeseeker's Call",
    "rite de passage": "Rite of Passage",
    "la grinceinture": "The Gnashing Sash",
    "toucher de kalandra": "Kalandra's Touch",
    "l'emprise du maitre": "The Master's Reach",
    "exigence de la souveraine pale": "Pale Sovereign's Demand",
    "la formation dechue": "The Fallen Formation",
    "determination de safrin": "Safrin's Resolve",
    "le vertex": "The Vertex",
    "le vagabond": "The Wanderer",
    "tragedie heroique": "Heroic Tragedy",
    "contre les tenebres": "Against the Darkness",
    "nuance du spectre": "Grand Spectrum",
    "visage de la tempete de sable": "Sandstorm Visage",
    "ingeniosite": "Ingenuity",
    "le coeur du puits": "Heart of the Well",
    "le monarque sacre": "The Hallowed Monarch",
    "foulees de sept lieues": "Seven-League Step",
    "pari de ventor": "Ventor's Gamble",
    "pilier du dieu en cage": "Pillar of the Caged God",
    "main de sagesse et d'action": "Hand of Wisdom and Action",
    "piqure frissonnante": "Shiversting",
    "languebleue": "Bluetongue",
    "mande-cendres": "Ashcaller",
    "main de la noirceur purulente": "Hand of Weeping Black",
    "prix du sang": "Blood Price",
    "spire de ryslatha": "Ryslatha's Coil",
}

for _cle, _valeur in (_noms_fr_en.get("uniques") or {}).items():
    UNIQUES_FR_EN.setdefault(_cle, _valeur)

# Bases anglaises connues, pour extraire la base d'un nom Magic
# (« Barbed Arcane Raiment of the Polar Bear » -> Arcane Raiment ;
# en français la base vient en premier, déjà traduite par
# _traduire_base). Sans ça, le price-check cherchait le nom Magic
# complet comme base, rejeté par le trade (panne MK5, 30 déc. 2026).
BASES_EN_CONNUES = sorted(set(BASES_FR_EN.values()) | {
    "Arcane Raiment", "Vile Robe", "Flowing Raiment", "Gladiator Armour",
    "Sekhema Sandals", "Kamasan Tiara", "Engraved Crossbow",
    "Vampiric Longsword", "Arced Longsword", "Rattling Sceptre",
    "Withered Wand", "Masterwork Trap", "Mechanised Trap",
    "Heavy Trap", "Iron Ring", "Gold Ring", "Prismatic Ring",
    "Stellar Amulet", "Solar Amulet", "Heavy Belt", "Plate Belt",
}, key=len, reverse=True)


def _extraire_base_magic(nom_traduit):
    """Base contenue dans un nom Magic traduit, ou None si inconnue
    (on n'invente pas : le price-check élargira à la catégorie)."""
    for base in BASES_EN_CONNUES:
        if nom_traduit == base or nom_traduit.startswith(base + " ") \
                or (" " + base + " ") in (" " + nom_traduit + " "):
            return base
    return None


# MK27 : vrais noms rares générés, traduits depuis les fichiers du jeu.
# Sebastien : « les noms de l'item toujours pas présents » (30 déc. 2026,
# capture Historique : Body Armour / Shield / Gloves / Weapon au lieu des
# noms). La table Words du jeu (Data/Balance/Words.datc64 et sa version
# française Data/Balance/French/Words.datc64, patch 1.0.1.2.2, extraites
# du serveur de patch officiel) contient les pools : Wordlist 1 = premier
# mot anglais (« Onslaught »), Wordlist 2 = second mot (« Jack »), et le
# français met le second mot d'abord suivi de la forme accordée du
# premier : « Veste de l'assaut » = Onslaught Jack, « Bastion du golem »
# = Golem Bastion, « Doigts apocalyptiques » = Apocalypse Fingers,
# « Fléau de la goule » = Ghoul Bane, « Écraseur tourbillonnant » =
# Vortex Crusher (l'ancien registre manuel disait Whirling : corrigé).
# noms_rares_fr_en.json garde les mots qui peuvent réellement sortir
# (poids d'apparition > 0) avec leurs tags d'apparition, qui servent à
# départager les rares formes françaises identiques pour deux mots
# anglais. Si plusieurs noms anglais restent possibles, on ne devine
# pas : retour None, l'affichage retombe sur la base exacte en anglais.
try:
    _noms_rares = json.loads((ICI / "noms_rares_fr_en.json").read_text(
        encoding="utf-8"))
except Exception:
    _noms_rares = {}
_SUFFIXES_RARES_PAR_FR = {}
for _suf in _noms_rares.get("suffixes") or []:
    _SUFFIXES_RARES_PAR_FR.setdefault(_norm(_suf["fr"]), []).append(_suf)
_PREFIXES_RARES_PAR_FORME = {}
for _pref in _noms_rares.get("prefixes") or []:
    for _code, _forme in (_pref.get("formes") or {}).items():
        _PREFIXES_RARES_PAR_FORME.setdefault(
            _norm(_forme), []).append((_pref, _code))
_GENRE_NOM_RARE = {"M": "MS", "F": "FS", "MP": "MP", "FP": "FP"}

# Classe d'item (anglais, comme parser_item la rend) -> tags
# d'apparition des mots de nom rare, pour départager les homonymes.
_TAGS_PAR_CLASSE = {
    "Body Armours": {"body_armour", "armour"},
    "Helmets": {"helmet", "armour"},
    "Gloves": {"gloves", "armour"},
    "Boots": {"boots", "armour"},
    "Shields": {"shield", "armour"}, "Bucklers": {"shield", "armour"},
    "Rings": {"ring"}, "Amulets": {"amulet"}, "Belts": {"belt"},
    "Quivers": {"quiver"}, "Foci": {"focus"},
    "Wands": {"wand", "weapon"}, "Sceptres": {"sceptre", "weapon"},
    "Staves": {"staff", "weapon"},
    "Quarterstaves": {"warstaff", "weapon"},
    "Bows": {"bow", "weapon"}, "Crossbows": {"crossbow", "weapon"},
    "Daggers": {"dagger", "weapon"}, "Claws": {"claw", "weapon"},
    "Spears": {"spear", "weapon"}, "Flails": {"flail", "weapon"},
    "Talismans": {"talisman", "weapon"},
    "One Hand Swords": {"sword", "weapon"},
    "Two Hand Swords": {"sword", "weapon"},
    "One Hand Axes": {"axe", "weapon"},
    "Two Hand Axes": {"axe", "weapon"},
    "One Hand Maces": {"mace", "weapon"},
    "Two Hand Maces": {"mace", "weapon"},
    "Jewels": {"jewel", "strjewel", "dexjewel", "intjewel",
               "abyss_jewel"},
    "Traps": {"trap"}, "Trap Tools": {"trap"},
}

def traduire_nom_rare_fr(nom, classe=None):
    """Nom rare généré français -> vrai nom anglais du jeu, ou None.

    Décompose « <second mot FR> <forme accordée du premier mot> » avec
    les pools officiels (voir ci-dessus). Si la classe est connue, les
    deux mots doivent pouvoir sortir sur cette classe (tags
    d'apparition). Un seul nom anglais possible : on le rend.
    Plusieurs : None, jamais un choix au hasard."""
    mots = _norm(nom).split(" ")
    if len(mots) < 2:
        return None
    tags_classe = _TAGS_PAR_CLASSE.get(classe or "")
    candidats = set()
    for k in range(1, len(mots)):
        for suf in _SUFFIXES_RARES_PAR_FR.get(" ".join(mots[:k]), []):
            if tags_classe and not tags_classe.intersection(
                    suf.get("tags") or []):
                continue
            for pref, code in _PREFIXES_RARES_PAR_FORME.get(
                    " ".join(mots[k:]), []):
                if code != _GENRE_NOM_RARE.get(suf.get("genre")):
                    continue
                # Chaque mot sort selon les tags de l'item (un préfixe
                # « armour » sort sur une armure de corps taguée aussi
                # body_armour) : pas d'intersection préfixe/suffixe,
                # mais les deux doivent pouvoir sortir sur la classe.
                if tags_classe and not tags_classe.intersection(
                        pref.get("tags") or []):
                    continue
                candidats.add(f"{pref['en']} {suf['en']}")
    if len(candidats) == 1:
        return candidats.pop()
    return None

def _traduire_nom(nom):
    if nom and _norm(nom) in UNIQUES_FR_EN:
        return UNIQUES_FR_EN[_norm(nom)]
    return _traduire_base(nom)

_TYPES_DEGATS = {"physiques": "Physical", "de feu": "Fire",
                 "de froid": "Cold", "de foudre": "Lightning",
                 "de chaos": "Chaos", "elementaires": "Elemental"}

def traduire_mod(ligne):
    """Ligne de mod FR -> équivalent anglais canonique (mêmes chiffres),
    pour matcher les motifs anglais des données et afficher en anglais.
    Ligne anglaise ou inconnue : retournée telle quelle (on n'invente
    pas de traduction)."""
    t = _norm(ligne)
    def n(motif):
        m = re.search(motif, t)
        return m.group(1) if m else None
    # Épines : « Les Épines ont X à Y Dégâts Physiques » (préfixe
    # « Denté » de l'item de Sebastien, 30 déc. 2026)
    m = re.search(r"epines ont (\d+) a (\d+) degats (physiques|de feu|de froid|de foudre)", t)
    if m:
        return (f"{m.group(1)} to {m.group(2)} "
                f"{_TYPES_DEGATS[m.group(3)]} Thorns damage")
    # Ajoute X à Y Dégâts ... (aux attaques / aux sorts), avec ou sans
    # fourchettes de la copie avancée : « Ajoute 1(1-6) à 111(85-112)
    # Dégâts de Foudre » (quarterstaff de Sebastien, 30 déc. 2026)
    m = re.search(r"ajoute (\d+)(?:\(\d+-\d+\))? a (\d+)(?:\(\d+-\d+\))? degats (physiques|de feu|de froid|de foudre|de chaos)", t)
    if m:
        suf = " to Attacks" if "aux attaques" in t else (" to Spells" if "aux sorts" in t else "")
        return (f"Adds {m.group(1)} to {m.group(2)} "
                f"{_TYPES_DEGATS[m.group(3)]} Damage{suf}")
    # Niveaux d'aptitudes : +3 au Niveau de toutes les Aptitudes de Mêlée
    m = re.search(r"\+(\d+) au niveau de toutes les (?:aptitudes|gemmes d'aptitude)(?: de | d')?(melee|attaque|creatures?|chaos|sorts?|projectiles?|pieges?|feu|froid|foudre)?", t)
    if m:
        genre = {"melee": "Melee", "attaque": "Attack", "creature": "Minion",
                 "creatures": "Minion", "chaos": "Chaos Spell",
                 "sort": "Spell", "sorts": "Spell",
                 "projectile": "Projectile", "projectiles": "Projectile",
                 "piege": "Trap", "pieges": "Trap"}.get(m.group(2) or "", "")
        return f"+{m.group(1)} to Level of all {genre + ' ' if genre else ''}Skills"
    # Résistances
    m = re.search(r"\+(\d+)% a toutes les resistances elementaires", t)
    if m:
        v = m.group(1)
        return (f"+{v}% to all Elemental Resistances "
                f"(+{v}% to Fire Resistance, +{v}% to Cold Resistance, "
                f"+{v}% to Lightning Resistance)")
    res = []
    for fr, en in (("au feu", "Fire"), ("au froid", "Cold"),
                   ("a la foudre", "Lightning"), ("au chaos", "Chaos")):
        m = re.search(r"\+(\d+)% (?:a la resistance|aux resistances) [^,]*" + fr, t)
        if m:
            res.append(f"+{m.group(1)}% to {en} Resistance")
    if res:
        return ", ".join(res)
    # Octroie une aptitude (ex. bouclier, fléau de Sebastien)
    m = re.search(r"octroie l'aptitude:?\s*(?:niveau (\d+)\s*)?(.+)$", t)
    if m:
        aptitudes = {"lever de bouclier": "Raise Shield",
                     "nova foudroyante": "Enervating Nova"}
        nom_apt = aptitudes.get(m.group(2).strip())
        if nom_apt:
            niveau = f"Level {m.group(1)} " if m.group(1) else ""
            return f"Grants Skill: {niveau}{nom_apt}"
    m = re.search(r"chances de blocage:?\s*(\d+)%", t)
    if m:
        return f"{m.group(1)}% Block chance"
    # Augmentations en %
    aug = [
        (r"(\d+)% d'augmentation des degats physiques", "% increased Physical Damage"),
        (r"(\d+)% d'augmentation des degats de feu", "% increased Fire Damage"),
        (r"(\d+)% d'augmentation des degats de froid", "% increased Cold Damage"),
        (r"(\d+)% d'augmentation des degats de foudre", "% increased Lightning Damage"),
        (r"(\d+)% d'augmentation des degats de chaos", "% increased Chaos Damage"),
        (r"(\d+)% d'augmentation des degats des sorts", "% increased Spell Damage"),
        (r"(\d+)% davantage de degats des sorts", "% more Spell Damage"),
        (r"(\d+)% d'augmentation des degats elementaires", "% increased Elemental Damage"),
        (r"(\d+)% d'augmentation de la vitesse d'attaque", "% increased Attack Speed"),
        (r"(\d+)% d'augmentation de la vitesse d'incantation", "% increased Cast Speed"),
        (r"(\d+)% d'augmentation de l'esprit", "% increased Spirit"),
        (r"(\d+)% d'augmentation de la rarete des objets", "% increased Rarity of Items found"),
        (r"(\d+)% d'augmentation des chances de touche critique pour les sorts", "% increased Critical Hit Chance for Spells"),
        (r"(\d+)% d'augmentation des chances de touche critique", "% increased Critical Hit Chance"),
        (r"(\d+)% d'augmentation des chances de blocage", "% increased Block chance"),
        (r"(\d+)% d'augmentation du taux de regeneration de mana", "% increased Mana Regeneration Rate"),
    ]
    for motif, en in aug:
        v = n(motif)
        if v is not None:
            sortie = f"{v}{en}"
            acc = n(r"\+(\d+) au score de precision")
            if acc:
                sortie += f", +{acc} to Accuracy Rating"
            return sortie
    if "vitesse de deplacement" in t and "sprint" not in t:
        v = n(r"(\d+)% d'augmentation de la vitesse de deplacement")
        if v is not None:
            return f"{v}% increased Movement Speed"
    for motif, en in [
            (r"(\d+)% d'augmentation de l'armure, de l'evasion et du bouclier d'energie", "% increased Armour, Evasion and Energy Shield"),
            (r"(\d+)% d'augmentation de l'armure et du bouclier d'energie", "% increased Armour and Energy Shield"),
            (r"(\d+)% d'augmentation de l'evasion et du bouclier d'energie", "% increased Evasion and Energy Shield"),
            (r"(\d+)% d'augmentation du score d'evasion et du bouclier d'energie", "% increased Evasion and Energy Shield"),
            (r"(\d+)% d'augmentation de l'armure et de l'evasion", "% increased Armour and Evasion"),
            (r"(\d+)% d'augmentation de l'armure et du score d'evasion", "% increased Armour and Evasion")]:
        v = n(motif)
        if v is not None:
            return f"{v}{en}"
    for motif, en in [
            (r"(\d+)% d'augmentation de l'armure", "% increased Armour"),
            (r"(\d+)% d'augmentation du score d'evasion", "% increased Evasion"),
            (r"(\d+)% d'augmentation de l'evasion", "% increased Evasion"),
            (r"(\d+)% d'augmentation du bouclier d'energie", "% increased Energy Shield")]:
        v = n(motif)
        if v is not None:
            return f"{v}{en}"
    # Créatures / alliés (cibles minion)
    m = re.search(r"creatures ont (\d+)% d'augmentation de (?:la )?vie maximale", t)
    if m:
        return f"Minions have {m.group(1)}% increased maximum Life"
    m = re.search(r"allies en votre presence infligent (\d+)% d'augmentation des degats", t)
    if m:
        return f"Allies in your Presence deal {m.group(1)}% increased Damage"
    # Valeurs plates +N
    plats = [
        (r"\+(\d+) de vie maximale", "+{} to maximum Life"),
        (r"\+(\d+) de mana maximal", "+{} to maximum Mana"),
        (r"\+(\d+) de bouclier d'energie maximal", "+{} to maximum Energy Shield"),
        (r"\+(\d+) d'esprit", "+{} to Spirit"),
        (r"\+(\d+) de force", "+{} to Strength"),
        (r"\+(\d+) de dexterite", "+{} to Dexterity"),
        (r"\+(\d+) d'intelligence", "+{} to Intelligence"),
        (r"\+(\d+) a tous les attributs", "+{} to all Attributes"),
        (r"\+(\d+) d'armure", "+{} to Armour"),
        (r"\+(\d+) au score d'evasion", "+{} to Evasion Rating"),
        (r"\+(\d+) au score de precision", "+{} to Accuracy Rating"),
    ]
    for motif, en in plats:
        v = n(motif)
        if v is not None:
            return en.format(v)
    # Mods du quarterstaff de Sebastien (30 déc. 2026), suffixes peu
    # recherchés mais à reconnaître pour compter les places libres
    m = re.search(r"([\d.,]+)\s*% des degats physiques drained du mana", t)
    if m:
        return f"{m.group(1)}% of Physical Damage Leeched as Mana"
    m = re.search(r"([\d.,]+)\s*% des degats physiques drained de la vie", t)
    if m:
        return f"{m.group(1)}% of Physical Damage Leeched as Life"
    m = re.search(r"(\d+)\s*% de reduction du prerequis d'attributs", t)
    if m:
        return f"{m.group(1)}% reduced Attribute Requirements"
    m = re.search(r"octroie (\d+) de vie par ennemi touche", t)
    if m:
        return f"Grants {m.group(1)} Life per Enemy Hit"
    m = re.search(r"octroie (\d+) de mana par ennemi touche", t)
    if m:
        return f"Grants {m.group(1)} Mana per Enemy Hit"
    return ligne

_PROPRIETES_FR_EN = {
    "degats physiques": "Physical Damage",
    "degats de feu": "Fire Damage",
    "degats de froid": "Cold Damage",
    "degats de foudre": "Lightning Damage",
    "degats de chaos": "Chaos Damage",
    "chances de touche critique": "Critical Hit Chance",
    "attaques par seconde": "Attacks per Second",
    "armure": "Armour",
    "score d'evasion": "Evasion Rating",
    "bouclier d'energie": "Energy Shield",
    "vitesse de deplacement": "Movement Speed",
}

def _traduire_propriete(ligne):
    """Ligne de propriété de base -> anglais, ou None si ce n'est pas
    une propriété de stat (classe, rareté, prérequis...). MK29 :
    les stats de base font partie des stats sous le nom dans
    l'historique, même quand aucun mod n'est traduisible."""
    if ":" not in ligne:
        return None
    etiquette, valeur = ligne.split(":", 1)
    cle = _norm(etiquette)
    if cle in _PROPRIETES_FR_EN:
        return f"{_PROPRIETES_FR_EN[cle]}: {valeur.strip()}"
    if cle in ("physical damage", "fire damage", "cold damage",
               "lightning damage", "chaos damage",
               "critical hit chance", "attacks per second",
               "armour", "evasion rating", "energy shield",
               "movement speed"):
        return ligne.strip()
    return None


def parser_item(texte):
    """Parse le texte copié, FR ou EN. Les champs retournés sont
    normalisés en anglais (rareté, classe, base, mods_en) pour les
    données ; les originaux sont gardés (nom_original, mods, langue)."""
    lignes = [l.strip() for l in texte.strip().splitlines() if l.strip()]
    langue = "en"
    rarete = "Normal"
    champs = {}
    for l in lignes:
        nl = _norm(l)
        for etiquettes, cle in (
                (("classe d'objet:", "item class:"), "classe"),
                (("rarete:", "rarity:"), "rarete"),
                (("niveau de l'objet:", "item level:"), "ilvl"),
                (("qualite:", "quality:"), "qualite"),
                (("chasses:", "sockets:"), "sockets")):
            if nl.startswith(etiquettes):
                champs[cle] = l.split(":", 1)[1].strip()
                if etiquettes[0] in nl[:len(etiquettes[0]) + 2] and cle in ("classe", "rarete"):
                    langue = "fr"
    if "rarete" in champs:
        rarete = RARETES_FR_EN.get(_norm(champs["rarete"]),
                                  champs["rarete"].strip().title())
    # Métadonnées à ne pas compter comme mods (EN + FR, normalisées)
    meta = ("item class:", "classe d'objet:", "rarity:", "rarete:",
            "item level:", "niveau de l'objet:", "quality:", "qualite:",
            "sockets:", "chasses:", "requires", "prerequis", "requiert",
            "level:", "niveau:", "str:", "dex:", "int:", "for:",
            "physical damage:", "degats physiques:", "degats de feu:",
            "degats de froid:", "degats de foudre:", "degats de chaos:",
            "fire damage:", "cold damage:", "lightning damage:",
            "chaos damage:", "critical hit chance:",
            "chances de touche critique:", "attacks per second:",
            "attaques par seconde:", "armour:", "armure:", "evasion",
            "score d'evasion:", "energy shield:", "bouclier d'energie:",
            "movement speed:", "vitesse de deplacement:", "note:",
            "corrupted", "corrompu", "unidentified", "non identifie")
    mods = []
    tiers_mods = []      # tier lu en copie avancée, aligné sur mods
    proprietes = []      # Physical Damage, Armour... (stats de base)
    implicites = []      # implicites de copie avancée, pour l'historique
    tier_courant = None
    implicite = False
    for l in lignes:
        nl = _norm(l)
        if l == "--------":
            implicite = False
            continue
        if nl.startswith("{"):
            # Copie avancée : { Modificateur Implicite ... } annonce un
            # implicite (à ne pas compter) ; { Préfixe/Suffixe ... }
            # annonce un vrai mod.
            implicite = ("implicite" in nl or "implicit" in nl
                         or "enchant" in nl)
            # MK10 : « (Tier: 2) » de la copie avancée, pour ne
            # filtrer au prix que les mods forts (tier 1-2).
            m_tier = re.search(r"tier[: ]*(\d+)", nl)
            tier_courant = int(m_tier.group(1)) if m_tier else None
            continue
        if implicite:
            # Pas compté comme mod, mais gardé pour les stats de
            # l'historique (MK29 : stats sous le nom, partout).
            if not nl.startswith(meta):
                implicites.append(l)
            tier_courant = None
            continue
        if nl.startswith(meta):
            propriete = _traduire_propriete(l)
            if propriete:
                proprietes.append(propriete)
            tier_courant = None
            continue
        mods.append(l)
        tiers_mods.append(tier_courant)
        tier_courant = None
    # Retirer le nom et la base (avant le premier séparateur)
    avant = texte.split("--------")[0]
    noms = [l.strip() for l in avant.splitlines()
            if l.strip() and not _norm(l).startswith(
                ("item class:", "classe d'objet:", "rarity:", "rarete:"))]
    for nom in noms:
        if nom in mods:
            i = mods.index(nom)
            mods.pop(i)
            tiers_mods.pop(i)
    classe_brute = champs.get("classe", "?")
    classe = CLASSES_FR_EN.get(_norm(classe_brute), classe_brute)
    ilvl_brut = champs.get("ilvl", "")
    m_ilvl = re.search(r"\d+", ilvl_brut)
    qualite_brute = champs.get("qualite", "")
    sockets_brut = champs.get("sockets", "")
    if sockets_brut.strip().isdigit():
        nb_sockets = int(sockets_brut.strip())
    else:
        nb_sockets = sockets_brut.count("S")
    nom_brut = noms[0] if noms else "?"
    base_brute = noms[-1] if noms else "?"
    base = _traduire_base(base_brute)
    if rarete == "Magic" and len(noms) == 1:
        # Une seule ligne de nom : base + affixes. On extrait la
        # base connue, sinon le price-check reçoit un nom que le
        # trade rejette et tombe en catégorie entière (MK5).
        extraite = _extraire_base_magic(base)
        if extraite:
            base = extraite
    nom_en = _traduire_nom(nom_brut)
    nom_rare_en = None
    if langue == "fr" and rarete == "Rare":
        # MK27 : le vrai nom rare en anglais, depuis les pools du jeu.
        nom_rare_en = traduire_nom_rare_fr(nom_brut, classe)
        if nom_rare_en:
            nom_en = nom_rare_en
    base_en_connue = (
        langue == "en" or base != base_brute
        or base in BASES_EN_CONNUES)
    # Un nom Magic dont seule la base est traduite n'est pas un nom
    # anglais complet connu : ses affixes peuvent rester en français.
    # Un nom rare traduit sans ambiguïté depuis les pools du jeu
    # (MK27) est, lui, un vrai nom anglais connu. L'affichage s'en
    # sert pour ne jamais présenter une traduction inventée.
    nom_en_connu = (
        langue == "en"
        or _norm(nom_brut) in UNIQUES_FR_EN
        or bool(nom_rare_en)
        or (rarete == "Normal" and base_en_connue))
    return {"rarete": rarete, "mods": mods, "tiers_mods": tiers_mods,
            "mods_en": [traduire_mod(m) for m in mods],
            "proprietes_en": proprietes,
            "implicites": implicites,
            "implicites_en": [traduire_mod(m) for m in implicites],
            "nom": nom_en, "nom_original": nom_brut,
            "nom_en_connu": nom_en_connu,
            "base": base, "base_originale": base_brute,
            "base_en_connue": base_en_connue,
            "classe": classe, "classe_originale": classe_brute,
            "langue": langue,
            "ilvl": int(m_ilvl.group()) if m_ilvl else None,
            "qualite": int(re.sub(r"\D", "", qualite_brute)) if re.search(r"\d", qualite_brute) else 0,
            "sockets": nb_sockets,
            "corrupted": any(_norm(l) in ("corrupted", "corrompu")
                             or _norm(l).startswith(("corrupted ", "corrompu "))
                             for l in lignes)}

def _classe_singulier(classe):
    """Classe anglaise au singulier pour l'affichage (Body Armours ->
    Body Armour). Seulement quand le nom anglais exact est inconnu :
    on affiche le type en anglais, jamais le nom français lu."""
    c = (classe or "Item").strip()
    special = {"Body Armours": "Body Armour", "Boots": "Boots",
               "Gloves": "Gloves", "Quarterstaves": "Quarterstaff",
               "Staves": "Staff", "Foci": "Focus"}
    if c in special:
        return special[c]
    if c.endswith("ies"):
        return c[:-3] + "y"
    if c.endswith("s") and not c.endswith("ss"):
        return c[:-1]
    return c


def nom_affiche_item(item):
    """Nom affiché en ANGLAIS seulement (MK24, demande de Sebastien :
    « Les items sont encore écrits en français. Ça me dérange. »).

    Nom anglais connu : lui seul, sans français entre parenthèses.
    Sinon base anglaise reconnue, sinon type d'item en anglais
    (ex. Body Armour) — jamais le nom français lu, jamais une
    traduction inventée. Le parsing français reste en arrière-plan."""
    nom = (item.get("nom") or "").strip()
    base = (item.get("base") or "").strip()
    if item.get("langue") == "en":
        return nom or base or _classe_singulier(item.get("classe"))
    if item.get("nom_en_connu") and nom:
        return nom
    if item.get("base_en_connue") and base:
        return base
    return _classe_singulier(item.get("classe"))


def _mod_court(mod, maximum=64):
    """Mod raccourci pour un repère de file, valeurs conservées.

    Les fourchettes de la copie avancée sont retirées : le roll réel
    suffit pour reconnaître l'item dans le stash."""
    texte = re.sub(r"\((?:\d+(?:[.,]\d+)?\s*[-–]\s*)?\d+(?:[.,]\d+)?\)",
                   "", mod or "")
    texte = re.sub(r"\s+", " ", texte).strip(" ,;")
    if len(texte) > maximum:
        texte = texte[:maximum - 1].rstrip() + "…"
    return texte


def mods_reperes(item, maximum=2):
    """Un ou deux mods distinctifs, en anglais seulement (MK24).

    Un mod français non traduit n'est pas affiché tel quel : il est
    sauté au profit d'un mod traduit. Les tiers forts passent
    d'abord quand la copie avancée les donne."""
    originaux = item.get("mods") or []
    mods = item.get("mods_en") or originaux
    tiers = item.get("tiers_mods") or []
    indexes = list(range(len(mods)))
    if item.get("langue") == "fr":
        indexes = [i for i in indexes
                   if i >= len(originaux)
                   or _norm(mods[i]) != _norm(originaux[i])]
    if any(isinstance(t, int) for t in tiers):
        indexes.sort(key=lambda i: (
            tiers[i] if i < len(tiers) and isinstance(tiers[i], int) else 99,
            i))
    choisis = sorted(indexes[:maximum])
    return [_mod_court(mods[i]) for i in choisis if _mod_court(mods[i])]


def identification_item(item, numero=None, avec_mods=False):
    """Repère complet d'un item, noms en anglais seulement (MK24).

    Format : « #3 · Vortex Crusher — Rare, ilvl 77 · repères : … ».
    Sans numéro, le même texte sans le préfixe."""
    morceaux = []
    if numero is not None:
        morceaux.append(f"#{numero}")
    morceaux.append(nom_affiche_item(item))
    detail = item.get("rarete") or "?"
    if item.get("ilvl") is not None:
        detail += f", ilvl {item['ilvl']}"
    texte = " · ".join(morceaux) + f" — {detail}"
    if avec_mods:
        reperes = mods_reperes(item)
        if reperes:
            texte += " · repères : " + " ; ".join(reperes)
    return texte


# Ancien historique (avant MK26) : la base n'était pas stockée, seul
# le nom rare généré français. Son dernier mot dit le type d'item :
# on affiche ce type précis en anglais, jamais « Rare item ».
_TYPES_NOM_RARE_FR = {
    "veste": "Body Armour", "manteau": "Body Armour",
    "cuirasse": "Body Armour", "robe": "Body Armour",
    "plastron": "Body Armour", "habits": "Body Armour",
    "bastion": "Shield", "bouclier": "Shield", "egide": "Shield",
    "doigts": "Gloves", "gants": "Gloves", "mains": "Gloves",
    "bottes": "Boots", "pas": "Boots", "souliers": "Boots",
    "casque": "Helmet", "couronne": "Helmet", "heaume": "Helmet",
    "anneau": "Ring", "bague": "Ring", "amulette": "Amulet",
    "ceinture": "Belt", "epee": "Sword", "lame": "Sword",
    "masse": "Mace", "ecraseur": "Mace", "arc": "Bow",
    "baguette": "Wand", "sceptre": "Sceptre", "dague": "Dagger",
    "lance": "Spear", "arbalete": "Crossbow", "hache": "Axe",
    "baton": "Staff", "fleau": "Weapon", "carquois": "Quiver",
}

def _type_depuis_nom_rare(nom_fr, reste=""):
    mots = _norm(re.sub(r"\s*\([^)]*\)", "", nom_fr or "")).split()
    for mot in mots:
        if mot in _TYPES_NOM_RARE_FR:
            return _TYPES_NOM_RARE_FR[mot]
    r = _norm(reste)
    if "blocage" in r or "block" in r or "lever de bouclier" in r:
        return "Shield"
    if "vitesse de deplacement" in r or "movement speed" in r:
        return "Boots"
    return "Equipment"

def nettoyer_identification(texte):
    """Nettoie une identification d'ancien historique pour l'affichage.

    MK27 : le nom rare français stocké (« Veste de l'assaut (nom
    anglais inconnu) ») se retraduit en vrai nom anglais depuis les
    pools du jeu (Onslaught Jack) : l'ancien historique de Sebastien
    retrouve donc ses noms, sans rien réécrire dans les données
    stockées. Sans traduction sans ambiguïté : type précis en
    anglais, jamais « Rare item » générique, jamais le français."""
    texte = (texte or "").strip()
    m = re.match(r"^(#\d+\s*·\s*)?(.*?)(\s*—\s*.*)$", texte)
    if not m:
        return re.sub(r"\s*\([^)]*\)", "", texte)
    prefixe, nom, reste = m.group(1) or "", m.group(2), m.group(3)
    nom_fr = re.sub(r"\s*\([^)]*\)\s*$", "", nom).strip()
    traduit = traduire_nom_rare_fr(nom_fr) \
        if nom_fr and nom_fr != "Rare item" else None
    if traduit:
        nom = traduit
    elif nom.strip() == "Rare item" or "(nom anglais inconnu)" in nom \
            or "(nom lu" in nom:
        nom = _type_depuis_nom_rare(nom, reste)
    else:
        nom = nom_fr
    if "repères :" in reste:
        avant, reperes = reste.split("repères :", 1)
        traduits = []
        for mod in reperes.split(";"):
            mod = mod.strip()
            if not mod:
                continue
            en = traduire_mod(mod)
            if _norm(en) != _norm(mod):
                traduits.append(_mod_court(en))
            elif not _semble_francais(mod):
                # MK29, régression corrigée : un repère DÉJÀ en
                # anglais (« 28% increased Armour... ») était jeté
                # ici parce que traduire_mod le rendait inchangé.
                # Sebastien voyait les stats disparaître dans
                # l'historique. On le garde.
                traduits.append(_mod_court(mod))
        reste = avant.rstrip().rstrip("·").rstrip()
        if traduits:
            reste += " · repères : " + " ; ".join(traduits)
    return f"{prefixe}{nom}{reste}"


_MOTS_FRANCAIS_MOD = (
    "augmentation", "degats", "vie maximale", "mana maximal",
    "resistance", "vitesse", "deplacement", "chances de",
    "octroie", "aptitude", "bouclier d'energie", "score d'evasion",
    "force", "dexterite", "intelligence", "esprit", "armure",
    "creatures", "ennemis", "attaques", "sorts", "niveau de",
    "drained", "reduction du prerequis",
)

def _semble_francais(mod):
    t = _norm(mod)
    return any(mot in t for mot in _MOTS_FRANCAIS_MOD)


def stats_item(item):
    """Toutes les stats affichables en anglais, pour l'historique
    (MK29, demande de Sebastien : les statistiques/mods sous le nom,
    pour tous les items). Propriétés de base + implicites + mods,
    en anglais seulement ; un mod français non traduit est sauté,
    jamais affiché en français ni inventé. Jamais vide : à défaut,
    base/classe, ilvl, qualité et sockets en anglais."""
    stats = []
    def ajouter(texte):
        texte = (texte or "").strip()
        if texte and texte not in stats:
            stats.append(texte)
    for p in item.get("proprietes_en") or []:
        ajouter(p)
    for original, en in zip(item.get("implicites") or [],
                            item.get("implicites_en") or []):
        ajouter(ligne_mod_affichee(original, en, item.get("langue")))
    for original, en in zip(item.get("mods") or [],
                            item.get("mods_en") or item.get("mods") or []):
        ajouter(ligne_mod_affichee(original, en, item.get("langue")))
    if item.get("qualite"):
        ajouter(f"Quality: +{item['qualite']}%")
    if item.get("sockets"):
        ajouter(f"Sockets: {item['sockets']}")
    if not stats:
        base = item.get("base") if item.get("base_en_connue") else None
        ajouter(base or _classe_singulier(item.get("classe")))
        if item.get("ilvl") is not None:
            ajouter(f"Item Level: {item['ilvl']}")
    return stats


def separer_identification(texte):
    """Identification nettoyée -> (titre sans repères, stats).
    L'historique affiche le nom en titre et les stats en dessous
    (MK29), au lieu de tout écraser dans le titre."""
    propre = nettoyer_identification(texte)
    if " · repères : " in propre:
        titre, reperes = propre.split(" · repères : ", 1)
        return titre.strip(), [s.strip() for s in reperes.split(";")
                                if s.strip()]
    return propre, []


def ligne_mod_affichee(mod_original, mod_en, langue="en"):
    """Mod affiché en anglais seulement (MK24), ou None si la
    traduction est inconnue : on n'affiche pas le français lu et on
    n'invente pas d'équivalent."""
    original = (mod_original or "").strip()
    anglais = (mod_en or original).strip()
    if langue == "fr" and _norm(anglais) == _norm(original):
        return None
    return anglais


def valeur_mod(ligne):
    m = re.search(r"(\d+)", ligne)
    return int(m.group(1)) if m else None

def evaluer_blanc(item, piece):
    """Item blanc (Normal) : garder pour craft, vendre à un joueur,
    ou vendre au vendeur. Critères dans bases.json (réglages ajustables)."""
    data = json.loads((ICI / "bases.json").read_text(encoding="utf-8"))
    reg = data["reglages"]
    base, classe, ilvl = item["base"], item["classe"], item["ilvl"]
    bonus = []
    if item.get("qualite", 0) >= reg["qualite_interessante"]:
        bonus.append(f"qualité {item['qualite']} % déjà là : bonus gratuit, "
                     "ça bonifie les stats de base sans dépenser de currency de qualité")
    if item.get("sockets", 0) > 0:
        bonus.append(f"{item['sockets']} socket(s) déjà là : tu économises un Artificer's Orb, "
                     "et la rune que tu mettras dedans est un bonus sûr, sans hasard")
    suffix = (" Bonus : " + " ; ".join(bonus) + ".") if bonus else ""
    ilvl_txt = f"ilvl {ilvl}" if ilvl is not None else "item level inconnu"

    # 1) Bonne base pour la pièce cible de SON build ?
    cfg = data["par_piece"].get(piece["id"], {})
    bonne_classe = classe in cfg.get("classes", [])
    bonne_base = not cfg.get("bases") or base in cfg["bases"]
    if bonne_classe and bonne_base:
        if ilvl is not None and ilvl >= cfg.get("ilvl_min", reg["ilvl_min_craft_endgame"]):
            trouves, manquants = analyser(item, piece)
            return ("GARDER POUR CRAFT",
                    f"C'est {cfg['pourquoi_base']}, et {ilvl_txt} : assez haut pour que "
                    "les meilleurs tiers de mods puissent rouler."
                    + suffix
                    + marche_a_suivre(item, piece, trouves, manquants))
        return ("VENDRE AU VENDEUR",
                f"C'est le bon type de base pour ton build : {cfg['pourquoi_base']}. Mais "
                f"{ilvl_txt} est trop bas : les meilleurs tiers de mods ne peuvent "
                f"pas rouler dessus (vise ilvl {cfg.get('ilvl_min', 82)}+, réglage ajustable). "
                "Crafter là-dessus plafonnerait ton item dès le départ. "
                "Vends-la au vendeur ou laisse-la tomber." + suffix)

    # 2) Base recherchée par d'autres builds ?
    for r in data["bases_recherchees"]:
        if base == r["base"]:
            if ilvl is not None and ilvl >= r["ilvl_min"]:
                return ("VENDRE",
                        f"Pas pour ton build, mais c'est une base recherchée : {r['pourquoi']}. "
                        f"À {ilvl_txt}, d'autres joueurs la veulent pour crafter : "
                        "mets-la en vente telle quelle (stash tab public) au lieu de la jeter. "
                        "Pourquoi : tu ne dépenses aucun orb et tu récupères de la currency "
                        "d'un item que ton loot filter t'a fait ramasser." + suffix)
            return ("VENDRE AU VENDEUR",
                    f"La base {base} est recherchée en principe ({r['pourquoi']}), "
                    f"mais {ilvl_txt} est sous le seuil utile (ilvl {r['ilvl_min']}+, "
                    "réglage ajustable) : les crafteurs ne la voudront pas. "
                    "Vends-la au vendeur ou laisse-la tomber." + suffix)

    # 3) Rien de spécial
    return ("VENDRE AU VENDEUR",
            f"Base Normal ordinaire ({base}, {ilvl_txt}) : ce n'est ni une base visée "
            "par ton build, ni une base recherchée par les autres crafteurs. "
            "Ton loot filter te l'a fait ramasser, mais il n'y a rien à en tirer : "
            "vends-la au vendeur pour quelques shards ou laisse-la tomber, "
            "et garde ta place pour de meilleures bases." + suffix)


def analyser(item, piece):
    """Compare les mods de l'item aux mods cibles d'une pièce."""
    trouves, manquants = [], []
    for cible in piece["mods_cibles"]:
        hit = None
        for ligne, ligne_en in zip(item["mods"],
                                   item.get("mods_en", item["mods"])):
            if any(re.search(p, ligne) or re.search(p, ligne_en)
                   for p in cible["motifs"]):
                v = valeur_mod(ligne)
                if cible.get("min") and v is not None and v < cible["min"]:
                    hit = (ligne, f"trop bas ({v} < {cible['min']} visé)")
                else:
                    hit = (ligne, None)
                break
        if hit and not hit[1]:
            trouves.append((cible, hit[0]))
        else:
            manquants.append((cible, hit[1] if hit else "absent"))
    return trouves, manquants


# ---------- Places libres prefix/suffix + marche à suivre (MK7) ----------
# Retour de Sebastien en jeu (30 déc. 2026) : verdict CONTINUER qui
# disait seulement « Exalted Orb : il reste 2 place(s)... l'omen force
# le bon côté », sans dire QUEL omen ni la marche à suivre. Depuis
# MK7, tout CONTINUER/CRAFTER donne les étapes numérotées complètes
# dans la boîte de verdict : omen exact par son nom anglais, ordre
# d'activation, orb, mod espéré, relecture Ctrl+C + Insert, critères
# d'arrêt. Et un frein économique : un item dont les mods actuels ne
# sont pas les mods cibles ne reçoit plus un CONTINUER automatique
# juste parce qu'il reste de la place.

# Côté (prefix/suffix) des mods courants, d'après les motifs anglais
# canoniques (mods_en). Un mod inconnu reste « inconnu » : on le dit
# franchement au lieu d'affirmer un nombre de places par côté.
MOTIFS_PREFIX = [
    r"increased (Physical|Fire|Cold|Lightning|Chaos|Elemental|Spell) Damage",
    r"more Spell Damage",
    r"Adds \d+ to \d+ .* Damage",
    r"to Level of all .*Skills",
    r"to maximum (Life|Mana|Energy Shield)",
    r"increased (Armour|Evasion|Energy Shield)",
    r"\+[\d]+ to (Armour|Evasion Rating|Spirit)\b",
    r"increased Spirit",
    r"Minions have .* increased maximum Life",
    r"Allies in your Presence deal",
    r"Thorns damage",
    r"increased Rarity of Items",
]
MOTIFS_SUFFIX = [
    r"increased (Attack|Cast|Movement) Speed",
    r"to (Fire|Cold|Lightning|Chaos) Resistance",
    r"to all Elemental Resistances",
    r"to (Strength|Dexterity|Intelligence|all Attributes)",
    r"to Accuracy Rating",
    r"increased Critical Hit Chance",
    r"increased Mana Regeneration",
    r"increased Block chance",
    r"Leeched as (Mana|Life)",
    r"reduced Attribute Requirements",
    r"(Life|Mana) per Enemy Hit",
    r"increased Rarity of Items",
]


def cote_mod(ligne_en):
    """'prefix', 'suffix' ou None si on ne sait pas (jamais deviné)."""
    if any(re.search(p, ligne_en) for p in MOTIFS_PREFIX):
        # Rarity peut tomber des deux côtés selon la pièce : inconnu
        if "Rarity of Items" in ligne_en:
            return None
        return "prefix"
    if any(re.search(p, ligne_en) for p in MOTIFS_SUFFIX):
        return "suffix"
    return None


def places_libres(item):
    """Places libres par côté, d'après les mods présents.
    Retourne (prefix_libres, suffix_libres, inconnus) ; un côté vaut
    None si un mod inconnu empêche de le savoir exactement."""
    maxi = 1 if item["rarete"] == "Magic" else 3
    prefixes = suffixes = 0
    inconnus = []
    for ligne, ligne_en in zip(item["mods"],
                               item.get("mods_en", item["mods"])):
        cote = cote_mod(ligne_en)
        if cote == "prefix":
            prefixes += 1
        elif cote == "suffix":
            suffixes += 1
        else:
            inconnus.append(ligne_en)
    if inconnus:
        return None, None, inconnus
    return max(0, maxi - prefixes), max(0, maxi - suffixes), []


def _libelle_cible(c):
    marque = "OBLIGATOIRE" if c["obligatoire"] else "bonus"
    return f"{c['libelle']} ({marque})"


def _omen_pour(types):
    if types == {"prefix"}:
        return "Omen of Sinistral Exaltation", "prefix"
    if types == {"suffix"}:
        return "Omen of Dextral Exaltation", "suffix"
    return None, None


def marche_a_suivre(item, piece, trouves, manquants):
    """Marche à suivre numérotée, concrète, pour CET item lu.
    À afficher directement dans la boîte de verdict (MK7)."""
    oblig_manquants = [c for c, _ in manquants if c["obligatoire"]]
    bonus_manquants = [c for c, _ in manquants if not c["obligatoire"]]
    vise = oblig_manquants or bonus_manquants[:1]
    lignes = ["", "MARCHE À SUIVRE, dans l'ordre :"]
    n = 0

    def etape(texte):
        nonlocal n
        n += 1
        lignes.append(f"{n}. {texte}")

    if item["rarete"] == "Normal":
        for e in piece.get("etapes", [])[:3]:
            etape(f"{e['action']}. Pourquoi : {e['pourquoi']}")
            etape("Relis l'item : Ctrl+C dessus dans le jeu, puis "
                  "Insert. Le verdict se met à jour avant que tu "
                  "dépenses l'orb suivant.")
        etape("Arrête dès que les mods obligatoires sont là : "
              "mets l'item en vente au prix du panneau Prix. "
              "Si un départ ne donne aucun mod cible, abandonne "
              "cette base et recommence sur une autre : ne mets "
              "jamais d'orb cher sur un mauvais départ.")
        return "\n".join(lignes)

    if item["rarete"] == "Magic":
        if len(item["mods"]) < 2:
            etape("Orb of Augmentation sur l'item, UN seul. "
                  "Pourquoi : le 2e mod Magic est presque gratuit "
                  "et décide si l'item vaut le passage en Rare.")
        else:
            types = {c["type"] for c in vise}
            omen, cote = _omen_pour(types)
            if vise:
                etape("Passe l'item en Rare avec une Essence qui "
                      f"garantit « {vise[0]['libelle']} » si elle "
                      "existe pour cette pièce (section Matériaux "
                      "> Essences). Pourquoi : l'Essence garantit "
                      "le mod manquant au lieu de laisser le hasard "
                      "décider.")
                if omen:
                    cor = omen.replace("Exaltation", "Coronation")
                    etape(f"Sinon, Regal Orb, mais active d'abord un "
                          f"{cor} (clic droit dessus dans ton "
                          f"inventaire) : il force le mod ajouté du "
                          f"côté {cote}, là où se trouve le mod "
                          "manquant. Puis Regal Orb sur l'item.")
                else:
                    etape("Sinon, Regal Orb sur l'item (mod ajouté "
                          "aléatoire, des deux côtés).")
            else:
                etape("Regal Orb ou Essence pour passer en Rare, "
                      "selon le mod que tu veux garantir.")
        etape("Relis l'item : Ctrl+C dessus dans le jeu, puis "
              "Insert, avant tout autre orb.")
        etape("Critères d'arrêt : si le nouveau mod n'est pas un "
              "mod cible et qu'aucun mod obligatoire n'est là, "
              "arrête et vends tel quel ou recycle. Si les mods "
              "obligatoires sont là, arrête de dépenser et vends "
              "(ou garde pour ton build).")
        return "\n".join(lignes)

    # Rare
    pre_libres, suf_libres, inconnus = places_libres(item)
    total_libres = 6 - len(item["mods"])
    if inconnus:
        lignes.append(
            f"Places libres : {total_libres} au total. Je ne peux "
            "pas savoir exactement combien sont prefix et combien "
            "suffix, parce que je ne reconnais pas le côté de : "
            + " ; ".join(inconnus)
            + ". L'omen ci-dessous vise quand même le côté du mod "
            "manquant, donc il reste le bon choix.")
    else:
        lignes.append(
            f"Places libres : {pre_libres} prefix, "
            f"{suf_libres} suffix (sur {total_libres} au total).")
    if total_libres > 0 and vise:
        types = {c["type"] for c in vise}
        omen, cote = _omen_pour(types)
        if omen:
            etape(f"Active un {omen} : clic droit dessus dans ton "
                  "inventaire. Il reste actif jusqu'au prochain "
                  f"Exalted Orb et force le mod ajouté du côté "
                  f"{cote} — c'est là que se trouve le mod "
                  "manquant. Pourquoi : sans l'omen, l'Exalted "
                  "Orb peut gaspiller ta place libre du mauvais "
                  "côté.")
        else:
            etape("Aucun omen de côté nécessaire cette fois : il "
                  "manque des mods des deux côtés (prefix et "
                  "suffix), donc un Exalted Orb sans omen peut "
                  "tomber juste des deux côtés.")
        etape("Exalted Orb sur l'item, UN seul. Mod espéré : "
              + ", ".join(_libelle_cible(c) for c in vise)
              + ". L'omen garantit le côté, pas le mod exact : "
              "c'est un pari, tes mods actuels ne risquent rien, "
              "seul le prix de l'orb et de l'omen est en jeu "
              "(coût estimé dans le panneau Prix).")
        etape("Relis l'item tout de suite : Ctrl+C dessus dans "
              "le jeu, puis Insert. Ne mets jamais un 2e Exalted "
              "Orb sans relire.")
        etape("Si le mod visé tombe : continue seulement s'il "
              "reste un mod obligatoire manquant ET une place "
              "libre de son côté (réactive alors l'omen du bon "
              "côté, Sinistral = prefix, Dextral = suffix). Dès "
              "que les mods obligatoires sont là, arrête de "
              "dépenser : vends au prix du panneau Prix.")
        etape("Si un autre mod tombe : s'il ne reste plus de "
              "place du côté du mod manquant, c'est raté pour "
              "cette cible — arrête, vends l'item tel quel, ne "
              "mets pas de Chaos Orb pour rattraper (il enlèverait "
              "un mod au hasard, peut-être ton bon mod). S'il "
              "reste une place du bon côté, un dernier essai "
              "seulement si le panneau Prix dit que le gain "
              "possible dépasse le coût orb + omen.")
    elif total_libres == 0:
        etape("Item plein (6 mods) : aucun Exalted Orb possible. "
              "Pour changer un mod, il faudrait un Chaos Orb + "
              "Omen of Whittling (active l'omen par clic droit, "
              "puis Chaos Orb : il enlève le mod de plus bas "
              "niveau et en ajoute un aléatoire).")
        etape("Relis l'item : Ctrl+C + Insert après l'essai, un "
              "seul essai à la fois.")
        etape("Critère d'arrêt : si le mod obligatoire n'est "
              "toujours pas là après un essai, arrête et vends "
              "tel quel. Chaque Chaos Orb de plus risque ton "
              "bon mod et mange le profit.")
    return "\n".join(lignes)


def mods_hors_cible(item, piece):
    """Mods présents qui ne correspondent à aucun mod cible."""
    hors = []
    for ligne, ligne_en in zip(item["mods"],
                               item.get("mods_en", item["mods"])):
        if not any(re.search(p, ligne) or re.search(p, ligne_en)
                   for c in piece["mods_cibles"] for p in c["motifs"]):
            hors.append(ligne_en)
    return hors


def frein_economique(item, piece, trouves, manquants):
    """True si continuer serait jeter des orbs : item Rare, mod
    obligatoire manquant, un seul mod obligatoire présent au plus,
    et au moins 3 mods hors cible qui occupent les places. C'est le
    cas du quarterstaff de Sebastien (30 déc. 2026) : flat lightning
    présent, mais 3 suffixes peu recherchés et % physical damage
    manquant, item estimé ~1,5 Exalted Orbs — un Exalted Orb + omen
    coûte plus cher que le gain réaliste."""
    if item["rarete"] != "Rare":
        return False
    oblig_trouves = [c for c, _ in trouves if c["obligatoire"]]
    oblig_manquants = [c for c, _ in manquants if c["obligatoire"]]
    return (bool(oblig_manquants) and len(oblig_trouves) <= 1
            and len(mods_hors_cible(item, piece)) >= 3)

def evaluer(item, piece):
    texte_mods = item["mods"]
    trouves, manquants = analyser(item, piece)
    mauvais = [l for l, l_en in zip(texte_mods,
                                    item.get("mods_en", texte_mods))
               if any(re.search(p, l) or re.search(p, l_en)
                      for p in piece.get("mods_a_eviter", []))]
    oblig_manquants = [c for c, _ in manquants if c["obligatoire"]]
    n_mods = len(texte_mods)
    rarete = item["rarete"]

    # --- Verdict ---
    if not oblig_manquants and rarete == "Rare":
        return ("REUSSI", "Tous les mods obligatoires sont là. "
                "Finition possible : qualité, sockets (Artificer's Orb), rune, "
                "puis Divine Orb seulement si les rolls valent le prix. "
                "Pourquoi : les mods sont réglés, il ne reste que des bonus sûrs, sans hasard.")
    if rarete == "Normal":
        return evaluer_blanc(item, piece)
    if rarete == "Magic":
        if not trouves:
            return ("VENDRE", "Aucun mod cible sur l'item Magic. "
                    "Ne mets pas de Regal/Essence là-dessus : vends ou recycle, "
                    "repars d'une base Normal. "
                    "Pourquoi : les orbs chers ne rattrapent pas un mauvais départ.")
        return ("CONTINUER", "Bon début : "
                + ", ".join(c["libelle"] for c, _ in trouves) + "."
                + marche_a_suivre(item, piece, trouves, manquants))
    # Rare
    nb_places = 6 - n_mods
    if len(oblig_manquants) > nb_places + 1:
        return ("VENDRE", f"Il manque {len(oblig_manquants)} mods obligatoires "
                f"et il ne reste que {nb_places} place(s) libre(s). "
                "Même avec des Chaos/Annulment, rattraper ça coûtera plus cher "
                "que repartir d'une base propre. Vends l'item tel quel. "
                "Pourquoi : chaque essai de rattrapage coûte des orbs chers pour un résultat incertain.")
    if frein_economique(item, piece, trouves, manquants):
        hors = mods_hors_cible(item, piece)
        return ("VENDRE", "Honnêtement, ça ne vaut pas la peine de "
                "continuer sur cet item, même s'il reste "
                f"{nb_places} place(s). Il manque "
                + ", ".join(_libelle_cible(c) for c in oblig_manquants)
                + ", et les places sont occupées par des mods peu "
                "recherchés : " + " ; ".join(hors) + ". Un Exalted "
                "Orb + l'omen coûterait plus cher que le gain "
                "réaliste sur un item de cette valeur (regarde le "
                "prix estimé dans le panneau Prix). Vends-le tel "
                "quel au prix suggéré, ou repars d'une meilleure "
                "base. Pourquoi : continuer juste parce qu'il reste "
                "de la place, c'est jeter des orbs."
                "\n\nSi tu tiens quand même à essayer, voici "
                "comment, en connaissance de cause :"
                + marche_a_suivre(item, piece, trouves, manquants))
    if mauvais and len(trouves) >= 3:
        return ("CONTINUER", "Bonne base avec un mod à enlever."
                + marche_a_suivre(item, piece, trouves, manquants))
    if nb_places > 0:
        return ("CONTINUER", "Les mods manquants peuvent encore "
                "tomber : "
                + ", ".join(_libelle_cible(c) for c in oblig_manquants)
                + "."
                + marche_a_suivre(item, piece, trouves, manquants))
    return ("VENDRE", "Item plein (6 mods) et il manque encore un mod "
            "obligatoire. Un Chaos/Annulment risquerait un bon mod : "
            "vends-le à quelqu'un dont le build veut ces mods-là. "
                "Pourquoi : corriger un item plein risque de détruire un bon mod.")

PRIX_NOTE = ("Côté prix : le prix estimé depuis les annonces réelles de "
             "PoE Trade s'affiche sous le verdict (MK4, connecté en "
             "permanence). Aucun prix n'est garanti : c'est une estimation "
             "d'après les annonces en ligne, pas une promesse de vente.")

def cibles_revente():
    data = json.loads((ICI / "builds.json").read_text(encoding="utf-8"))
    for arch in data.get("cibles_revente", {}).get("archetypes", []):
        for piece in arch["pieces"]:
            yield arch, piece

def correspond(item, piece):
    if piece.get("bases"):
        # le nom copié d'un item Magic inclut les affixes (« Rattling
        # Sceptre of the Horde ») : on reconnaît la base dedans
        return any(b in item["base"] for b in piece["bases"])
    return item["classe"] in piece.get("classes", [])

def evaluer_revente(item):
    """Meilleure cible de revente pour cet item, ou None.
    Retourne (score, verdict, raison)."""
    meilleur = None
    for arch, piece in cibles_revente():
        if not correspond(item, piece):
            continue
        trouves, manquants = analyser(item, piece)
        oblig_trouves = [c for c, _ in trouves if c["obligatoire"]]
        oblig_manquants = [c for c, _ in manquants if c["obligatoire"]]
        score = (len(oblig_trouves), len(trouves))
        ilvl_ok = item["ilvl"] is None or item["ilvl"] >= piece.get("ilvl_min", 0)
        cible_txt = f"cible de revente : {piece['slot']} pour build {arch['nom']}"
        if item["rarete"] == "Normal":
            if not ilvl_ok:
                continue
            if piece.get("craft_depuis_blanc"):
                res = (score, "CRAFTER POUR REVENDRE",
                       f"Pas pour ton build, mais {cible_txt}. Pourquoi ça se vend : "
                       f"{piece['pourquoi_vente']}."
                       + marche_a_suivre(item, piece, trouves, manquants)
                       + f"\n{PRIX_NOTE}")
            else:
                res = (score, "VENDRE TEL QUEL",
                       f"Pas pour ton build, mais {cible_txt}. Pourquoi ça se vend : "
                       f"{piece['pourquoi_vente']}. Ne craft pas dessus au hasard : "
                       "mets-la en vente telle quelle, un crafteur paiera pour la base. "
                       f"Pourquoi : {piece['etapes'][0]['pourquoi']} {PRIX_NOTE}")
        elif not trouves:
            continue  # aucun mod de la cible : pas un item de revente
        elif item["rarete"] == "Magic":
            res = (score, "CONTINUER",
                   f"Craft de revente en cours, {cible_txt}. Bon départ : "
                   + ", ".join(c["libelle"] for c, _ in trouves) + "."
                   + marche_a_suivre(item, piece, trouves, manquants)
                   + f"\n{PRIX_NOTE}")
        elif not oblig_manquants:  # Rare, mods obligatoires là
            res = (score, "REUSSI",
                   f"Craft de revente réussi, {cible_txt} : les mods obligatoires sont là ("
                   + ", ".join(c["libelle"] for c, _ in trouves)
                   + "). Arrête de dépenser des orbs et mets-le en vente. "
                   f"Pourquoi ça se vend : {piece['pourquoi_vente']}. {PRIX_NOTE}")
        else:
            places = 6 - len(item["mods"])
            if frein_economique(item, piece, trouves, manquants):
                hors = mods_hors_cible(item, piece)
                res = (score, "VENDRE TEL QUEL",
                       f"{cible_txt}, mais honnêtement, ça ne vaut pas "
                       "la peine de continuer sur cet item, même s'il "
                       f"reste {places} place(s). Il manque "
                       + ", ".join(_libelle_cible(c)
                                   for c in oblig_manquants)
                       + ", et les places sont occupées par des mods "
                       "peu recherchés : " + " ; ".join(hors)
                       + ". Un Exalted Orb + l'omen coûterait plus "
                       "cher que le gain réaliste sur un item de "
                       "cette valeur (regarde le prix estimé dans le "
                       "panneau Prix). Vends-le tel quel au prix "
                       "suggéré, ou repars d'une meilleure base. "
                       "Pourquoi : continuer juste parce qu'il reste "
                       "de la place, c'est jeter des orbs.\n\n"
                       "Si tu tiens quand même à essayer, voici "
                       "comment, en connaissance de cause :"
                       + marche_a_suivre(item, piece, trouves, manquants)
                       + f"\n{PRIX_NOTE}")
            elif len(oblig_manquants) > places + 1 or places == 0:
                res = (score, "VENDRE TEL QUEL",
                       f"{cible_txt}, mais il manque {len(oblig_manquants)} mod(s) obligatoire(s) "
                       f"({', '.join(c['libelle'] for c in oblig_manquants)}) et il reste "
                       f"{places} place(s) : rattraper ça coûterait plus cher que le profit espéré. "
                       "Vends-le tel quel à quelqu'un que ces mods intéressent, ou au vendeur. "
                       f"Pourquoi : pour la revente, chaque orb de rattrapage mange le profit. {PRIX_NOTE}")
            else:
                res = (score, "CONTINUER",
                       f"Craft de revente en cours, {cible_txt}. Il manque : "
                       + ", ".join(_libelle_cible(c)
                                   for c in oblig_manquants) + "."
                       + marche_a_suivre(item, piece, trouves, manquants)
                       + f"\n{PRIX_NOTE}")
        if meilleur is None or res[0] > meilleur[0]:
            meilleur = res
    return meilleur

def sert_au_build(item, piece):
    """L'item correspond-il à la pièce choisie du build de Sebastien ?"""
    data = json.loads((ICI / "bases.json").read_text(encoding="utf-8"))
    cfg = data["par_piece"].get(piece["id"], {})
    if cfg.get("classes"):
        # La classe d'item doit correspondre : une Two Hand Mace ou une
        # Dagger avec des dégâts physiques n'est pas son épée.
        return (item["classe"] in cfg["classes"]
                and (not cfg.get("bases") or item["base"] in cfg["bases"]))
    trouves, _ = analyser(item, piece)
    return any(c["obligatoire"] for c, _ in trouves)

def evaluer_unique(item):
    """Item Unique : recherché (gros prix), commun connu, ou à vérifier.
    Base de données : uniques.json. Aucun prix promis : le vrai prix se
    vérifie sur le site de trade officiel avant de vendre."""
    data = json.loads((ICI / "uniques.json").read_text(encoding="utf-8"))
    nom = item["nom"]
    for u in data["uniques_recherches"]:
        if nom == u["nom"]:
            palier = data["paliers"][u["palier"]]
            details = []
            for r in u["rolls_a_verifier"]:
                for ligne, ligne_en in zip(item["mods"],
                                           item.get("mods_en", item["mods"])):
                    m = re.search(r["motif"], ligne) or re.search(r["motif"], ligne_en)
                    if m:
                        details.append(f"{r['libelle']} : {ligne.strip()} "
                                       f"({r['bon_si']})")
                        break
            txt = (f"C'est un unique {palier}. Pourquoi il est recherché : "
                   f"{u['pourquoi']} ")
            if details:
                txt += "Rolls lus sur ta copie : " + " ; ".join(details) + ". "
            elif u["rolls_a_verifier"]:
                txt += ("Je n'ai pas pu lire les rolls qui comptent dans le texte "
                        "copié : regarde " + ", ".join(r["libelle"] for r in u["rolls_a_verifier"])
                        + ". ")
            if item.get("corrupted"):
                txt += ("Ta copie est Corrupted : ça peut augmenter ou baisser la "
                        "valeur selon la corruption, compare avec des copies Corrupted. ")
            if item.get("qualite", 0) >= 20:
                txt += f"Qualité {item['qualite']} % : petit bonus gratuit. "
            txt += (f"Avant de vendre : {u['verifier_avant_vendre']} "
                    "Ne le vends surtout pas au vendeur. " + PRIX_NOTE)
            return ("UNIQUE RECHERCHE", txt)
    for c in data["uniques_communs_connus"]:
        if nom == c["nom"]:
            return ("UNIQUE COMMUN",
                    f"Unique commun : {c['pourquoi']} Tu peux le vendre pour "
                    "quelques Exalted Orbs si tu veux prendre le temps, le vendre "
                    "au vendeur, ou le disenchanter (1 Chance Shard). Pourquoi : "
                    "il y en a des milliers en vente, personne ne paie cher pour ça.")
    return ("UNIQUE A VERIFIER",
            f"« {nom_affiche_item(item)} » n'est pas dans la liste des uniques recherchés "
            f"(vérifiée le {data['date_verification']}), mais il y a plus de 500 "
            "uniques dans le jeu : absent de la liste ne veut pas dire sans valeur. "
            "Vérifie son prix une fois sur le site de trade officiel avant de le "
            "vendre au vendeur ou de le disenchanter. Pourquoi : un unique recherché "
            "vendu au vendeur, c'est des Divine Orbs perdus pour rien.")


def evaluer_complet(item, piece):
    """Verdict final : Unique d'abord, sinon priorité au build, sinon revente."""
    if item["rarete"] == "Unique":
        return evaluer_unique(item)
    verdict, raison = evaluer(item, piece)
    revente = evaluer_revente(item)
    if sert_au_build(item, piece) and verdict in ("REUSSI", "CONTINUER", "GARDER POUR CRAFT"):
        if revente and revente[1] in ("CRAFTER POUR REVENDRE", "CONTINUER", "REUSSI"):
            raison += (" Note : cet item servirait aussi à la revente, mais priorité "
                       "à ton build — garde-le pour toi d'abord.")
        return verdict, raison
    if revente and (not sert_au_build(item, piece)
                    or verdict in ("VENDRE", "VENDRE AU VENDEUR")):
        return revente[1], revente[2]
    return verdict, raison

def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    texte = Path(sys.argv[1]).read_text(encoding="utf-8")
    build, piece = charger_piece(sys.argv[2])
    item = parser_item(texte)
    verdict, raison = evaluer_complet(item, piece)
    print(f"Build : {build['nom']}")
    print(f"Pièce cible : {piece['slot']} — {piece['base']}")
    print(f"Item : {identification_item(item, avec_mods=True)} "
          f"({len(item['mods'])} mods lus)")
    for m, m_en in zip(item["mods"], item.get("mods_en", item["mods"])):
        print(f"  - {ligne_mod_affichee(m, m_en, item.get('langue'))}")
    print(f"\nVERDICT : {verdict}")
    print(raison)

if __name__ == "__main__":
    main()
