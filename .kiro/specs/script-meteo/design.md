# Design — Script Météo

## Vue d'ensemble

Le script est un outil en **ligne de commande** (CLI) écrit en Python 3.
Il interroge l'API REST d'OpenWeatherMap pour récupérer les données météo
d'une ville saisie par l'utilisateur et les affiche de façon lisible dans le terminal.

---

## Architecture

```
┌─────────────────────────────────────────────┐
│                  meteo.py                   │
│                                             │
│  ┌──────────┐   ┌──────────┐  ┌──────────┐ │
│  │  CLI     │ → │  Core    │→ │ Display  │ │
│  │ (argparse│   │(fetch_   │  │(print_   │ │
│  │  main)   │   │ weather) │  │ weather) │ │
│  └──────────┘   └────┬─────┘  └──────────┘ │
│                      │                      │
└──────────────────────┼──────────────────────┘
                       ▼
          ┌─────────────────────────┐
          │  OpenWeatherMap API     │
          │  /data/2.5/weather      │
          └─────────────────────────┘
```

### Modules internes

| Fonction | Responsabilité |
|---|---|
| `main()` | Point d'entrée, orchestration générale |
| `parse_args()` | Lecture des arguments CLI (argparse) |
| `fetch_weather()` | Appel HTTP à l'API, retourne le JSON brut |
| `print_weather()` | Mise en forme et affichage terminal |
| `print_banner()` | Affichage du titre du programme |
| Helpers | `ms_to_kmh()`, `get_wind_direction()`, `get_weather_icon()`, `get_uv_color()` |

---

## Interface utilisateur (CLI)

### Syntaxe

```bash
python meteo.py <ville> [--lang <code>]
```

### Arguments

| Argument | Type | Obligatoire | Défaut | Description |
|---|---|---|---|---|
| `ville` | positional | ✅ Oui | — | Nom de la ville |
| `--lang` | option | ❌ Non | `fr` | Langue des descriptions météo |

### Exemples

```bash
python meteo.py Paris
python meteo.py "New York"
python meteo.py Londres --lang en
python meteo.py --help
```

---

## Source de données

| Paramètre | Valeur |
|---|---|
| API | OpenWeatherMap — Current Weather Data |
| Endpoint | `https://api.openweathermap.org/data/2.5/weather` |
| Format | JSON |
| Unités | `metric` (°C, m/s) |
| Langue | `fr` (configurable via `--lang`) |
| Authentification | Clé API via variable d'environnement `OPENWEATHER_API_KEY` |
| Timeout | 10 secondes |

### Données extraites

| Champ JSON | Affiché comme |
|---|---|
| `main.temp` | Température (°C) |
| `main.feels_like` | Ressenti (°C) |
| `main.temp_min/max` | Min / Max (°C) |
| `main.humidity` | Humidité (%) |
| `main.pressure` | Pression (hPa) |
| `weather[0].description` | Conditions (texte) |
| `weather[0].main` | Icône emoji |
| `wind.speed` | Vent (km/h, converti depuis m/s) |
| `wind.deg` | Direction cardinale |
| `visibility` | Visibilité (km) |
| `clouds.all` | Couverture nuageuse (%) |
| `sys.sunrise/sunset` | Lever/coucher de soleil (HH:MM) |
| `sys.country` | Code pays |

---

## Affichage terminal

### Structure visuelle

```
  🌍  SCRIPT MÉTÉO — OpenWeatherMap
────────────────────────────────────────
┌──────────────────────────────────────┐
│  [icône]  [Ville], [PAYS]            │
├──────────────────────────────────────┤
│  Température      XX.X°C (ressenti)  │
│  Min / Max        XX.X / XX.X°C      │
│  Conditions       [description]      │
│  Humidité         XX%                │
│  Vent             XX km/h  (dir)     │
│  Pression         XXXX hPa           │
│  Visibilité       XX.X km            │
│  Couverture       XX% de nuages      │
├──────────────────────────────────────┤
│  Lever du soleil  🌅  HH:MM          │
│  Coucher du soleil🌇  HH:MM          │
└──────────────────────────────────────┘
  Données mises à jour le JJ/MM/AAAA à HH:MM
```

### Palette de couleurs

| Élément | Couleur ANSI |
|---|---|
| Cadre de la boîte | Cyan |
| Température ≤ 0°C | Bleu |
| Température 1–10°C | Cyan |
| Température 11–20°C | Vert |
| Température 21–30°C | Jaune |
| Température > 30°C | Rouge |
| Description météo | Jaune |
| Erreurs | Rouge |
| Labels | Dim (gris) |

---

## Gestion des erreurs

| Code HTTP / Exception | Message affiché | Exit code |
|---|---|---|
| `401 Unauthorized` | Clé API invalide ou non activée | 1 |
| `404 Not Found` | Ville introuvable | 1 |
| `429 Too Many Requests` | Quota API dépassé | 1 |
| `ConnectionError` | Aucune connexion Internet | 1 |
| `Timeout` | API ne répond pas | 1 |
| Autre code HTTP | Erreur inattendue + code HTTP | 1 |
| Clé API absente | Instructions pour créer `.env` | 1 |

---

## Configuration

La clé API est lue dans cet ordre de priorité :
1. Fichier `.env` à la racine du projet (via `python-dotenv`)
2. Variable d'environnement système `OPENWEATHER_API_KEY`

---

## Dépendances

| Package | Version | Usage |
|---|---|---|
| `requests` | ≥ 2.28.0 | Appels HTTP à l'API |
| `python-dotenv` | ≥ 1.0.0 | Lecture du fichier `.env` |
| `argparse` | stdlib | Parsing des arguments CLI |
| `json` | stdlib | Désérialisation JSON |
| `os`, `sys` | stdlib | Variables d'env, exit |
| `datetime` | stdlib | Formatage des timestamps |

---

## Contraintes non-fonctionnelles

- **Compatibilité** : Python 3.8+ (Windows, Linux, macOS)
- **Lisibilité** : Code commenté, noms de variables explicites
- **Robustesse** : Aucune exception non-gérée ne doit cranter le terminal
- **Sécurité** : La clé API n'est jamais affichée ni loggée
- **Performance** : Réponse en < 15 s grâce au timeout de 10 s
