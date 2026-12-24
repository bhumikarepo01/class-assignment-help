document.addEventListener("DOMContentLoaded", function () {

    const message = document.getElementById("id_message");

    const counter = document.getElementById(
        "contact-message-count"
    );

    const progressBar = document.getElementById(
        "contact-progress-bar"
    );

    if (!message || !counter || !progressBar) {
        return;
    }

    if (message.maxLength <= 0) {
        message.maxLength = 3000;
    }

    const limit = message.maxLength;
    const progress = progressBar.parentElement;

    counter.hidden = false;
    progress.hidden = false;

    const description = message.getAttribute("aria-describedby") || "";

    message.setAttribute(
        "aria-describedby",
        `${description} contact-message-limit`.trim()
    );

    function updateCounter() {

        const length = message.value.length;

        const percentage = Math.min(
            (length / limit) * 100,
            100
        );

        counter.textContent = `${length} / ${limit.toLocaleString("en-US")}`;

        progressBar.style.width = `${percentage}%`;

        counter.classList.toggle(
            "is-near-limit",
            percentage >= 90
        );

        progressBar.classList.toggle(
            "is-near-limit",
            percentage >= 90
        );
    }

    message.addEventListener("input", updateCounter);

    updateCounter();

});