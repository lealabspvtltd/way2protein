/**
 * Admin dashboard — sidebar toggle and section switching
 */
window.addEventListener('pageshow', (event) => {
    if (event.persisted) {
        window.location.reload();
    }
});

document.addEventListener('DOMContentLoaded', () => {
    const dashboard = document.querySelector('.admin-dashboard');
    const sidebarToggle = document.getElementById('admin-sidebar-toggle');
    const navLinks = document.querySelectorAll('[data-admin-section]');
    const panels = document.querySelectorAll('[data-admin-panel]');
    const sectionTitle = document.getElementById('admin-section-title');
    const sectionSubtitle = document.getElementById('admin-section-subtitle');
    const activeSection = window.adminDashboardConfig?.activeSection || 'orders';
    const productUnitPrice = window.adminDashboardConfig?.unitPrice || 150;
    const editModal = document.getElementById('status-edit-modal');
    const historyModal = document.getElementById('status-history-modal');
    const editForm = document.getElementById('status-edit-form');
    const editOrderLabel = document.getElementById('status-edit-order-label');
    const statusSelect = document.getElementById('status-select');
    const statusNote = document.getElementById('status-note');
    const historyOrderLabel = document.getElementById('status-history-order-label');
    const historyContent = document.getElementById('status-history-content');
    const deliveryLocationModal = document.getElementById('delivery-location-modal');
    const createLocationButton = document.getElementById('create-location-btn');
    const couponModal = document.getElementById('coupon-modal');
    const createCouponButton = document.getElementById('create-coupon-btn');
    const couponStatusModal = document.getElementById('coupon-status-modal');
    const couponStatusForm = document.getElementById('coupon-status-form');
    const couponStatusLabel = document.getElementById('coupon-status-order-label');
    const couponStatusSelect = document.getElementById('coupon-status-select');
    const couponExpiryModal = document.getElementById('coupon-expiry-modal');
    const couponExpiryForm = document.getElementById('coupon-expiry-form');
    const couponExpiryLabel = document.getElementById('coupon-expiry-label');
    const couponExpiryDateInput = document.getElementById('coupon-expiry-edit-date');
    const couponRemoveExpiryCheckbox = document.getElementById('coupon-remove-expiry');
    const ordersPerPageSelect = document.getElementById('orders-per-page');
    const ordersPerPageForm = document.getElementById('orders-per-page-form');
    const locationStatusModal = document.getElementById('location-status-modal');
    const locationStatusForm = document.getElementById('location-status-form');
    const locationStatusLabel = document.getElementById('location-status-label');
    const locationStatusSelect = document.getElementById('location-status-select');
    const couponDiscountType = document.getElementById('coupon-discount-type');
    const couponDiscountPrefix = document.getElementById('coupon-discount-prefix');
    const couponMinOrderQuantity = document.getElementById('coupon-min-order-quantity');
    const couponMinOrderValue = document.getElementById('coupon-min-order-value');
    const couponMinOrderHint = document.getElementById('coupon-min-order-hint');
    const couponQtyControls = document.querySelector('[data-coupon-min-order]');

    const sectionMeta = {
        orders: {
            title: 'Orders',
            subtitle: 'View and manage customer orders.',
        },
        coupons: {
            title: 'Coupon Codes',
            subtitle: 'Review active and inactive discount codes.',
        },
        delivery_locations: {
            title: 'Delivery Location',
            subtitle: 'View all delivery locations and order count.',
        },
    };

    if (!dashboard || !sidebarToggle) {
        return;
    }

    const activateSection = (section, updateUrl = false) => {
        if (!sectionMeta[section]) {
            return;
        }

        navLinks.forEach((item) => {
            const isActive = item.dataset.adminSection === section;
            item.classList.toggle('is-active', isActive);
            if (isActive) {
                item.setAttribute('aria-current', 'page');
            } else {
                item.removeAttribute('aria-current');
            }
        });

        panels.forEach((panel) => {
            const isActive = panel.dataset.adminPanel === section;
            panel.classList.toggle('is-active', isActive);
            panel.hidden = !isActive;
        });

        sectionTitle.textContent = sectionMeta[section].title;
        sectionSubtitle.textContent = sectionMeta[section].subtitle;

        if (updateUrl) {
            const url = new URL(window.location.href);
            url.searchParams.set('section', section);
            if (section !== 'orders') {
                url.searchParams.delete('page');
            }
            window.history.replaceState({}, '', url);
        }
    };

    activateSection(activeSection);

    sidebarToggle.addEventListener('click', () => {
        const isCollapsed = dashboard.classList.toggle('is-sidebar-collapsed');
        sidebarToggle.setAttribute('aria-expanded', String(!isCollapsed));
    });

    if (ordersPerPageSelect && ordersPerPageForm) {
        ordersPerPageSelect.addEventListener('change', () => {
            ordersPerPageForm.submit();
        });
    }

    navLinks.forEach((link) => {
        link.addEventListener('click', () => {
            const section = link.dataset.adminSection;
            activateSection(section, true);

            if (window.innerWidth <= 900) {
                dashboard.classList.add('is-sidebar-collapsed');
                sidebarToggle.setAttribute('aria-expanded', 'false');
            }
        });
    });

    const openModal = (modal) => {
        if (!modal) {
            return;
        }
        modal.hidden = false;
        document.body.classList.add('is-modal-open');
    };

    const closeModal = (modal) => {
        if (!modal) {
            return;
        }
        modal.hidden = true;
        document.body.classList.remove('is-modal-open');
    };

    document.querySelectorAll('[data-modal-close]').forEach((button) => {
        button.addEventListener('click', () => {
            closeModal(editModal);
        });
    });

    document.querySelectorAll('[data-history-modal-close]').forEach((button) => {
        button.addEventListener('click', () => {
            closeModal(historyModal);
        });
    });

    document.querySelectorAll('[data-location-modal-close]').forEach((button) => {
        button.addEventListener('click', () => {
            closeModal(deliveryLocationModal);
        });
    });

    document.querySelectorAll('[data-coupon-modal-close]').forEach((button) => {
        button.addEventListener('click', () => {
            closeModal(couponModal);
        });
    });

    document.querySelectorAll('[data-coupon-status-modal-close]').forEach((button) => {
        button.addEventListener('click', () => {
            closeModal(couponStatusModal);
        });
    });

    document.querySelectorAll('[data-coupon-expiry-modal-close]').forEach((button) => {
        button.addEventListener('click', () => {
            closeModal(couponExpiryModal);
        });
    });

    document.querySelectorAll('[data-location-status-modal-close]').forEach((button) => {
        button.addEventListener('click', () => {
            closeModal(locationStatusModal);
        });
    });

    if (createLocationButton) {
        createLocationButton.addEventListener('click', () => {
            openModal(deliveryLocationModal);
        });
    }

    if (createCouponButton) {
        createCouponButton.addEventListener('click', () => {
            openModal(couponModal);
        });
    }

    document.querySelectorAll('[data-coupon-status-edit-btn]').forEach((button) => {
        button.addEventListener('click', () => {
            if (!couponStatusForm || !couponStatusSelect) {
                return;
            }
            const couponId = button.dataset.couponId;
            const couponCode = button.dataset.couponCode;
            const currentStatus = button.dataset.couponStatus || 'active';

            couponStatusForm.action = `/admin-portal/coupons/${couponId}/status/`;
            couponStatusSelect.value = currentStatus;
            couponStatusLabel.textContent = `Coupon ${couponCode}`;
            openModal(couponStatusModal);
        });
    });

    document.querySelectorAll('[data-coupon-expiry-edit-btn]').forEach((button) => {
        button.addEventListener('click', () => {
            if (!couponExpiryForm || !couponExpiryDateInput || !couponRemoveExpiryCheckbox) {
                return;
            }
            const couponId = button.dataset.couponId;
            const couponCode = button.dataset.couponCode;
            const currentExpiry = button.dataset.couponExpiry || '';

            couponExpiryForm.action = `/admin-portal/coupons/${couponId}/expiry/`;
            couponExpiryDateInput.value = currentExpiry;
            couponExpiryDateInput.disabled = false;
            couponRemoveExpiryCheckbox.checked = false;
            couponExpiryLabel.textContent = `Coupon ${couponCode}`;
            openModal(couponExpiryModal);
        });
    });

    if (couponRemoveExpiryCheckbox && couponExpiryDateInput) {
        couponRemoveExpiryCheckbox.addEventListener('change', () => {
            couponExpiryDateInput.disabled = couponRemoveExpiryCheckbox.checked;
            if (couponRemoveExpiryCheckbox.checked) {
                couponExpiryDateInput.value = '';
            }
        });
    }

    document.querySelectorAll('[data-location-status-edit-btn]').forEach((button) => {
        button.addEventListener('click', () => {
            if (!locationStatusForm || !locationStatusSelect) {
                return;
            }
            const locationId = button.dataset.locationId;
            const locationName = button.dataset.locationName;
            const currentStatus = button.dataset.locationStatus || 'active';

            locationStatusForm.action = `/admin-portal/delivery-locations/${locationId}/status/`;
            locationStatusSelect.value = currentStatus;
            locationStatusLabel.textContent = locationName;
            openModal(locationStatusModal);
        });
    });

    const updateCouponDiscountPrefix = () => {
        if (!couponDiscountType || !couponDiscountPrefix) {
            return;
        }
        couponDiscountPrefix.textContent = couponDiscountType.value === 'fixed' ? '₹' : '%';
    };

    const updateCouponMinOrderHint = () => {
        if (!couponMinOrderQuantity || !couponMinOrderValue || !couponMinOrderHint) {
            return;
        }
        const quantity = Math.max(0, parseInt(couponMinOrderQuantity.value || '0', 10) || 0);
        const rupees = quantity * productUnitPrice;
        couponMinOrderQuantity.value = quantity;
        couponMinOrderValue.value = String(rupees);
        couponMinOrderHint.textContent = `${quantity} product${quantity === 1 ? '' : 's'} (₹${rupees})`;
    };

    updateCouponDiscountPrefix();
    updateCouponMinOrderHint();

    if (couponDiscountType) {
        couponDiscountType.addEventListener('change', updateCouponDiscountPrefix);
    }

    if (couponQtyControls) {
        couponQtyControls.querySelectorAll('[data-qty-action]').forEach((button) => {
            button.addEventListener('click', () => {
                if (!couponMinOrderQuantity) {
                    return;
                }
                const action = button.dataset.qtyAction;
                const current = parseInt(couponMinOrderQuantity.value || '0', 10) || 0;
                const next = action === 'increment' ? current + 1 : Math.max(0, current - 1);
                couponMinOrderQuantity.value = String(next);
                updateCouponMinOrderHint();
            });
        });
    }

    document.querySelectorAll('[data-status-edit-btn]').forEach((button) => {
        button.addEventListener('click', () => {
            if (!editForm) {
                return;
            }

            const orderId = button.dataset.orderId;
            const orderNumber = button.dataset.orderNumber;
            const currentStatus = button.dataset.currentStatus || 'pending';

            editForm.action = `/admin-portal/orders/${orderId}/status/`;
            editOrderLabel.textContent = `Order ${orderNumber}`;
            statusSelect.value = currentStatus;
            statusNote.value = '';
            editForm.dataset.orderNumber = orderNumber;
            editForm.dataset.currentStatus = currentStatus;

            openModal(editModal);
        });
    });

    if (editForm && statusSelect && statusNote) {
        editForm.addEventListener('submit', (event) => {
            const selectedOption = statusSelect.options[statusSelect.selectedIndex];
            const nextStatusLabel = selectedOption ? selectedOption.text : statusSelect.value;
            const currentStatusValue = editForm.dataset.currentStatus || '';
            const currentStatusLabel = currentStatusValue
                ? currentStatusValue.charAt(0).toUpperCase() + currentStatusValue.slice(1)
                : 'Unknown';
            const noteText = statusNote.value.trim() || 'No note added.';
            const orderNumber = editForm.dataset.orderNumber || 'Unknown order';

            const preview = [
                `Order: ${orderNumber}`,
                `Current status: ${currentStatusLabel}`,
                `New status: ${nextStatusLabel}`,
                `Note: ${noteText}`,
                '',
                'Confirm update?',
            ].join('\n');

            if (!window.confirm(preview)) {
                event.preventDefault();
            }
        });
    }

    document.querySelectorAll('[data-status-history-btn]').forEach((button) => {
        button.addEventListener('click', async () => {
            const historyUrl = button.dataset.historyUrl;
            const orderNumber = button.dataset.orderNumber;
            historyOrderLabel.textContent = `Order ${orderNumber}`;
            historyContent.innerHTML = '<p class="admin-history-empty">Loading history...</p>';
            openModal(historyModal);

            try {
                const response = await fetch(historyUrl, { credentials: 'same-origin' });
                if (!response.ok) {
                    throw new Error('Failed to load history');
                }
                const data = await response.json();
                const items = data.history || [];
                if (!items.length) {
                    historyContent.innerHTML = '<p class="admin-history-empty">No status updates yet.</p>';
                    return;
                }

                historyContent.innerHTML = items
                    .map((item) => {
                        const noteHtml = item.note
                            ? `<p class="admin-history-item__note">${item.note}</p>`
                            : '<p class="admin-history-item__note admin-history-item__note--empty">No note added.</p>';
                        return `
                            <article class="admin-history-item">
                                <p class="admin-history-item__meta">${item.created_at}</p>
                                <p class="admin-history-item__status">${item.previous_status} → ${item.new_status}</p>
                                ${noteHtml}
                            </article>
                        `;
                    })
                    .join('');
            } catch (error) {
                historyContent.innerHTML = '<p class="admin-history-empty">Unable to load history right now.</p>';
            }
        });
    });

    document.addEventListener('keydown', (event) => {
        if (event.key === 'Escape') {
            closeModal(editModal);
            closeModal(historyModal);
            closeModal(deliveryLocationModal);
            closeModal(couponModal);
            closeModal(couponStatusModal);
            closeModal(couponExpiryModal);
            closeModal(locationStatusModal);
        }
    });
});
