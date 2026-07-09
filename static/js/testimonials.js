/**
 * Testimonials — carousel navigation and video modal
 */
document.addEventListener('DOMContentLoaded', () => {
    const carousel = document.querySelector('[data-testimonials-carousel]');

    if (!carousel) {
        return;
    }

    const track = carousel.querySelector('[data-carousel-track]');
    const viewport = carousel.querySelector('.testimonials__viewport');
    const prevBtn = carousel.querySelector('[data-carousel-prev]');
    const nextBtn = carousel.querySelector('[data-carousel-next]');
    const dotsContainer = carousel.querySelector('[data-carousel-dots]');
    const cards = Array.from(track.querySelectorAll('.testimonials__card'));

    const modal = document.getElementById('testimonials-modal');
    const modalTitle = document.getElementById('testimonials-modal-title');
    const modalVideo = modal?.querySelector('.testimonials-modal__video');
    const modalFallback = modal?.querySelector('[data-video-fallback]');
    const videoOpenButtons = document.querySelectorAll('[data-video-open]');
    const videoCloseTargets = document.querySelectorAll('[data-video-close]');

    let currentIndex = 0;
    let slidesPerView = 1;
    let lastFocusedElement = null;

    const getSlidesPerView = () => {
        if (window.innerWidth > 1024) {
            return 3;
        }

        if (window.innerWidth > 768) {
            return 2;
        }

        return 1;
    };

    const getMaxIndex = () => Math.max(0, cards.length - slidesPerView);

    const buildDots = () => {
        dotsContainer.innerHTML = '';
        const dotCount = getMaxIndex() + 1;

        for (let i = 0; i < dotCount; i += 1) {
            const dot = document.createElement('button');
            dot.type = 'button';
            dot.className = 'testimonials__dot';
            dot.setAttribute('role', 'tab');
            dot.setAttribute('aria-label', `Go to review slide ${i + 1}`);
            dot.setAttribute('aria-selected', i === currentIndex ? 'true' : 'false');

            if (i === currentIndex) {
                dot.classList.add('is-active');
            }

            dot.addEventListener('click', () => goToSlide(i));
            dotsContainer.appendChild(dot);
        }
    };

    const updateDots = () => {
        const dots = dotsContainer.querySelectorAll('.testimonials__dot');
        dots.forEach((dot, index) => {
            const isActive = index === currentIndex;
            dot.classList.toggle('is-active', isActive);
            dot.setAttribute('aria-selected', isActive ? 'true' : 'false');
        });
    };

    const updateCarousel = () => {
        slidesPerView = getSlidesPerView();
        currentIndex = Math.min(currentIndex, getMaxIndex());

        const cardWidth = cards[0].getBoundingClientRect().width;
        const gap = window.innerWidth > 768 ? 16 : 12;
        const offset = currentIndex * (cardWidth + gap);

        track.style.transform = `translateX(-${offset}px)`;

        if (prevBtn) {
            prevBtn.disabled = currentIndex === 0;
        }

        if (nextBtn) {
            nextBtn.disabled = currentIndex >= getMaxIndex();
        }

        if (dotsContainer.children.length !== getMaxIndex() + 1) {
            buildDots();
        } else {
            updateDots();
        }
    };

    const goToSlide = (index) => {
        currentIndex = Math.max(0, Math.min(index, getMaxIndex()));
        updateCarousel();
    };

    prevBtn?.addEventListener('click', () => goToSlide(currentIndex - 1));
    nextBtn?.addEventListener('click', () => goToSlide(currentIndex + 1));

    let touchStartX = 0;

    viewport?.addEventListener('touchstart', (event) => {
        touchStartX = event.changedTouches[0].screenX;
    }, { passive: true });

    viewport?.addEventListener('touchend', (event) => {
        const touchEndX = event.changedTouches[0].screenX;
        const diff = touchStartX - touchEndX;

        if (Math.abs(diff) > 50) {
            if (diff > 0) {
                goToSlide(currentIndex + 1);
            } else {
                goToSlide(currentIndex - 1);
            }
        }
    }, { passive: true });

    window.addEventListener('resize', () => {
        buildDots();
        updateCarousel();
    });

    const resetModalVideo = () => {
        if (!modalVideo) {
            return;
        }

        modalVideo.pause();
        modalVideo.removeAttribute('src');
        modalVideo.load();
        modalVideo.classList.remove('is-active');
        modalFallback?.classList.remove('is-hidden');
    };

    const openModal = (title, videoUrl, trigger) => {
        if (!modal || !modalTitle) {
            return;
        }

        lastFocusedElement = trigger || document.activeElement;
        modalTitle.textContent = title;
        modal.hidden = false;
        document.body.style.overflow = 'hidden';

        if (videoUrl && modalVideo) {
            modalVideo.src = videoUrl;
            modalVideo.classList.add('is-active');
            modalFallback?.classList.add('is-hidden');
            modalVideo.play().catch(() => {
                modalFallback?.classList.remove('is-hidden');
            });
        } else {
            resetModalVideo();
        }

        modal.querySelector('.testimonials-modal__close')?.focus();
    };

    const closeModal = () => {
        if (!modal) {
            return;
        }

        resetModalVideo();
        modal.hidden = true;
        document.body.style.overflow = '';

        if (lastFocusedElement instanceof HTMLElement) {
            lastFocusedElement.focus();
        }
    };

    videoOpenButtons.forEach((button) => {
        button.addEventListener('click', () => {
            const title = button.dataset.videoTitle || 'Customer review';
            const videoUrl = button.dataset.videoUrl || '';
            openModal(title, videoUrl, button);
        });
    });

    videoCloseTargets.forEach((target) => {
        target.addEventListener('click', closeModal);
    });

    document.addEventListener('keydown', (event) => {
        if (event.key === 'Escape' && modal && !modal.hidden) {
            closeModal();
        }
    });

    buildDots();
    updateCarousel();
});
