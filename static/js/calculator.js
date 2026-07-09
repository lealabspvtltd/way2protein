/**
 * Interactive Calculator — daily protein comparison
 *
 * Packaging claim: 6 Way2Protein chapatis provide 100% daily protein.
 */

const DAILY_PROTEIN_GRAMS = 60;
const WAY2_CHAPATIS_FOR_FULL_DAILY = 6;
const REGULAR_PROTEIN_PER_CHAPATI = 3.5;
const WAY2_PROTEIN_PER_CHAPATI = DAILY_PROTEIN_GRAMS / WAY2_CHAPATIS_FOR_FULL_DAILY;

const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

document.addEventListener('DOMContentLoaded', () => {
    const slider = document.getElementById('chapati-slider');
    const countOutput = document.getElementById('chapati-count');
    const regularEl = document.getElementById('regular-protein');
    const way2El = document.getElementById('way2-protein');
    const deltaEl = document.getElementById('protein-delta');

    if (!slider || !countOutput || !regularEl || !way2El || !deltaEl) {
        return;
    }

    const updateSliderFill = () => {
        const min = Number(slider.min);
        const max = Number(slider.max);
        const value = Number(slider.value);
        const percent = ((value - min) / (max - min)) * 100;
        slider.style.setProperty('--fill-percent', `${percent}%`);
    };

    const formatGrams = (value) => `${value}g`;

    const setValueInstant = (element, value) => {
        element.textContent = formatGrams(value);
        element.dataset.value = String(value);
    };

    const pulseValue = (element) => {
        element.classList.remove('is-updating');
        void element.offsetWidth;
        element.classList.add('is-updating');
    };

    const updateCalculator = () => {
        const chapatiCount = Number(slider.value);
        const regularTotal = Math.round(REGULAR_PROTEIN_PER_CHAPATI * chapatiCount);
        const way2Total = Math.round(WAY2_PROTEIN_PER_CHAPATI * chapatiCount);
        const delta = way2Total - regularTotal;

        countOutput.textContent = String(chapatiCount);
        slider.setAttribute('aria-valuenow', String(chapatiCount));
        updateSliderFill();

        setValueInstant(regularEl, regularTotal);
        setValueInstant(way2El, way2Total);
        setValueInstant(deltaEl, delta);

        if (!prefersReducedMotion) {
            pulseValue(deltaEl);
        }
    };

    slider.addEventListener('input', updateCalculator);

    updateSliderFill();
    updateCalculator();
});
