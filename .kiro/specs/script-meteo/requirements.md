# Requirements — Script Météo

## Objectif du projet

Créer un script Python qui récupère et affiche les informations météorologiques d'une ville donnée.

## Fonctionnalités souhaitées

1. **Saisie de la ville** : L'utilisateur peut entrer le nom d'une ville.
2. **Récupération des données** : Le script interroge une API météo (ex: OpenWeatherMap).
3. **Affichage des résultats** : Le script affiche :
   - La température actuelle (°C)
   - La description du temps (ex: "Partiellement nuageux")
   - L'humidité (%)
   - La vitesse du vent (km/h) 
   Nom de la ville et du pays (tel que normalisé par l'API)
   - Heure locale de la ville
4. **Gestion des erreurs** : Message clair si la ville est introuvable ou si l'API est inaccessible.

## Contraintes techniques

- **Langage** : Python 3
- **Librairies autorisées** : `requests`, `json`
- **Clé API** : Lue depuis une variable d'environnement ou un fichier `.env`

## Critères de succès

- Le script s'exécute en ligne de commande : `python meteo.py <nom_ville>`
- Les données s'affichent proprement dans le terminal
- Le code est bien commenté et lisible

## Questions ouvertes

- Quelle API météo utiliser ? (OpenWeatherMap Free Tier recommandé)
- Faut-il gérer plusieurs langues pour les descriptions météo ?
- Doit-on sauvegarder l'historique des recherches ?
