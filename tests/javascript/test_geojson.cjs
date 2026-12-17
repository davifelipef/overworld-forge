"use strict";

const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const { randomUUID } = require("node:crypto");

const scriptsDirectory = path.resolve(
    __dirname,
    "../../src/overworld_forge/assets/viewer/js"
);

const context = vm.createContext({
    console,
    crypto: { randomUUID }
});

for (const filename of [
    "sprites.js",
    "locations.js",
    "geojson.js"
]) {
    const source = fs.readFileSync(
        path.join(scriptsDirectory, filename),
        "utf8"
    );

    vm.runInContext(source, context, {
        filename: path.join(scriptsDirectory, filename)
    });
}

const GeoJSON = vm.runInContext("GeoJSON", context);
const Locations = vm.runInContext("Locations", context);

function createLocation(overrides = {}) {
    return Locations.create({
        name: "Example location",
        description: "Example description.",
        lat: -23.5505,
        lng: -46.6333,
        sprite: "metropolis",
        color: "original",
        ...overrides
    });
}

function createCollection(overrides = {}) {
    const location = createLocation();

    const collection = GeoJSON.serialize([location]);

    Object.assign(
        collection.features[0],
        overrides
    );

    return collection;
}

function normalize(value) {
    return JSON.parse(JSON.stringify(value));
}

test("serializes locations into a FeatureCollection", () => {
    const location = createLocation();

    const result = normalize(
        GeoJSON.serialize([location])
    );

    assert.deepEqual(result, {
        type: "FeatureCollection",
        features: [
            {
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
            }
        ]
    });
});

test("preserves locations during a complete round-trip", () => {
    const original = [
        createLocation(),
        createLocation({
            name: "Second location",
            description: "",
            lat: 35.6762,
            lng: 139.6503,
            sprite: "laboratory",
            color: "red"
        })
    ];

    const exported = GeoJSON.stringify(original);
    const restored = GeoJSON.parse(exported);

    assert.deepEqual(
        normalize(restored),
        normalize(original)
    );
});

test("supports empty collections", () => {
    const exported = GeoJSON.stringify([]);
    const restored = GeoJSON.parse(exported);

    assert.deepEqual(normalize(restored), []);
});

test("generates an ID when the feature has no ID", () => {
    const collection = createCollection();

    delete collection.features[0].id;

    const [location] = GeoJSON.deserialize(collection);

    assert.match(
        location.id,
        /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i
    );
});

test("rejects invalid location collections", () => {
    assert.throws(
        () => GeoJSON.serialize(null),
        /Invalid location collection/
    );
});

test("rejects malformed JSON", () => {
    assert.throws(
        () => GeoJSON.parse("{invalid"),
        { name: "SyntaxError" }
    );
});

test("rejects invalid GeoJSON collections", () => {
    for (const collection of [
        null,
        {},
        { type: "Invalid" },
        { type: "FeatureCollection", features: null }
    ]) {
        assert.throws(
            () => GeoJSON.deserialize(collection),
            /Invalid GeoJSON collection/
        );
    }
});

test("rejects invalid GeoJSON features", () => {
    const collection = createCollection({
        type: "Invalid"
    });

    assert.throws(
        () => GeoJSON.deserialize(collection),
        /Feature 1: Invalid GeoJSON feature/
    );
});

test("rejects unsupported geometry types", () => {
    const collection = createCollection({
        geometry: {
            type: "Polygon",
            coordinates: []
        }
    });

    assert.throws(
        () => GeoJSON.deserialize(collection),
        /Unsupported geometry type/
    );
});

test("rejects invalid point coordinates", () => {
    for (const coordinates of [
        null,
        [],
        [10],
        [10, 20, 30]
    ]) {
        const collection = createCollection({
            geometry: {
                type: "Point",
                coordinates
            }
        });

        assert.throws(
            () => GeoJSON.deserialize(collection),
            /Invalid point coordinates/
        );
    }
});

test("rejects invalid geographic coordinates", () => {
    const cases = [
        { coordinates: [181, 0], error: /Invalid longitude/ },
        { coordinates: [-181, 0], error: /Invalid longitude/ },
        { coordinates: [0, 91], error: /Invalid latitude/ },
        { coordinates: [0, -91], error: /Invalid latitude/ },
        { coordinates: [NaN, 0], error: /Invalid longitude/ },
        { coordinates: [0, Infinity], error: /Invalid latitude/ },
        { coordinates: ["10", 20], error: /Invalid longitude/ },
        { coordinates: [10, "20"], error: /Invalid latitude/ }
    ];

    for (const { coordinates, error } of cases) {
        const collection = createCollection({
            geometry: {
                type: "Point",
                coordinates
            }
        });

        assert.throws(
            () => GeoJSON.deserialize(collection),
            error
        );
    }
});

test("normalizes longitude at the antimeridian", () => {
    const collection = createCollection({
        geometry: {
            type: "Point",
            coordinates: [180, 0]
        }
    });

    const [location] = GeoJSON.deserialize(collection);

    assert.equal(location.lng, -180);
    assert.equal(location.lat, 0);
});

test("rejects invalid location properties", () => {
    for (const property of [
        "name",
        "description",
        "sprite",
        "color"
    ]) {
        const collection = createCollection();

        delete collection.features[0].properties[property];

        assert.throws(
            () => GeoJSON.deserialize(collection),
            /Invalid location properties/
        );
    }
});

test("enforces existing location validation rules", () => {
    const cases = [
        {
            property: "name",
            value: "   ",
            error: /Location name is required/
        },
        {
            property: "sprite",
            value: "unknown-sprite",
            error: /Invalid location sprite/
        },
        {
            property: "color",
            value: "unknown-color",
            error: /Invalid sprite color/
        }
    ];

    for (const { property, value, error } of cases) {
        const collection = createCollection();

        collection.features[0].properties[property] = value;

        assert.throws(
            () => GeoJSON.deserialize(collection),
            error
        );
    }
});

test("rejects invalid feature IDs", () => {
    for (const id of [null, 123, "", "   "]) {
        const collection = createCollection({ id });

        assert.throws(
            () => GeoJSON.deserialize(collection),
            /Invalid location ID/
        );
    }
});

test("rejects duplicate location IDs", () => {
    const collection = createCollection();

    collection.features.push({
        ...collection.features[0]
    });

    assert.throws(
        () => GeoJSON.deserialize(collection),
        /Feature 2: Duplicate location ID/
    );
});

test("rejects the entire collection when a feature is invalid", () => {
    const collection = createCollection();

    collection.features.push({
        type: "Invalid"
    });

    assert.throws(
        () => GeoJSON.deserialize(collection),
        /Feature 2: Invalid GeoJSON feature/
    );
});

test("does not modify the current location collection", () => {
    const before = normalize(Locations.getAll());

    const collection = createCollection();

    GeoJSON.deserialize(collection);
    GeoJSON.serialize(Locations.getAll());

    assert.deepEqual(
        normalize(Locations.getAll()),
        before
    );
});