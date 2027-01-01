#!/usr/bin/env python3
"""Prix de vente réel, connecté au site officiel de trade PoE2 (MK10).

MK10 (30 décembre 2026) : en essayant MK8 puis MK9, Sebastien a
vérifié plusieurs items d'affilée. L'indicateur a affiché « Hors
ligne (PoE Trade) » et le panneau « trop de demandes... réessaie
dans environ 297 secondes » : il a cru l'application déconnectée.
C'était la limite API (429 : 5 recherches/10 s, 15/60 s, 30/300 s),
atteinte parce que chaque item pouvait lancer plusieurs recherches
espacées de seulement 6 s (50/300 s en régime soutenu, au-dessus
de 30/300 s), dans des threads séparés. MK10 : un seul travailleur,
une file d'attente de vérification (vidage de sacoche : l'item lu
part en file, Sebastien le met de côté dans son stash et continue),
un limiteur à jetons (rafale de 4, puis 1 recherche toutes les
12 s, donc au plus 29 recherches
sur les premiers 300 s rafale comprise, puis 25/300 s, sous les trois limites), cache avant
toute recherche, rafraîchissement seulement si le quota le permet,
et en cas de 429 quand même : « Limite PoE Trade atteinte, reprise
dans X min Y s » avec compte à rebours et reprise automatique dans
l'ordre. « Hors ligne » est réservé à une vraie absence de
connexion.
MK10, étude Awakened PoE Trade / Exiled Exchange 2 (30 décembre
2026, idées reprises, aucun code ni donnée copié ; licences MIT,
attribution dans SOURCES.md) : limites dynamiques lues dans les
en-têtes x-rate-limit de chaque réponse de recherche, compteurs
ajustés en continu avec marge de latence, pseudo-mods en totaux
dans la recherche étroite, et seuls les mods forts filtrés (tier
1-2 quand le tier est connu), bornes abaissées de 10 %, jamais le
roll exact.

MK6 (30 décembre 2026) : Sebastien teste MK5, « Ça ne fonctionne
pas ». Capture à l'appui : item « Vêtement arcanique Denté de
l'Ours polaire » (Magic, ilvl 78), panneau Prix en rouge « Prix
inconnu : 12332 annonce(s) trouvée(s) pour Body Armours Magic,
mais aucun prix comparable propre ». Causes : base FR non traduite
(Arcane Raiment absent de moteur.py) -> repli catégorie entière ;
mods non reconnus (Thorns, résistance en fourchette) -> aucun
filtre ; et les 20 annonces les moins chères d'une catégorie
entière sont toutes à 1 Orb of Augmentation, devise que MK5
jetait. Corrections : recherche étroite d'abord (base + mods),
élargissement par étapes seulement si trop peu de résultats,
niveau d'élargissement dit dans le panneau, et TOUTES les devises
affichées telles qu'annoncées — s'il existe des annonces, le
panneau montre les moins chères, jamais un renvoi au navigateur.

MK5 (30 décembre 2026) : retour de Sebastien, mot pour mot :
  « Ok, quand je fais voir les prix, ça m'envoie sur PoE direct.
    Il y a pas moyen de faire comme l'autre application là de trade
    là qui donne les prix directement sur l'application? »
Donc les annonces détaillées (prix, vendeur, mods clés) remontent
maintenant jusqu'au panneau Prix DANS l'overlay, comme Awakened
PoE Trade. Le navigateur n'est plus qu'un petit repli secondaire.

Demandes de Sebastien (29 décembre 2026, 23 h 55-23 h 58) :
  « Verdict vendre. Ça veut dire qu'il veut que je vende à d'autres
    joueurs. Mais il me donne pas le montant. Combien ça coûte?
    Combien je peux le vendre? »
  « Faut que ça soit connecté avec POE Trade tout le temps. En
    permanence. »
  « Si l'application se rend compte que j'ai un super bon item mais
    qui peut se vendre beaucoup plus cher si je le craft, il faut
    qu'il me dise qu'est-ce qu'il faut que je fasse. »

Comment ça marche, honnêtement :
  - Lecture seule sur l'API publique du site officiel
    (pathofexile.com/api/trade2) : recherche d'annonces comparables
    EN LIGNE dans la league choisie, puis lecture des prix affichés.
    Aucune action en jeu, aucun trade automatisé, rien n'est acheté
    ni mis en vente par l'application. Sebastien clique lui-même.
  - Unique : recherche par nom anglais. Item blanc : par base +
    item level. Rare/Magic : par catégorie + les mods clés reconnus,
    avec un minimum prudent (90 % de la valeur de l'item, jamais le roll exact), pour
    trouver de vrais comparables plutôt que des items parfaits.
  - Anti price-fixing : les devises farfelues (ex. 99 Waystones pour
    un Headhunter, vu pour vrai le 30 décembre 2026) sont ignorées,
    et les prix très en dessous du groupe suivant sont écartés.
  - Conversion Divine/Chaos/Regal -> Exalted : le taux vient des
    annonces réelles de ces orbs (recherche par type, prix par unité,
    médiane), mis en cache 15 minutes. L'échange officiel (exchange)
    demande une connexion au compte (401 sans), on ne l'utilise pas.
  - Jamais de prix inventé : pas de comparable, pas d'Internet ou
    limite atteinte (429) = message clair au lieu d'un chiffre.
  - Requêtes seulement quand Sebastien lit un item, plus un léger
    contrôle de connexion (liste des leagues) toutes les 60 s et le
    rafraîchissement du prix affiché toutes les 3 minutes, ce
    dernier seulement si la file est vide et le quota disponible.
    Cache local de 3 minutes par recherche, consulté avant toute
    recherche, pour ne pas spammer l'API.
  - Bibliothèque standard seulement (http.client) : rien à installer.
    Une seule connexion réutilisée (search + fetch), gzip, en-tête
    User-Agent honnête qui dit ce que c'est.

Testé pour vrai depuis la machine de développement le 30 décembre
2026 (voir PLAN.md, section MK4) : Headhunter 282-335 Divine Orbs
(6 annonces, 2 fausses à 99 Waystones écartées), bottes rares
30 % movement speed + Life à 1 Exalted Orb, Divine Orb ~34-36
Exalted, Chaos Orb ~28-30 Exalted.
"""
import gzip
import http.client
import json
import os
import re
import ssl
import threading
import time
import urllib.parse

HOTE = "www.pathofexile.com"
USER_AGENT = "poe2-craft-overlay/1.0 (outil personnel de Sebastien, lecture seule)"
TIMEOUT = 15
CACHE_PRIX_SECONDES = 180        # 3 minutes par recherche
CACHE_TAUX_SECONDES = 900        # 15 minutes pour les taux de change

# MK10, rythme des recherches. Limites API lues dans les en-têtes
# le 30 décembre 2026 : 5 recherches/10 s, 15/60 s, 30/300 s.
# Limiteur à jetons : rafale courte de 4 recherches au départ
# (premier item : recherche + taux), puis un jeton toutes les
# 12 s. Au plus 29 recherches sur les premiers 300 s rafale
# comprise, puis 25/300 s en régime soutenu, 9/60 s,
# 4/10 s au pire : sous les trois limites, avec marge pour les
# recherches faites par un autre outil sur la même connexion.
RAFALE_RECHERCHES = 4
RECHARGE_RECHERCHE_SECONDES = 12.0
# Étude Awakened/Exiled (MK10) : les limites réelles sont lues dans
# les en-têtes x-rate-limit de chaque réponse de recherche et les
# compteurs ajustés en continu. Le limiteur à jetons ci-dessus reste
# le plafond prudent ; les en-têtes ne peuvent que ralentir encore
# (ex. un autre outil a consommé du quota sur la même connexion).
# Marge de latence : une recherche compte encore LATENCE_API_SECONDES
# après la fin de sa fenêtre, le temps que le serveur et nous soyons
# d'accord sur l'heure. Réserve : on garde toujours 1 recherche de
# marge sous chaque limite lue (si la limite le permet).
LATENCE_API_SECONDES = 1.0
RESERVE_LIMITE_API = 1
ABAISSMENT_BORNE = 0.10          # bornes de filtre : -10 %, jamais exact
FILE_VERIFICATION_MAX = 12       # items actifs max dans la file
RESULTATS_FILE_MAX = 8           # résultats prêts gardés à l'écran

