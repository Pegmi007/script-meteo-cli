# 📄 Fiche Technique & Architecture — Script Météo CLI

**Projet** : Application Météo en Ligne de Commande (CLI)
**Auteur** : Serges (assisté par l'Agent IA Antigravity)
**Version** : 1.0.0
**Environnement** : Python 3.8+

---

## 1. Déroulement du Projet (Méthodologie)

Le projet a été pensé, conçu et développé selon la méthodologie professionnelle **Spec-Driven Development (SDD)** sous le framework local *Kiro*. 
Au lieu de passer directement au code, le cycle de vie du logiciel a été segmenté ainsi :

1. **Phase de Spécification** : Rédaction des besoins fonctionnels (`requirements.md`).
2. **Phase de Conception Technique** : Choix des API, formats de données et librairies (`design.md`).
3. **Tasking & Suivi** : Découpage granulaire des actions en phases validées au fur et à mesure (`tasks.md`).
4. **Développement Itératif** : Implémentation du moteur principal, puis ajout des modes avancés.
5. **Phase de Résilience et QA** : Couverture des exceptions API et implémentation de tests unitaires simulant le réseau (`pytest` + `mock`).
6. **Packaging & Déploiement** : Git, fichier d'entrée `setup.py` et intégration à la base système via `pip`.

---

## 2. Choix Techniques Décisionnels

### Pourquoi Python ?
- Écosystème natif particulièrement riche pour les outils de Command Line Interface (CLI) grâce aux modules intégrés (`sys`, `argparse`).
- Typage dynamique et excellente gestion du JSON induite nativement via `dict`. 
- Rapidité d'exécution et facilité de packaging (`setuptools`).

### Fetching Data : API OpenWeatherMap
- **Endpoint 1** : `/data/2.5/weather` pour la condition actuelle.
- **Endpoint 2** : `/data/2.5/forecast` pour les prévisions glissantes sur 5 jours avec fenêtres de 3 heures.
- **Authentification** : Token sécurisé (Clé API) extrait de manière "Zero-Trust" depuis les variables d'environnement (`.env` via `python-dotenv`), évitant toute fuite dans le versioning Git.

### Interface Utilisateur (Terminal TUI)
- L'affichage se passe de bibliothèques lourdes complexes (comme `curses` ou `rich`). Le choix s'est porté sur des séquences d'échappement **ANSI courantes (`\033[...]`) et de l'ASCII Art** couplé à de l'UTF-8 Emoji, permettant une application "Zero-Dependency TUI" hautement compatible.

### Économie Réseau : Module de Cache (TTL)
- **Problème** : Les requêtes répétées vers une ville dilapident les limites de la clé API gratuite.
- **Solution** : Implémentation d'un système de *Time-To-Live (TTL)* défini sur 10 minutes. 
- **Stockage** : Fichier tampon invisible `.cache_meteo.json`. Si une requête est effectuée pour une ville déjà présente avec un "timestamp" de moins de 600 secondes, l'API réseau n'est volontairement **pas sollicitée**. La donnée locale est injectée instantanément.

---

## 3. Détail Systémique du Code Documenté

Le monolythe `meteo.py` est architecturé en mode "Separation of Concerns" (Séparation des préoccupations) :

### A. Les Helpers Purs
Des fonctions strictement mathématiques ou de formatage qui ne font aucun appel extérieur.
- `ms_to_kmh(float) -> float` : Conversion métrique de l'API OWM.
- `get_wind_direction(int) -> str` : Déduction des points cardinaux depuis les degrés bruts OWM.
- `get_temp_color(float) -> ANSI` : Rendu couleur de Température conditionnel (ex: chaud = `\033[91m` Rouge).

### B. Moteur Réseau (`fetch_weather` / `fetch_forecast`)
Implémente le protocole de requête via `requests.get()` mais agit surtout comme un puissant routeur d'anomalies (Exception Handling) :
- `Timeout` réseau géré à 10s max.
- `HTTP 401` = Renvoyé comme un `PermissionError` (Clé Invalide).
- `HTTP 404` = Renvoyé comme un `LookupError` (Ville non trouvée).
- `HTTP 429` = Renvoyé comme un `RuntimeError` (Limites de requêtes atteintes).

### C. Modes d'Exécutions (Le Routage CLI)
La fonction `parse_args()` via `argparse` capte l'intention de l'utilisateur :
- **Mode Standard** : Parcourt `args.villes`, interroge l'API, formate le rendu, puis `sys.exit(0)`.
- **Mode Interactif (`-i`)** : Boucle `While True:` surchargée interrogeant le système en continu jusqu'à détection d'une séquence interruptive (`Ctrl+C` ou clavier *'q'*).
- **Mode Démo (`--demo`)** : Schunte intégralement la couche `requests` et le parser API pour injecter les données d'un gros dictionnaire "Static/Mock" embarqué, démontrant l'indépendance de l'Interface par rapport à la Connexion Réseau.

---

## 4. Stratégie de Testing et Qualité (QA)

**Dossier / Fichier concerné** : `test_meteo.py`

L'objectif du Test n'était pas de requêter à blanc l'API (cela serait non hermétique et coûteux), mais de **garantir la fiabilité du parseur interne**.

### Techniques de Test (Pytest)
- **Assertions logiques** : Validation des frontières mathématiques Helpers.
- **Le Mocking (L'Isolation par `unittest.mock`)** :
  Utilisation intensive du décorateur Python `@patch`. Lors de l'exécution, `requests.get` est virtuellement remplacé en RAM. L'architecture a codé un faux client OWM injectant des Statuts "404" forgés de toutes pièces, pour certifier mathématiquement que les Exceptions customisées du code protègent et informent bien l'utilisateur comme dicté par le Cahier des Charges.

---

## 5. Déploiement et Opération (Packaging)

- L'utilisation d'un fichier standard **`setup.py`** a paramétré les métadonnées logicielles et l'"Entry point" (`console_scripts`).
- Au moment du `pip install -e .`, CPython a généré un raccourci de binaire exécutable global (`meteo.exe` sur Windows) exposé dans le PATH de la machine.
- Le projet a ainsi évolué d'un simple fichier de Scripting à un Paquetage Logiciel (Package) installable, testable et distribuable (via la wheel `script_meteo.whl` générée).
