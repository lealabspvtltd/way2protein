document.addEventListener('DOMContentLoaded', () => {
    const paymentRoot = document.querySelector('[data-checkout-payment]');
    const payButton = document.getElementById('razorpay-pay-btn');
    const paymentError = document.getElementById('payment-error');

    if (!paymentRoot || !payButton || typeof Razorpay === 'undefined') {
        return;
    }

    const getCsrfToken = () => {
        const input = document.querySelector('[name=csrfmiddlewaretoken]');
        if (input?.value) {
            return input.value;
        }

        const match = document.cookie.match(/csrftoken=([^;]+)/);
        return match ? match[1] : '';
    };

    const showPaymentError = (message) => {
        if (!paymentError) {
            return;
        }

        paymentError.textContent = message;
        paymentError.hidden = !message;
    };

    const normalizePhoneContact = (phoneValue) => {
        const digits = String(phoneValue || '').replace(/\D/g, '');
        if (digits.length > 10 && digits.startsWith('91')) {
            return digits.slice(-10);
        }
        return digits;
    };

    const verifyPayment = async (paymentResponse) => {
        const verifyUrl = paymentRoot.dataset.verifyUrl;
        const orderNumber = paymentRoot.dataset.orderNumber;

        const response = await fetch(verifyUrl, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCsrfToken(),
            },
            body: JSON.stringify({
                order_number: orderNumber,
                razorpay_order_id: paymentResponse.razorpay_order_id,
                razorpay_payment_id: paymentResponse.razorpay_payment_id,
                razorpay_signature: paymentResponse.razorpay_signature,
            }),
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.message || 'Payment verification failed.');
        }

        window.location.href = data.redirect_url;
    };

    const openRazorpayCheckout = () => {
        showPaymentError('');

        const options = {
            key: paymentRoot.dataset.razorpayKey,
            amount: paymentRoot.dataset.amountPaise,
            currency: 'INR',
            name: 'Way2Protein',
            description: paymentRoot.dataset.productName,
            order_id: paymentRoot.dataset.razorpayOrderId,
            prefill: {
                name: paymentRoot.dataset.customerName,
                email: paymentRoot.dataset.customerEmail,
                contact: normalizePhoneContact(paymentRoot.dataset.customerPhone),
            },
            theme: {
                color: '#00AEEF',
            },
            handler(paymentResponse) {
                payButton.disabled = true;
                payButton.textContent = 'Verifying payment...';

                verifyPayment(paymentResponse).catch((error) => {
                    payButton.disabled = false;
                    payButton.textContent = `Pay ₹${Math.round(Number(paymentRoot.dataset.amountPaise) / 100)}`;
                    showPaymentError(error.message || 'Payment verification failed. Please try again.');
                });
            },
            modal: {
                ondismiss() {
                    payButton.disabled = false;
                },
            },
        };

        const razorpay = new Razorpay(options);
        razorpay.on('payment.failed', (response) => {
            const message = response?.error?.description || 'Payment failed. Please try again.';
            showPaymentError(message);
            payButton.disabled = false;
        });

        payButton.disabled = true;
        razorpay.open();
        payButton.disabled = false;
    };

    payButton.addEventListener('click', openRazorpayCheckout);
});