# Devises convertibles en Exalted pour le prix suggéré (taux depuis
# les annonces réelles de ces orbs).
DEVISES = {"exalted": "Exalted Orbs", "divine": "Divine Orbs",
           "chaos": "Chaos Orbs", "regal": "Regal Orbs"}
ORB_PAR_DEVISE = {"divine": "Divine Orb", "chaos": "Chaos Orb",
                  "regal": "Regal Orb"}

# MK6 : noms affichés de TOUTES les devises courantes. Une annonce
# dans une devise sans taux connu s'affiche quand même, telle
# qu'annoncée (ex. 1 Orb of Augmentation, le prix réel des items
# Magic ordinaires) au lieu d'être jetée. Seules les devises
# manifestement farfelues pour un gros item (Waystones...) sont
# écartées du prix suggéré comme price-fixing, et même là, si ça
# vide le panneau, on montre les annonces brutes.
NOMS_DEVISES = dict(DEVISES, **{
    "aug": "Orbs of Augmentation",
    "transmute": "Orbs of Transmutation",
    "alch": "Orbs of Alchemy",
    "chance": "Orbs of Chance",
    "vaal": "Vaal Orbs",
    "annul": "Orbs of Annulment",
    "greater-exalted": "Greater Exalted Orbs",
    "perfect-exalted": "Perfect Exalted Orbs",
    "greater-chaos": "Greater Chaos Orbs",
    "perfect-chaos": "Perfect Chaos Orbs",
    "greater-regal": "Greater Regal Orbs",
    "perfect-regal": "Perfect Regal Orbs",
    "greater-aug": "Greater Orbs of Augmentation",
    "perfect-aug": "Perfect Orbs of Augmentation",
    "greater-transmute": "Greater Orbs of Transmutation",
    "perfect-transmute": "Perfect Orbs of Transmutation",
    "fracturing": "Fracturing Orbs",
    "artificers": "Artificer's Orbs",
    "gemcutters": "Gemcutter's Prisms",
    "glassblowers": "Glassblower's Baubles",
    "scrap": "Armourer's Scraps",
    "whetstone": "Blacksmith's Whetstones",
    "mirror": "Mirrors of Kalandra",
    "hinekoras-lock": "Hinekora's Locks",
})


def nom_devise(devise):
    if devise in NOMS_DEVISES:
        return NOMS_DEVISES[devise]
    if devise.startswith("waystone"):
        return "Waystones"
    return devise.replace("-", " ").title()


def formater_duree(secondes):
    """Durée lisible pour le compte à rebours : « 4 min 57 s »."""
    total = max(0, int(round(secondes)))
    minutes, reste = divmod(total, 60)
    if minutes:
        return f"{minutes} min {reste:02d} s"
    return f"{reste} s"


class PrixErreur(Exception):
    """genre : hors-ligne | limite | http | reponse.

    Pour « limite » (429), `secondes` et `bloque_jusqua` disent
    quand la reprise automatique peut repartir : ce n'est pas une
    déconnexion, et l'interface ne doit jamais l'afficher comme
    « Hors ligne » (panne MK9 rapportée par Sebastien)."""
    def __init__(self, genre, message, secondes=None, bloque_jusqua=None):
        super().__init__(message)
        self.genre = genre
        self.message = message
        self.secondes = secondes
        self.bloque_jusqua = bloque_jusqua


class LimiteurRecherches:
    """Jetons de recherche PoE Trade (MK10), testable sans réseau.

    Capacité RAFALE_RECHERCHES, recharge d'un jeton toutes les
    RECHARGE_RECHERCHE_SECONDES. `attendre()` bloque le fil
    travailleur (jamais la fenêtre) jusqu'à ce qu'une recherche
    soit permise, puis consomme le jeton. Horloge et sommeil sont
    injectables pour simuler le rythme localement, sans marteler
    la vraie API."""

    def __init__(self, capacite=RAFALE_RECHERCHES,
                 recharge=RECHARGE_RECHERCHE_SECONDES,
                 horloge=time.monotonic, sommeil=time.sleep):
        self.capacite = float(capacite)
        self.recharge = float(recharge)
        self._horloge = horloge
        self._sommeil = sommeil
        self._jetons = float(capacite)
        self._dernier = horloge()
        self._verrou = threading.Lock()
        self.recherches = 0          # compteur, pour les tests
        self._historique = []        # instants des recherches envoyées
        self._regles_serveur = []    # limites lues dans les en-têtes

    def _recharger(self, maintenant):
        ecoule = max(0.0, maintenant - self._dernier)
        self._jetons = min(self.capacite,
                           self._jetons + ecoule / self.recharge)
        self._dernier = maintenant

    def _delai_jeton(self, maintenant):
        self._recharger(maintenant)
        if self._jetons >= 1.0:
            return 0.0
        return (1.0 - self._jetons) * self.recharge

    def _delai_serveur(self, maintenant):
        """Attente imposée par les limites lues dans les en-têtes.

        Pour chaque fenêtre (max, période) : le compte effectif est
        le plus grand du compte local et du compte dit par le
        serveur à la dernière réponse (un autre outil sur la même
        connexion compte aussi). On garde RESERVE_LIMITE_API de
        marge et LATENCE_API_SECONDES après chaque fenêtre. Le
        compte serveur est supposé plein jusqu'à la fin de sa
        période depuis la réponse : prudent, jamais agressif."""
        attente = 0.0
        for regle in self._regles_serveur:
            maximum, periode = regle["max"], regle["periode"]
            seuil = maximum - (RESERVE_LIMITE_API if maximum > 2 else 0)
            if seuil <= 0:
                continue
            fenetre = periode + LATENCE_API_SECONDES
            locales = [t for t in self._historique
                       if maintenant - t < fenetre]
            serveur = (regle["actuel"]
                       if maintenant - regle["recu_a"] < fenetre else 0)
            if max(len(locales), serveur) < seuil:
                continue
            if len(locales) >= seuil:
                attente = max(attente,
                              locales[-seuil] + fenetre - maintenant)
            if serveur >= seuil:
                attente = max(attente,
                              regle["recu_a"] + fenetre - maintenant)
        return max(0.0, attente)

    def delai(self):
        """Secondes avant la prochaine recherche permise (0 = libre).

        Le plus grand du délai du limiteur à jetons et du délai
        imposé par les limites dynamiques du serveur."""
        with self._verrou:
            maintenant = self._horloge()
            return max(self._delai_jeton(maintenant),
                       self._delai_serveur(maintenant))

    def enregistrer_reponse(self, entetes, appliquer=True):
        """Lit les en-têtes x-rate-limit d'une réponse de recherche.

        Format serveur : x-rate-limit-<règle> = « max:période:
        restriction, ... » et x-rate-limit-<règle>-state =
        « actuel:période:restriction active, ... ». Retourne les
        secondes de restriction active annoncées (0 si aucune) ;
        le client en fait un compte à rebours honnête. En-têtes
        absents ou illisibles : on garde les règles connues, le
        limiteur à jetons continue de protéger."""
        if not entetes:
            return 0.0
        basses = {str(k).lower(): str(v) for k, v in entetes.items()}
        regles, restriction = [], 0.0
        for nom, valeur in basses.items():
            if (not nom.startswith("x-rate-limit-")
                    or nom.endswith("-state")
                    or nom in ("x-rate-limit-policy",
                               "x-rate-limit-rules")):
                continue
            etat = basses.get(nom + "-state", "")
            actuels = {}
            for morceau in etat.split(","):
                champs = morceau.strip().split(":")
                if len(champs) >= 2:
                    try:
                        actuels[int(champs[1])] = (
                            int(champs[0]),
                            int(champs[2]) if len(champs) > 2 else 0)
                    except ValueError:
                        continue
            for morceau in valeur.split(","):
                champs = morceau.strip().split(":")
                if len(champs) < 2:
                    continue
                try:
                    maximum, periode = int(champs[0]), int(champs[1])
                except ValueError:
                    continue
                actuel, active = actuels.get(periode, (0, 0))
                restriction = max(restriction, float(active))
                regles.append({"max": maximum, "periode": periode,
                               "actuel": actuel,
                               "recu_a": self._horloge()})
        if regles and appliquer:
            with self._verrou:
                self._regles_serveur = regles
        return restriction

    def regles_serveur(self):
        """Limites dynamiques connues, pour les tests et le rapport."""
        with self._verrou:
            return [dict(r) for r in self._regles_serveur]

    def attendre(self):
        """Attend le droit de chercher et le consomme.

        Jeton du limiteur prudent ET feu vert des limites
        dynamiques du serveur. Retourne l'attente subie."""
        attente_totale = 0.0
        while True:
            with self._verrou:
                maintenant = self._horloge()
                attente = max(self._delai_jeton(maintenant),
                              self._delai_serveur(maintenant))
                if attente <= 0:
                    self._jetons -= 1.0
                    self.recherches += 1
                    self._historique.append(maintenant)
                    # Ne garder que ce qui peut encore compter.
                    self._historique = [
                        t for t in self._historique
                        if maintenant - t < 3600]
                    return attente_totale
            self._sommeil(attente)
            attente_totale += attente


