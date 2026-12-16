"use strict";

const METADATA_URL = new URL(
    "./data/metadata.json",
    document.baseURI
).href;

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
        bounceAtZoomLimits: false,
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

    let selectedLocationId = null;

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

function createMovementIndicatorIcon(size) {
    const indicatorSize = Math.round(size * 1.8);

    const anchorY =
        Math.round(size * 30 / 32) +
        (indicatorSize - size) / 2;

    return L.divIcon({
        className: "location-movement-indicator",

        iconSize: [
            indicatorSize,
            indicatorSize
        ],

        iconAnchor: [
            indicatorSize / 2,
            anchorY
        ],

        html: `
            <svg
                xmlns="http://www.w3.org/2000/svg"
                viewBox="0 0 120 120"
                shape-rendering="crispEdges"
                aria-hidden="true"
            >
                <g
                    fill="#ffdf00"
                    stroke="#725000"
                    stroke-width="2"
                >
                    <path d="
                        M60 4
                        L49 15
                        H55 V24 H65 V15 H71 Z
                    "/>

                    <path d="
                        M60 116
                        L49 105
                        H55 V96 H65 V105 H71 Z
                    "/>

                    <path d="
                        M4 60
                        L15 49
                        V55 H24 V65 H15 V71 Z
                    "/>

                    <path d="
                        M116 60
                        L105 49
                        V55 H96 V65 H105 V71 Z
                    "/>
                </g>
            </svg>
        `
    });
}

