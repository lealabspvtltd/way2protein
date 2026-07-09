document.addEventListener('DOMContentLoaded', () => {
    const phoneInput = document.getElementById('customer-phone');

    if (!phoneInput) {
        return;
    }

    phoneInput.addEventListener('input', () => {
        phoneInput.value = phoneInput.value.replace(/\D/g, '').slice(0, 10);
    });
});