class FileVerification:
    """File d'attente de vérification des prix (MK10).

    Idée de Sebastien, vidage de sacoche : il lit ses items un
    après l'autre, chaque item part en file, il le met de côté
    dans son stash et continue ; un seul travailleur vérifie en
    arrière-plan au rythme permis et les résultats s'affichent
    quand ils arrivent, sans le bloquer item par item.

    Une tâche = un dict libre (item, potentiel, verdict, phase...)
    identifié par `cle`. Doublons fusionnés (même cle en attente,
    en cours ou prête : pas de deuxième recherche). File bornée.
    Priorités : nouvel item lu > complément (prix une fois fini,
    matériaux) > rafraîchissement. En limite API, la tâche bloquée
    repart la première à la fin du compte à rebours, puis la file
    continue dans l'ordre ; aucun réessai agressif."""

    def __init__(self, maximum=FILE_VERIFICATION_MAX,
                 resultats_max=RESULTATS_FILE_MAX, horloge=time.time):
        self.maximum = maximum
        self.resultats_max = resultats_max
        self._horloge = horloge
        self._taches = []
        self._condition = threading.Condition()
        self._sequence = 0

    # --- lecture d'état (fil fenêtre) ---
    def instantane(self):
        """Copie superficielle des tâches, pour l'affichage."""
        with self._condition:
            return [dict(t) for t in self._taches]

    def tache(self, cle):
        with self._condition:
            for t in self._taches:
                if t["cle"] == cle:
                    return dict(t)
            return None

    def nb_actives(self):
        with self._condition:
            return sum(1 for t in self._taches
                       if t["statut"] != "pret")

    def a_du_travail(self):
        return self.nb_actives() > 0

    def position(self, cle):
        """Position 1-based parmi les tâches en attente, ou None."""
        with self._condition:
            attente = [t for t in self._taches
                       if t["statut"] == "en_attente"]
            attente.sort(key=lambda t: (-t["priorite"], t["sequence"]))
            for i, t in enumerate(attente, 1):
                if t["cle"] == cle:
                    return i
            return None

    # --- ajout (fil fenêtre) ---
    def ajouter(self, cle, donnees, priorite=2, forcer=False):
        """Ajoute ou fusionne. Retourne (tâche, créée, pleine).

        Doublon en attente/en cours : fusionné, position gardée.
        Doublon déjà prêt : rendu tel quel (résultat immédiat),
        sauf `forcer` (rafraîchissement) qui le remet en file.
        File pleine : (None, False, True), rien n'est perdu en
        silence, l'interface le dit."""
        with self._condition:
            for t in self._taches:
                if t["cle"] != cle:
                    continue
                if t["statut"] == "pret" and not forcer:
                    return dict(t), False, False
                if t["statut"] == "pret":
                    t.update(donnees)
                    t.update(statut="en_attente", priorite=priorite,
                             bloque_jusqua=0.0, resultat=None,
                             resume=None, url=None)
                    self._sequence += 1
                    t["sequence"] = self._sequence
                else:
                    # Fusion : les données fraîches (verdict, potentiel)
                    # remplacent, la place dans la file ne bouge pas.
                    statut, sequence = t["statut"], t["sequence"]
                    t.update(donnees)
                    t["statut"], t["sequence"] = statut, sequence
                    t["priorite"] = max(t["priorite"], priorite)
                self._condition.notify_all()
                return dict(t), False, False
            if self.nb_actives() >= self.maximum:
                return None, False, True
            self._sequence += 1
            tache = dict(donnees, cle=cle, statut="en_attente",
                         priorite=priorite, sequence=self._sequence,
                         bloque_jusqua=0.0, resultat=None, resume=None,
                         url=None, tentatives=0)
            self._taches.append(tache)
            self._condition.notify_all()
            return dict(tache), True, False

    def retirer(self, cle):
        """Retire une tâche en attente (ex. rafraîchissement périmé)."""
        with self._condition:
            avant = len(self._taches)
            self._taches = [t for t in self._taches
                            if not (t["cle"] == cle
                                    and t["statut"] == "en_attente")]
            if len(self._taches) != avant:
                self._condition.notify_all()
                return True
            return False

    # --- travailleur (un seul fil) ---
    def prendre(self):
        """Bloque jusqu'à la prochaine tâche à traiter, la marque
        en cours et la retourne. En limite API, attend la fin du
        compte à rebours et rend d'abord la tâche bloquée."""
        with self._condition:
            while True:
                maintenant = self._horloge()
                bloquees = [t for t in self._taches
                            if t["statut"] == "en_attente"
                            and t["bloque_jusqua"] > maintenant]
                if bloquees:
                    # Limite en cours : aucune recherche ne part,
                    # on dort jusqu'à la reprise, puis la tâche
                    # bloquée (la plus ancienne) repart la première.
                    reprise = min(t["bloque_jusqua"] for t in bloquees)
                    self._condition.wait(
                        timeout=max(0.05, reprise - maintenant))
                    continue
                pretes = [t for t in self._taches
                          if t["statut"] == "en_attente"]
                if pretes:
                    # Une tâche qui a déjà subi la limite passe
                    # avant les autres : la file garde son ordre.
                    pretes.sort(key=lambda t: (
                        0 if t["tentatives"] else 1,
                        -t["priorite"], t["sequence"]))
                    tache = pretes[0]
                    tache["statut"] = "en_cours"
                    tache["bloque_jusqua"] = 0.0
                    return dict(tache)
                self._condition.wait()

    def terminer(self, cle, resultat=None, resume=None, url=None,
                 bloque_jusqua=0.0, reessayer=False):
        """Clôt une tâche, ou la remet en file après une limite.

        `reessayer` + `bloque_jusqua` : la tâche repartira toute
        seule à la fin du compte à rebours, en tête de file."""
        with self._condition:
            for t in self._taches:
                if t["cle"] != cle:
                    continue
                if reessayer:
                    t.update(statut="en_attente",
                             bloque_jusqua=bloque_jusqua,
                             resultat=resultat, resume=resume,
                             url=url or t.get("url"))
                    t["tentatives"] += 1
                else:
                    t.update(statut="pret", bloque_jusqua=0.0,
                             resultat=resultat, resume=resume,
                             url=url or t.get("url"))
                    self._trim_resultats()
                self._condition.notify_all()
                return dict(t)
            return None

    def maj_resultat(self, cle, resultat, resume=None, url=None):
        """Résultat partiel (prix tel quel avant le complément)."""
        with self._condition:
            for t in self._taches:
                if t["cle"] == cle:
                    t["resultat"] = resultat
                    if resume is not None:
                        t["resume"] = resume
                    if url:
                        t["url"] = url
                    self._condition.notify_all()
                    return dict(t)
            return None

    def _trim_resultats(self):
        prets = [t for t in self._taches if t["statut"] == "pret"]
        surplus = len(prets) - self.resultats_max
        if surplus > 0:
            a_retirer = {id(t) for t in prets[:surplus]}
            self._taches = [t for t in self._taches
                            if id(t) not in a_retirer]


