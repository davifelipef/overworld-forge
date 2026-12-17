"use strict";

const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const scriptPath = path.resolve(
    __dirname,
    "../../src/overworld_forge/assets/viewer/js/sprites.js"
);

const source = fs.readFileSync(scriptPath, "utf8");

const BASE_URL = "./sprites/locations/";

const SOURCE_PIXELS = [
    170, 185, 195, 255,
    124, 139, 152, 255,
    89, 107, 121, 255,
    57, 70, 80, 255,
    170, 185, 195, 0,
    170, 185, 195, 128
];

const RED_PIXELS = [
    229, 115, 115, 255,
    192, 57, 43, 255,
    135, 37, 29, 255,
    57, 70, 80, 255,
    170, 185, 195, 0,
    229, 115, 115, 128
];

function normalize(value) {
    return JSON.parse(JSON.stringify(value));
}

function createEnvironment() {
    const state = {
        imageLoads: 0,
        canvasCreations: 0,
        drawCalls: 0,
        pixelReads: 0,
        pixelWrites: 0,
        encodings: 0,
        iconCreations: 0,

        failImageLoad: false,
        failCanvasContext: false,

        loadedURLs: [],
        renderedPixels: null,
        lastCanvas: null,
        lastContext: null,
        lastIcon: null
    };

    class MockImage {
        constructor() {
            this.naturalWidth = 3;
            this.naturalHeight = 2;
            this.onload = null;
            this.onerror = null;
        }

        set src(value) {
            this._src = value;

            state.imageLoads++;
            state.loadedURLs.push(value);

            queueMicrotask(() => {
                if (state.failImageLoad) {
                    this.onerror();
                } else {
                    this.onload();
                }
            });
        }

        get src() {
            return this._src;
        }
    }

    const document = {
        createElement(tagName) {
            assert.equal(tagName, "canvas");

            state.canvasCreations++;

            const context = {
                imageSmoothingEnabled: true,

                drawImage(image, x, y) {
                    assert.ok(image instanceof MockImage);
                    assert.equal(x, 0);
                    assert.equal(y, 0);

                    state.drawCalls++;
                },

                getImageData(x, y, width, height) {
                    assert.equal(x, 0);
                    assert.equal(y, 0);
                    assert.equal(width, 3);
                    assert.equal(height, 2);

                    state.pixelReads++;

                    return {
                        data: new Uint8ClampedArray(
                            SOURCE_PIXELS
                        )
                    };
                },

                putImageData(imageData, x, y) {
                    assert.equal(x, 0);
                    assert.equal(y, 0);

                    state.pixelWrites++;

                    state.renderedPixels = Array.from(
                        imageData.data
                    );
                }
            };

            const canvas = {
                width: 0,
                height: 0,

                getContext(type) {
                    assert.equal(type, "2d");

                    if (state.failCanvasContext) {
                        return null;
                    }

                    return context;
                },

                toDataURL(type) {
                    assert.equal(type, "image/png");

                    state.encodings++;

                    const encoded = Buffer.from(
                        state.renderedPixels
                    ).toString("base64");

                    return `data:image/png;base64,${encoded}`;
                }
            };

            state.lastCanvas = canvas;
            state.lastContext = context;

            return canvas;
        }
    };

    const L = {
        icon(options) {
            state.iconCreations++;
            state.lastIcon = options;

            return {
                options
            };
        }
    };

    const context = vm.createContext({
        console,
        Image: MockImage,
        document,
        L
    });

    vm.runInContext(source, context, {
        filename: scriptPath
    });

    const LocationSprites = vm.runInContext(
        "LocationSprites",
        context
    );

    return {
        LocationSprites,
        state
    };
}

test("exposes the complete immutable sprite catalog", () => {
    const { LocationSprites } = createEnvironment();

    assert.deepEqual(
        normalize(LocationSprites.catalog),
        {
            metropolis: "Metropolis",
            town: "Town",
            mansion: "Mansion",
            laboratory: "Laboratory",
            "military-base": "Military Base",
            castle: "Castle",
            church: "Church",
            factory: "Factory",
            "polar-base": "Polar Base",
            prison: "Prison",
            port: "Port",
            airport: "Airport"
        }
    );

    assert.ok(Object.isFrozen(LocationSprites.catalog));
    assert.ok(Object.isFrozen(LocationSprites));
});

test("exposes all supported colors as an immutable collection", () => {
    const { LocationSprites } = createEnvironment();

    assert.deepEqual(
        normalize(LocationSprites.colors),
        [
            "original",
            "red",
            "blue",
            "green",
            "yellow",
            "orange",
            "purple",
            "white",
            "black"
        ]
    );

    assert.ok(Object.isFrozen(LocationSprites.colors));
});

test("returns the original URL by default", async () => {
    const { LocationSprites, state } = createEnvironment();

    const url = await LocationSprites.getSpriteURL(
        "metropolis"
    );

    assert.equal(
        url,
        `${BASE_URL}metropolis.png`
    );

    assert.equal(state.imageLoads, 0);
    assert.equal(state.canvasCreations, 0);
});

