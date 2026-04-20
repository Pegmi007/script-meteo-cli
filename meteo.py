#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script Météo — Récupère et affiche la météo d'une ou plusieurs villes.
Usage : python meteo.py <ville> [ville2 ...] [options]
"""

import sys
import os
import json
import argparse
import time
import requests
from datetime import datetime
from pathlib import Path

# ── Chargement optionnel de python-dotenv ─────────────────────────────────────
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# ── Constantes ────────────────────────────────────────────────────────────────
API_BASE_URL     = "https://api.openweathermap.org/data/2.5/weather"
API_FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"
API_KEY_ENV      = "OPENWEATHER_API_KEY"
DEFAULT_UNITS   = "metric"
DEFAULT_LANG    = "en"
CACHE_FILE      = Path(".cache_meteo.json")
HISTORY_FILE    = Path("historique.json")
CACHE_TTL_SEC   = 600   # 10 minutes

# ── Couleurs ANSI ─────────────────────────────────────────────────────────────
class C:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    CYAN    = "\033[96m"
    YELLOW  = "\033[93m"
    GREEN   = "\033[92m"
    RED     = "\033[91m"
    BLUE    = "\033[94m"
    MAGENTA = "\033[95m"
    WHITE   = "\033[97m"
    BG_BLUE = "\033[44m"
    BG_DARK = "\033[40m"

# ── Icônes météo ──────────────────────────────────────────────────────────────
WEATHER_ICONS = {
    "Thunderstorm": "⛈️ ", "Drizzle": "🌦️ ", "Rain": "🌧️ ",
    "Snow": "❄️ ",  "Mist": "🌫️ ",  "Smoke": "🌫️ ", "Haze": "🌫️ ",
    "Dust": "🌫️ ", "Fog": "🌫️ ",   "Sand": "🌫️ ", "Ash": "🌫️ ",
    "Squall": "💨 ", "Tornado": "🌪️ ", "Clear": "☀️ ", "Clouds": "☁️ ",
}

# ── Données de démonstration ───────────────────────────────────────────────────
DEMO_DATA = {
    "paris": {
        "name": "Paris", "sys": {"country": "FR", "sunrise": 1712472000, "sunset": 1712520000},
        "main": {"temp": 18.4, "feels_like": 17.2, "temp_min": 14.1, "temp_max": 21.3,
                 "humidity": 52, "pressure": 1018},
        "weather": [{"main": "Clear", "description": "ciel dégagé"}],
        "wind": {"speed": 4.0, "deg": 225},
        "visibility": 10000, "clouds": {"all": 0},
    },
    "montreal": {
        "name": "Montréal", "sys": {"country": "CA", "sunrise": 1712480000, "sunset": 1712528000},
        "main": {"temp": 8.2, "feels_like": 5.6, "temp_min": 4.0, "temp_max": 11.5,
                 "humidity": 68, "pressure": 1012},
        "weather": [{"main": "Clouds", "description": "nuageux"}],
        "wind": {"speed": 5.5, "deg": 290},
        "visibility": 8000, "clouds": {"all": 75},
    },
    "new york": {
        "name": "New York", "sys": {"country": "US", "sunrise": 1712473000, "sunset": 1712521000},
        "main": {"temp": 14.7, "feels_like": 13.2, "temp_min": 10.0, "temp_max": 18.3,
                 "humidity": 61, "pressure": 1016},
        "weather": [{"main": "Rain", "description": "pluie légère"}],
        "wind": {"speed": 6.2, "deg": 180},
        "visibility": 6000, "clouds": {"all": 90},
    },
    "tokyo": {
        "name": "Tokyo", "sys": {"country": "JP", "sunrise": 1712450000, "sunset": 1712496000},
        "main": {"temp": 22.1, "feels_like": 22.0, "temp_min": 17.5, "temp_max": 24.8,
                 "humidity": 55, "pressure": 1020},
        "weather": [{"main": "Clear", "description": "ciel dégagé"}],
        "wind": {"speed": 3.1, "deg": 90},
        "visibility": 10000, "clouds": {"all": 10},
    },
    "dakar": {
        "name": "Dakar", "sys": {"country": "SN", "sunrise": 1712480000, "sunset": 1712524000},
        "main": {"temp": 28.5, "feels_like": 30.2, "temp_min": 25.0, "temp_max": 32.0,
                 "humidity": 78, "pressure": 1008},
        "weather": [{"main": "Clouds", "description": "partiellement nuageux"}],
        "wind": {"speed": 7.8, "deg": 270},
        "visibility": 9000, "clouds": {"all": 40},
    },
}

# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def get_weather_icon(main_condition: str) -> str:
    return WEATHER_ICONS.get(main_condition, "🌡️ ")

def ms_to_kmh(speed_ms: float) -> float:
    return round(speed_ms * 3.6, 1)

def get_wind_direction(degrees: int) -> str:
    directions = ["N", "NE", "E", "SE", "S", "SO", "O", "NO"]
    return directions[round(degrees / 45) % 8]

def get_temp_color(temp: float) -> str:
    if temp <= 0:   return C.BLUE
    if temp <= 10:  return C.CYAN
    if temp <= 20:  return C.GREEN
    if temp <= 30:  return C.YELLOW
    return C.RED

def get_humidity_bar(humidity: int) -> str:
    """Barre de progression ASCII pour l'humidité."""
    filled = round(humidity / 10)
    bar = "█" * filled + "░" * (10 - filled)
    return f"{bar} {humidity}%"

