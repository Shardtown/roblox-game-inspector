# Roblox Game Inspector — Guide français

**Trouve les problèmes de sauvegarde, de sécurité et de performance de ton jeu Roblox avant tes joueurs.**

Un kit d'audit Roblox indépendant, destiné à Claude, avec un scanner Luau en lecture seule. Il contient seize skills, huit modes de review, des modèles de rapports et des outils de suivi. Il ne contient pas de connexion Roblox intégrée et ne garantit pas de résultat à lui seul.

## Installation
Dans Claude Code :
```text
/plugin marketplace add shardtown/roblox-game-inspector
/plugin install roblox-inspector@roblox-game-tools
```
Tu peux aussi tester le dossier local avec `claude --plugin-dir /chemin/vers/roblox-game-inspector/plugins/roblox-inspector`. Connecte séparément ton MCP Studio avec des permissions adaptées, ou fournis les sources, captures et exports. Le plugin doit découvrir les outils avant de les utiliser.

Pour Claude classique : téléverse le ZIP du skill modulaire depuis la page de gestion des compétences/plugins, si disponible. Demande « Utilise Roblox Game Inspector, audit complet en lecture seule, réponds en français ». Le code et la documentation technique sont en anglais pour faciliter la contribution open source.

## Scanner Luau
Il lit les fichiers `.lua` et `.luau` d'un projet Rojo ou de scripts exportés. Il faut Python 3.10 ou plus récent ; rien n'est envoyé et ton jeu n'est pas modifié.
```bash
python3 plugins/roblox-inspector/scripts/scan.py examples/buggy-game/src
```
Ses 10 règles cherchent par exemple une récompense choisie par le client, un achat confirmé sans sauvegarde visible ou un DataStore sans `pcall`. Options utiles : `--list-rules`, `--json`, `--min-confidence high`. Pour accepter une ligne : `-- inspector: ignore RGI001`.

Ce sont des soupçons à vérifier : il y a de fausses alertes et des oublis. Un scan vide ne prouve pas que le jeu est sûr.

## Utilisation
- `/roblox-inspector:full-review` : tout le jeu.
- `/roblox-inspector:tutorial-review` : les premières minutes.
- `/roblox-inspector:analytics-review` : rétention et coût publicitaire.
- `/roblox-inspector:pre-launch` : preuves avant publication.
- Les autres commandes sont listées dans le README principal.

Modes : quick (rapide), deep (approfondi), extreme (exhaustif), emergency (urgence), fix (corrections autorisées), verify (contre-tests), pre-launch (préparation), resume (reprise).
- « Mode emergency, corrige uniquement les anomalies P0 autorisées sur une copie de test. Utilise des données isolées. »
- « Mode extreme, inventorie tous les scripts et cinématiques accessibles, marque ce qui n'a pas été vérifié. »
- « Mode resume, reprends mon registre existant sans refaire les vérifications non affectées. »

## Rapports
Le registre distingue les faits, les hypothèses, les simulations et le jeu réellement observé. La vérification d'un correctif exige un véritable retest de surface appropriée ; une version compilable ne suffit pas. Le tableau HTML local n'envoie aucune donnée vers un serveur. Conserve les rapports privés dans `.roblox-inspector/`.

## Sécurité
Par défaut, aucune modification du jeu, aucun achat, aucune publication ni changement d'avantage payant. Les modifications dépendent toujours de ton autorisation et des permissions des outils. N'utilise jamais ta vraie sauvegarde pour les essais. Aucun secret ni rapport réel ne doit être publié sur GitHub.

Les scripts locaux sont testables avec Python ; un essai d'installation sur ton Claude et un test avec Studio restent nécessaires.
