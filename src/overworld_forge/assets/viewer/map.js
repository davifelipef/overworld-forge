"use strict";

const METADATA_URL = "/data/metadata.json";

const TEST_LOCATIONS = [
    {
        name: "São Paulo",
        lat: -23.5505,
        lng: -46.6333,
        sprite: "metropolis",
        color: "red"
    },
    {
        name: "Tokyo",
        lat: 35.6762,
        lng: 139.6503,
        sprite: "laboratory",
        color: "blue"
    },
    {
        name: "London",
        lat: 51.5074,
        lng: -0.1278,
        sprite: "castle",
        color: "original"
    },
    {
        name: "New York",
        lat: 40.7128,
        lng: -74.0060,
        sprite: "military-base",
        color: "green"
    },
    {
        name: "Cairo",
        lat: 30.0444,
        lng: 31.2357,
        sprite: "mansion",
        color: "yellow"
    },
    {
        name: "Sydney",
        lat: -33.8688,
        lng: 151.2093,
        sprite: "port",
        color: "purple"
    }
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
        wrapLng: [west, east],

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

function calculateMinZoom(map, metadata) {
    const viewport = map.getSize();

    const baseWidth = metadata.levels[0].width;
    const baseHeight = metadata.levels[0].height;

    const horizontalScale = viewport.x / baseWidth;
    const verticalScale = viewport.y / baseHeight;

    const requiredScale = Math.max(
        horizontalScale,
        verticalScale
    );

    const requiredZoom = Math.log2(requiredScale);

    return Math.max(
        metadata.min_zoom,
        Math.ceil(requiredZoom * 4) / 4
    );
}

function configureViewport(map, metadata) {
    const { south, north } = metadata.bounds;

    const verticalBounds = L.latLngBounds(
        [south, -Infinity],
        [north, Infinity]
    );

    function updateViewport() {
        const previousMinZoom = map.getMinZoom();
        const currentZoom = map.getZoom();

        const minZoom = calculateMinZoom(
            map,
            metadata
        );

        const wasAtMinimum =
            currentZoom <= previousMinZoom + 0.001;

        map.setMinZoom(minZoom);

        if (wasAtMinimum || currentZoom < minZoom) {
            map.setZoom(minZoom, {
                animate: false
            });
        }

        map.panInsideBounds(verticalBounds, {
            animate: false
        });
    }

    map.setMaxBounds(verticalBounds);
    map.on("resize", updateViewport);

    updateViewport();
}

function createMap(metadata) {
    const { west, south, east, north } = metadata.bounds;

    const map = L.map("map", {
        crs: createCRS(metadata),
        minZoom: metadata.min_zoom,
        maxZoom: metadata.max_zoom + 4,
        maxBoundsViscosity: 1,
        zoomSnap: 0.25,
        zoomDelta: 0.25,
        worldCopyJump: true,
        attributionControl: true,
        fadeAnimation: false,
    });

    const metadataURL = new URL(
        METADATA_URL,
        window.location.href
    );

    const METROPOLIS_ICON = L.icon({
        iconUrl: "/sprites/locations/metropolis.png",
        iconSize: [32, 32],
        iconAnchor: [16, 30],
        popupAnchor: [0, -30],
        className: "location-sprite"
    });

    const tileTemplate = new URL(
        metadata.tile_url_template,
        metadataURL
    ).href.replace(/%7B/gi, "{").replace(/%7D/gi, "}");

    map.createPane("backgroundTiles");

    map.getPane("backgroundTiles").style.zIndex = "190";
    map.getPane("backgroundTiles").style.pointerEvents = "none";

    L.tileLayer(tileTemplate, {
        pane: "backgroundTiles",
        tileSize: metadata.tile_size,
        minZoom: metadata.min_zoom,
        minNativeZoom: metadata.min_zoom,
        maxNativeZoom: metadata.min_zoom,
        maxZoom: metadata.max_zoom + 4,
        noWrap: false,
        keepBuffer: 4,
        updateWhenIdle: false,
        updateInterval: 50
    }).addTo(map);

    L.tileLayer(tileTemplate, {
        tileSize: metadata.tile_size,
        minZoom: metadata.min_zoom,
        maxNativeZoom: metadata.max_zoom,
        maxZoom: metadata.max_zoom + 4,
        noWrap: false,
        keepBuffer: 4,
        updateWhenIdle: false,
        updateInterval: 50,
        attribution: "OverworldForge | Natural Earth | GMBA | MODIS/OpenGeoHub | Bedmap3",
    }).addTo(map);

    const center = [
        (south + north) / 2,
        (west + east) / 2
    ];

    const minZoom = calculateMinZoom(
        map,
        metadata
    );

    map.setMinZoom(minZoom);

    map.setView(center, minZoom, {
        animate: false
    });

    configureViewport(map, metadata);

    return map;
}

async function addTestMarkers(map, metadata) {
    const { west, east } = metadata.bounds;
    const worldWidth = east - west;

    const markers = [];

    let currentIconSize = getLocationIconSize(map);

    for (const location of TEST_LOCATIONS) {
        const currentIcon = await LocationSprites.createIcon(
            location.sprite,
            location.color,
            currentIconSize
        );
        for (const offset of [-1, 0, 1]) {
            const marker = L.marker(
                [
                    location.lat,
                    location.lng + offset * worldWidth
                ],
                {
                    icon: currentIcon,
                    title: location.name,
                    alt: location.name,
                    riseOnHover: true
                }
            )
                .bindPopup(
                    `<strong>${location.name}</strong><br>` +
                    `Latitude: ${location.lat}<br>` +
                    `Longitude: ${location.lng}`,
                    {
                        autoPan: false
                    }
                )
                .addTo(map);

            markers.push({
                marker,
                location,
                offset
            });
        }
    }

    function updateMarkers() {
        const center = map.getCenter();

        for (const { marker, location, offset } of markers) {
            const nearestWorld = Math.round(
                (center.lng - location.lng) / worldWidth
            );

            const longitude =
                location.lng +
                (nearestWorld + offset) * worldWidth;

            const currentPosition = marker.getLatLng();

            if (currentPosition.lng !== longitude) {
                marker.setLatLng([
                    location.lat,
                    longitude
                ]);
            }
        }
    }

    function updateMarkerIcons() {
        const newSize = getLocationIconSize(map);

        if (newSize === currentIconSize) {
            return;
        }

        currentIconSize = newSize;

        const anchorY = Math.round(newSize * 30 / 32);

        for (const { marker } of markers) {
            const element = marker.getElement();

            if (!element) {
                continue;
            }

            element.style.width = `${newSize}px`;
            element.style.height = `${newSize}px`;
            element.style.marginLeft = `${-newSize / 2}px`;
            element.style.marginTop = `${-anchorY}px`;

            marker.options.icon.options.popupAnchor = [
                0,
                -anchorY
            ];
        }
    }

    map.on("move", updateMarkers);
    map.on("zoomend", updateMarkerIcons);

    updateMarkers();
}

function configureStatus(map, metadata) {
    const status = document.getElementById("status");

    function updateStatus() {
        const center = map.wrapLatLng(
            map.getCenter()
        );

        status.textContent = [
            `OverworldForge ${metadata.generator.version}`,
            `Projection: ${metadata.projection}`,
            `Zoom: ${map.getZoom().toFixed(2)}`,
            `Min zoom: ${map.getMinZoom().toFixed(2)}`,
            `Native max zoom: ${metadata.max_zoom}`,
            `Latitude: ${center.lat.toFixed(4)}`,
            `Longitude: ${center.lng.toFixed(4)}`
        ].join("\n");
    }

    map.on("move zoom zoomlevelschange", updateStatus);

    updateStatus();
}

function getLocationIconSize(map) {
    const minSize = 16;
    const maxSize = 64;

    const minZoom = map.getMinZoom();
    const maxZoom = map.getMaxZoom();

    const progress = Math.max(
        0,
        Math.min(
            1,
            (map.getZoom() - minZoom) /
            (maxZoom - minZoom)
        )
    );

    return Math.round(
        minSize + (maxSize - minSize) * progress
    );
}

async function initialize() {
    try {
        const metadata = await loadMetadata();
        const map = createMap(metadata);

        await addTestMarkers(map, metadata);
        configureStatus(map, metadata);
    } catch (error) {
        console.error(error);

        document.getElementById("status").textContent =
            error.message;
    }
}

initialize();