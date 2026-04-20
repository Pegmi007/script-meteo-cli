# Guide d'Utilisation des Commandes CLI - Script Météo

Ce document recense l'ensemble des commandes disponibles pour exploiter pleinement l'application `meteo` en ligne de commande.

> **Prérequis :** L'application doit être installée localement via la commande `pip install -e .` à la racine du projet. Si vous ne l'avez pas installée, vous pouvez remplacer `meteo` par `python meteo.py` dans les commandes ci-dessous.

---

## 1. Météo Actuelle (Par défaut)

Affiche les conditions météorologiques en temps réel pour une ville spécifique.

```bash
meteo Newark
```

## 2. Prévisions sur 5 jours (`-p` ou `--forecast`)

Affiche les prévisions météorologiques détaillées pour les 5 prochains jours.

```bash
meteo -p Newark
```

## 3. Consultations Multiples

Permet de consulter la météo de plusieurs villes à la suite avec une seule commande. Si le nom d'une ville contient des espaces, il doit être entouré de guillemets.

```bash
meteo "New York" Tokyo Dakar
```

## 4. Mode Interactif (`-i` ou `--interactive`)

Lance l'application dans une boucle interactive. Ce mode vous permet de rechercher la météo de plusieurs villes successivement sans avoir à relancer la commande depuis le terminal à chaque fois. Pour quitter, il suffit de taper `quit` ou `exit` (ou de faire `Ctrl+C`).

```bash
meteo -i
```

## 5. Mode Démo (`--demo`)

Exécute l'application hors ligne en utilisant des données fictives. Idéal pour tester l'interface graphique du terminal (TUI) ou lorsque vous n'avez pas de connexion internet ou de clé API configurée.

```bash
meteo --demo Paris
```

## 6. Aide et Options (`-h` ou `--help`)

Affiche l'aide complète générée par l'application, listant tous les arguments et options disponibles.

```bash
meteo --help
```
