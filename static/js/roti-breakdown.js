/**
 * Chapati Breakdown — scroll-triggered progress bars
 */
document.addEventListener('DOMContentLoaded', () => {
    const section = document.querySelector('.roti-breakdown');

    if (!section) {
        return;
    }

    const fills = section.querySelectorAll('.roti-breakdown__fill');
    const tracks = section.querySelectorAll('.roti-breakdown__track');
    const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    const revealBars = () => {
        fills.forEach((fill) => {
            const percent = fill.dataset.percent || '0';
            fill.style.setProperty('--percent', percent);
        });

        section.classList.add('is-visible');

        tracks.forEach((track) => {
            const fill = track.querySelector('.roti-breakdown__fill');
            const percent = fill ? Number(fill.dataset.percent) : 0;
            track.setAttribute('aria-valuenow', String(percent));
        });
    };

    if (prefersReducedMotion) {
        revealBars();
        return;
    }

    const observer = new IntersectionObserver(
        (entries) => {
            entries.forEach((entry) => {
                if (entry.isIntersecting) {
                    revealBars();
                    observer.disconnect();
                }
            });
        },
        { threshold: 0.25 },
    );

    observer.observe(section);
});