class ClientTrade:
    """Client API trade2, une connexion réutilisée, verrouillé (threads).

    MK10 : toutes les recherches passent par LimiteurRecherches
    (rafale de 4, puis 1 toutes les 12 s) et par le verrou, donc
    jamais plus d'une recherche à la fois, même si plusieurs fils
    demandent. Horloges et sommeil injectables pour les tests."""

    def __init__(self, league, horloge=time.time,
                 horloge_mono=time.monotonic, sommeil=time.sleep):
        self.league = league
        self._conn = None
        self._verrou = threading.Lock()
        self._horloge = horloge
        self._sommeil = sommeil
        self.limiteur = LimiteurRecherches(horloge=horloge_mono,
                                           sommeil=sommeil)
        self.dernier_succes = 0.0      # horodatage du dernier appel OK
        self.bloque_jusqua = 0.0       # après un 429 : reprise à cette heure
        self.derniere_recherche = 0.0

    def reste_limite(self):
        """Secondes restantes de limite API (0 = pas de limite)."""
        return max(0.0, self.bloque_jusqua - self._horloge())

    def etat_connexion(self):
        """« limite » | « connecte » | « inconnu », sans réseau.

        Une limite 429 n'est pas une déconnexion : l'indicateur
        doit le dire avec le compte à rebours (MK10)."""
        if self.reste_limite() > 0:
            return "limite"
        if self._horloge() - self.dernier_succes < 55:
            return "connecte"
        return "inconnu"

    def _erreur_limite(self):
        reste = self.reste_limite()
        return PrixErreur(
            "limite",
            "limite PoE Trade atteinte : reprise automatique dans "
            + formater_duree(reste),
            secondes=reste, bloque_jusqua=self.bloque_jusqua)

    # --- connexion (proxy d'environnement respecté, sinon direct) ---
    def _connexion(self):
        if self._conn is not None:
            return self._conn
        contexte = ssl.create_default_context()
        proxy = (os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY")
                 or os.environ.get("all_proxy") or "")
        if proxy:
            p = urllib.parse.urlparse(proxy)
            conn = http.client.HTTPSConnection(p.hostname, p.port or 3128,
                                               context=contexte, timeout=TIMEOUT)
            conn.set_tunnel(HOTE, 443)
        else:
            conn = http.client.HTTPSConnection(HOTE, 443, context=contexte,
                                               timeout=TIMEOUT)
        self._conn = conn
        return conn

    def _fermer(self):
        try:
            if self._conn is not None:
                self._conn.close()
        except Exception:
            pass
        self._conn = None

    def _requete(self, methode, chemin, donnees=None):
        corps = json.dumps(donnees).encode("utf-8") if donnees is not None else None
        entetes = {"User-Agent": USER_AGENT, "Accept": "application/json",
                   "Accept-Encoding": "gzip", "Content-Type": "application/json"}
        derniere = None
        for essai in range(2):          # 1 réessai après reconnexion
            try:
                conn = self._connexion()
                conn.request(methode, chemin, body=corps, headers=entetes)
                reponse = conn.getresponse()
                brut = reponse.read()
                # MK10, étude Awakened/Exiled : limites dynamiques
                # lues dans les en-têtes x-rate-limit de chaque
                # réponse. Les règles d'une réponse de recherche
                # ajustent le limiteur ; une restriction active
                # annoncée par le serveur devient un compte à
                # rebours honnête, avec marge de latence.
                try:
                    entetes_reponse = dict(reponse.getheaders())
                except Exception:
                    entetes_reponse = {}
                restriction = self.limiteur.enregistrer_reponse(
                    entetes_reponse,
                    appliquer=chemin.startswith("/api/trade2/search/"))
                if restriction > 0 and reponse.status != 429:
                    self.bloque_jusqua = max(
                        self.bloque_jusqua,
                        self._horloge() + restriction
                        + LATENCE_API_SECONDES)
                if reponse.getheader("Content-Encoding") == "gzip" and brut:
                    brut = gzip.decompress(brut)
                if reponse.status == 429:
                    # Limite API, pas une déconnexion (MK10) : on
                    # retient l'heure de reprise dite par le serveur
                    # et on ne réessaie pas avant. Retry-After peut
                    # être un nombre de secondes ou une date HTTP.
                    attente = reponse.getheader("Retry-After") or "60"
                    try:
                        secondes = float(attente)
                    except ValueError:
                        secondes = 60.0
                        try:
                            from email.utils import parsedate_to_datetime
                            quand = parsedate_to_datetime(attente)
                            if quand is not None:
                                secondes = quand.timestamp() - self._horloge()
                        except Exception:
                            pass
                    secondes = max(1.0, secondes,
                                   restriction + LATENCE_API_SECONDES)
                    self.bloque_jusqua = self._horloge() + secondes
                    raise self._erreur_limite()
                if reponse.status >= 400:
                    raise PrixErreur("http", f"PoE Trade a répondu "
                                     f"{reponse.status}")
                self.dernier_succes = self._horloge()
                return json.loads(brut.decode("utf-8"))
            except PrixErreur:
                raise
            except (OSError, http.client.HTTPException, ValueError) as e:
                derniere = e
                self._fermer()          # connexion morte : on rouvre
                if essai == 0:
                    self._sommeil(0.5)
        raise PrixErreur("hors-ligne",
                         f"pas de connexion à PoE Trade ({derniere})")

    def verifier_connexion(self):
        """État pour l'indicateur : « connecte » | « limite » |
        « hors-ligne ». Léger (liste des leagues), réutilise les
        appels récents, et ne vole jamais le tour d'une recherche :
        si le verrou est pris, on rend l'état connu sans réseau.
        MK10 : un 429 rend « limite », jamais « hors-ligne »."""
        etat = self.etat_connexion()
        if etat != "inconnu":
            return etat
        if not self._verrou.acquire(blocking=False):
            return "connecte" if self.dernier_succes else "inconnu"
        try:
            self._requete("GET", "/api/trade2/data/leagues")
            return "connecte"
        except PrixErreur as e:
            return "limite" if e.genre == "limite" else "hors-ligne"
        finally:
            self._verrou.release()

    def rechercher(self, requete):
        """POST search + GET fetch des 20 premières annonces.
        Retourne (search_id, total, [annonces]).

        MK10 : une seule recherche à la fois (verrou), rythme du
        limiteur à jetons, et en limite API on lève tout de suite
        sans toucher au réseau jusqu'à l'heure de reprise."""
        if self.reste_limite() > 0:
            raise self._erreur_limite()
        league = urllib.parse.quote(self.league)
        with self._verrou:
            if self.reste_limite() > 0:
                raise self._erreur_limite()
            self.limiteur.attendre()
            if self.reste_limite() > 0:
                raise self._erreur_limite()
            self.derniere_recherche = self._horloge()
            resultat = self._requete(
                "POST", f"/api/trade2/search/poe2/{league}",
                {"query": requete, "sort": {"price": "asc"}})
            ids = resultat.get("result") or []
            total = resultat.get("total", len(ids))
            search_id = resultat.get("id", "")
            if not ids:
                return search_id, total, []
            # 20 annonces (2 fetch de 10, le maximum par appel) :
            # le panneau Prix MK5 montre les ~10 moins chères propres,
            # même après écart des fausses annonces.
            annonces = []
            for debut in range(0, min(len(ids), 20), 10):
                fetch = self._requete(
                    "GET", "/api/trade2/fetch/"
                    + ",".join(ids[debut:debut + 10])
                    + "?query=" + urllib.parse.quote(search_id)
                    + "&realm=poe2")
                annonces += [r for r in (fetch.get("result") or []) if r]
            return search_id, total, annonces

    def url_recherche(self, search_id=""):
        base = (f"https://www.pathofexile.com/trade2/search/poe2/"
                f"{urllib.parse.quote(self.league)}")
        return f"{base}/{search_id}" if search_id else base


# ---------- Taux de change, depuis les annonces réelles ----------
_taux_cache = {"quand": 0.0, "valeurs": {"exalted": 1.0}}


def _mediane(valeurs):
    v = sorted(valeurs)
    n = len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2


def _nettoyer_prix(prix):
    """Écarte le price-fixing : prix très en dessous du groupe suivant.
    Retourne (prix_gardés, nb_écartés)."""
    prix = sorted(prix)
    ecartes = 0
    while len(prix) >= 4 and ecartes < 3:
        # MK6 : seuil abaissé (0,4 -> 0,3 de la 4e annonce). À 0,4,
        # les vraies annonces pas chères d'un item Magic ordinaire
        # (1 Regal, 15-20 Exalted) étaient écartées comme fausses et
        # le prix suggéré gonflait (cas Sebastien, 30 déc. 2026).
        reference = prix[2]
        if prix[0] < 0.3 * reference:
            prix.pop(0)
            ecartes += 1
        else:
            break
    return prix, ecartes


