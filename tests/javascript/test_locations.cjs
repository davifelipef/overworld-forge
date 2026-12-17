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

function createEnvironment() {
    const storage = new Map();

    const localStorage = {
        getItem(key) {
            return storage.get(key) ?? null;
        },

        setItem(key, value) {
            storage.set(key, String(value));
        },

        removeItem(key) {
            storage.delete(key);
        }
    };

    const context = vm.createContext({
        console,
        crypto: { randomUUID },
        localStorage
    });

    for (const filename of [
        "sprites.js",
        "locations.js"
    ]) {
        const source = fs.readFileSync(
            path.join(scriptsDirectory, filename),
            "utf8"
        );

        vm.runInContext(source, context, {
            filename: path.join(scriptsDirectory, filename)
        });
    }

    const Locations = vm.runInContext(
        "Locations",
        context
    );

    Locations.initialize();

    return {
        Locations,
        localStorage
    };
}

function createLocation(Locations, overrides = {}) {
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

function normalize(value) {
    return JSON.parse(JSON.stringify(value));
}

test("initializes an empty location collection", () => {
    const { Locations } = createEnvironment();

    assert.deepEqual(
        normalize(Locations.getAll()),
        []
    );
});

test("creates and persists a location", () => {
    const { Locations } = createEnvironment();

    const location = createLocation(Locations);

    Locations.add(location);

    assert.deepEqual(
        normalize(Locations.getById(location.id)),
        normalize(location)
    );

    Locations.initialize();

    assert.equal(Locations.getAll().length, 1);
});

test("rejects duplicate locations", () => {
    const { Locations } = createEnvironment();

    const location = createLocation(Locations);

    Locations.add(location);

    assert.throws(
        () => Locations.add(location),
        /Location already exists/
    );
});

test("updates a location while preserving its ID", () => {
    const { Locations } = createEnvironment();

    const location = createLocation(Locations);

    Locations.add(location);

    const updated = Locations.update(location.id, {
        name: "Updated location",
        color: "red"
    });

    assert.equal(updated.id, location.id);
    assert.equal(updated.name, "Updated location");
    assert.equal(updated.color, "red");
});

test("removes an existing location", () => {
    const { Locations } = createEnvironment();

    const location = createLocation(Locations);

    Locations.add(location);
    Locations.remove(location.id);

    assert.equal(
        Locations.getById(location.id),
        null
    );

    assert.equal(Locations.getAll().length, 0);
});

test("rejects operations on missing locations", () => {
    const { Locations } = createEnvironment();

    assert.throws(
        () => Locations.update("missing", {}),
        /Location not found/
    );

    assert.throws(
        () => Locations.remove("missing"),
        /Location not found/
    );
});

test("replaces the entire location collection", () => {
    const { Locations } = createEnvironment();

    const original = createLocation(Locations);

    Locations.add(original);

    const replacement = [
        createLocation(Locations, {
            name: "First replacement"
        }),
        createLocation(Locations, {
            name: "Second replacement"
        })
    ];

    Locations.replaceAll(replacement);

    assert.deepEqual(
        normalize(Locations.getAll()),
        normalize(replacement)
    );

    assert.equal(
        Locations.getById(original.id),
        null
    );
});

test("persists the replacement collection", () => {
    const { Locations } = createEnvironment();

    const replacement = [
        createLocation(Locations)
    ];

    Locations.replaceAll(replacement);
    Locations.initialize();

    assert.deepEqual(
        normalize(Locations.getAll()),
        normalize(replacement)
    );
});

test("clears all locations using an empty collection", () => {
    const { Locations } = createEnvironment();

    Locations.add(createLocation(Locations));

    Locations.replaceAll([]);

    assert.equal(Locations.getAll().length, 0);

    Locations.initialize();

    assert.equal(Locations.getAll().length, 0);
});

test("rejects invalid replacement collections", () => {
    const { Locations } = createEnvironment();

    for (const collection of [null, {}, "invalid"]) {
        assert.throws(
            () => Locations.replaceAll(collection),
            /Invalid location collection/
        );
    }
});

test("rejects invalid replacement IDs", () => {
    const { Locations } = createEnvironment();

    const location = createLocation(Locations);

    for (const id of [null, undefined, 123, "", "   "]) {
        assert.throws(
            () => Locations.replaceAll([
                { ...location, id }
            ]),
            /Invalid location ID/
        );
    }
});

test("rejects duplicate IDs in replacement collections", () => {
    const { Locations } = createEnvironment();

    const location = createLocation(Locations);

    assert.throws(
        () => Locations.replaceAll([
            location,
            { ...location }
        ]),
        /Duplicate location ID/
    );
});

test("preserves existing locations when validation fails", () => {
    const { Locations } = createEnvironment();

    const original = createLocation(Locations);

    Locations.add(original);

    const replacement = [
        createLocation(Locations),
        {
            ...createLocation(Locations),
            lat: 100
        }
    ];

    assert.throws(
        () => Locations.replaceAll(replacement),
        /Invalid latitude/
    );

    assert.deepEqual(
        normalize(Locations.getAll()),
        normalize([original])
    );

    Locations.initialize();

    assert.deepEqual(
        normalize(Locations.getAll()),
        normalize([original])
    );
});

test("preserves existing locations when persistence fails", () => {
    const {
        Locations,
        localStorage
    } = createEnvironment();

    const original = createLocation(Locations);

    Locations.add(original);

    localStorage.setItem = () => {
        throw new Error("Storage quota exceeded.");
    };

    assert.throws(
        () => Locations.replaceAll([
            createLocation(Locations)
        ]),
        /Storage quota exceeded/
    );

    assert.deepEqual(
        normalize(Locations.getAll()),
        normalize([original])
    );

    Locations.initialize();

    assert.deepEqual(
        normalize(Locations.getAll()),
        normalize([original])
    );
});

test("protects stored locations from external mutation", () => {
    const { Locations } = createEnvironment();

    const location = createLocation(Locations);

    const replacement = [location];

    const result = Locations.replaceAll(replacement);

    replacement[0].name = "External modification";
    result[0].name = "Returned value modification";

    assert.equal(
        Locations.getById(location.id).name,
        "Example location"
    );
});