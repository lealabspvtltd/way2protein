/**
 * Shop reviews — auto-scroll marquee, pause on hover/focus
 */
document.addEventListener('DOMContentLoaded', () => {
    const marquee = document.querySelector('[data-shop-reviews-marquee]');

    if (!marquee) {
        return;
    }

    const viewport = marquee.querySelector('.shop-reviews__viewport');
    const track = marquee.querySelector('[data-shop-reviews-track]');
    const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    if (!track || prefersReducedMotion) {
        marquee.classList.add('is-static');
        return;
    }

    const pause = () => {
        marquee.classList.add('is-paused');
    };

    const resume = () => {
        marquee.classList.remove('is-paused');
    };

    marquee.addEventListener('mouseenter', pause);
    marquee.addEventListener('mouseleave', resume);
    viewport?.addEventListener('focusin', pause);
    viewport?.addEventListener('focusout', (event) => {
        if (!marquee.contains(event.relatedTarget)) {
            resume();
        }
    });
});
