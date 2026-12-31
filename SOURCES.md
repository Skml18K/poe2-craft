# Sources vérifiées (29 décembre 2026)

Faits de crafting et de build utilisés dans `builds.json` et
`crafting.json`. En cas de doute, le tooltip en jeu fait foi.

## Crafting 1.0 (orbs, Essences, omens, desecration, runes)
- https://therealsmaw.com/gameguides/poe2/crafting-economy/crafting-and-currency-guide/
- https://poe2forge.com/guides/path-of-exile-2-crafting-guide/
- https://poe2forge.com/guides/path-of-exile-2-currency-guide/
- https://allthings.how/path-of-exile-2-crafting-guide/
- https://www.pathofexile2wiki.wiki/items/poe2-essence
- https://cfnboost.com/blog/path-of-exile-2/guides/poe-2-essences-guide
- https://conquestcapped.com/guides/path-of-exile-2/essences/
- https://cfnboost.com/blog/path-of-exile-2/guides/poe-2-omens-guide
- https://poe2launch.com/crafting
- https://gnomewire.com/article/path-of-exile-2-currency
- https://poe2craft.com/codex/runes
- https://poe2builds.wiki/guides/runes-soul-cores-augments/
- https://games.gg/path-of-exile-2/guides/path-of-exile-2-guide-how-to-craft-weapons/

## Build Cyclone Duelist (Master at Arms)
- https://poeatlasplanner.com/poe2/builds/fgkorbyn21-cyclone
- https://www.vietrpg.com/en/guides/path-of-exile-2/builds/cyclone-master-at-arms-duelist-build
- https://mobalytics.gg/poe-2/profile/mobauser-hl9ebl/builds/0221d211-5db5-4602-ba58-560d465b8a2d
- https://raiddex.com/en/path-of-exile-2/builds/cyclone-master-at-arms?variant=2
- https://worstguidesever.com/poe2-cyclone-duelist-build/
- https://exilesbase.com/poe2/build/trinity-cyclone-charged-slash-master-at-arms-duelist-B9NqAaj19t

## Règles GGG (outils tiers)
- https://poe2auto.com/guides/poe2-automation-rules
- https://pathofexilebot.com/guides/poe2-third-party-tools

Note d'honnêteté : les seuils chiffrés (ex. 80 % phys, 25 % movement
speed, 80 Life) sont des cibles de départ d'après les guides, pas des
valeurs officielles — à ajuster selon le budget et les prix de la league.

## Étude Awakened PoE Trade / Exiled Exchange 2 (30 décembre 2026)
- Awakened PoE Trade, github.com/SnosMe/awakened-poe-trade, licence
  MIT, Copyright (c) 2020 Alexander Drozdov.
- Exiled Exchange 2, github.com/Kvan7/Exiled-Exchange-2, licence MIT,
  même avis de copyright d'origine.
- Synthèse : references/ETUDE-AWAKENED-EXILED.md (hors zip).
- MK10 reprend leurs idées de réglage (limites dynamiques depuis les
  en-têtes x-rate-limit, pseudo-mods en totaux, mods forts seulement
  avec bornes abaissées) sans copier de code ni de données. Si un
  jour du code ou des données sont repris tels quels, conserver
  l'avis de copyright et le texte de la licence MIT dans ce qui est
  distribué, y compris si l'application part en ligne.
- IDs pseudo-mods vérifiés sur l'API officielle
  /api/trade2/data/stats le 30 décembre 2026.

## Noms FR -> EN des bases et uniques (MK26, 30 décembre 2026)
- `noms_fr_en.json` est extrait des données françaises d'Exiled
  Exchange 2 (github.com/Kvan7/Exiled-Exchange-2, licence MIT,
  Copyright (c) 2020 Alexander Drozdov) : 2 545 bases + 519 uniques,
  name FR -> refName EN.
- Les noms rares générés par le jeu ne sont dans aucune source
  vérifiable consultée (Exiled Exchange, poe2db) : ils ne sont pas
  traduits, la base précise en anglais est affichée à la place.

## Noms rares générés FR -> EN (MK27, 30 décembre 2026)
- `noms_rares_fr_en.json` vient de la table Words des fichiers du
  jeu PoE2 1.0.1.2.2 : Data/Balance/Words.datc64 (anglais) et
  Data/Balance/French/Words.datc64 (français), extraites du serveur
  de patch officiel de GGG (patch-poe2.poecdn.com) avec
  @poe2-toolkit/ggpk (MIT, github.com/rajtik76/poe2-toolkit), le
  30 décembre 2026. Wordlist 1 = premier mot du nom rare (173 mots
  qui peuvent sortir), Wordlist 2 = second mot (393). Le français
  met le second mot d'abord, suivi de la forme accordée du premier
  (genre/nombre stockés dans la table). Données du jeu © Grinding
  Gear Games ; à re-vérifier à chaque gros patch.
- Vérifié sur les items de Sebastien : Veste de l'assaut =
  Onslaught Jack, Bastion du golem = Golem Bastion, Doigts
  apocalyptiques = Apocalypse Fingers, Fléau de la goule =
  Ghoul Bane, Écraseur tourbillonnant = Vortex Crusher.