async function initializeLocationMarkers(map, metadata) {
    const { west, east } = metadata.bounds;
    const worldWidth = east - west;

    const markers = [];

    let selectedLocationId = null;
    let movement = null;

    let currentIconSize = getLocationIconSize(map);

    function updateSelection() {
        for (const { marker, location } of markers) {
            const element = marker.getElement();

            if (!element) {
                continue;
            }

            element.classList.toggle(
                "is-selected",
                location.id === selectedLocationId
            );
        }
    }

    function selectLocation(id) {
        selectedLocationId = id;

        updateSelection();
    }

    function clearSelection() {
        selectedLocationId = null;

        updateSelection();
    }

    function getSelectedLocation() {
        if (selectedLocationId === null) {
            return null;
        }

        return Locations.getById(selectedLocationId);
    }

    async function deleteLocation(id) {
        if (ConfirmationDialog.isOpen()) {
            return false;
        }

        const location = Locations.getById(id);

        if (!location) {
            return false;
        }

        const confirmed = await ConfirmationDialog.show({
            title: "Delete location",
            message:
                `Are you sure you want to delete "${location.name}"?\n\n` +
                "This action cannot be undone.",
            options: [
                {
                    label: "Cancel",
                    value: false,
                    variant: "secondary",
                    autofocus: true
                },
                {
                    label: "Delete",
                    value: true,
                    variant: "danger"
                }
            ],
            cancelValue: false
        });

        if (!confirmed) {
            return false;
        }

        Locations.remove(id);

        for (let index = markers.length - 1; index >= 0; index--) {
            const entry = markers[index];

            if (entry.location.id !== id) {
                continue;
            }

            entry.marker.remove();

            markers.splice(index, 1);
        }

        if (selectedLocationId === id) {
            clearSelection();
        }

        return true;
    }

    async function updateLocation(id, changes) {
        const current = Locations.getById(id);

        if (!current) {
            throw new Error(`Location not found: ${id}`);
        }

        const candidate = Locations.create({
            ...current,
            ...changes
        });

        const icon = await LocationSprites.createIcon(
            candidate.sprite,
            candidate.color,
            getLocationIconSize(map)
        );

        const updated = Locations.update(id, candidate);

        for (const entry of markers) {
            if (entry.location.id !== id) {
                continue;
            }

            entry.location = updated;

            const marker = entry.marker;

            marker.options.title = updated.name;
            marker.options.alt = updated.name;

            marker.setIcon(icon);

            const element = marker.getElement();

            if (element) {
                element.title = updated.name;
                element.alt = updated.name;
            }

            const popup = document.createElement("div");
            const title = document.createElement("strong");

            title.textContent = updated.name;

            popup.appendChild(title);

            if (updated.description) {
                const description = document.createElement("p");

                description.textContent = updated.description;

                popup.appendChild(description);
            }

            marker.setPopupContent(popup);
        }

        updateMarkers();
        updateMarkerIcons(true);
        updateSelection();

        return updated;
    }

    function updateMovementIndicator() {
        if (!movement) {
            return;
        }

        movement.indicator.setLatLng(
            movement.marker.getLatLng()
        );
    }

    function resizeMovementIndicator() {
        if (!movement) {
            return;
        }

        movement.indicator.setIcon(
            createMovementIndicatorIcon(
                getLocationIconSize(map)
            )
        );
    }

    function finishMovement() {
        if (!movement) {
            return;
        }

        const current = movement;

        movement = null;

        current.marker.dragging.disable();

        current.indicator.remove();

        for (const entry of markers) {
            if (entry.location.id !== current.id) {
                continue;
            }

            entry.marker.getElement()?.classList.remove(
                "is-moving"
            );
        }

        clearSelection();

        updateMarkers();

        map.closePopup();

        current.marker.getElement()?.blur();
    }

    function startMovement(marker, id) {
        if (
            movement ||
            LocationEditor.isOpen() ||
            ConfirmationDialog.isOpen()
        ) {
            return;
        }

        const location = Locations.getById(id);

        if (!location) {
            return;
        }

        map.closePopup();

        clearSelection();

        const indicator = L.marker(
            marker.getLatLng(),
            {
                icon: createMovementIndicatorIcon(
                    getLocationIconSize(map)
                ),

                interactive: false,
                keyboard: false,
                zIndexOffset: 2000
            }
        ).addTo(map);

        movement = {
            id,
            marker,
            indicator,
            original: {
                lat: location.lat,
                lng: location.lng
            },
            confirming: false
        };

        for (const entry of markers) {
            if (entry.location.id !== id) {
                continue;
            }

            entry.marker.getElement()?.classList.add(
                "is-moving"
            );
        }

        marker.dragging.enable();
    }

    async function confirmMovement(marker) {
        if (
            !movement ||
            movement.marker !== marker ||
            movement.confirming
        ) {
            return;
        }

        const current = movement;

        const position = marker.getLatLng();

        const destination = {
            lat: position.lat,
            lng: Locations.normalizeLongitude(
                position.lng
            )
        };

        current.confirming = true;

        marker.dragging.disable();

        if (
            destination.lat < -90 ||
            destination.lat > 90
        ) {
            finishMovement();

            await ConfirmationDialog.show({
                title: "Invalid position",
                message:
                    "The location must remain within the map boundaries.",
                options: [
                    {
                        label: "OK",
                        value: true,
                        variant: "primary",
                        autofocus: true
                    }
                ]
            });

            return;
        }

        const original = current.original;

        const unchanged =
            Math.abs(destination.lat - original.lat) < 0.000001 &&
            Math.abs(destination.lng - original.lng) < 0.000001;

        if (unchanged) {
            finishMovement();

            return;
        }

        try {
            const confirmed = await ConfirmationDialog.show({
                title: "Move location",

                message:
                    "Are you sure you want to move this location " +
                    "to the new position?\n\n" +

                    "Current coordinates:\n" +
                    `${original.lat.toFixed(6)}, ` +
                    `${original.lng.toFixed(6)}\n\n` +

                    "New coordinates:\n" +
                    `${destination.lat.toFixed(6)}, ` +
                    `${destination.lng.toFixed(6)}`,

                options: [
                    {
                        label: "Cancel",
                        value: false,
                        variant: "secondary",
                        autofocus: true
                    },
                    {
                        label: "Move location",
                        value: true,
                        variant: "primary"
                    }
                ],

                cancelValue: false
            });

            if (confirmed) {
                await updateLocation(
                    current.id,
                    destination
                );
            }
        } catch (error) {
            console.error(error);

            finishMovement();

            await ConfirmationDialog.show({
                title: "Movement failed",
                message: "The location could not be moved.",
                options: [
                    {
                        label: "OK",
                        value: true,
                        variant: "primary",
                        autofocus: true
                    }
                ]
            });
        } finally {
            finishMovement();
        }
    }

    async function addLocation(location, persist = false) {
        const icon = await LocationSprites.createIcon(
            location.sprite,
            location.color,
            getLocationIconSize(map)
        );

        if (persist) {
            Locations.add(location);
        }

        const center = map.getCenter();

        const nearestWorld = Math.round(
            (center.lng - location.lng) / worldWidth
        );

        for (const offset of [-1, 0, 1]) {
            const longitude =
                location.lng +
                (nearestWorld + offset) * worldWidth;

            const popup = document.createElement("div");
            const title = document.createElement("strong");
            const description = document.createElement("p");

            title.textContent = location.name;
            description.textContent = location.description || "";

            popup.appendChild(title);

            if (location.description) {
                popup.appendChild(description);
            }

            const marker = L.marker(
                [location.lat, longitude],
                {
                    icon,
                    title: location.name,
                    alt: location.name,
                    riseOnHover: true,
                    bubblingMouseEvents: false
                }
            )
                .bindPopup(popup, {
                    autoPan: false
                })
                .addTo(map);

            markers.push({
                marker,
                location,
                offset
            });

            marker.on("click", () => {
                if (movement) {
                    map.closePopup();

                    return;
                }

                selectLocation(location.id);
            });

            marker.on("dblclick", event => {
                if (event.originalEvent) {
                    L.DomEvent.stop(event.originalEvent);
                }

                startMovement(
                    marker,
                    location.id
                );
            });

            marker.on("drag", () => {
                if (movement?.marker === marker) {
                    updateMovementIndicator();
                }
            });

            marker.on("dragend", () => {
                if (movement?.marker === marker) {
                    void confirmMovement(marker);
                }
            });

            marker.on("contextmenu", event => {
                if (event.originalEvent) {
                    L.DomEvent.stop(event.originalEvent);
                }

                if (
                    movement ||
                    ConfirmationDialog.isOpen()
                ) {
                    return;
                }

                const current = Locations.getById(location.id);

                if (!current) {
                    return;
                }

                map.closePopup();

                selectLocation(current.id);

                LocationEditor.edit(current);
            });
        }

        updateMarkerIcons(true);
    }

    function updateMarkers() {
        const center = map.getCenter();

        for (const { marker, location, offset } of markers) {
            if (
                movement &&
                movement.marker === marker
            ) {
                continue;
            }

            const nearestWorld = Math.round(
                (center.lng - location.lng) / worldWidth
            );

            const longitude =
                location.lng +
                (nearestWorld + offset) * worldWidth;

            const position = marker.getLatLng();

            if (
                position.lat !== location.lat ||
                position.lng !== longitude
            ) {
                marker.setLatLng([
                    location.lat,
                    longitude
                ]);
            }
        }

        updateMovementIndicator();
    }

    function updateMarkerIcons(force = false) {
        const newSize = getLocationIconSize(map);

        if (force !== true && newSize === currentIconSize) {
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

            element.style.marginLeft =
                `${-newSize / 2}px`;

            element.style.marginTop =
                `${-anchorY}px`;

            marker.options.icon.options.popupAnchor = [
                0,
                -anchorY
            ];
        }
    }

    map.on("click", () => {
        if (
            movement ||
            LocationEditor.isOpen() ||
            ConfirmationDialog.isOpen()
        ) {
            return;
        }

        clearSelection();
    });

    document.addEventListener("keydown", async event => {
        if (
            LocationEditor.isOpen() ||
            ConfirmationDialog.isOpen()
        ) {
            return;
        }

        const target = event.target;

        if (
            target instanceof HTMLElement &&
            (
                target.closest("input, textarea, select") ||
                target.isContentEditable
            )
        ) {
            return;
        }

        if (event.key === "Escape") {
            if (movement) {
                event.preventDefault();

                finishMovement();

                return;
            }

            clearSelection();

            map.closePopup();

            return;
        }

        if (movement) {
            return;
        }

        if (event.key !== "Delete" || event.repeat) {
            return;
        }

        const location = getSelectedLocation();

        if (!location) {
            return;
        }

        event.preventDefault();

        try {
            await deleteLocation(location.id);
        } catch (error) {
            console.error(error);

            await ConfirmationDialog.show({
                title: "Deletion failed",
                message: "The location could not be deleted.",
                options: [
                    {
                        label: "OK",
                        value: "ok",
                        variant: "primary",
                        autofocus: true
                    }
                ]
            });
        }
    });

    map.on("move", updateMarkers);

    map.on(
        "zoom zoomend zoomlevelschange",
        () => {
            updateMarkerIcons();

            resizeMovementIndicator();
        }
    );

    for (const location of Locations.getAll()) {
        await addLocation(location);
    }

    updateMarkers();

    return Object.freeze({
        addLocation,
        updateLocation,
        deleteLocation,
        selectLocation,
        clearSelection,
        getSelectedLocation,
        isMoving: () => movement !== null
    });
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

        Locations.initialize();

        const locationMarkers = await initializeLocationMarkers(
            map,
            metadata
        );

        LocationEditor.initialize(map, {
            create: location =>
                locationMarkers.addLocation(location, true),

            update: (id, changes) =>
                locationMarkers.updateLocation(id, changes),

            remove: id =>
                locationMarkers.deleteLocation(id),
            
            isMoving: () => locationMarkers.isMoving()
        });
        
    } catch (error) {
        console.error(error);

        document.getElementById("status").textContent =
            error.message;
    }
}

initialize();