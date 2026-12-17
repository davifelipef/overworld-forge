"use strict";

const GeoJSON = (() => {
    function serialize(locations) {
        if (!Array.isArray(locations)) {
            throw new Error("Invalid location collection.");
        }

        return {
            type: "FeatureCollection",
            features: locations.map(location => ({
                type: "Feature",
                id: location.id,
                geometry: {
                    type: "Point",
                    coordinates: [
                        location.lng,
                        location.lat
                    ]
                },
                properties: {
                    name: location.name,
                    description: location.description,
                    sprite: location.sprite,
                    color: location.color
                }
            }))
        };
    }

    function deserializeFeature(feature) {
        if (!feature || feature.type !== "Feature") {
            throw new Error("Invalid GeoJSON feature.");
        }

        const geometry = feature.geometry;

        if (!geometry || geometry.type !== "Point") {
            throw new Error("Unsupported geometry type.");
        }

        const coordinates = geometry.coordinates;

        if (
            !Array.isArray(coordinates) ||
            coordinates.length !== 2
        ) {
            throw new Error("Invalid point coordinates.");
        }

        const [longitude, latitude] = coordinates;

        if (
            !Number.isFinite(longitude) ||
            longitude < -180 ||
            longitude > 180
        ) {
            throw new Error("Invalid longitude.");
        }

        const properties = feature.properties;

        if (
            !properties ||
            typeof properties.name !== "string" ||
            typeof properties.description !== "string" ||
            typeof properties.sprite !== "string" ||
            typeof properties.color !== "string"
        ) {
            throw new Error("Invalid location properties.");
        }

        const location = Locations.create({
            name: properties.name,
            description: properties.description,
            lat: latitude,
            lng: longitude,
            sprite: properties.sprite,
            color: properties.color
        });

        if (feature.id !== undefined) {
            if (
                typeof feature.id !== "string" ||
                !feature.id.trim()
            ) {
                throw new Error("Invalid location ID.");
            }

            location.id = feature.id;
        }

        return location;
    }

    function deserialize(data) {
        if (
            !data ||
            data.type !== "FeatureCollection" ||
            !Array.isArray(data.features)
        ) {
            throw new Error("Invalid GeoJSON collection.");
        }

        const locations = [];
        const ids = new Set();

        for (const [index, feature] of data.features.entries()) {
            try {
                const location = deserializeFeature(feature);

                if (ids.has(location.id)) {
                    throw new Error(
                        `Duplicate location ID: ${location.id}`
                    );
                }

                ids.add(location.id);
                locations.push(location);
            } catch (error) {
                throw new Error(
                    `Feature ${index + 1}: ${error.message}`
                );
            }
        }

        return locations;
    }

    function stringify(locations) {
        return JSON.stringify(
            serialize(locations),
            null,
            4
        );
    }

    function parse(content) {
        return deserialize(JSON.parse(content));
    }

    return Object.freeze({
        serialize,
        deserialize,
        stringify,
        parse
    });
})();