test("returns original URLs for every supported sprite", async () => {
    const { LocationSprites, state } = createEnvironment();

    for (const sprite of Object.keys(LocationSprites.catalog)) {
        const url = await LocationSprites.getSpriteURL(
            sprite,
            "original"
        );

        assert.equal(
            url,
            `${BASE_URL}${sprite}.png`
        );
    }

    assert.equal(state.imageLoads, 0);
    assert.equal(state.canvasCreations, 0);
});

test("rejects unknown sprite identifiers", async () => {
    const { LocationSprites, state } = createEnvironment();

    for (const sprite of [
        "unknown",
        "",
        null,
        undefined,
        "constructor",
        "__proto__"
    ]) {
        await assert.rejects(
            () => LocationSprites.getSpriteURL(sprite),
            /Unknown location sprite/
        );
    }

    assert.equal(state.imageLoads, 0);
});

test("rejects unknown sprite colors", async () => {
    const { LocationSprites, state } = createEnvironment();

    for (const color of [
        "unknown",
        "",
        null,
        "constructor",
        "__proto__"
    ]) {
        await assert.rejects(
            () => LocationSprites.getSpriteURL(
                "metropolis",
                color
            ),
            /Unknown sprite color/
        );
    }

    assert.equal(state.imageLoads, 0);
});

test("recolors matching pixels and preserves alpha and unrelated colors", async () => {
    const { LocationSprites, state } = createEnvironment();

    const url = await LocationSprites.getSpriteURL(
        "metropolis",
        "red"
    );

    assert.deepEqual(
        state.renderedPixels,
        RED_PIXELS
    );

    assert.equal(
        url,
        `data:image/png;base64,${Buffer.from(RED_PIXELS).toString("base64")}`
    );

    assert.deepEqual(
        state.loadedURLs,
        [`${BASE_URL}metropolis.png`]
    );

    assert.equal(state.imageLoads, 1);
    assert.equal(state.canvasCreations, 1);
    assert.equal(state.drawCalls, 1);
    assert.equal(state.pixelReads, 1);
    assert.equal(state.pixelWrites, 1);
    assert.equal(state.encodings, 1);

    assert.equal(state.lastCanvas.width, 3);
    assert.equal(state.lastCanvas.height, 2);

    assert.equal(
        state.lastContext.imageSmoothingEnabled,
        false
    );
});

test("correctly applies every supported replacement palette", async () => {
    const { LocationSprites, state } = createEnvironment();

    const palettes = {
        red: [
            [229, 115, 115],
            [192, 57, 43],
            [135, 37, 29]
        ],
        blue: [
            [113, 150, 223],
            [40, 85, 181],
            [25, 59, 128]
        ],
        green: [
            [118, 189, 128],
            [39, 131, 60],
            [25, 90, 41]
        ],
        yellow: [
            [245, 223, 121],
            [217, 181, 44],
            [146, 120, 25]
        ],
        orange: [
            [255, 179, 107],
            [223, 120, 37],
            [153, 80, 25]
        ],
        purple: [
            [185, 139, 213],
            [128, 59, 165],
            [84, 37, 111]
        ],
        white: [
            [255, 255, 255],
            [232, 232, 232],
            [166, 166, 166]
        ],
        black: [
            [98, 98, 98],
            [41, 41, 41],
            [21, 21, 21]
        ]
    };

    for (const [color, palette] of Object.entries(palettes)) {
        await LocationSprites.getSpriteURL(
            "metropolis",
            color
        );

        const expected = [
            ...palette[0], 255,
            ...palette[1], 255,
            ...palette[2], 255,
            57, 70, 80, 255,
            170, 185, 195, 0,
            ...palette[0], 128
        ];

        assert.deepEqual(
            state.renderedPixels,
            expected,
            `Incorrect pixel values for ${color}`
        );
    }

    assert.equal(state.imageLoads, 1);
    assert.equal(state.canvasCreations, 8);
});

test("reuses cached recolored sprites", async () => {
    const { LocationSprites, state } = createEnvironment();

    const first = await LocationSprites.getSpriteURL(
        "metropolis",
        "red"
    );

    const second = await LocationSprites.getSpriteURL(
        "metropolis",
        "red"
    );

    assert.equal(first, second);
    assert.equal(state.imageLoads, 1);
    assert.equal(state.canvasCreations, 1);
    assert.equal(state.encodings, 1);
});

test("deduplicates concurrent requests for the same sprite and color", async () => {
    const { LocationSprites, state } = createEnvironment();

    const results = await Promise.all([
        LocationSprites.getSpriteURL("metropolis", "red"),
        LocationSprites.getSpriteURL("metropolis", "red"),
        LocationSprites.getSpriteURL("metropolis", "red")
    ]);

    assert.equal(results[0], results[1]);
    assert.equal(results[1], results[2]);

    assert.equal(state.imageLoads, 1);
    assert.equal(state.canvasCreations, 1);
    assert.equal(state.encodings, 1);
});