def get_wind_strength(kmh: float) -> str:
    """Description de la force du vent selon l'échelle de Beaufort simplifiée."""
    if kmh < 5:    return "calme"
    if kmh < 20:   return "légère brise"
    if kmh < 40:   return "bonne brise"
    if kmh < 60:   return "vent fort"
    if kmh < 90:   return "tempête"
    return "ouragan"

# ─────────────────────────────────────────────────────────────────────────────
# CACHE
# ─────────────────────────────────────────────────────────────────────────────

def load_cache() -> dict:
    if CACHE_FILE.exists():
        try:
            return json.loads(CACHE_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            pass
    return {}

def save_cache(cache: dict):
    try:
        CACHE_FILE.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError:
        pass

def get_from_cache(city: str) -> dict | None:
    cache = load_cache()
    entry = cache.get(city.lower())
    if entry:
        age = time.time() - entry.get("timestamp", 0)
        if age < CACHE_TTL_SEC:
            remaining = int((CACHE_TTL_SEC - age) / 60)
            print(f"  {C.DIM}💾  Données en cache (valides encore ~{remaining} min){C.RESET}")
            return entry["data"]
    return None

def set_in_cache(city: str, data: dict):
    cache = load_cache()
    cache[city.lower()] = {"timestamp": time.time(), "data": data}
    save_cache(cache)

def clear_cache():
    if CACHE_FILE.exists():
        CACHE_FILE.unlink()
        print(f"  {C.GREEN}✅  Cache vidé.{C.RESET}")
    else:
        print(f"  {C.DIM}Aucun cache à vider.{C.RESET}")

# ─────────────────────────────────────────────────────────────────────────────
# HISTORIQUE
# ─────────────────────────────────────────────────────────────────────────────

def add_to_history(city: str, country: str, temp: float, description: str):
    history = []
    if HISTORY_FILE.exists():
        try:
            history = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            history = []

    entry = {
        "date":        datetime.now().strftime("%d/%m/%Y %H:%M"),
        "ville":       city,
        "pays":        country,
        "temperature": f"{temp:.1f}°C",
        "conditions":  description,
    }
    history.insert(0, entry)
    history = history[:50]  # garder les 50 dernières entrées

    try:
        HISTORY_FILE.write_text(json.dumps(history, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError:
        pass

def print_history(limit: int = 10):
    if not HISTORY_FILE.exists():
        print(f"\n  {C.DIM}Aucun historique disponible.{C.RESET}\n")
        return

    try:
        history = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        print(f"\n  {C.RED}❌  Impossible de lire l'historique.{C.RESET}\n")
        return

    if not history:
        print(f"\n  {C.DIM}L'historique est vide.{C.RESET}\n")
        return

    W = 55
    print()
    print(f"{C.CYAN}┌{'─' * (W - 2)}┐{C.RESET}")
    print(f"{C.CYAN}│{C.RESET}{C.BOLD}  📜  Historique des {min(limit, len(history))} dernières recherches{C.RESET}")
    print(f"{C.CYAN}├{'─' * (W - 2)}┤{C.RESET}")

    for i, entry in enumerate(history[:limit]):
        date    = entry.get("date", "—")
        ville   = entry.get("ville", "—")
        pays    = entry.get("pays", "—")
        temp    = entry.get("temperature", "—")
        cond    = entry.get("conditions", "—")
        num     = f"{C.DIM}{i+1:2}.{C.RESET}"
        line    = f"  {num} {C.BOLD}{C.WHITE}{ville}, {pays}{C.RESET}  {get_temp_color(float(temp.replace('°C','').strip()))}{temp}{C.RESET}  {C.DIM}{cond}  [{date}]{C.RESET}"
        print(f"{C.CYAN}│{C.RESET}{line}")

    print(f"{C.CYAN}└{'─' * (W - 2)}┘{C.RESET}")
    print()

# ─────────────────────────────────────────────────────────────────────────────
# AFFICHAGE
# ─────────────────────────────────────────────────────────────────────────────

def print_banner():
    print()
    print(f"{C.BG_BLUE}{C.WHITE}{C.BOLD}  🌍  SCRIPT MÉTÉO — OpenWeatherMap  {C.RESET}")
    print(f"{C.DIM}{'─' * 40}{C.RESET}")

def print_weather(data: dict, demo: bool = False):
    city        = data.get("name", "Inconnue")
    country     = data.get("sys", {}).get("country", "??")
    temp        = data["main"]["temp"]
    feels_like  = data["main"]["feels_like"]
    temp_min    = data["main"]["temp_min"]
    temp_max    = data["main"]["temp_max"]
    humidity    = data["main"]["humidity"]
    pressure    = data["main"]["pressure"]
    description = data["weather"][0]["description"].capitalize()
    main_cond   = data["weather"][0]["main"]
    wind_speed  = ms_to_kmh(data["wind"]["speed"])
    wind_deg    = data["wind"].get("deg", 0)
    visibility  = data.get("visibility", None)
    clouds      = data["clouds"]["all"]
    sunrise_ts  = data["sys"]["sunrise"]
    sunset_ts   = data["sys"]["sunset"]
    icon        = get_weather_icon(main_cond)
    temp_color  = get_temp_color(temp)

    sunrise = datetime.fromtimestamp(sunrise_ts).strftime("%H:%M")
    sunset  = datetime.fromtimestamp(sunset_ts).strftime("%H:%M")

    W = 44
    top    = f"┌{'─' * (W - 2)}┐"
    bot    = f"└{'─' * (W - 2)}┘"
    sep    = f"├{'─' * (W - 2)}┤"

    def row(label: str, value: str, color: str = C.WHITE) -> str:
        return f"{C.CYAN}│{C.RESET}  {C.DIM}{label:<18}{C.RESET}{color}{value}{C.RESET}"

    demo_tag = f"  {C.YELLOW}[MODE DÉMO]{C.RESET}" if demo else ""
    print()
    print(f"{C.CYAN}{top}{C.RESET}{demo_tag}")
    print(f"{C.CYAN}│{C.RESET}  {icon} {C.BOLD}{C.WHITE}{city}, {country}{C.RESET}")
    print(f"{C.CYAN}{sep}{C.RESET}")
    print(row("🌡  Température",  f"{temp:.1f}°C  (ressenti {feels_like:.1f}°C)", temp_color))
    print(row("↕  Min / Max",     f"{temp_min:.1f}°C  /  {temp_max:.1f}°C"))
    print(row("🌤  Conditions",   description, C.YELLOW))
    print(row("💧 Humidité",      get_humidity_bar(humidity), C.CYAN))
    print(row("💨 Vent",          f"{wind_speed} km/h  ({get_wind_direction(wind_deg)}) — {get_wind_strength(wind_speed)}", C.CYAN))
    print(row("🔵 Pression",      f"{pressure} hPa"))
    if visibility is not None:
        print(row("👁  Visibilité",  f"{visibility / 1000:.1f} km"))
    print(row("☁  Couverture",    f"{clouds}% de nuages"))
    print(f"{C.CYAN}{sep}{C.RESET}")
    print(row("🌅 Lever soleil",  sunrise, C.YELLOW))
    print(row("🌇 Coucher soleil",sunset,  C.MAGENTA))
    print(f"{C.CYAN}{bot}{C.RESET}")
    print(f"  {C.DIM}Mis à jour le {datetime.now().strftime('%d/%m/%Y à %H:%M')}{C.RESET}")
    print()

    # Enregistrement dans l'historique (sauf en mode démo)
    if not demo:
        add_to_history(city, country, temp, description)

def print_forecast(data: dict, demo: bool = False):
    city = data.get("city", {}).get("name", "Inconnue")
    country = data.get("city", {}).get("country", "??")
    
    daily = {}
    for item in data.get("list", []):
        if "dt_txt" in item:
            date_str = item["dt_txt"][:10]
        else:
            date_str = datetime.fromtimestamp(item["dt"]).strftime("%Y-%m-%d")
        if date_str not in daily:
            daily[date_str] = []
        daily[date_str].append(item)
    
    W = 44
    top    = f"┌{'─' * (W - 2)}┐"
    bot    = f"└{'─' * (W - 2)}┘"
    sep    = f"├{'─' * (W - 2)}┤"

    demo_tag = f"  {C.YELLOW}[MODE DÉMO]{C.RESET}" if demo else ""
    print()
    print(f"{C.CYAN}{top}{C.RESET}{demo_tag}")
    print(f"{C.CYAN}│{C.RESET}  📅 {C.BOLD}{C.WHITE}Prévisions 5 jours - {city}, {country}{C.RESET}")
    print(f"{C.CYAN}{sep}{C.RESET}")

    days = sorted(daily.keys())[:5]
    for day in days:
        items = daily[day]
        t_min = min(i["main"]["temp_min"] for i in items)
        t_max = max(i["main"]["temp_max"] for i in items)
        
        midday_item = items[0]
        for i in items:
            if "12:00:00" in i.get("dt_txt", ""):
                midday_item = i
                break
        
        main_cond = midday_item["weather"][0]["main"]
        icon = get_weather_icon(main_cond)
        desc = midday_item["weather"][0]["description"].capitalize()
        
        d_obj = datetime.strptime(day, "%Y-%m-%d")
        jour = ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"][d_obj.weekday()]
        date_fmt = f"{jour} {d_obj.strftime('%d/%m')}"
        
        temp_str = f"{t_min:.1f}° / {t_max:.1f}°"
        
        print(f"{C.CYAN}│{C.RESET}  {C.DIM}{date_fmt:<10}{C.RESET} {icon} {temp_str:<15} {C.YELLOW}{desc}{C.RESET}")

    print(f"{C.CYAN}{bot}{C.RESET}")
    print()

# ─────────────────────────────────────────────────────────────────────────────
# API & DONNÉES DÉMO
# ─────────────────────────────────────────────────────────────────────────────

def get_demo_data(city: str) -> dict:
    """Retourne des données fictives pour tester sans API."""
    key = city.lower()
    if key in DEMO_DATA:
        return DEMO_DATA[key]
    # Génère une entrée générique si la ville n'est pas dans la liste
    return {
        "name": city.title(),
        "sys": {"country": "XX", "sunrise": 1712472000, "sunset": 1712520000},
        "main": {"temp": 20.0, "feels_like": 19.5, "temp_min": 15.0, "temp_max": 25.0,
                 "humidity": 60, "pressure": 1013},
        "weather": [{"main": "Clear", "description": "données de démonstration"}],
        "wind": {"speed": 3.5, "deg": 180},
        "visibility": 10000, "clouds": {"all": 20},
    }

def get_demo_forecast(city: str) -> dict:
    return {
        "city": {"name": city.title(), "country": "XX"},
        "list": [
            {
                "dt": int(time.time()) + 86400 * i,
                "dt_txt": datetime.fromtimestamp(int(time.time()) + 86400 * i).strftime("%Y-%m-%d 12:00:00"),
                "main": {"temp_min": 10+i, "temp_max": 20+i},
                "weather": [{"main": "Clouds", "description": "nuageux"}]
            } for i in range(5)
        ]
    }

def fetch_forecast(city: str, api_key: str, lang: str = DEFAULT_LANG) -> dict:
    params = {"q": city, "appid": api_key, "units": DEFAULT_UNITS, "lang": lang}
    try:
        response = requests.get(API_FORECAST_URL, params=params, timeout=10)
    except requests.exceptions.ConnectionError:
        raise ConnectionError("❌  Impossible de joindre l'API. Vérifiez votre connexion Internet.")
    except requests.exceptions.Timeout:
        raise TimeoutError("❌  L'API n'a pas répondu à temps (timeout 10 s). Réessayez plus tard.")

    if response.status_code == 200:
        return response.json()
    elif response.status_code == 401:
        raise PermissionError("❌  Clé API invalide ou non encore activée.")
    elif response.status_code == 404:
        raise LookupError(f"❌  Ville introuvable : « {city} ».")
    elif response.status_code == 429:
        raise RuntimeError("❌  Quota API dépassé. Attendez quelques minutes.")
    else:
        raise RuntimeError(f"❌  Erreur inattendue de l'API (code HTTP {response.status_code}).")

def fetch_weather(city: str, api_key: str, lang: str = DEFAULT_LANG) -> dict:
    """Interroge l'API OpenWeatherMap et retourne les données JSON."""
    # Vérifier le cache d'abord
    cached = get_from_cache(city)
    if cached:
        return cached

    params = {"q": city, "appid": api_key, "units": DEFAULT_UNITS, "lang": lang}

    try:
        response = requests.get(API_BASE_URL, params=params, timeout=10)
    except requests.exceptions.ConnectionError:
        raise ConnectionError("❌  Impossible de joindre l'API. Vérifiez votre connexion Internet.")
    except requests.exceptions.Timeout:
        raise TimeoutError("❌  L'API n'a pas répondu à temps (timeout 10 s). Réessayez plus tard.")

    if response.status_code == 200:
        data = response.json()
        set_in_cache(city, data)
        return data
    elif response.status_code == 401:
        raise PermissionError(
            "❌  Clé API invalide ou non encore activée.\n"
            "    → Les nouvelles clés peuvent mettre jusqu'à 2h à s'activer.\n"
            "    → Vérifiez OPENWEATHER_API_KEY dans votre fichier .env"
        )
    elif response.status_code == 404:
        raise LookupError(f"❌  Ville introuvable : « {city} »\n    → Vérifiez l'orthographe ou essayez en anglais.")
    elif response.status_code == 429:
        raise RuntimeError("❌  Quota API dépassé. Attendez quelques minutes.")
    else:
        raise RuntimeError(f"❌  Erreur inattendue de l'API (code HTTP {response.status_code}).")

# ─────────────────────────────────────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────────────────────────────────────

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="meteo.py",
        description="Affiche la météo actuelle d'une ou plusieurs villes.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Exemples :\n"
            "  python meteo.py Paris\n"
            "  python meteo.py Paris Lyon Marseille\n"
            "  python meteo.py --demo Paris\n"
            "  python meteo.py --historique\n"
            "  python meteo.py --vider-cache\n"
            "  python meteo.py --json Paris\n\n"
            "Villes de démo disponibles : Paris, Montreal, \"New York\", Tokyo, Dakar\n\n"
            "Configuration :\n"
            "  Créez un fichier .env avec : OPENWEATHER_API_KEY=votre_clé"
        )
    )
    parser.add_argument(
        "villes", nargs="*", default=["Newark"],
        help="Nom(s) de ville(s) — plusieurs villes possibles (défaut: Newark)"
    )
    parser.add_argument(
        "--lang", default=DEFAULT_LANG,
        help="Langue des descriptions (fr, en, es…) — défaut : en"
    )
    parser.add_argument(
        "--demo", action="store_true",
        help="Mode démonstration : utilise des données fictives (pas besoin de clé API)"
    )
    parser.add_argument(
        "-i", "--interactif", action="store_true",
        help="Mode interactif : recherche en boucle sans relancer le script"
    )
    parser.add_argument(
        "-p", "--previsions", action="store_true",
        help="Affiche les prévisions sur 5 jours"
    )
    parser.add_argument(
        "--json", action="store_true",
        help="Affiche les données brutes en JSON"
    )
    parser.add_argument(
        "--historique", action="store_true",
        help="Affiche les dernières recherches"
    )
    parser.add_argument(
        "--vider-cache", action="store_true",
        help="Supprime le cache local"
    )
    return parser.parse_args()

# ─────────────────────────────────────────────────────────────────────────────
# POINT D'ENTRÉE
# ─────────────────────────────────────────────────────────────────────────────

def main():
    if sys.platform == "win32":
        os.system("color")

    print_banner()
    args = parse_args()

    # ── Actions sans ville ────────────────────────────────────────────────────
    if args.historique:
        print_history()
        return

    if args.vider_cache:
        clear_cache()
        return

    # ── Mode interactif ───────────────────────────────────────────────────────
    if args.interactif:
        print(f"  {C.CYAN}🔁  Mode Interactif lancé. (Tapez 'q' ou 'quitter' pour arrêter){C.RESET}\n")
        
        api_key = os.getenv(API_KEY_ENV)
        if not args.demo and not api_key:
            print(f"{C.RED}❌  Clé API manquante !{C.RESET}")
            sys.exit(1)

        while True:
            try:
                city = input(f"  {C.BOLD}Ville > {C.RESET}").strip()
                if not city:
                    continue
                if city.lower() in ('q', 'quitter', 'quit', 'exit'):
                    print(f"  {C.DIM}Fin du mode interactif.{C.RESET}\n")
                    break
                    
                print(f"  🔍  Recherche : {C.BOLD}{city}{C.RESET}…")
                if args.demo:
                    if args.previsions:
                        data = get_demo_forecast(city)
                        if args.json:
                            print(json.dumps(data, ensure_ascii=False, indent=2))
                        else:
                            print_forecast(data, demo=True)
                    else:
                        data = get_demo_data(city)
                        if args.json:
                            print(json.dumps(data, ensure_ascii=False, indent=2))
                        else:
                            print_weather(data, demo=True)
                else:
                    try:
                        if args.previsions:
                            data = fetch_forecast(city, api_key, args.lang)
                            if args.json:
                                print(json.dumps(data, ensure_ascii=False, indent=2))
                            else:
                                print_forecast(data, demo=False)
                        else:
                            data = fetch_weather(city, api_key, args.lang)
                            if args.json:
                                print(json.dumps(data, ensure_ascii=False, indent=2))
                            else:
                                print_weather(data, demo=False)
                    except (LookupError, PermissionError, ConnectionError, TimeoutError, RuntimeError) as e:
                        print(f"\n{C.RED}{e}{C.RESET}\n")
                    except Exception as e:
                        print(f"\n{C.RED}❌  Erreur inattendue pour « {city} » : {e}{C.RESET}\n")
            except (KeyboardInterrupt, EOFError):
                print(f"\n  {C.DIM}Fin du mode interactif.{C.RESET}\n")
                break
        return

    # ── Vérification des villes ───────────────────────────────────────────────
    if not args.villes:
        if args.demo:
            # Mode démo sans ville : affiche toutes les villes de démo
            print(f"  {C.YELLOW}Mode démo — affichage de toutes les villes de démonstration{C.RESET}\n")
            for city in DEMO_DATA:
                if args.previsions:
                    data = get_demo_forecast(city)
                    if args.json:
                        print(json.dumps(data, ensure_ascii=False, indent=2))
                    else:
                        print_forecast(data, demo=True)
                else:
                    data = get_demo_data(city)
                    if args.json:
                        print(json.dumps(data, ensure_ascii=False, indent=2))
                    else:
                        print_weather(data, demo=True)
            return
        else:
            print(f"  {C.RED}❌  Aucune ville spécifiée.{C.RESET}")
            print(f"  Usage : {C.CYAN}python meteo.py <ville>{C.RESET}")
            print(f"  Aide  : {C.CYAN}python meteo.py --help{C.RESET}")
            print(f"  Interactif : {C.CYAN}python meteo.py -i{C.RESET}\n")
            sys.exit(1)

    # ── Mode démo ────────────────────────────────────────────────────────────
    if args.demo:
        print(f"  {C.YELLOW}⚠  Mode démonstration activé — données fictives{C.RESET}\n")
        for city in args.villes:
            if args.previsions:
                data = get_demo_forecast(city)
                if args.json:
                    print(json.dumps(data, ensure_ascii=False, indent=2))
                else:
                    print_forecast(data, demo=True)
            else:
                data = get_demo_data(city)
                if args.json:
                    print(json.dumps(data, ensure_ascii=False, indent=2))
                else:
                    print_weather(data, demo=True)
        return

    # ── Mode réel : vérification clé API ─────────────────────────────────────
    api_key = os.getenv(API_KEY_ENV)
    if not api_key:
        print(f"{C.RED}❌  Clé API manquante !{C.RESET}")
        print(f"   Créez un fichier {C.YELLOW}.env{C.RESET} avec :")
        print(f"   {C.CYAN}OPENWEATHER_API_KEY=votre_clé_ici{C.RESET}")
        print(f"   Clé gratuite sur : {C.BLUE}https://openweathermap.org/api{C.RESET}")
        print(f"\n   💡 En attendant, utilisez le mode démo :")
        print(f"   {C.CYAN}python meteo.py --demo Paris{C.RESET}\n")
        sys.exit(1)

    # ── Appels API pour chaque ville ─────────────────────────────────────────
    errors = []
    for city in args.villes:
        print(f"  🔍  Recherche : {C.BOLD}{city}{C.RESET}…")
        try:
            if args.previsions:
                data = fetch_forecast(city, api_key, args.lang)
                if args.json:
                    print(json.dumps(data, ensure_ascii=False, indent=2))
                else:
                    print_forecast(data, demo=False)
            else:
                data = fetch_weather(city, api_key, args.lang)
                if args.json:
                    print(json.dumps(data, ensure_ascii=False, indent=2))
                else:
                    print_weather(data, demo=False)
        except (LookupError, PermissionError, ConnectionError, TimeoutError, RuntimeError) as e:
            print(f"\n{C.RED}{e}{C.RESET}\n")
            errors.append(city)
        except Exception as e:
            print(f"\n{C.RED}❌  Erreur inattendue pour « {city} » : {e}{C.RESET}\n")
            errors.append(city)

    if errors:
        sys.exit(1)

if __name__ == "__main__":
    main()
