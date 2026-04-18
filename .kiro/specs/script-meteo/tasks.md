# Tasks — Script Météo

Suivi des tâches de développement selon le workflow Spec-Driven Development (Kiro).
Dernière mise à jour : 07/04/2026

---

## Phase 1 — Spécification ✅

- [x] Créer la structure `.kiro/specs/script-meteo/`
- [x] Rédiger `requirements.md` (cahier des charges)
- [x] Rédiger `design.md` (architecture et choix techniques)
- [x] Rédiger `tasks.md` (ce fichier)

---

## Phase 2 — Mise en place du projet ✅

- [x] Créer `requirements.txt` avec les dépendances (`requests`, `python-dotenv`)
- [x] Créer `.env.example` comme modèle de configuration
- [x] Installer les dépendances via `pip install -r requirements.txt`
- [x] Créer `README.md` avec instructions d'installation et d'utilisation

---

## Phase 3 — Développement ✅

- [x] **CLI** : `parse_args()` avec `argparse` (argument `ville`, option `--lang`)
- [x] **Config** : Lecture de `OPENWEATHER_API_KEY` depuis `.env` ou variable d'env
- [x] **API** : `fetch_weather()` — appel HTTP avec timeout et gestion des codes d'erreur
- [x] **Affichage** : `print_banner()` — bandeau titre avec couleurs ANSI
- [x] **Affichage** : `print_weather()` — boîte ASCII avec toutes les données météo
- [x] **Helpers** :
  - [x] `ms_to_kmh()` — conversion vitesse vent
  - [x] `get_wind_direction()` — conversion degrés → direction cardinale
  - [x] `get_weather_icon()` — icône emoji selon condition météo
  - [x] `get_uv_color()` — couleur ANSI selon température
- [x] **Point d'entrée** : `main()` avec orchestration complète

---

## Phase 4 — Gestion des erreurs ✅

- [x] Ville introuvable (HTTP 404)
- [x] Clé API invalide (HTTP 401)
- [x] Quota dépassé (HTTP 429)
- [x] Pas de connexion Internet (`ConnectionError`)
- [x] Timeout API (`TimeoutError`)
- [x] Clé API absente → message d'aide avec lien
- [x] Exceptions inattendues → message générique + exit 1

---

## Phase 5 — Vérification ✅

- [x] Vérification syntaxe Python (`py_compile` / `ast.parse`)
- [x] Test `--help` → affichage correct
- [x] Test sans clé API → message d'erreur explicite + exit 1
- [x] Test avec vraie clé API et ville valide (nécessite clé OpenWeatherMap)
- [ ] Test avec ville invalide (nécessite clé OpenWeatherMap)
- [ ] Test hors connexion (nécessite simulation réseau)

---

## Phase 6 — Fonctionnalités avancées ✅

- [x] **Mode démo** (`--demo`) : données fictives pour 5 villes, sans clé API
- [x] **Multi-villes** : `python meteo.py Paris Lyon Marseille`
- [x] **Historique** : sauvegarde automatique dans `historique.json` (50 entrées max)
- [x] **Cache TTL** : évite les appels répétés à l'API (10 min), fichier `.cache_meteo.json`
- [x] **Vider le cache** : option `--vider-cache`
- [x] **Export JSON** : option `--json` pour données brutes
- [x] **Barre d'humidité** : affichage visuel ASCII `█████░░░░░`
- [x] **Force du vent** : description Beaufort simplifiée (ex : "légère brise")

---

## Phase 7 — Améliorations futures (backlog)

- [x] **Mode interactif** : boucle de saisie sans relancer le script
- [x] **Prévisions 5 jours** : endpoint `/forecast` avec affichage graphique
- [x] **Tests unitaires** : pytest avec mock des appels API
- [x] **Packaging** : commande `meteo` installable via pip

---

## Récapitulatif des fichiers créés

| Fichier | Rôle | État |
|---|---|---|
| `.kiro/specs/script-meteo/requirements.md` | Cahier des charges | ✅ Complet |
| `.kiro/specs/script-meteo/design.md` | Architecture technique | ✅ Complet |
| `.kiro/specs/script-meteo/tasks.md` | Suivi des tâches | ✅ Complet |
| `meteo.py` | Script principal | ✅ Complet |
| `requirements.txt` | Dépendances Python | ✅ Complet |
| `.env.example` | Modèle de configuration | ✅ Complet |
| `README.md` | Documentation utilisateur | ✅ Complet |
| `.env` | Clé API réelle | ⏳ À créer par l'utilisateur |