test("shares source images between different color variants", async () => {
    const { LocationSprites, state } = createEnvironment();

    const [red, blue] = await Promise.all([
        LocationSprites.getSpriteURL("metropolis", "red"),
        LocationSprites.getSpriteURL("metropolis", "blue")
    ]);

    assert.notEqual(red, blue);

    assert.equal(state.imageLoads, 1);
    assert.equal(state.canvasCreations, 2);
    assert.equal(state.encodings, 2);
});

test("keeps cache entries separate for different sprites", async () => {
    const { LocationSprites, state } = createEnvironment();

    await LocationSprites.getSpriteURL("metropolis", "red");
    await LocationSprites.getSpriteURL("town", "red");

    assert.equal(state.imageLoads, 2);
    assert.equal(state.canvasCreations, 2);

    assert.deepEqual(
        state.loadedURLs,
        [
            `${BASE_URL}metropolis.png`,
            `${BASE_URL}town.png`
        ]
    );
});

test("removes failed image and sprite cache entries and permits retry", async () => {
    const { LocationSprites, state } = createEnvironment();

    state.failImageLoad = true;

    await assert.rejects(
        () => LocationSprites.getSpriteURL(
            "metropolis",
            "red"
        ),
        /Failed to load sprite: metropolis/
    );

    assert.equal(state.imageLoads, 1);
    assert.equal(state.canvasCreations, 0);

    state.failImageLoad = false;

    const url = await LocationSprites.getSpriteURL(
        "metropolis",
        "red"
    );

    assert.match(url, /^data:image\/png;base64,/);

    assert.equal(state.imageLoads, 2);
    assert.equal(state.canvasCreations, 1);
    assert.equal(state.encodings, 1);
});

test("recovers from an unavailable canvas context without reloading the image", async () => {
    const { LocationSprites, state } = createEnvironment();

    state.failCanvasContext = true;

    await assert.rejects(
        () => LocationSprites.getSpriteURL(
            "metropolis",
            "red"
        ),
        /Canvas 2D context unavailable/
    );

    assert.equal(state.imageLoads, 1);
    assert.equal(state.canvasCreations, 1);
    assert.equal(state.drawCalls, 0);
    assert.equal(state.encodings, 0);

    state.failCanvasContext = false;

    const url = await LocationSprites.getSpriteURL(
        "metropolis",
        "red"
    );

    assert.match(url, /^data:image\/png;base64,/);

    assert.equal(state.imageLoads, 1);
    assert.equal(state.canvasCreations, 2);
    assert.equal(state.drawCalls, 1);
    assert.equal(state.encodings, 1);
});

test("creates a Leaflet icon using the original sprite", async () => {
    const { LocationSprites, state } = createEnvironment();

    const icon = await LocationSprites.createIcon(
        "metropolis",
        "original",
        32
    );

    assert.deepEqual(
        normalize(icon.options),
        {
            iconUrl: `${BASE_URL}metropolis.png`,
            iconSize: [32, 32],
            iconAnchor: [16, 30],
            popupAnchor: [0, -30],
            className: "location-sprite"
        }
    );

    assert.equal(state.iconCreations, 1);
    assert.equal(state.imageLoads, 0);
});

test("creates a Leaflet icon using a recolored sprite", async () => {
    const { LocationSprites, state } = createEnvironment();

    const icon = await LocationSprites.createIcon(
        "laboratory",
        "red",
        64
    );

    assert.match(
        icon.options.iconUrl,
        /^data:image\/png;base64,/
    );

    assert.deepEqual(
        normalize(icon.options.iconSize),
        [64, 64]
    );

    assert.deepEqual(
        normalize(icon.options.iconAnchor),
        [32, 60]
    );

    assert.deepEqual(
        normalize(icon.options.popupAnchor),
        [0, -60]
    );

    assert.equal(
        icon.options.className,
        "location-sprite"
    );

    assert.equal(state.iconCreations, 1);
    assert.equal(state.imageLoads, 1);
    assert.equal(state.canvasCreations, 1);
});

test("calculates icon dimensions and anchors for different sizes", async () => {
    const { LocationSprites } = createEnvironment();

    const cases = [
        { size: 16, anchor: [8, 15] },
        { size: 17, anchor: [8.5, 16] },
        { size: 24, anchor: [12, 23] },
        { size: 32, anchor: [16, 30] },
        { size: 48, anchor: [24, 45] },
        { size: 64, anchor: [32, 60] }
    ];

    for (const { size, anchor } of cases) {
        const icon = await LocationSprites.createIcon(
            "metropolis",
            "original",
            size
        );

        assert.deepEqual(
            normalize(icon.options.iconSize),
            [size, size]
        );

        assert.deepEqual(
            normalize(icon.options.iconAnchor),
            anchor
        );

        assert.deepEqual(
            normalize(icon.options.popupAnchor),
            [0, -anchor[1]]
        );
    }
});

test("does not create an icon when sprite validation fails", async () => {
    const { LocationSprites, state } = createEnvironment();

    await assert.rejects(
        () => LocationSprites.createIcon(
            "unknown",
            "original",
            32
        ),
        /Unknown location sprite/
    );

    assert.equal(state.iconCreations, 0);
});