def taux_change(client, devises=None, forcer=False):
    """1 Divine/Chaos/Regal = combien d'Exalted, d'après les annonces
    réelles de ces orbs (prix par unité, médiane des annonces propres).
    Cache 15 min. En cas d'échec, garde les anciens taux connus."""
    if (not forcer and time.time() - _taux_cache["quand"] < CACHE_TAUX_SECONDES
            and len(_taux_cache["valeurs"]) > 1):
        return dict(_taux_cache["valeurs"])
    valeurs = {"exalted": 1.0}
    connues = _taux_cache["valeurs"]
    if devises is not None:
        # Seulement les devises présentes dans les annonces (+ divine
        # pour l'affichage des gros montants) : moins de requêtes.
        a_chercher = {d: o for d, o in ORB_PAR_DEVISE.items()
                      if d in devises or d == "divine"}
        if (time.time() - _taux_cache["quand"] < CACHE_TAUX_SECONDES
                and all(d in connues for d in a_chercher)):
            return dict(connues)
    else:
        a_chercher = ORB_PAR_DEVISE
    for devise, orb in a_chercher.items():
        try:
            _sid, _total, annonces = client.rechercher(
                {"status": {"option": "online"}, "type": orb})
            unitaires = []
            for a in annonces:
                prix = (a.get("listing") or {}).get("price") or {}
                if prix.get("currency") != "exalted":
                    continue
                # MK31 : sur trade2, le montant d'une annonce de
                # currency/matériau empilable est le prix PAR UNITÉ,
                # pas le prix de la pile (vérifié le 1er janvier
                # 2027 : Orb of Extraction à 1 Divine en piles de
                # 1, 2 et 3). Diviser par stackSize donnait des taux
                # faux (Divine à 80 Exalted, Orb of Extraction à
                # 33 Exalted au lieu d'environ 1-2 Divine).
                if prix.get("amount"):
                    unitaires.append(prix["amount"])
            propres, _e = _nettoyer_prix(unitaires)
            if propres:
                valeurs[devise] = _mediane(propres[:6])
        except PrixErreur as e:
            # MK10 : en limite ou hors ligne, inutile d'essayer les
            # autres devises, elles échoueront pareil. Les taux
            # déjà connus restent utilisables, les autres seront
            # dits inconnus au lieu d'être inventés.
            if e.genre in ("limite", "hors-ligne"):
                break
    fusion = dict(_taux_cache["valeurs"])
    fusion.update(valeurs)
    if len(valeurs) > 1:
        _taux_cache.update(quand=time.time(), valeurs=dict(fusion))
    return fusion


def formater_montant(exalted, taux):
    """Montant lisible : Divine si c'est gros, sinon Exalted/Chaos."""
    if exalted is None:
        return "?"
    div = taux.get("divine")
    if div and exalted >= div * 0.8:
        return f"{exalted / div:.1f}".replace(".0", "") + " Divine Orbs"
    if exalted >= 1:
        v = f"{exalted:.0f}" if exalted >= 10 else f"{exalted:.1f}".replace(".0", "")
        return f"{v} Exalted Orbs"
    regal = taux.get("regal")
    if regal:
        return f"{exalted / regal:.1f}".replace(".0", "") + " Regal Orbs"
    return f"{exalted:.2f} Exalted Orbs"


# ---------- Reconnaissance des mods clés -> filtres trade ----------
# (motif sur le mod anglais, id stat trade2, facteur minimum prudent)
# IDs vérifiés le 30 décembre 2026 sur /api/trade2/data/stats.
MODS_CLES = [
    (r"\+(\d+) to Level of all Melee Skills", "explicit.stat_9187492", 1.0),
    (r"\+(\d+) to Level of all Minion Skills", "explicit.stat_2162097452", 1.0),
    (r"\+(\d+) to Level of all Chaos Spell Skills", "explicit.stat_4226189338", 1.0),
    (r"\+(\d+) to Level of all Spell Skills", "explicit.stat_124131830", 1.0),
    (r"\+(\d+) to Level of all Projectile Skills", "explicit.stat_1202301673", 1.0),
    (r"\+(\d+) to Level of all Trap Skills", "explicit.stat_239953100", 1.0),
    (r"\+(\d+) to Level of all Attack Skills", "explicit.stat_3035140377", 1.0),
    (r"(\d+)% increased Movement Speed", "explicit.stat_2250533757", 0.85),
    (r"(\d+)% increased Physical Damage", "explicit.stat_1509134228", 0.8),
    (r"Adds (\d+) to (\d+) Physical Damage to Attacks", "explicit.stat_3032590688", 0.8),
    (r"\+(\d+) to Spirit", "explicit.stat_3981240776", 0.8),
    (r"(\d+)% increased Rarity of Items found", "explicit.stat_3917489142", 0.8),
    (r"\+(\d+) to maximum Life", "explicit.stat_3299347043", 0.8),
    (r"\+(\d+)% to Fire Resistance", "explicit.stat_3372524247", 0.8),
    (r"\+(\d+)% to Cold Resistance", "explicit.stat_4220027924", 0.8),
    (r"\+(\d+)% to Lightning Resistance", "explicit.stat_1671376347", 0.8),
    (r"\+(\d+)% to Chaos Resistance", "explicit.stat_2923486259", 0.8),
    (r"\+(\d+)% to all Elemental Resistances", "explicit.stat_2901986750", 0.8),
    (r"(\d+)% increased Attack Speed", "explicit.stat_681332047", 0.8),
    (r"(\d+)% increased Cast Speed", "explicit.stat_2891184298", 0.8),
    (r"(\d+)% increased Spell Damage", "explicit.stat_2974417149", 0.8),
    (r"\+(\d+) to maximum Energy Shield", "explicit.stat_3489782002", 0.8),
    (r"(\d+)% increased Energy Shield", "explicit.stat_4015621042", 0.8),
    (r"\+(\d+) to all Attributes", "explicit.stat_1379411836", 0.8),
    (r"\+(\d+) to Strength", "explicit.stat_4080418644", 0.8),
    (r"\+(\d+) to Dexterity", "explicit.stat_3261801346", 0.8),
    (r"\+(\d+) to Intelligence", "explicit.stat_328541901", 0.8),
    (r"\+(\d+) to maximum Mana", "explicit.stat_1050105434", 0.8),
    (r"(\d+)% increased Armour", "explicit.stat_1062208444", 0.8),
    (r"(\d+)% increased Evasion", "explicit.stat_124859000", 0.8),
    # Ajoutés MK6 (IDs vérifiés sur /api/trade2/data/stats le
    # 30 déc. 2026) : sans eux, un item Magic ordinaire n'avait
    # aucun filtre et la recherche partait en catégorie entière.
    (r"(\d+)% increased Armour and Evasion", "explicit.stat_2451402625", 0.8),
    (r"(\d+)% increased Armour and Energy Shield", "explicit.stat_3321629045", 0.8),
    (r"(\d+)% increased Evasion and Energy Shield", "explicit.stat_1999113824", 0.8),
    (r"(\d+)% increased Elemental Damage", "explicit.stat_3141070085", 0.8),
    (r"(\d+)% increased Critical Hit Chance for Spells", "explicit.stat_737908626", 0.8),
    (r"(\d+)% increased Critical Hit Chance", "explicit.stat_587431675", 0.8),
    (r"(\d+)% increased Mana Regeneration Rate", "explicit.stat_789117908", 0.8),
    (r"(\d+)% increased Energy Shield Recharge Rate", "explicit.stat_2339757871", 0.8),
    (r"\+(\d+) to Accuracy Rating", "explicit.stat_691932474", 0.8),
    (r"\+(\d+) to Stun Threshold", "explicit.stat_915769802", 0.8),
    (r"([\d.]+) Life Regeneration per second", "explicit.stat_3325883026", 0.8),
    (r"\+(\d+) to Armour\b", "explicit.stat_3484657501", 0.8),
    (r"\+(\d+) to Evasion Rating", "explicit.stat_53045048", 0.8),
    # Thorns en dernier : mod faible valeur, c'est lui qu'on lâche
    # en premier quand on élargit (voir niveaux dans estimer()).
    (r"(\d+) to (\d+) Physical Thorns damage", "explicit.stat_2881298780", 0.8),
    (r"(\d+) to (\d+) Fire Thorns damage", "explicit.stat_1993950627", 0.8),
    (r"(\d+) to (\d+) Cold Thorns damage", "explicit.stat_1515531208", 0.8),
]

