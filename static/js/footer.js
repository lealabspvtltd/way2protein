/**
 * Footer — newsletter validation and mobile nav accordions
 */
document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('footer-newsletter');
    const emailInput = document.getElementById('footer-email');
    const emailError = document.getElementById('footer-email-error');
    const navToggles = document.querySelectorAll('.site-footer__nav-toggle');
    const mobileQuery = window.matchMedia('(max-width: 768px)');

    if (form && emailInput && emailError) {
        const clearNewsletterError = () => {
            emailInput.classList.remove('is-invalid');
            emailInput.setAttribute('aria-invalid', 'false');
            emailError.hidden = true;
        };

        emailInput.addEventListener('input', () => {
            if (emailInput.validity.valid) {
                clearNewsletterError();
            }
        });

        form.addEventListener('submit', (event) => {
            event.preventDefault();

            if (!emailInput.validity.valid) {
                emailInput.classList.add('is-invalid');
                emailInput.setAttribute('aria-invalid', 'true');
                emailError.hidden = false;
                emailInput.focus();
                return;
            }

            clearNewsletterError();
            form.reset();
        });
    }

    const closeAllNavPanels = () => {
        document.querySelectorAll('.site-footer__nav-col').forEach((col) => {
            col.classList.remove('is-open');
            const toggle = col.querySelector('.site-footer__nav-toggle');
            toggle?.setAttribute('aria-expanded', 'false');
        });
    };

    const resetNavForDesktop = () => {
        if (!mobileQuery.matches) {
            closeAllNavPanels();
            document.querySelectorAll('.site-footer__nav-panel').forEach((panel) => {
                panel.style.gridTemplateRows = '';
            });
        }
    };

    navToggles.forEach((toggle) => {
        toggle.addEventListener('click', () => {
            if (!mobileQuery.matches) {
                return;
            }

            const col = toggle.closest('.site-footer__nav-col');
            const isOpen = col?.classList.contains('is-open');

            closeAllNavPanels();

            if (!isOpen && col) {
                col.classList.add('is-open');
                toggle.setAttribute('aria-expanded', 'true');
            }
        });
    });

    mobileQuery.addEventListener('change', resetNavForDesktop);
    resetNavForDesktop();
});
