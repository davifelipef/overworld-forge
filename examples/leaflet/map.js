"use strict";

const METADATA_URL = "../../output/web/metadata.json";

const TEST_LOCATIONS = [
    { name: "São Paulo", lat: -23.5505, lng: -46.6333 },
    { name: "Tokyo", lat: 35.6762, lng: 139.6503 },
    { name: "London", lat: 51.5074, lng: -0.1278 },
    { name: "New York", lat: 40.7128, lng: -74.0060 },
    { name: "Cairo", lat: 30.0444, lng: 31.2357 },
    { name: "Sydney", lat: -33.8688, lng: 151.2093 },
];

async function loadMetadata() {
    const response = await fetch(METADATA_URL);

    if (!response.ok) {
        throw new Error(
            `Failed to load metadata: ${response.status}`
        );
    }

    return response.json();
}

function createCRS(metadata) {
    const { west, south, east, north } = metadata.bounds;

    const width = metadata.levels[0].width;
    const height = metadata.levels[0].height;

    return L.extend({}, L.CRS.EPSG4326, {
        transformation: new L.Transformation(
            width / (east - west),
            -west * width / (east - west),
            -height / (north - south),
            north * height / (north - south)
        ),

        scale(zoom) {
            return Math.pow(2, zoom);
        },

        zoom(scale) {
            return Math.log2(scale);
        }
    });
}

function createMap(metadata) {
    const { west, south, east, north } = metadata.bounds;

    const bounds = L.latLngBounds(
        [south, west],
        [north, east]
    );

    const map = L.map("map", {
        crs: createCRS(metadata),
        minZoom: metadata.min_zoom,
        maxZoom: metadata.max_zoom + 4,
        maxBounds: bounds,
        maxBoundsViscosity: 1,
        zoomSnap: 1,
        zoomDelta: 1,
        worldCopyJump: false,
        attributionControl: true
    });

    const metadataURL = new URL(
        METADATA_URL,
        window.location.href
    );

    const tileTemplate = new URL(
        metadata.tile_url_template,
        metadataURL
    ).href.replace(/%7B/gi, "{").replace(/%7D/gi, "}");

    L.tileLayer(tileTemplate, {
        tileSize: metadata.tile_size,
        minZoom: metadata.min_zoom,
        maxNativeZoom: metadata.max_zoom,
        maxZoom: metadata.max_zoom + 4,
        bounds,
        noWrap: true,
        attribution: "OverworldForge | Natural Earth"
    }).addTo(map);

    map.fitBounds(bounds);

    return map;
}

function addTestMarkers(map) {
    for (const location of TEST_LOCATIONS) {
        L.circleMarker(
            [location.lat, location.lng],
            {
                radius: 5,
                color: "#ffffff",
                weight: 2,
                fillColor: "#ff3333",
                fillOpacity: 1
            }
        )
            .bindPopup(
                `<strong>${location.name}</strong><br>` +
                `Latitude: ${location.lat}<br>` +
                `Longitude: ${location.lng}`
            )
            .addTo(map);
    }
}

function configureStatus(map, metadata) {
    const status = document.getElementById("status");

    function updateStatus() {
        const center = map.getCenter();

        status.textContent = [
            `OverworldForge ${metadata.generator.version}`,
            `Projection: ${metadata.projection}`,
            `Zoom: ${map.getZoom()}`,
            `Native max zoom: ${metadata.max_zoom}`,
            `Latitude: ${center.lat.toFixed(4)}`,
            `Longitude: ${center.lng.toFixed(4)}`
        ].join("\n");
    }

    map.on("move zoom", updateStatus);

    updateStatus();
}

async function initialize() {
    try {
        const metadata = await loadMetadata();
        const map = createMap(metadata);

        addTestMarkers(map);
        configureStatus(map, metadata);
    } catch (error) {
        console.error(error);

        document.getElementById("status").textContent =
            error.message;
    }
}

initialize();