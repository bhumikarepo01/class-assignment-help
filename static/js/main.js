"use strict";

document.addEventListener("DOMContentLoaded", () => {
    // Preserve native link navigation and Django's server-side redirects.
    // Close the mobile menu when navigating to a section on the current page.
    const menu = document.getElementById("main-navigation");
    if (menu && window.bootstrap) {
        menu.querySelectorAll("a[href]").forEach((link) => {
            link.addEventListener("click", () => {
                const target = new URL(link.href, window.location.href);
                if (target.pathname === window.location.pathname && target.hash &&
                    menu.classList.contains("show")) {
                    window.bootstrap.Collapse.getOrCreateInstance(menu, {toggle: false}).hide();
                }
            });
        });
    }

    // Password visibility is progressive enhancement, never a replacement for
    // Django AuthenticationForm or the CSRF-protected POST request.
    document.querySelectorAll("[data-password-toggle]").forEach((button) => {
        const field = document.getElementById(button.getAttribute("aria-controls"));
        if (!field) return;
        button.hidden = false;
        button.addEventListener("click", () => {
            const show = field.type === "password";
            field.type = show ? "text" : "password";
            button.textContent = show ? "Hide" : "Show";
            button.setAttribute("aria-pressed", String(show));
        });
    });
});
