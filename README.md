# 🌤️ Meteo CLI (Script Météo)

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.8+-yellow)
![Tests](https://img.shields.io/badge/tests-passing-brightgreen)

Une application en ligne de commande (CLI) moderne, rapide et esthétique pour consulter la météo en temps réel et les prévisions sur 5 jours. 

Développé selon la méthode **Spec-Driven Development**, ce projet démontre des pratiques d'ingénierie logicielle professionnelles : consommation d'API RESTful, mise en cache, tests unitaires par Mocking, et architecture orientée ligne de commande.

---

## ✨ Fonctionnalités clés

- **Données en Temps Réel & Prévisions** : Interroge l'API OpenWeatherMap (`/weather` et `/forecast`).
- **Interface Utilisateur Terminal (TUI)** : Rendu ASCII soigné avec icônes emojis interactives, couleurs ANSI dynamiques selon les températures, et barre de progression de l'humidité.
- **Résilience & Gestion des Erreurs** : 
  - Gestion stricte des codes HTTP (401 Non Autorisé, 404 Introuvable, 429 Quota Dépassé).
  - Interception propre des exceptions réseau (`Timeout`, `ConnectionError`).
- **Performances (Cache Local)** : Mise en place d'un cache local (`TTL` de 10 minutes) pour limiter la consommation réseau et économiser les quotas de l'API.
- **Mode Interactif (`-i`)** : Capacité à tourner en boucle d'exécution continue pour chercher de multiples villes sans redémarrage du script.
- **Architecture Testable** : Tests unitaires implémentés avec `pytest` et isolation des appels réseau via la bibliothèque `unittest.mock`.
- **Packaging Standard** : Déploiement global natif via `setuptools`.

---

## 🛠️ Stack Technique

- **Langage** : Python 3.8+
- **Réseau** : `requests`
- **Configuration** : `python-dotenv`
- **Tests** : `pytest`, `unittest.mock`
- **Packaging** : `setuptools`

---

## ⚙️ Installation & Lancement

```bash
# 1. Cloner le projet
git clone <votre_depot> && cd projet_kiro

# 2. Installer dynamiquement via le packaging (crée la commande 'meteo')
pip install -e .

# 3. Configurer votre clé API
copy .env.example .env          # Sous Windows
# cp .env.example .env          # Sous Linux/Mac
# -> Éditez le fichier .env avec votre propre clé OpenWeatherMap
```

### 🚀 Exemples d'Utilisation

Grâce au packaging, le projet s'utilise comme un outil système natif.

```bash
# Consulter une ville (météo actuelle)
meteo Paris

# Consulter plusieurs villes en chaîne
meteo "New York" Tokyo Dakar

# Obtenir les prévisions sur 5 jours
meteo -p Londres

# Lancer le Mode Interactif (Requêtes en boucle)
meteo -i

# Mode Démo hors ligne (Données fictives)
meteo --demo Paris
```

---

## 🧪 Tests Unitaires

La logique métier et les appels distants sont testés de bout en bout avec isolation. 
Le projet utilise abondamment le décorateur `@patch` pour surcharger `requests.get` afin de garantir un environnement de test hermétique (mocking réseau complet).

```bash
pip install pytest
pytest test_meteo.py
```

---

## 🗂️ Structure du Code

├── `meteo.py` : Point d'entrée principal, logique CLI et fonctions pures.
├── `setup.py` : Règles de packaging (`console_scripts`).
├── `test_meteo.py` : Suite de tests (`pytest` + `mock`).
├── `.env.example` : Modèle de la configuration des secrets.
└── `.kiro/` : Documentation produit et Specs-Driven Development.

## 📜 Licence

Projet éducatif et technique de démonstration de compétences Python. Libre d'utilisation.