# Mod cible manquant (libellé des données) -> filtre trade, pour le
# prix « une fois fini ». Mots-clés cherchés dans le libellé.
MANQUANT_VERS_STAT = [
    ("movement speed", "explicit.stat_2250533757", 25),
    ("melee skills", "explicit.stat_9187492", 2),
    ("minion skills", "explicit.stat_2162097452", 2),
    ("chaos spell", "explicit.stat_4226189338", 2),
    ("spell skills", "explicit.stat_124131830", 2),
    ("projectile skills", "explicit.stat_1202301673", 2),
    ("trap skills", "explicit.stat_239953100", 2),
    ("spirit", "explicit.stat_3981240776", 30),
    ("rarity", "explicit.stat_3917489142", 10),
    ("physical damage", "explicit.stat_1509134228", 80),
    ("life", "explicit.stat_3299347043", 80),
    ("fire resistance", "explicit.stat_3372524247", 25),
    ("cold resistance", "explicit.stat_4220027924", 25),
    ("lightning resistance", "explicit.stat_1671376347", 25),
    ("chaos resistance", "explicit.stat_2923486259", 15),
    ("resistance", "explicit.stat_3372524247", 25),
    ("attack speed", "explicit.stat_681332047", 10),
    ("cast speed", "explicit.stat_2891184298", 10),
]

CATEGORIES = {
    "Boots": "armour.boots", "Gloves": "armour.gloves",
    "Helmets": "armour.helmet", "Body Armours": "armour.chest",
    "Shields": "armour.shield", "Bucklers": "armour.buckler",
    "Rings": "accessory.ring", "Amulets": "accessory.amulet",
    "Belts": "accessory.belt",
    "Two Hand Swords": "weapon.twosword", "One Hand Swords": "weapon.sword",
    "Two Hand Maces": "weapon.twomace", "One Hand Maces": "weapon.mace",
    "Two Hand Axes": "weapon.twoaxe", "One Hand Axes": "weapon.axe",
    "Bows": "weapon.bow", "Crossbows": "weapon.crossbow",
    "Daggers": "weapon.dagger", "Spears": "weapon.spear",
    "Quarterstaves": "weapon.warstaff", "Staves": "weapon.staff",
    "Wands": "weapon.wand", "Sceptres": "weapon.sceptre",
    "Foci": "armour.focus", "Quivers": "armour.quiver",
    "Claws": "weapon.claw", "Flails": "weapon.flail",
    "Talismans": "weapon.talisman", "Trap Tools": "weapon.trap",
    "Jewels": "jewel",
}


def _borne_basse(valeur):
    """Borne de recherche abaissée de ABAISSMENT_BORNE (10 %).

    MK10, étude Awakened/Exiled : « au moins presque aussi bon »,
    jamais le roll exact. Petit pourcentage seulement, pour que
    les comparables restent de vrais comparables."""
    borne = valeur * (1.0 - ABAISSMENT_BORNE)
    if borne >= 10:
        return int(borne)
    return round(borne, 1)


# Pseudo-mods en totaux (MK10, étude Awakened/Exiled) : un acheteur
# cherche un total, pas une répartition. IDs vérifiés le
# 30 décembre 2026 sur /api/trade2/data/stats (groupe Pseudo).
PSEUDO_RESISTANCE_TOTALE = "pseudo.pseudo_total_resistance"
PSEUDO_VIE_TOTALE = "pseudo.pseudo_total_life"
PSEUDO_ATTRIBUTS_TOTAUX = "pseudo.pseudo_total_attributes"
STATS_RESISTANCES = {
    "explicit.stat_3372524247",   # Fire
    "explicit.stat_4220027924",   # Cold
    "explicit.stat_1671376347",   # Lightning
    "explicit.stat_2923486259",   # Chaos
    "explicit.stat_2901986750",   # all Elemental (compte x3)
}
STAT_VIE = "explicit.stat_3299347043"
STATS_ATTRIBUTS = {
    "explicit.stat_1379411836",   # all Attributes (compte x3)
    "explicit.stat_4080418644",   # Strength
    "explicit.stat_3261801346",   # Dexterity
    "explicit.stat_328541901",    # Intelligence
}


def filtres_mods(item, maximum=4):
    """Filtres stat de la recherche étroite. Retourne (filtres,
    libellés lisibles).

    MK10, étude Awakened/Exiled :
    - pseudo-mods en totaux : résistances fusionnées en résistance
      totale dès deux lignes de résistance, vie en vie totale,
      attributs fusionnés dès deux lignes d'attributs ;
    - seuls les mods forts sont filtrés : tier 1-2 quand le tier
      est connu (copie avancée), mod faible connu ignoré pour le
      prix mais toujours montré dans le verdict ; tier inconnu =
      nos mods clés reconnus, filtrés comme avant ;
    - bornes abaissées de 10 %, jamais le roll exact."""
    filtres, libelles, vus = [], [], set()
    # Fourchettes du client avancé (« +31-35% to Cold Resistance »,
    # item de Sebastien MK6) : on prend le milieu pour le filtre.
    def milieu(m):
        return str(round((int(m.group(1)) + int(m.group(2))) / 2))
    mods = [re.sub(r"(\d+)\s*[-–]\s*(\d+)", milieu, mod)
            for mod in item.get("mods_en", item.get("mods", []))]
    tiers = item.get("tiers_mods") or [None] * len(mods)
    if len(tiers) < len(mods):
        tiers = list(tiers) + [None] * (len(mods) - len(tiers))

    # Valeurs reconnues par stat, avec tier, pour les totaux.
    valeurs = {}
    for motif, stat_id, _facteur in MODS_CLES:
        if stat_id in valeurs:
            continue
        for i, mod in enumerate(mods):
            m = re.search(motif, mod)
            if m:
                nombres = [float(g) for g in m.groups()]
                valeurs[stat_id] = (sum(nombres) / len(nombres),
                                    mod, tiers[i])
                break

    def total(stats, triples):
        lignes = [st for st in stats if st in valeurs]
        somme = sum(valeurs[st][0] * (3 if st in triples else 1)
                    for st in lignes)
        return lignes, somme

    lignes_res, total_res = total(
        STATS_RESISTANCES, {"explicit.stat_2901986750"})
    pseudo_res = len(lignes_res) >= 2
    lignes_attr, total_attr = total(
        STATS_ATTRIBUTS, {"explicit.stat_1379411836"})
    pseudo_attr = len(lignes_attr) >= 2

    def ajouter(stat_id, valeur, libelle):
        if len(filtres) >= maximum or stat_id in vus:
            return
        filtres.append({"id": stat_id,
                        "value": {"min": _borne_basse(valeur)}})
        libelles.append(libelle)
        vus.add(stat_id)

    for _motif, stat_id, _facteur in MODS_CLES:
        if len(filtres) >= maximum:
            break
        if stat_id not in valeurs:
            continue
        valeur, mod, tier = valeurs[stat_id]
        if stat_id in STATS_RESISTANCES and pseudo_res:
            # Une seule ligne totale remplace les résistances
            # séparées, même si chacune est faible : c'est le
            # total que l'acheteur paie.
            ajouter(PSEUDO_RESISTANCE_TOTALE, total_res,
                    f"+{total_res:g}% total Resistance")
            continue
        if stat_id in STATS_ATTRIBUTS and pseudo_attr:
            ajouter(PSEUDO_ATTRIBUTS_TOTAUX, total_attr,
                    f"+{total_attr:g} total Attributes")
            continue
        if tier is not None and tier > 2:
            continue          # mod faible connu : pas de filtre prix
        if stat_id == STAT_VIE:
            ajouter(PSEUDO_VIE_TOTALE, valeur,
                    f"+{valeur:g} total maximum Life")
            continue
        ajouter(stat_id, valeur, mod)
    return filtres, libelles

