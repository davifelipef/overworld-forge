"use strict";

const LocationSprites = (() => {
    const BASE_URL = "./sprites/locations/";

    const CATALOG = Object.freeze({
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
    });

    const SOURCE_PALETTE = [
        "#AAB9C3",
        "#7C8B98",
        "#596B79"
    ];

    const COLOR_PALETTES = Object.freeze({
        original: null,

        red: [
            "#E57373",
            "#C0392B",
            "#87251D"
        ],

        blue: [
            "#7196DF",
            "#2855B5",
            "#193B80"
        ],

        green: [
            "#76BD80",
            "#27833C",
            "#195A29"
        ],

        yellow: [
            "#F5DF79",
            "#D9B52C",
            "#927819"
        ],

        orange: [
            "#FFB36B",
            "#DF7825",
            "#995019"
        ],

        purple: [
            "#B98BD5",
            "#803BA5",
            "#54256F"
        ],

        white: [
            "#FFFFFF",
            "#E8E8E8",
            "#A6A6A6"
        ],

        black: [
            "#626262",
            "#292929",
            "#151515"
        ]
    });

    const imageCache = new Map();
    const spriteCache = new Map();

    function hexToRGB(hex) {
        return [
            parseInt(hex.slice(1, 3), 16),
            parseInt(hex.slice(3, 5), 16),
            parseInt(hex.slice(5, 7), 16)
        ];
    }

    function validateSprite(sprite) {
        if (!Object.hasOwn(CATALOG, sprite)) {
            throw new Error(`Unknown location sprite: ${sprite}`);
        }
    }

    function validateColor(color) {
        if (!Object.hasOwn(COLOR_PALETTES, color)) {
            throw new Error(`Unknown sprite color: ${color}`);
        }
    }

    function loadImage(sprite) {
        if (!imageCache.has(sprite)) {
            const promise = new Promise((resolve, reject) => {
                const image = new Image();

                image.onload = () => resolve(image);

                image.onerror = () => reject(
                    new Error(`Failed to load sprite: ${sprite}`)
                );

                image.src = `${BASE_URL}${sprite}.png`;
            });

            imageCache.set(sprite, promise);

            promise.catch(() => {
                imageCache.delete(sprite);
            });
        }

        return imageCache.get(sprite);
    }

    async function recolorSprite(sprite, color) {
        const image = await loadImage(sprite);

        const canvas = document.createElement("canvas");

        canvas.width = image.naturalWidth;
        canvas.height = image.naturalHeight;

        const context = canvas.getContext("2d");

        if (!context) {
            throw new Error("Canvas 2D context unavailable.");
        }

        context.imageSmoothingEnabled = false;
        context.drawImage(image, 0, 0);

        const imageData = context.getImageData(
            0,
            0,
            canvas.width,
            canvas.height
        );

        const pixels = imageData.data;

        const source = SOURCE_PALETTE.map(hexToRGB);
        const target = COLOR_PALETTES[color].map(hexToRGB);

        for (let i = 0; i < pixels.length; i += 4) {
            if (pixels[i + 3] === 0) {
                continue;
            }

            for (let j = 0; j < source.length; j++) {
                const [r, g, b] = source[j];

                if (
                    pixels[i] === r &&
                    pixels[i + 1] === g &&
                    pixels[i + 2] === b
                ) {
                    pixels[i] = target[j][0];
                    pixels[i + 1] = target[j][1];
                    pixels[i + 2] = target[j][2];

                    break;
                }
            }
        }

        context.putImageData(imageData, 0, 0);

        return canvas.toDataURL("image/png");
    }

    async function getSpriteURL(sprite, color = "original") {
        validateSprite(sprite);
        validateColor(color);

        if (color === "original") {
            return `${BASE_URL}${sprite}.png`;
        }

        const key = `${sprite}:${color}`;

        if (!spriteCache.has(key)) {
            const promise = recolorSprite(sprite, color);

            spriteCache.set(key, promise);

            promise.catch(() => {
                spriteCache.delete(key);
            });
        }

        return spriteCache.get(key);
    }

    async function createIcon(sprite, color, size) {
        const iconUrl = await getSpriteURL(sprite, color);
        const anchorY = Math.round(size * 30 / 32);

        return L.icon({
            iconUrl,
            iconSize: [size, size],
            iconAnchor: [size / 2, anchorY],
            popupAnchor: [0, -anchorY],
            className: "location-sprite"
        });
    }

    return Object.freeze({
        catalog: CATALOG,
        colors: Object.freeze(Object.keys(COLOR_PALETTES)),
        getSpriteURL,
        createIcon
    });
})();