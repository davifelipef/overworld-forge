"use strict";

const Locations = (() => {
    const STORAGE_KEY = "overworld-forge.locations.v1";

    let locations = [];

    function initialize() {
        try {
            const stored = localStorage.getItem(STORAGE_KEY);

            locations = stored ? JSON.parse(stored) : [];

            if (!Array.isArray(locations)) {
                throw new Error("Invalid location storage.");
            }
        } catch (error) {
            console.error(error);
            locations = [];
        }
    }

    function getAll() {
        return locations.map(location => ({ ...location }));
    }

    function normalizeLongitude(longitude) {
        return ((longitude + 180) % 360 + 360) % 360 - 180;
    }

    function create(data) {
        const name = data.name.trim();
        const latitude = data.lat;
        const longitude = data.lng;

        if (!name) {
            throw new Error("Location name is required.");
        }

        if (
            !Number.isFinite(latitude) ||
            latitude < -90 ||
            latitude > 90
        ) {
            throw new Error("Invalid latitude.");
        }

        if (!Number.isFinite(longitude)) {
            throw new Error("Invalid longitude.");
        }

        if (!Object.hasOwn(LocationSprites.catalog, data.sprite)) {
            throw new Error("Invalid location sprite.");
        }

        if (!LocationSprites.colors.includes(data.color)) {
            throw new Error("Invalid sprite color.");
        }

        return {
            id: crypto.randomUUID(),
            name,
            description: data.description.trim(),
            lat: latitude,
            lng: normalizeLongitude(longitude),
            sprite: data.sprite,
            color: data.color
        };
    }

    function add(location) {
        if (getById(location.id)) {
            throw new Error(
                `Location already exists: ${location.id}`
            );
        }

        persist([
            ...locations,
            { ...location }
        ]);

        return { ...location };
    }

    function getById(id) {
        const location = locations.find(
            location => location.id === id
        );

        return location ? { ...location } : null;
    }

    function persist(updated) {
        localStorage.setItem(
            STORAGE_KEY,
            JSON.stringify(updated)
        );

        locations = updated;
    }

    function update(id, changes) {
        const current = getById(id);

        if (!current) {
            throw new Error(`Location not found: ${id}`);
        }

        const updated = {
            ...create({
                ...current,
                ...changes
            }),
            id: current.id
        };

        persist(
            locations.map(location =>
                location.id === id ? updated : location
            )
        );

        return { ...updated };
    }

    function remove(id) {
        const current = getById(id);

        if (!current) {
            throw new Error(`Location not found: ${id}`);
        }

        persist(
            locations.filter(location => location.id !== id)
        );

        return current;
    }

    function replaceAll(updated) {
        if (!Array.isArray(updated)) {
            throw new Error("Invalid location collection.");
        }

        const validated = [];
        const ids = new Set();

        for (const location of updated) {
            if (
                !location ||
                typeof location.id !== "string" ||
                !location.id.trim()
            ) {
                throw new Error("Invalid location ID.");
            }

            if (ids.has(location.id)) {
                throw new Error(
                    `Duplicate location ID: ${location.id}`
                );
            }

            const candidate = {
                ...create(location),
                id: location.id
            };

            ids.add(candidate.id);
            validated.push(candidate);
        }

        persist(validated);

        return getAll();
    }

    return Object.freeze({
        initialize,
        getAll,
        getById,
        create,
        add,
        update,
        remove,
        replaceAll,
        normalizeLongitude
    });
})();