def filtre_manquant(cible):
    """Filtre trade pour un mod cible manquant (prix une fois fini),
    ou None si on ne sait pas le chercher honnêtement."""
    libelle = (cible.get("libelle") or "").lower()
    minimum_cible = cible.get("min")
    for mot, stat_id, minimum_defaut in MANQUANT_VERS_STAT:
        if mot in libelle:
            minimum = minimum_cible or minimum_defaut
            return {"id": stat_id, "value": {"min": int(minimum)}}
    return None


def _requete_base(item, avec_base, filtres_stats, ilvl_min=None):
    """Requête trade2 : base précise ou catégorie, rareté, mods, ilvl."""
    requete = {"status": {"option": "online"}}
    filtres_type = {"rarity": {"option": item["rarete"].lower()}}
    categorie = CATEGORIES.get(item["classe"])
    if avec_base and item.get("base"):
        requete["type"] = item["base"]
    elif categorie:
        filtres_type["category"] = {"option": categorie}
    requete["filters"] = {"type_filters": {"filters": filtres_type}}
    if ilvl_min:
        # PoE2 : ilvl est dans type_filters (misc_filters = PoE1,
        # rejeté en 400 par trade2, constaté le 30 déc. 2026).
        filtres_type["ilvl"] = {"min": int(ilvl_min)}
    if filtres_stats:
        requete["stats"] = [{"type": "and", "filters": filtres_stats}]
    return requete


def construire_niveaux(item, filtres_extra=None):
    """Niveaux de recherche, du plus étroit au plus large (MK6).

    Chaque niveau : (requete, description, dernier_recours).
    dernier_recours = on n'y va que si les niveaux étroits donnent
    0 annonce (sinon quelques comparables précis valent mieux que
    12 332 annonces de catégorie entière, panne MK5 de Sebastien).
    """
    if item["rarete"] == "Unique":
        return [({"status": {"option": "online"}, "name": item["nom"]},
                 f"annonces de {item['nom']}", False)]
    if item["rarete"] not in ("Normal", "Magic", "Rare"):
        type_ = item["base"] or item["nom"]
        return [({"status": {"option": "online"}, "type": type_},
                 f"annonces de {type_}", False)]
    ilvl = int(item["ilvl"]) if item.get("ilvl") else None
    base_ok = bool(item.get("base")) and item["base"] != item.get("nom")
    if item["rarete"] == "Normal":
        niveaux = []
        if base_ok:
            niveaux.append((
                _requete_base(item, True, [], ilvl),
                f"recherche précise : bases {item['base']} blanches"
                + (f" ilvl {ilvl}+" if ilvl else ""), False))
        niveaux.append((
            _requete_base(item, False, [], ilvl),
            f"recherche élargie : {item['classe']} Normal"
            + (f" ilvl {ilvl}+" if ilvl else "")
            + " (toutes bases)", not base_ok))
        return niveaux
    filtres, libelles = filtres_mods(item)
    extra = [f for f in (filtres_extra or [])
             if f["id"] not in {x["id"] for x in filtres}]
    tous = filtres + extra
    principal = filtres[:1] + extra     # le mod qui compte le plus
    nom_base = f"{item['base']} {item['rarete']}"
    nom_cat = f"{item['classe']} {item['rarete']}"
    avec = (" avec " + ", ".join(libelles[:3])) if libelles else ""
    niveaux = []
    if base_ok:
        niveaux.append((_requete_base(item, True, tous),
                        f"recherche précise : {nom_base}{avec}", False))
        if len(filtres) > 1:
            niveaux.append((
                _requete_base(item, True, principal),
                f"recherche élargie : {nom_base} avec {libelles[0]} "
                "seulement (peu d'annonces avec tous les mods)", False))
        niveaux.append((
            _requete_base(item, True, extra),
            f"recherche élargie : {nom_base} sans filtre de mod "
            "(peu d'annonces avec les mods)", False))
    ilvl_cat = max(1, ilvl - 5) if ilvl else None
    if len(filtres) > 1:
        # Catégorie mais TOUS les mods d'abord : sinon une catégorie
        # entière + 1 mod = des milliers de « comparables » (bottes
        # Iron Greaves inconnues du trade : 7 600, constaté MK6).
        niveaux.append((
            _requete_base(item, False, tous, ilvl_cat),
            f"recherche élargie : {nom_cat} toutes bases{avec}"
            + (f", ilvl {ilvl_cat}+" if ilvl_cat else ""), False))
    niveaux.append((
        _requete_base(item, False, principal, ilvl_cat),
        f"recherche élargie : {nom_cat} toutes bases"
        + (f" avec {libelles[0]}" if libelles else "")
        + (f", ilvl {ilvl_cat}+" if ilvl_cat else ""), False))
    niveaux.append((
        _requete_base(item, False, extra, ilvl_cat),
        f"recherche très élargie : {nom_cat} toutes bases sans "
        "filtre de mod" + (f", ilvl {ilvl_cat}+" if ilvl_cat else ""),
        True))
    return niveaux


def construire_requete(item, filtres_extra=None):
    """Première requête (la plus étroite). Compatibilité."""
    requete, description, _dr = construire_niveaux(item, filtres_extra)[0]
    return requete, description


def _detail_annonce(annonce, montant, devise, prix_ex):
    """Une annonce comparable pour le panneau Prix : prix tel
    qu'affiché (toute devise, MK6), vendeur, mods clés en anglais."""
    listing = annonce.get("listing") or {}
    compte = listing.get("account") or {}
    vendeur = (compte.get("lastCharacterName") or compte.get("name")
               or "?")
    objet = annonce.get("item") or {}
    bruts = []
    for mod in objet.get("explicitMods") or []:
        if isinstance(mod, dict):
            mod = mod.get("description") or ""
        if mod:
            bruts.append(mod)
    def nettoyer(mod):
        propre = re.sub(r"\[[^\]|]*\|([^\]]*)\]", r"\1", mod)
        return re.sub(r"\[([^\]]*)\]", r"\1", propre).strip()
    mods = [nettoyer(m) for m in bruts
            if any(re.search(motif, nettoyer(m))
                   for motif, _id, _f in MODS_CLES)]
    if not mods:
        mods = [nettoyer(m) for m in bruts[:2]]
    montant_txt = (f"{montant:.0f}" if float(montant).is_integer()
                   else f"{montant:g}")
    return {"prix_affiche": f"{montant_txt} {nom_devise(devise)}",
            "prix_ex": prix_ex, "vendeur": vendeur,
            "mods": mods[:4],
            "nom": objet.get("name") or objet.get("typeLine") or ""}


# ---------- Estimation ----------
_cache_prix = {}
SEUIL_ELARGIR = 5     # en dessous, on élargit d'un niveau


