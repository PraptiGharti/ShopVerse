
document.addEventListener("DOMContentLoaded", () => {

    const toggleButton = document.getElementById("kinzo-toggle");
    const closeButton = document.getElementById("kinzo-close");
    const panel = document.getElementById("kinzo-panel");

    if (!toggleButton || !closeButton || !panel) {
        return;
    }

    // Open KINZO panel
    toggleButton.addEventListener("click", () => {
        panel.hidden = false;
        toggleButton.hidden = true;
    });

    // Close KINZO panel
    closeButton.addEventListener("click", () => {
        panel.hidden = true;
        toggleButton.hidden = false;
    });

});
