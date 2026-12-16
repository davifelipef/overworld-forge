"use strict";

const LocationEditor = (() => {
    const COLOR_SWATCHES = Object.freeze({
        original: "#7C8B98",
        red: "#C0392B",
        blue: "#2855B5",
        green: "#27833C",
        yellow: "#D9B52C",
        orange: "#DF7825",
        purple: "#803BA5",
        white: "#E8E8E8",
        black: "#292929"
    });

    let selectedSprite = "metropolis";
    let selectedColor = "original";
    let previewRequest = 0;

    let editingLocationId = null;
    let openLocationEditor = null;

    function edit(location) {
        if (!openLocationEditor) {
            throw new Error("Location editor is not initialized.");
        }

        openLocationEditor(location);
    }

    function initialize(map, handlers) {
        const toggle = document.getElementById("editor-toggle");
        const panel = document.getElementById("location-editor");
        const close = document.getElementById("editor-close");
        const title = document.getElementById("editor-title");
        const form = document.getElementById("location-form");

        const name = document.getElementById("location-name");
        const description = document.getElementById(
            "location-description"
        );

        const latitude = document.getElementById(
            "location-latitude"
        );

        const longitude = document.getElementById(
            "location-longitude"
        );

        const save = document.getElementById("location-save");
        const remove = document.getElementById("location-delete");
        const message = document.getElementById("editor-message");

        let busy = false;

        function setOpen(open) {
            panel.hidden = !open;

            toggle.textContent = open
                ? "Close editor"
                : "Edit locations";

            toggle.setAttribute(
                "aria-expanded",
                String(open)
            );
        }

        function setMessage(text, type = "") {
            message.textContent = text;
            message.dataset.type = type;
        }

        function setBusy(value) {
            busy = value;
            save.disabled = value;
            remove.disabled = value;
        }

        function setCoordinates(latlng) {
            latitude.value = latlng.lat.toFixed(6);

            longitude.value = Locations.normalizeLongitude(
                latlng.lng
            ).toFixed(6);
        }

        function resetEditor() {
            editingLocationId = null;

            form.reset();

            selectedSprite = "metropolis";
            selectedColor = "original";

            title.textContent = "Create location";
            save.textContent = "Save location";

            remove.hidden = true;

            updateSelection();
            updatePreview();
        }

        function closeEditor() {
            resetEditor();
            setOpen(false);
        }

        function openCreate(latlng = null) {
            if (
                busy ||
                handlers.isMoving() ||
                ConfirmationDialog.isOpen()
            ) {
                return;
            }

            resetEditor();

            if (latlng) {
                setCoordinates(latlng);
            }

            setOpen(true);
        }

        openLocationEditor = location => {
            if (busy || ConfirmationDialog.isOpen()) {
                return;
            }

            editingLocationId = location.id;

            name.value = location.name;
            description.value = location.description;

            setCoordinates(location);

            selectedSprite = location.sprite;
            selectedColor = location.color;

            title.textContent = "Edit location";
            save.textContent = "Save changes";

            remove.hidden = false;

            updateSelection();
            updatePreview();

            setOpen(true);
        };

        toggle.addEventListener("click", () => {
            if (busy) {
                return;
            }

            if (isOpen()) {
                closeEditor();
            } else {
                openCreate();
            }
        });

        close.addEventListener("click", () => {
            if (busy) {
                return;
            }

            closeEditor();
            toggle.focus();
        });

        map.on("contextmenu", event => {
            if (busy || ConfirmationDialog.isOpen()) {
                return;
            }

            L.DomEvent.preventDefault(event.originalEvent);

            openCreate(event.latlng);
        });

        map.on("click", event => {
            if (
                !isOpen() ||
                busy ||
                ConfirmationDialog.isOpen() ||
                editingLocationId !== null
            ) {
                return;
            }

            setCoordinates(event.latlng);
        });

        form.addEventListener("submit", async event => {
            event.preventDefault();

            if (busy) {
                return;
            }

            setBusy(true);
            previewRequest++;

            try {
                const data = {
                    name: name.value,
                    description: description.value,
                    lat: latitude.valueAsNumber,
                    lng: longitude.valueAsNumber,
                    sprite: selectedSprite,
                    color: selectedColor
                };

                if (editingLocationId !== null) {
                    await handlers.update(
                        editingLocationId,
                        data
                    );
                } else {
                    const location = Locations.create(data);

                    await handlers.create(location);
                }

                closeEditor();
            } catch (error) {
                console.error(error);

                setMessage(error.message, "error");
            } finally {
                setBusy(false);
            }
        });

        remove.addEventListener("click", async () => {
            if (busy || editingLocationId === null) {
                return;
            }

            setBusy(true);
            previewRequest++;

            try {
                const deleted = await handlers.remove(
                    editingLocationId
                );

                if (deleted) {
                    closeEditor();
                }
            } catch (error) {
                console.error(error);

                setMessage(error.message, "error");
            } finally {
                setBusy(false);
            }
        });

        L.DomEvent.disableClickPropagation(panel);
        L.DomEvent.disableClickPropagation(toggle);
        L.DomEvent.disableScrollPropagation(panel);

        renderSpriteSelector();
        renderColorSelector();

        resetEditor();
    }

    function renderSpriteSelector() {
        const container = document.getElementById(
            "sprite-selector"
        );

        container.replaceChildren();

        for (const [sprite, label] of Object.entries(
            LocationSprites.catalog
        )) {
            const button = document.createElement("button");

            button.type = "button";
            button.className = "sprite-option";
            button.dataset.sprite = sprite;
            button.title = label;

            button.setAttribute("aria-label", label);

            const image = document.createElement("img");

            image.alt = "";
            image.width = 32;
            image.height = 32;

            LocationSprites.getSpriteURL(sprite)
                .then((url) => {
                    image.src = url;
                })
                .catch(console.error);

            button.appendChild(image);

            button.addEventListener("click", () => {
                selectedSprite = sprite;

                updateSelection();
                updatePreview();
            });

            container.appendChild(button);
        }

        updateSelection();
    }

    function renderColorSelector() {
        const container = document.getElementById(
            "color-selector"
        );

        container.replaceChildren();

        for (const color of LocationSprites.colors) {
            const button = document.createElement("button");

            const label =
                color.charAt(0).toUpperCase() +
                color.slice(1);

            button.type = "button";
            button.className = "color-option";
            button.dataset.color = color;
            button.title = label;
            button.style.backgroundColor = COLOR_SWATCHES[color];

            button.setAttribute("aria-label", label);

            button.addEventListener("click", () => {
                selectedColor = color;

                updateSelection();
                updatePreview();
            });

            container.appendChild(button);
        }

        updateSelection();
    }

    function updateSelection() {
        for (const button of document.querySelectorAll(
            ".sprite-option"
        )) {
            const selected =
                button.dataset.sprite === selectedSprite;

            button.classList.toggle("selected", selected);

            button.setAttribute(
                "aria-pressed",
                String(selected)
            );
        }

        for (const button of document.querySelectorAll(
            ".color-option"
        )) {
            const selected =
                button.dataset.color === selectedColor;

            button.classList.toggle("selected", selected);

            button.setAttribute(
                "aria-pressed",
                String(selected)
            );
        }
    }

    async function updatePreview() {
        const request = ++previewRequest;

        const image = document.getElementById(
            "sprite-preview-image"
        );

        const message = document.getElementById(
            "editor-message"
        );

        delete message.dataset.type;

        try {
            const url = await LocationSprites.getSpriteURL(
                selectedSprite,
                selectedColor
            );

            if (request !== previewRequest) {
                return;
            }

            image.src = url;

            message.textContent =
                `${LocationSprites.catalog[selectedSprite]} · ` +
                selectedColor;
        } catch (error) {
            if (request !== previewRequest) {
                return;
            }

            message.textContent = "Failed to load sprite.";
            console.error(error);
        }
    }

    function isOpen() {
        return !document.getElementById(
            "location-editor"
        ).hidden;
    }

    return Object.freeze({
        initialize,
        isOpen,
        edit
    });
})();