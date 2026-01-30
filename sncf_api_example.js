#!/usr/bin/env node
/**
 * Exemples d'utilisation de l'API SNCF en JavaScript/Node.js
 */

// Votre clé API SNCF
const API_KEY = '987f0d9b-17ba-4ade-b8a6-c6aeff3c4d5a';
const BASE_URL = 'https://api.sncf.com/v1';

// Créer les headers d'authentification (Basic Auth)
const authHeader = 'Basic ' + Buffer.from(API_KEY + ':').toString('base64');

/**
 * Récupère les modes de transport disponibles
 */
async function getCommercialModes() {
    const url = `${BASE_URL}/coverage/sncf/commercial_modes`;

    try {
        const response = await fetch(url, {
            headers: {
                'Authorization': authHeader
            }
        });

        const data = await response.json();

        console.log('=== Modes de transport disponibles ===');
        data.commercial_modes.forEach(mode => {
            console.log(`- ${mode.name} (ID: ${mode.id})`);
        });

        return data;
    } catch (error) {
        console.error('Erreur:', error);
    }
}

/**
 * Recherche d'itinéraires entre deux lieux
 */
async function getJourney(fromPlace, toPlace, datetime = null) {
    if (!datetime) {
        const now = new Date();
        datetime = now.toISOString().replace(/[-:]/g, '').split('.')[0];
    }

    const url = `${BASE_URL}/coverage/sncf/journeys?from=${fromPlace}&to=${toPlace}&datetime=${datetime}`;

    try {
        const response = await fetch(url, {
            headers: {
                'Authorization': authHeader
            }
        });

        const data = await response.json();

        console.log(`\n=== Itinéraires de ${fromPlace} à ${toPlace} ===`);

        if (data.journeys) {
            data.journeys.forEach((journey, i) => {
                const duration = journey.duration || 0;
                const hours = Math.floor(duration / 3600);
                const minutes = Math.floor((duration % 3600) / 60);

                console.log(`\nItinéraire ${i + 1}:`);
                console.log(`  Durée: ${hours}h${minutes.toString().padStart(2, '0')}`);
                console.log(`  Départ: ${journey.departure_date_time || 'N/A'}`);
                console.log(`  Arrivée: ${journey.arrival_date_time || 'N/A'}`);
                console.log(`  Nb de correspondances: ${journey.nb_transfers || 0}`);
            });
        } else {
            console.log('Aucun itinéraire trouvé');
        }

        return data;
    } catch (error) {
        console.error('Erreur:', error);
    }
}

/**
 * Récupère les prochains départs depuis une gare
 */
async function getDepartures(stopAreaId, datetime = null) {
    if (!datetime) {
        const now = new Date();
        datetime = now.toISOString().replace(/[-:]/g, '').split('.')[0];
    }

    const url = `${BASE_URL}/coverage/sncf/stop_areas/${stopAreaId}/departures?datetime=${datetime}`;

    try {
        const response = await fetch(url, {
            headers: {
                'Authorization': authHeader
            }
        });

        const data = await response.json();

        console.log(`\n=== Prochains départs depuis ${stopAreaId} ===`);

        if (data.departures) {
            data.departures.slice(0, 10).forEach(departure => {
                const route = departure.route || {};
                const stopDateTime = departure.stop_date_time || {};

                console.log(`\n${route.name || 'N/A'}`);
                console.log(`  Départ: ${stopDateTime.departure_date_time || 'N/A'}`);
                console.log(`  Direction: ${route.direction?.name || 'N/A'}`);
            });
        } else {
            console.log('Aucun départ trouvé');
        }

        return data;
    } catch (error) {
        console.error('Erreur:', error);
    }
}

/**
 * Recherche de lieux (gares, villes, etc.)
 */
async function searchPlaces(query) {
    const url = `${BASE_URL}/coverage/sncf/places?q=${encodeURIComponent(query)}`;

    try {
        const response = await fetch(url, {
            headers: {
                'Authorization': authHeader
            }
        });

        const data = await response.json();

        console.log(`\n=== Résultats pour '${query}' ===`);

        if (data.places) {
            data.places.slice(0, 10).forEach(place => {
                console.log(`\n${place.name || 'N/A'}`);
                console.log(`  Type: ${place.embedded_type || 'N/A'}`);
                console.log(`  ID: ${place.id || 'N/A'}`);
            });
        } else {
            console.log('Aucun lieu trouvé');
        }

        return data;
    } catch (error) {
        console.error('Erreur:', error);
    }
}

// Exemples d'utilisation
(async () => {
    // Exemple 1: Lister les modes de transport
    await getCommercialModes();

    // Exemple 2: Chercher des itinéraires Paris -> Lyon
    await getJourney('admin:fr:75056', 'admin:fr:69123', '20260130T140010');

    // Exemple 3: Prochains départs à Montparnasse
    await getDepartures('stop_area:SNCF:87391003', '20260130T140010');

    // Exemple 4: Rechercher des gares
    await searchPlaces('Gare de Lyon');
})();
