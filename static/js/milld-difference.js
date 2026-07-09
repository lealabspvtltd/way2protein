/**
 * MillD Difference — flip cards with hover auto-rotation
 */
document.addEventListener('DOMContentLoaded', () => {
    const grid = document.querySelector('[data-milld-difference]');
    const cards = document.querySelectorAll('[data-flip-card]');

    if (!grid || !cards.length) {
        return;
    }

    const canHover = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
    const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    let rotateInterval = null;
    let activeIndex = 0;
    let isPaused = false;

    const setCardFlipped = (card, isFlipped) => {
        const triggers = card.querySelectorAll('[data-flip-trigger]');

        card.classList.toggle('is-flipped', isFlipped);
        triggers.forEach((trigger) => {
            trigger.setAttribute('aria-expanded', String(isFlipped));
        });
    };

    const setAutoActive = (index) => {
        cards.forEach((card, i) => {
            const isActive = i === index;
            card.classList.toggle('is-auto-active', isActive);
            setCardFlipped(card, isActive);
        });
    };

    const clearAutoActive = () => {
        cards.forEach((card) => {
            card.classList.remove('is-auto-active');
            setCardFlipped(card, false);
        });
    };

    const stopRotation = () => {
        if (rotateInterval) {
            window.clearInterval(rotateInterval);
            rotateInterval = null;
        }

        grid.classList.remove('is-auto-rotating');
        isPaused = false;
        clearAutoActive();
    };

    const startRotation = () => {
        if (!canHover || prefersReducedMotion || isPaused) {
            return;
        }

        stopRotation();
        grid.classList.add('is-auto-rotating');
        activeIndex = 0;
        setAutoActive(activeIndex);

        rotateInterval = window.setInterval(() => {
            if (isPaused) {
                return;
            }

            activeIndex = (activeIndex + 1) % cards.length;
            setAutoActive(activeIndex);
        }, 2800);
    };

    cards.forEach((card) => {
        const triggers = card.querySelectorAll('[data-flip-trigger]');

        setCardFlipped(card, false);

        triggers.forEach((trigger) => {
            trigger.addEventListener('click', (event) => {
                event.stopPropagation();
                const isFlipped = !card.classList.contains('is-flipped');
                cards.forEach((other) => {
                    other.classList.remove('is-auto-active');
                    setCardFlipped(other, other === card && isFlipped);
                });
            });
        });

        if (canHover) {
            card.addEventListener('mouseenter', () => {
                isPaused = true;
                cards.forEach((other) => {
                    other.classList.remove('is-auto-active');
                    setCardFlipped(other, other === card);
                });
            });

            card.addEventListener('mouseleave', () => {
                isPaused = false;

                if (grid.matches(':hover')) {
                    setAutoActive(activeIndex);
                }
            });
        }
    });

    if (canHover && !prefersReducedMotion) {
        grid.addEventListener('mouseenter', startRotation);
        grid.addEventListener('mouseleave', stopRotation);
    }
});
