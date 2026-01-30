#!/usr/bin/env python3
"""
Exemples d'utilisation de l'API SNCF
"""

import requests
from datetime import datetime

# Votre clé API SNCF
API_KEY = "987f0d9b-17ba-4ade-b8a6-c6aeff3c4d5a"
BASE_URL = "https://api.sncf.com/v1"

# Configuration de l'authentification
auth = (API_KEY, '')


def get_commercial_modes():
    """Récupère les modes de transport disponibles"""
    url = f"{BASE_URL}/coverage/sncf/commercial_modes"
    response = requests.get(url, auth=auth)

    if response.status_code == 200:
        data = response.json()
        print("=== Modes de transport disponibles ===")
        for mode in data['commercial_modes']:
            print(f"- {mode['name']} (ID: {mode['id']})")
    else:
        print(f"Erreur: {response.status_code}")

    return response.json()


def get_journey(from_place, to_place, datetime_str=None):
    """
    Recherche d'itinéraires entre deux lieux

    Args:
        from_place: Code admin du lieu de départ (ex: 'admin:fr:75056' pour Paris)
        to_place: Code admin du lieu d'arrivée (ex: 'admin:fr:69123' pour Lyon)
        datetime_str: Date/heure au format YYYYMMDDTHHmmss (optionnel)
    """
    if datetime_str is None:
        datetime_str = datetime.now().strftime("%Y%m%dT%H%M%S")

    url = f"{BASE_URL}/coverage/sncf/journeys"
    params = {
        'from': from_place,
        'to': to_place,
        'datetime': datetime_str
    }

    response = requests.get(url, auth=auth, params=params)

    if response.status_code == 200:
        data = response.json()
        print(f"\n=== Itinéraires de {from_place} à {to_place} ===")

        if 'journeys' in data:
            for i, journey in enumerate(data['journeys'], 1):
                duration = journey.get('duration', 0)
                hours = duration // 3600
                minutes = (duration % 3600) // 60

                print(f"\nItinéraire {i}:")
                print(f"  Durée: {hours}h{minutes:02d}")
                print(f"  Départ: {journey.get('departure_date_time', 'N/A')}")
                print(f"  Arrivée: {journey.get('arrival_date_time', 'N/A')}")
                print(f"  Nb de correspondances: {journey.get('nb_transfers', 0)}")
        else:
            print("Aucun itinéraire trouvé")
    else:
        print(f"Erreur: {response.status_code}")

    return response.json()


def get_departures(stop_area_id, datetime_str=None):
    """
    Récupère les prochains départs depuis une gare

    Args:
        stop_area_id: ID de la zone d'arrêt (ex: 'stop_area:SNCF:87391003' pour Montparnasse)
        datetime_str: Date/heure au format YYYYMMDDTHHmmss (optionnel)
    """
    if datetime_str is None:
        datetime_str = datetime.now().strftime("%Y%m%dT%H%M%S")

    url = f"{BASE_URL}/coverage/sncf/stop_areas/{stop_area_id}/departures"
    params = {'datetime': datetime_str}

    response = requests.get(url, auth=auth, params=params)

    if response.status_code == 200:
        data = response.json()
        print(f"\n=== Prochains départs depuis {stop_area_id} ===")

        if 'departures' in data:
            for departure in data['departures'][:10]:  # Afficher les 10 premiers
                route = departure.get('route', {})
                stop_date_time = departure.get('stop_date_time', {})

                print(f"\n{route.get('name', 'N/A')}")
                print(f"  Départ: {stop_date_time.get('departure_date_time', 'N/A')}")
                print(f"  Direction: {route.get('direction', {}).get('name', 'N/A')}")
        else:
            print("Aucun départ trouvé")
    else:
        print(f"Erreur: {response.status_code}")

    return response.json()


def search_places(query):
    """
    Recherche de lieux (gares, villes, etc.)

    Args:
        query: Texte à rechercher (ex: 'Paris', 'Gare de Lyon')
    """
    url = f"{BASE_URL}/coverage/sncf/places"
    params = {'q': query}

    response = requests.get(url, auth=auth, params=params)

    if response.status_code == 200:
        data = response.json()
        print(f"\n=== Résultats pour '{query}' ===")

        if 'places' in data:
            for place in data['places'][:10]:  # Afficher les 10 premiers
                print(f"\n{place.get('name', 'N/A')}")
                print(f"  Type: {place.get('embedded_type', 'N/A')}")
                print(f"  ID: {place.get('id', 'N/A')}")
        else:
            print("Aucun lieu trouvé")
    else:
        print(f"Erreur: {response.status_code}")

    return response.json()


if __name__ == "__main__":
    # Exemple 1: Lister les modes de transport
    get_commercial_modes()

    # Exemple 2: Chercher des itinéraires Paris -> Lyon
    get_journey('admin:fr:75056', 'admin:fr:69123', '20260130T140010')

    # Exemple 3: Prochains départs à Montparnasse
    get_departures('stop_area:SNCF:87391003', '20260130T140010')

    # Exemple 4: Rechercher des gares
    search_places('Gare de Lyon')
