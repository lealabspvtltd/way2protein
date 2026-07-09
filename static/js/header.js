/**
 * Header — mobile navigation toggle
 */
document.addEventListener('DOMContentLoaded', () => {
    const menuToggle = document.querySelector('.site-header__menu-toggle');
    const siteNav = document.getElementById('site-nav');

    if (!menuToggle || !siteNav) {
        return;
    }

    menuToggle.addEventListener('click', () => {
        const isOpen = siteNav.classList.toggle('is-open');
        menuToggle.setAttribute('aria-expanded', String(isOpen));
        menuToggle.setAttribute('aria-label', isOpen ? 'Close menu' : 'Open menu');
    });

    document.addEventListener('click', (event) => {
        if (!siteNav.classList.contains('is-open')) {
            return;
        }

        const isClickInside = siteNav.contains(event.target) || menuToggle.contains(event.target);

        if (!isClickInside) {
            siteNav.classList.remove('is-open');
            menuToggle.setAttribute('aria-expanded', 'false');
            menuToggle.setAttribute('aria-label', 'Open menu');
        }
    });

    window.addEventListener('resize', () => {
        if (window.innerWidth >= 769 && siteNav.classList.contains('is-open')) {
            siteNav.classList.remove('is-open');
            menuToggle.setAttribute('aria-expanded', 'false');
            menuToggle.setAttribute('aria-label', 'Open menu');
        }
    });

    updateCartBadge();
});

/**
 * Updates cart badge visibility and cart aria-label from data-cart-count.
 * Call this when cart state changes (e.g. after add-to-cart).
 */
function updateCartBadge() {
    const cartLink = document.querySelector('.site-header__cart');
    const badge = document.querySelector('.site-header__cart-badge');

    if (!cartLink || !badge) {
        return;
    }

    const count = parseInt(badge.dataset.cartCount || '0', 10);

    if (count > 0) {
        badge.textContent = String(count);
        cartLink.setAttribute('aria-label', `Shopping cart, ${count} item${count === 1 ? '' : 's'}`);
    } else {
        badge.textContent = '';
        cartLink.setAttribute('aria-label', 'Shopping cart');
    }
}
