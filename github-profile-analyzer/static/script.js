// Fill username from example chips
function fillUsername(name) {
    const input = document.getElementById('username');
    if (input) {
        input.value = name;
        input.focus();
    }
}

// Show loading state on form submit
document.addEventListener('DOMContentLoaded', () => {
    const form = document.querySelector('.search-form');
    if (form) {
        form.addEventListener('submit', (e) => {
            const btn = document.getElementById('submitBtn');
            if (btn) {
                btn.querySelector('.btn-text').classList.add('hidden');
                btn.querySelector('.btn-arrow').classList.add('hidden');
                btn.querySelector('.btn-loader').classList.remove('hidden');
                btn.disabled = true;
            }
        });
    }
});
