/**
 * Shop page — gallery, quantity, accordions, sticky bar, cart, coupons
 */
document.addEventListener('DOMContentLoaded', () => {
    const mainImage = document.querySelector('[data-shop-main-image]');
    const thumbs = document.querySelectorAll('[data-shop-thumb]');
    const mobileSlider = document.querySelector('[data-shop-mobile-slider]');
    const dots = document.querySelectorAll('.shop-product__dot');
    const accordionItems = document.querySelectorAll('.shop-product__accordion-item');
    const buyNowBtns = document.querySelectorAll('[data-buy-now]');
    const pricingRoot = document.querySelector('[data-shop-pricing]');
    const couponInput = document.querySelector('[data-coupon-input]');
    const couponApplyBtn = document.querySelector('[data-coupon-apply]');
    const couponForm = document.querySelector('[data-coupon-form]');
    const couponApplied = document.querySelector('[data-coupon-applied]');
    const couponLabel = document.querySelector('[data-coupon-label]');
    const couponRemoveBtn = document.querySelector('[data-coupon-remove]');
    const couponMessage = document.querySelector('[data-coupon-message]');
    const couponSummary = document.querySelector('[data-coupon-summary]');
    const couponSubtotal = document.querySelector('[data-coupon-subtotal]');
    const couponDiscount = document.querySelector('[data-coupon-discount]');
    const couponTotal = document.querySelector('[data-coupon-total]');

    const unitPrice = parseInt(pricingRoot?.dataset.unitPrice || '150', 10);
    const applyCouponUrl = pricingRoot?.dataset.applyCouponUrl || '';
    const checkoutUrl = pricingRoot?.dataset.checkoutUrl || '/checkout/';
    let appliedCouponCode = null;

    const formatRupee = (amount) => `₹${amount}`;

    const getCsrfToken = () => {
        const input = document.querySelector('[name=csrfmiddlewaretoken]');
        if (input?.value) {
            return input.value;
        }

        const match = document.cookie.match(/csrftoken=([^;]+)/);
        return match ? match[1] : '';
    };

    const getQuantity = () => {
        const input = document.querySelector('[data-qty-input]');
        return parseInt(input?.value || '1', 10) || 1;
    };

    const getQtyInputs = () => document.querySelectorAll('[data-qty-input]');

    const setQuantity = (value) => {
        const clamped = Math.min(10, Math.max(1, value));

        getQtyInputs().forEach((input) => {
            input.value = String(clamped);
        });

        if (appliedCouponCode) {
            applyCoupon(appliedCouponCode, { silent: true });
        } else {
            updatePriceDisplays();
        }

        return clamped;
    };

    const clearCouponMessage = () => {
        if (!couponMessage) {
            return;
        }

        couponMessage.hidden = true;
        couponMessage.textContent = '';
        couponMessage.classList.remove(
            'shop-product__coupon-message--error',
            'shop-product__coupon-message--success',
        );
    };

    const showCouponMessage = (text, type) => {
        if (!couponMessage) {
            return;
        }

        couponMessage.textContent = text;
        couponMessage.hidden = false;
        couponMessage.classList.toggle('shop-product__coupon-message--error', type === 'error');
        couponMessage.classList.toggle('shop-product__coupon-message--success', type === 'success');
    };

    const updatePriceDisplays = (pricing = null) => {
        const qty = getQuantity();
        const hasCoupon = Boolean(pricing);
        const displayUnit = hasCoupon ? pricing.discounted_unit_price : unitPrice;
        const lineTotal = hasCoupon ? pricing.total : unitPrice * qty;

        document.querySelectorAll('[data-shop-price]').forEach((priceEl) => {
            const amountEl = priceEl.querySelector('[data-price-amount]');
            const isSticky = priceEl.hasAttribute('data-sticky-price');
            const value = isSticky ? lineTotal : displayUnit;

            if (amountEl) {
                amountEl.textContent = String(value);
            }

            priceEl.classList.toggle('is-discounted', hasCoupon && !isSticky);
            priceEl.setAttribute('aria-label', `Price ${value} rupees`);

            let originalEl = priceEl.querySelector('[data-price-original]');

            if (hasCoupon && !isSticky) {
                if (!originalEl) {
                    originalEl = document.createElement('span');
                    originalEl.className = 'shop-product__price-original';
                    originalEl.dataset.priceOriginal = '';
                    priceEl.appendChild(originalEl);
                }

                originalEl.textContent = formatRupee(unitPrice);
                originalEl.hidden = false;
            } else if (originalEl) {
                originalEl.remove();
            }
        });

        if (couponSummary) {
            couponSummary.hidden = !hasCoupon;
        }

        if (hasCoupon && couponSubtotal && couponDiscount && couponTotal) {
            couponSubtotal.textContent = formatRupee(pricing.subtotal);
            couponDiscount.textContent = `−${formatRupee(pricing.discount)}`;
            couponTotal.textContent = formatRupee(pricing.total);
        }
    };

    const setCouponAppliedState = (code) => {
        const normalizedCode = typeof code === 'string' ? code.trim() : '';
        const hasCode = Boolean(normalizedCode);
        appliedCouponCode = hasCode ? normalizedCode : null;

        if (couponForm) {
            couponForm.hidden = hasCode;
        }

        if (couponApplied) {
            couponApplied.hidden = !hasCode;
        }

        if (couponLabel) {
            couponLabel.textContent = hasCode ? normalizedCode : '';
        }

        if (couponInput) {
            couponInput.classList.remove('is-invalid');
            if (!hasCode) {
                couponInput.value = '';
            }
        }
    };

    const applyCoupon = async (code, options = {}) => {
        const { silent = false } = options;
        const normalized = code.trim().toUpperCase();

        if (!normalized) {
            couponInput?.classList.add('is-invalid');
            showCouponMessage('Please enter a coupon code.', 'error');
            return;
        }

        if (!applyCouponUrl) {
            return;
        }

        couponApplyBtn?.setAttribute('disabled', 'true');

        try {
            const response = await fetch(applyCouponUrl, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCsrfToken(),
                },
                body: JSON.stringify({
                    code: normalized,
                    quantity: getQuantity(),
                }),
            });

            const data = await response.json();

            if (!data.success) {
                setCouponAppliedState(null);
                updatePriceDisplays();
                couponInput?.classList.add('is-invalid');

                if (!silent) {
                    showCouponMessage(data.message || 'Could not apply coupon.', 'error');
                }

                return;
            }

            setCouponAppliedState(data.code);
            updatePriceDisplays(data);
            clearCouponMessage();

            if (!silent) {
                showCouponMessage(data.message, 'success');
            }
        } catch {
            if (!silent) {
                showCouponMessage('Something went wrong. Please try again.', 'error');
            }
        } finally {
            couponApplyBtn?.removeAttribute('disabled');
        }
    };

    const removeCoupon = () => {
        appliedCouponCode = null;
        setCouponAppliedState(null);
        updatePriceDisplays();
        clearCouponMessage();
    };

    /* Desktop thumbnail gallery with fade */
    if (mainImage && thumbs.length) {
        thumbs.forEach((thumb) => {
            thumb.addEventListener('click', () => {
                const src = thumb.dataset.src;
                const alt = thumb.dataset.alt;

                if (!src || thumb.classList.contains('is-active')) {
                    return;
                }

                thumbs.forEach((t) => {
                    t.classList.remove('is-active');
                    t.setAttribute('aria-selected', 'false');
                });
                thumb.classList.add('is-active');
                thumb.setAttribute('aria-selected', 'true');

                mainImage.classList.add('is-fading');

                window.setTimeout(() => {
                    mainImage.src = src;
                    mainImage.alt = alt || mainImage.alt;
                    mainImage.classList.remove('is-fading');
                }, 175);
            });
        });
    }

    /* Mobile swipe slider + dots */
    if (mobileSlider && dots.length) {
        const updateDots = () => {
            const slideWidth = mobileSlider.offsetWidth;
            if (!slideWidth) {
                return;
            }

            const index = Math.round(mobileSlider.scrollLeft / slideWidth);

            dots.forEach((dot, i) => {
                const isActive = i === index;
                dot.classList.toggle('is-active', isActive);
                dot.setAttribute('aria-selected', String(isActive));
            });
        };

        mobileSlider.addEventListener('scroll', () => {
            window.requestAnimationFrame(updateDots);
        }, { passive: true });

        dots.forEach((dot) => {
            dot.addEventListener('click', () => {
                const index = parseInt(dot.dataset.slide || '0', 10);
                const slideWidth = mobileSlider.offsetWidth;
                mobileSlider.scrollTo({ left: slideWidth * index, behavior: 'smooth' });
            });
        });

        updateDots();
    }

    /* Mobile accordions — exclusive */
    if (accordionItems.length) {
        const setAccordionState = (item, isOpen) => {
            const trigger = item.querySelector('.shop-product__accordion-trigger');
            const panel = item.querySelector('.shop-product__accordion-panel');

            item.classList.toggle('is-open', isOpen);
            trigger?.setAttribute('aria-expanded', String(isOpen));
            panel?.setAttribute('aria-hidden', String(!isOpen));
        };

        const closeAllAccordions = () => {
            accordionItems.forEach((item) => setAccordionState(item, false));
        };

        accordionItems.forEach((item) => {
            const trigger = item.querySelector('.shop-product__accordion-trigger');

            if (!trigger) {
                return;
            }

            setAccordionState(item, false);

            trigger.addEventListener('click', () => {
                const isOpen = item.classList.contains('is-open');
                closeAllAccordions();

                if (!isOpen) {
                    setAccordionState(item, true);
                }
            });
        });
    }

    document.querySelectorAll('[data-qty-decrease]').forEach((btn) => {
        btn.addEventListener('click', () => {
            setQuantity(getQuantity() - 1);
        });
    });

    document.querySelectorAll('[data-qty-increase]').forEach((btn) => {
        btn.addEventListener('click', () => {
            setQuantity(getQuantity() + 1);
        });
    });

    getQtyInputs().forEach((input) => {
        input.addEventListener('change', () => {
            setQuantity(parseInt(input.value, 10) || 1);
        });
    });

    couponApplyBtn?.addEventListener('click', () => {
        clearCouponMessage();
        applyCoupon(couponInput?.value || '');
    });

    couponInput?.addEventListener('keydown', (event) => {
        if (event.key === 'Enter') {
            event.preventDefault();
            clearCouponMessage();
            applyCoupon(couponInput.value);
        }
    });

    couponInput?.addEventListener('input', () => {
        couponInput.classList.remove('is-invalid');
    });

    couponRemoveBtn?.addEventListener('click', removeCoupon);

    const handleBuyNow = () => {
        const params = new URLSearchParams({
            quantity: String(getQuantity()),
        });

        if (appliedCouponCode) {
            params.set('coupon', appliedCouponCode);
        }

        window.location.href = `${checkoutUrl}?${params.toString()}`;
    };

    buyNowBtns.forEach((btn) => {
        btn.addEventListener('click', handleBuyNow);
    });

    setCouponAppliedState(null);
    updatePriceDisplays();
});
