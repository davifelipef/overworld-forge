"use strict";

const ConfirmationDialog = (() => {
    const VARIANTS = new Set([
        "primary",
        "secondary",
        "danger"
    ]);

    let activeDialog = null;

    function show({
        title = "Confirmation",
        message = "",
        options = [
            {
                label: "Cancel",
                value: false,
                variant: "secondary"
            },
            {
                label: "Confirm",
                value: true,
                variant: "primary"
            }
        ],
        cancelValue = null
    } = {}) {
        if (activeDialog) {
            return Promise.reject(
                new Error("A confirmation dialog is already open.")
            );
        }

        if (!Array.isArray(options) || options.length === 0) {
            return Promise.reject(
                new Error("At least one dialog option is required.")
            );
        }

        return new Promise((resolve, reject) => {
            const previousFocus = document.activeElement;

            const dialog = document.createElement("dialog");

            dialog.className = "confirmation-dialog";

            dialog.setAttribute(
                "aria-labelledby",
                "confirmation-title"
            );

            dialog.setAttribute(
                "aria-describedby",
                "confirmation-message"
            );

            const heading = document.createElement("h2");

            heading.id = "confirmation-title";
            heading.textContent = title;

            const content = document.createElement("p");

            content.id = "confirmation-message";
            content.textContent = message;

            const actions = document.createElement("div");

            actions.className = "confirmation-actions";

            let result = cancelValue;

            for (const option of options) {
                const button = document.createElement("button");

                const variant = VARIANTS.has(option.variant)
                    ? option.variant
                    : "secondary";

                button.type = "button";
                button.textContent = option.label;

                button.className =
                    `confirmation-button ${variant}`;

                if (option.autofocus === true) {
                    button.autofocus = true;
                }

                button.addEventListener("click", () => {
                    result = option.value;
                    dialog.close();
                });

                actions.appendChild(button);
            }

            dialog.append(heading, content, actions);

            dialog.addEventListener("cancel", (event) => {
                event.preventDefault();

                result = cancelValue;

                dialog.close();
            });

            dialog.addEventListener("close", () => {
                dialog.remove();

                activeDialog = null;

                if (
                    previousFocus instanceof HTMLElement &&
                    previousFocus.isConnected
                ) {
                    previousFocus.focus({
                        preventScroll: true
                    });
                }

                resolve(result);
            }, { once: true });

            document.body.appendChild(dialog);

            activeDialog = dialog;

            try {
                dialog.showModal();
            } catch (error) {
                dialog.remove();

                activeDialog = null;

                reject(error);
            }
        });
    }

    function isOpen() {
        return activeDialog !== null;
    }

    return Object.freeze({
        show,
        isOpen
    });
})();