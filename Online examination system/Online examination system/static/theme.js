// Check saved theme on load
document.addEventListener('DOMContentLoaded', function () {
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme === 'light') {
        document.body.classList.add('light-mode');
        // Update UI if variable exists (for settings page)
        if (typeof updateToggleUI === 'function') {
            updateToggleUI(true);
        }
    }
});

function toggleTheme() {
    document.body.classList.toggle('light-mode');
    const isLight = document.body.classList.contains('light-mode');
    localStorage.setItem('theme', isLight ? 'light' : 'dark');

    // Update UI if on settings page
    if (typeof updateToggleUI === 'function') {
        updateToggleUI(isLight);
    }
}
