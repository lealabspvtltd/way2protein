import razorpay
from django.conf import settings


class RazorpayConfigError(Exception):
    pass


class RazorpayOrderError(Exception):
    pass


class RazorpaySignatureError(Exception):
    pass


def get_razorpay_client():
    key_id = settings.RAZORPAY_KEY_ID
    key_secret = settings.RAZORPAY_KEY_SECRET

    if not key_id or not key_secret:
        raise RazorpayConfigError('Razorpay credentials are not configured.')

    return razorpay.Client(auth=(key_id, key_secret))


def create_razorpay_order(*, amount_paise, receipt, notes=None):
    if amount_paise <= 0:
        raise RazorpayOrderError('Payment amount must be greater than zero.')

    client = get_razorpay_client()
    payload = {
        'amount': amount_paise,
        'currency': 'INR',
        'receipt': receipt[:40],
    }

    if notes:
        payload['notes'] = notes

    try:
        return client.order.create(payload)
    except Exception as exc:
        raise RazorpayOrderError('Unable to create Razorpay order.') from exc


def verify_payment_signature(*, razorpay_order_id, razorpay_payment_id, razorpay_signature):
    client = get_razorpay_client()
    params = {
        'razorpay_order_id': razorpay_order_id,
        'razorpay_payment_id': razorpay_payment_id,
        'razorpay_signature': razorpay_signature,
    }

    try:
        client.utility.verify_payment_signature(params)
    except razorpay.errors.SignatureVerificationError as exc:
        raise RazorpaySignatureError('Payment signature verification failed.') from exc
    except Exception as exc:
        raise RazorpaySignatureError('Unable to verify payment signature.') from exc

    return True