def estimer(client, item, filtres_extra=None, forcer=False):
    """Prix estimé depuis les annonces réelles. Ne lève pas d'exception
    pour les cas normaux : retourne un dict avec 'ok' et 'texte' prêt
    à afficher (français simple, noms en anglais).

    MK6, règle absolue : s'il existe des annonces, le panneau montre
    les moins chères (prix bruts, toute devise). « Prix inconnu »
    seulement si 0 annonce, hors ligne ou limite API atteinte.
    MK10 : cache consulté avant toute recherche ; si la limite
    tombe pendant un élargissement, les annonces déjà trouvées
    sont montrées avec `limite_partielle` et l'heure de reprise,
    au lieu d'un panneau vide ; un résultat partiel n'est pas mis
    en cache, la file le revérifiera après le compte à rebours.
    """
    niveaux = construire_niveaux(item, filtres_extra)
    cle = json.dumps(niveaux[0][0], sort_keys=True)
    if cle in _cache_prix:
        quand, resultat = _cache_prix[cle]
        if not forcer and time.time() - quand < CACHE_PRIX_SECONDES:
            return dict(resultat, cache=True)
        if forcer and resultat.get("_requete_finale"):
            # Rafraîchissement : une seule recherche, au niveau qui
            # avait marché, au lieu de refaire tout l'élargissement
            # (limites API : 15 recherches / 60 s).
            niveaux = [(resultat["_requete_finale"],
                        resultat.get("description", ""), False)]
    search_id, total, annonces, description = "", 0, [], ""
    requete_finale = niveaux[0][0]
    erreur_partielle = None
    try:
        base_inconnue = False
        for requete, desc, dernier_recours in niveaux:
            if dernier_recours and total > 0:
                break       # quelques comparables précis suffisent
            if base_inconnue and "type" in requete:
                continue    # base rejetée par le trade (400)
            # Un filtre stat rejeté en 400 (constaté MK6, bottes
            # rares) ne doit pas tuer le price-check : on retire les
            # filtres un à un, du dernier au premier, et on réessaie.
            while True:
                try:
                    sid, tot, ann = client.rechercher(requete)
                    break
                except PrixErreur as e:
                    if e.genre != "http":
                        raise
                    stats = (requete.get("stats") or [{}])[0].get(
                        "filters") or []
                    if stats:
                        requete = json.loads(json.dumps(requete))
                        requete["stats"][0]["filters"] = stats[:-1]
                        if not requete["stats"][0]["filters"]:
                            requete.pop("stats")
                        continue
                    if "type" in requete:
                        # Base inconnue du trade (ex. base FR non
                        # traduite) : on saute aux niveaux catégorie.
                        base_inconnue = True
                        sid = None
                        break
                    raise
            if sid is None:
                continue
            if tot > 0 or total == 0:
                search_id, total, annonces = sid, tot, ann
                description, requete_finale = desc, requete
            if total >= SEUIL_ELARGIR:
                break
    except PrixErreur as e:
        if annonces and e.genre in ("limite", "hors-ligne"):
            # MK10 : on a déjà de vraies annonces, on les montre.
            # La file revérifiera après la reprise si c'est la limite.
            erreur_partielle = e
        else:
            if e.genre == "limite":
                texte = (f"Prix en attente : {e.message}. Mets "
                         "l'item de côté dans ton stash, la "
                         "vérification reprendra toute seule. Ce "
                         "n'est pas une déconnexion.")
            elif e.genre == "hors-ligne":
                texte = ("Prix inconnu : pas de connexion à PoE Trade. "
                         "Le reste de l'application marche hors ligne ; "
                         "le prix reviendra quand Internet reviendra.")
            else:
                texte = f"Prix inconnu : {e.message}."
            return {"ok": False, "genre": e.genre, "texte": texte,
                    "url": client.url_recherche(), "total": 0,
                    "annonces": [],
                    "secondes": getattr(e, "secondes", None),
                    "bloque_jusqua": getattr(e, "bloque_jusqua", None)}
    if total == 0 or not annonces:
        texte = ("Prix inconnu : aucune annonce comparable en ligne "
                 f"({description}). Ça peut vouloir dire très rare "
                 "ou sans demande ; ne le vends pas au vendeur sans "
                 "regarder toi-même sur PoE Trade.")
        resultat = {"ok": False, "genre": "aucun-comparable",
                    "texte": texte, "url": client.url_recherche(search_id),
                    "total": 0, "annonces": [],
                    "description": description,
                    "_requete_finale": requete_finale}
        _cache_prix[cle] = (time.time(), resultat)
        return resultat
    devises_presentes = {(a.get("listing") or {}).get("price", {}).get("currency")
                         for a in annonces}
    taux = (taux_change(client, devises=devises_presentes)
            if devises_presentes & set(DEVISES) else {"exalted": 1.0})
    prix_ex, details, farfelues = [], [], 0
    for a in annonces:
        prix = (a.get("listing") or {}).get("price") or {}
        devise, montant = prix.get("currency"), prix.get("amount")
        if not devise or not montant:
            continue
        converti = (montant * taux[devise]
                    if devise in DEVISES and devise in taux else None)
        if devise.startswith("waystone"):
            farfelues += 1      # price-fixing classique, écarté du calcul
            details.append(dict(_detail_annonce(a, montant, devise, None),
                                farfelue=True))
            continue
        if converti is not None:
            prix_ex.append(converti)
        details.append(_detail_annonce(a, montant, devise, converti))
    propres, ecartes = _nettoyer_prix(prix_ex)
    seuil = propres[0] if propres else None
    # Panneau : converties propres d'abord (moins chères), puis prix
    # bruts sans taux. Les farfelues seulement si rien d'autre.
    affichees = [d for d in details if not d.get("farfelue")
                 and (d["prix_ex"] is None or seuil is None
                      or d["prix_ex"] >= seuil)]
    if not affichees:
        affichees = details
    affichees.sort(key=lambda d: (d["prix_ex"] is None,
                                  d["prix_ex"] or 0))
    affichees = affichees[:10]
    if propres:
        suggere = propres[min(1, len(propres) - 1)]  # prudent : pas le 1er
        bas, haut = propres[0], propres[min(len(propres) - 1, 7)]
        texte = (f"Prix estimé : environ {formater_montant(suggere, taux)} "
                 f"(annonces comparables : {formater_montant(bas, taux)} à "
                 f"{formater_montant(haut, taux)}, {total} en ligne dans "
                 f"{client.league} — {description}).")
        if ecartes or farfelues:
            texte += (f". {ecartes + farfelues} annonce(s) écartée(s) du "
                      "calcul : prix aberrant ou devise farfelue "
                      "(price-fixing).")
        texte += (" Mets-le en vente autour de ça ; si ça ne part pas "
                  "en quelques heures, baisse un peu.")
    else:
        # Annonces réelles, mais aucune devise convertible : on montre
        # les prix bruts, on n'invente pas de conversion (MK6).
        suggere = bas = haut = None
        texte = (f"Annonces comparables trouvées ({total} en ligne — "
                 f"{description}), prix bruts ci-dessous : la devise "
                 "demandée n'a pas de taux de conversion fiable, donc "
                 "pas de prix suggéré inventé. Mets-le en vente autour "
                 "des annonces les moins chères.")
    # MK10 : limite tombée pendant l'élargissement ou les taux.
    # Les annonces ci-dessus sont réelles et affichées ; la file
    # revérifiera après le compte à rebours pour compléter.
    limite_partielle = (
        (erreur_partielle is not None
         and erreur_partielle.genre == "limite")
        or client.reste_limite() > 0)
    if limite_partielle:
        texte += (" Limite PoE Trade atteinte pendant la recherche : "
                  "reprise automatique dans "
                  + formater_duree(client.reste_limite())
                  + ", la vérification se complétera toute seule.")
    resultat = {"ok": True, "texte": texte, "suggere_ex": suggere,
                "bas_ex": bas, "haut_ex": haut, "total": total,
                "url": client.url_recherche(search_id), "taux": taux,
                "annonces": affichees, "description": description,
                "ecartees": ecartes + farfelues,
                "limite_partielle": limite_partielle,
                "bloque_jusqua": (client.bloque_jusqua
                                  if limite_partielle else None),
                "_requete_finale": requete_finale}
    if not limite_partielle:
        _cache_prix[cle] = (time.time(), resultat)
    return resultat


def cout_materiau(client, nom):
    """Prix approximatif d'un matériau (orb/omen/essence) en Exalted,
    depuis les annonces. None si inconnu. Cache 15 min."""
    cle = "materiau:" + nom
    if cle in _cache_prix:
        quand, resultat = _cache_prix[cle]
        if time.time() - quand < CACHE_TAUX_SECONDES:
            return resultat
    valeur = None
    a_mettre_en_cache = True
    try:
        _sid, _total, annonces = client.rechercher(
            {"status": {"option": "online"}, "type": nom})
        devises_presentes = {(a.get("listing") or {}).get("price", {}).get("currency")
                             for a in annonces}
        taux = taux_change(client, devises=devises_presentes)
        prix = []
        for a in annonces:
            p = (a.get("listing") or {}).get("price") or {}
            if p.get("currency") in taux and p.get("amount"):
                # MK31 : montant par unité, pas par pile (voir
                # taux_change). Ne pas diviser par stackSize.
                prix.append(p["amount"] * taux[p["currency"]])
        propres, _e = _nettoyer_prix(prix)
        if propres:
            valeur = _mediane(propres[:6])
        if valeur is None and client.reste_limite() > 0:
            a_mettre_en_cache = False   # MK10 : revérifier après reprise
    except PrixErreur as e:
        valeur = None
        if e.genre in ("limite", "hors-ligne"):
            # MK10 : ne pas figer « inconnu » 15 minutes pour une
            # limite passagère ; la file réessaiera après reprise.
            a_mettre_en_cache = False
    if a_mettre_en_cache:
        _cache_prix[cle] = (time.time(), valeur)
    return valeur
