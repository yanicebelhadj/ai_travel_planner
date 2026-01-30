# Guide d'utilisation de l'API SNCF

## Authentification

**Clé API** : `987f0d9b-17ba-4ade-b8a6-c6aeff3c4d5a`

**⚠️ IMPORTANT** : Ne partagez jamais votre clé API publiquement (GitHub, forums, etc.)

### Méthode d'authentification

L'API utilise HTTP Basic Authentication :
- **Username** : Votre clé API
- **Password** : Laisser vide

## URL de base

```
https://api.sncf.com/v1
```

## Exemples d'utilisation

### 1. Avec curl (ligne de commande)

```bash
# Lister les modes de transport
curl -u "987f0d9b-17ba-4ade-b8a6-c6aeff3c4d5a:" \
  "https://api.sncf.com/v1/coverage/sncf/commercial_modes"

# Rechercher des itinéraires Paris -> Lyon
curl -u "987f0d9b-17ba-4ade-b8a6-c6aeff3c4d5a:" \
  "https://api.sncf.com/v1/coverage/sncf/journeys?from=admin:fr:75056&to=admin:fr:69123&datetime=20260130T140010"

# Prochains départs à Montparnasse
curl -u "987f0d9b-17ba-4ade-b8a6-c6aeff3c4d5a:" \
  "https://api.sncf.com/v1/coverage/sncf/stop_areas/stop_area:SNCF:87391003/departures?datetime=20260130T140010"

# Rechercher des gares
curl -u "987f0d9b-17ba-4ade-b8a6-c6aeff3c4d5a:" \
  "https://api.sncf.com/v1/coverage/sncf/places?q=Lyon"
```

### 2. Avec Python

Voir le fichier [sncf_api_example.py](sncf_api_example.py)

```bash
# Installer la dépendance
pip install requests

# Exécuter
python sncf_api_example.py
```

### 3. Avec JavaScript/Node.js

Voir le fichier [sncf_api_example.js](sncf_api_example.js)

```bash
# Exécuter (pas besoin d'installation, utilise fetch natif de Node.js 18+)
node sncf_api_example.js
```

## Endpoints principaux

### 1. Modes de transport
```
GET /coverage/sncf/commercial_modes
```
Liste tous les modes de transport disponibles (TGV, TER, Intercités, etc.)

### 2. Recherche d'itinéraires
```
GET /coverage/sncf/journeys?from={départ}&to={arrivée}&datetime={date}
```
Paramètres :
- `from` : Code admin du lieu de départ (ex: `admin:fr:75056`)
- `to` : Code admin du lieu d'arrivée (ex: `admin:fr:69123`)
- `datetime` : Date/heure au format `YYYYMMDDTHHmmss`

### 3. Départs en temps réel
```
GET /coverage/sncf/stop_areas/{stop_area_id}/departures?datetime={date}
```
Paramètres :
- `stop_area_id` : ID de la gare (ex: `stop_area:SNCF:87391003`)
- `datetime` : Date/heure au format `YYYYMMDDTHHmmss`

### 4. Recherche de lieux
```
GET /coverage/sncf/places?q={recherche}
```
Paramètres :
- `q` : Texte à rechercher (nom de ville, gare, etc.)

### 5. Arrivées en temps réel
```
GET /coverage/sncf/stop_areas/{stop_area_id}/arrivals?datetime={date}
```

### 6. Informations sur une gare
```
GET /coverage/sncf/stop_areas/{stop_area_id}
```

## Codes de quelques villes principales

| Ville | Code admin |
|-------|------------|
| Paris | admin:fr:75056 |
| Lyon | admin:fr:69123 |
| Marseille | admin:fr:13055 |
| Toulouse | admin:fr:31555 |
| Bordeaux | admin:fr:33063 |
| Nice | admin:fr:06088 |
| Nantes | admin:fr:44109 |
| Lille | admin:fr:59350 |

## Codes de quelques gares principales

| Gare | Code stop_area |
|------|----------------|
| Paris Montparnasse | stop_area:SNCF:87391003 |
| Paris Gare de Lyon | stop_area:SNCF:87686006 |
| Paris Nord | stop_area:SNCF:87271007 |
| Lyon Part Dieu | stop_area:SNCF:87723197 |
| Marseille St-Charles | stop_area:SNCF:87751008 |

## Format de date/heure

Le format utilisé est `YYYYMMDDTHHmmss` :
- `YYYY` : Année (ex: 2026)
- `MM` : Mois (01-12)
- `DD` : Jour (01-31)
- `T` : Séparateur
- `HH` : Heure (00-23)
- `mm` : Minutes (00-59)
- `ss` : Secondes (00-59)

Exemple : `20260130T140010` = 30 janvier 2026 à 14h00:10

## Ressources utiles

- Documentation officielle : https://www.digital.sncf.com/startup/api
- Support : [Contacter SNCF Digital](https://www.digital.sncf.com/startup/api)

## Bonnes pratiques

1. **Respecter les limites** : Ne faites pas trop de requêtes simultanées
2. **Gérer les erreurs** : L'API peut retourner des erreurs 4xx ou 5xx
3. **Cacher les résultats** : Pour éviter des requêtes inutiles
4. **Ne jamais exposer votre clé** : Gardez-la secrète et ne la commitez pas sur GitHub
