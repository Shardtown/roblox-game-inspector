# Roblox Game Inspector — Guide français

Un kit d'audit Roblox indépendant, destiné à Claude. Il contient seize skills, huit modes de review, des modèles de rapports et des outils de suivi. Il ne contient pas de connexion Roblox intégrée et ne garantit pas de résultat à lui seul.

## Installation
Dans Claude Code, une fois le dépôt publié :
```text
/plugin marketplace add shardtown/roblox-game-inspector
/plugin install roblox-inspector@roblox-game-tools
```
Tu peux aussi tester le dossier local avec `claude --plugin-dir /chemin/vers/roblox-game-inspector/plugins/roblox-inspector`. Connecte séparément ton MCP Studio avec des permissions adaptées, ou fournis les sources, captures et exports. Le plugin doit découvrir les outils avant de les utiliser.

Pour Claude classique : téléverse le ZIP du skill modulaire depuis la page de gestion des compétences/plugins, si disponible. Demande « Utilise Roblox Game Inspector, audit complet en lecture seule, réponds en français ». Le code et la documentation technique sont en anglais pour faciliter la contribution open source.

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

Version 0.1.0 : les scripts locaux sont testables avec Python ; un essai d'installation sur ton Claude et un test avec Studio restent nécessaires.
