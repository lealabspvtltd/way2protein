import json
import uuid
from datetime import datetime, time
from decimal import Decimal, InvalidOperation
from urllib.parse import urlencode

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import CharField, Count, Q
from django.db.models.functions import Cast
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import Coupon, DeliveryLocation, Order, OrderStatusHistory
from .razorpay_utils import (
    RazorpayConfigError,
    RazorpayOrderError,
    RazorpaySignatureError,
    create_razorpay_order,
    verify_payment_signature,
)

PRODUCT_UNIT_PRICE = 150
PRODUCT_NAME = 'WAY2PROTEIN High Protein CHAPATI | 4x Protein in Every Chapati'
ADMIN_LOGIN_EMAIL = 'lealabspvtltd@gmail.com'
ADMIN_LOGIN_PASSWORD = '123456'
ADMIN_SESSION_KEY = 'is_custom_admin_authenticated'
ORDERS_PER_PAGE = 30
ORDERS_PER_PAGE_CHOICES = (10, 30, 50, 100)


def clamp_checkout_quantity(value):
    try:
        quantity = int(value)
    except (TypeError, ValueError):
        quantity = 1
    return max(1, min(quantity, 10))


def calculate_order_pricing(quantity, coupon_code=None):
    quantity = clamp_checkout_quantity(quantity)
    subtotal = Decimal(PRODUCT_UNIT_PRICE * quantity)
    discount = Decimal('0')
    coupon = None

    if coupon_code:
        coupon = Coupon.get_valid_coupon(coupon_code)
        if coupon:
            try:
                discount = Decimal(coupon.calculate_discount(int(subtotal)))
            except ValidationError:
                coupon = None
                discount = Decimal('0')

    total = subtotal - discount
    return {
        'quantity': quantity,
        'unit_price': Decimal(PRODUCT_UNIT_PRICE),
        'subtotal': subtotal,
        'discount': discount,
        'total': total,
        'coupon': coupon,
    }


def generate_order_number():
    prefix = 'W2P-'
    latest = (
        Order.objects.filter(order_number__startswith=prefix)
        .order_by('-order_number')
        .first()
    )
    if latest:
        try:
            next_number = int(latest.order_number.replace(prefix, '')) + 1
        except ValueError:
            next_number = 1001
    else:
        next_number = 1001
    return f'{prefix}{next_number}'


def generate_transaction_id():
    return f'TXN{uuid.uuid4().hex[:12].upper()}'


def parse_phone_digits(phone_value):
    digits = ''.join(char for char in str(phone_value) if char.isdigit())
    if len(digits) > 10 and digits.startswith('91'):
        digits = digits[-10:]
    return digits[:10]


def normalize_customer_phone(phone_value):
    digits = parse_phone_digits(phone_value)
    if len(digits) != 10:
        return None
    return f'+91 {digits[:5]} {digits[5:]}'


def build_star_icons(rating):
    icons = []
    for value in range(1, 6):
        if rating >= value:
            icons.append('full')
        elif rating >= (value - 0.5):
            icons.append('half')
        else:
            icons.append('half')
    return icons

SHOP_GALLERY_IMAGES = [
    {
        'src': 'images/shop1.png',
        'alt': 'WAY2PROTIEN High Protein CHAPATI pack — front view',
    },
    {
        'src': 'images/shop2.png',
        'alt': 'WAY2PROTIEN High Protein CHAPATI pack— product detail',
    },
    {
        'src': 'images/shop3.png',
        'alt': 'WAY2PROTIEN High Protein CHAPATI pack — lifestyle shot',
    },
    {
        'src': 'images/shop4.png',
        'alt': 'WAY2PROTIEN High Protein CHAPATI pack — packaging close-up',
    },
    {
        'src': 'images/shop5.png',
        'alt': 'Way2Protein protein-rich chapati pack — front and nutritional information',
    },
]

MILLD_DIFFERENCE_CARDS = [
    {
        'number': '01',
        'image': 'images/difference_section_1.png',
        'title': '4× MORE PROTEIN',
        'subtitle': 'than regular chapati',
        'icon': 'dumbbell',
        'back_text': (
            'Our chapatis are made of whole wheat + wheat protein, soya fraction and '
            'peanut fraction to naturally add more protein without any change in taste!'
        ),
    },
    {
        'number': '02',
        'image': 'images/difference_section_2.jpg',
        'title': 'LOW GI OF 42',
        'subtitle': 'better for balanced blood sugar',
        'icon': 'wave',
        'back_text': (
            'A low glycemic index of 42 means slower energy release — helping you stay '
            'fuller longer while supporting balanced blood sugar as part of everyday meals.'
        ),
    },
    {
        'number': '03',
        'image': 'images/difference_section_3.jpg',
        'title': 'MOST AFFORDABLE SOURCE OF PROTEIN',
        'subtitle': 'made for everyday Indian homes',
        'icon': 'grain',
        'back_text': (
            'Get more protein per rupee than most supplements — built into the chapati your '
            'family already uses every day, without changing your kitchen routine.'
        ),
    },
    {
        'number': '04',
        'image': 'images/difference_section_4.png',
        'title': '100% PLANT-BASED',
        'subtitle': 'zero preservatives. nothing artificial.',
        'icon': 'leaf',
        'back_text': (
            'Made entirely from plant-based ingredients with no artificial preservatives, '
            'colours, or flavours — just clean nutrition in every chapati.'
        ),
    },
]


PROTEIN_UPGRADE_ROWS = [
    {
        'name': 'Way2Protein',
        'is_brand': True,
        'icon': 'brand',
        'quantity_main': '3 Chapatis',
        'quantity_sub': '90g',
        'protein': '40g',
        'cost': '₹75',
        'strikethrough': False,
    },
    {
        'name': 'Whey Protein',
        'is_brand': False,
        'icon': 'whey',
        'quantity_main': '~1.7 Scoops',
        'quantity_sub': '40g',
        'protein': '40g',
        'cost': '₹174',
        'strikethrough': True,
    },
    {
        'name': 'Paneer',
        'is_brand': False,
        'icon': 'paneer',
        'quantity_main': '217g',
        'quantity_sub': '',
        'protein': '40g',
        'cost': '₹104',
        'strikethrough': True,
    },
]


OUR_INGREDIENTS_CARDS = [
    {
        'number': '01',
        'image': 'images/our_ingredients_1.jpg',
        'image_alt': 'Whole wheat grains and stalks',
        'title': 'WHOLE WHEAT + WHEAT PROTEIN FRACTION',
        'tagline': 'the soft, familiar base of every chapati',
        'icon': 'wheat',
    },
    {
        'number': '02',
        'image': 'images/our_ingredients_2.jpg',
        'image_alt': 'Soya protein powder and soybeans',
        'title': 'SOYA PROTEIN FRACTION',
        'tagline': 'a complete plant protein, all 9 amino acids',
        'icon': 'soya',
    },
    {
        'number': '03',
        'image': 'images/our_ingredients_3.jpg',
        'image_alt': 'Whole peanuts',
        'title': 'PEANUT PROTEIN FRACTION',
        'tagline': 'adds depth, healthy fats & satiety',
        'icon': 'peanut',
    },
]


LANDING_FAQ_ITEMS = [
    {
        'question': 'Is it safe for daily consumption?',
        'answer': (
            'Yes. Way2Protein is formulated for everyday meals and can be enjoyed as part '
            'of your regular chapati routine, just like standard atta.'
        ),
    },
    {
        'question': 'Does it taste like regular atta?',
        'answer': (
            'Most families describe the taste and texture as very close to everyday whole '
            'wheat chapati — without the chalky aftertaste of protein supplements.'
        ),
    },
    {
        'question': 'How many chapatis should I eat per day?',
        'answer': (
            'It depends on your protein goals. Many customers replace 2–4 regular chapatis '
            'a day with Way2Protein chapatis to boost daily protein without changing their meal routine.'
        ),
    },
    {
        'question': 'Is Way2Protein suitable for children?',
        'answer': (
            'Way2Protein is made from familiar kitchen ingredients. If your child eats chapati '
            'regularly, speak with your pediatrician about fitting it into their diet.'
        ),
    },
    {
        'question': 'How should I store the atta?',
        'answer': (
            'Store in a cool, dry place in an airtight container. Once opened, use within the '
            'best-before date on the pack for optimal freshness.'
        ),
    },
]

SHOP_FAQ_ITEMS = [
    {
        "question": "What is Way2Protein Protein-Rich Chapati?",
        "answer": "Way2Protein Protein-Rich Chapati is a convenient, ready-to-heat flatbread made with 100% whole wheat and a premium plant-based protein premix. It is designed to deliver unparalleled protein density without changing your family's eating habits."
    },
    {
        "question": "How much protein will I get from one chapati?",
        "answer": "A single 30g Way2Protein chapati delivers an incredible 13.85g of protein. Eating just three chapatis (90g) gives you over 40g of protein, and a full pack of 6 provides over 80g — completely replacing the need for expensive protein shakes."
    },
    {
        "question": "What are the key differentiators of Way2Protein compared to other protein sources?",
        "answer": "Way2Protein is 100% plant-based, GMO-free, and gut-friendly. Unlike expensive whey or heavy dairy like paneer, it offers massive protein at just ₹25 per chapati with zero prep time. Plus, it contains zero palm oil."
    },
    {
        "question": "What ingredients are used to make it so high in protein?",
        "answer": "We blend 50% Whole Wheat Atta with a specialized 6.2% Protein Premix consisting of Soy Protein Isolate, Pea Protein Isolate, and Brown Rice Protein. Everything is bound with RO-Purified Water and healthy edible vegetable oils (Sunflower and Soyabean)."
    },
    {
        "question": "How do I store and cook the chapatis?",
        "answer": "Since they are packed with real nutrition and zero harmful preservatives, you must store the pack in the refrigerator. To eat, simply heat each chapati on a flat pan for 30 to 40 seconds on both sides until it puffs up."
    },
    {
        "question": "Does the Way2Protein Chapati taste like regular roti?",
        "answer": "Yes! Despite having nearly 5x the protein of a standard homemade roti, they taste and feel like everyday soft whole wheat chapatis. There is no chalky, artificial, or prominent plant-protein aftertaste."
    },
    {
        "question": "Who should consume Way2Protein Chapatis?",
        "answer": "Anyone looking to effortlessly add clean protein to their diet. It is perfect for fitness enthusiasts, busy professionals lacking meal prep time, vegetarians struggling to hit their macro goals, and families wanting better everyday nutrition."
    }
]


SHOP_REVIEWS = [
    {
        "stars": 5,
        "text": "Living in Kalamassery, it's great to have a local brand making this. The chapatis stay incredibly soft even when packed for office lunch, and my family couldn't even tell it has added plant protein.",
        "author": "Jerry V., Kochi"
    },
    {
        "stars": 5,
        "text": "Honestly a lifesaver for my gym diet. Eating 6 of these after my workout gives me a massive 80g protein boost without having to chug multiple whey scoops or force-feed myself boiled eggs every single day.",
        "author": "Deepak M., Kochi"
    },
    {
        "stars": 4,
        "text": "Usually high-protein variants feel rubbery, but these roll out just like regular whole wheat chapatis. Just make sure to keep them refrigerated as instructed. Perfect addition to our standard vegetable kurma.",
        "author": "Lakshmi Suresh, Kochi"
    },
    {
        "stars": 5,
        "text": "No weird aftertaste or typical smell that usually comes with soy or pea protein isolates. Just normal, gut-friendly rotis. Delivery across Ernakulam was swift and the packaging was excellent.",
        "author": "Sneha T., Kochi"
    },
    {
        "stars": 5,
        "text": "We ordered this from my gym after seeing the macro breakdown. Getting 40g of clean protein from just 3 small chapatis is insane value for a vegetarian household. Switched our breakfast staple permanently.",
        "author": "Ragesh P., Kochi"
    },
    {
        "stars": 4,
        "text": "Great texture and pairs perfectly with traditional Kerala chicken curry. It's slightly more expensive than standard supermarket chapatis, but calculating the protein per rupee makes it totally worth it.",
        "author": "Faisal H., Kochi"
    },
    {
        "stars": 5,
        "text": "As a fitness trainer in Kochi, hitting macros on a plant-based diet is tough. These chapatis make it effortless. 100% whole wheat, zero palm oil, and high protein density. Highly recommended.",
        "author": "Muhammed Rizwan, Kochi"
    }
]


def home(request):
    return render(request, 'core/home.html', {
        'faq_items': LANDING_FAQ_ITEMS,
    })


def shop(request):
    shop_reviews = [
        {
            **review,
            'star_icons': build_star_icons(float(review['stars'])),
        }
        for review in SHOP_REVIEWS
    ]

    return render(request, 'core/shop.html', {
        'unit_price': PRODUCT_UNIT_PRICE,
        'shop_gallery_images': SHOP_GALLERY_IMAGES,
        'milld_difference_cards': MILLD_DIFFERENCE_CARDS,
        'protein_upgrade_rows': PROTEIN_UPGRADE_ROWS,
        'our_ingredients_cards': OUR_INGREDIENTS_CARDS,
        'shop_reviews': shop_reviews,
        'shop_summary_star_icons': build_star_icons(4.5),
        'faq_items': SHOP_FAQ_ITEMS,
        'faq_variant': 'shop',
    })


def checkout(request):
    coupon_code = str(request.GET.get('coupon', '') or request.POST.get('coupon', '')).strip()
    pricing = calculate_order_pricing(
        request.GET.get('quantity', request.POST.get('quantity', 1)),
        coupon_code,
    )
    delivery_locations = DeliveryLocation.objects.filter(is_active=True).order_by('name')
    active_location_names = list(delivery_locations.values_list('name', flat=True))
    form_values = {
        'customer_name': '',
        'customer_email': '',
        'phone_digits': '',
        'location': '',
    }
    form_errors = []

    if request.method == 'POST':
        phone_digits = parse_phone_digits(request.POST.get('customer_phone', ''))
        form_values = {
            'customer_name': str(request.POST.get('customer_name', '')).strip(),
            'customer_email': str(request.POST.get('customer_email', '')).strip(),
            'phone_digits': phone_digits,
            'location': str(request.POST.get('location', '')).strip(),
        }
        normalized_phone = normalize_customer_phone(phone_digits)

        if not form_values['customer_name']:
            form_errors.append('Please enter your full name.')
        if not normalized_phone:
            form_errors.append('Please enter a valid 10-digit phone number.')
        if not form_values['customer_email']:
            form_errors.append('Please enter your email.')
        elif '@' not in form_values['customer_email']:
            form_errors.append('Please enter a valid email address.')
        if not active_location_names:
            form_errors.append('Delivery locations are not available right now. Please try again later.')
        elif not form_values['location']:
            form_errors.append('Please select a delivery location.')
        elif form_values['location'] not in active_location_names:
            form_errors.append('Please select a valid delivery location.')

        if not form_errors:
            order_number = generate_order_number()
            order = Order.objects.create(
                order_number=order_number,
                transaction_id=f'PENDING-{order_number}',
                customer_name=form_values['customer_name'],
                customer_email=form_values['customer_email'],
                customer_phone=normalized_phone,
                location=form_values['location'],
                quantity=pricing['quantity'],
                unit_price=pricing['unit_price'],
                subtotal=pricing['subtotal'],
                discount=pricing['discount'],
                total=pricing['total'],
                coupon=pricing['coupon'],
                status=Order.Status.PENDING,
            )

            try:
                amount_paise = int(pricing['total'] * 100)
                razorpay_order = create_razorpay_order(
                    amount_paise=amount_paise,
                    receipt=order.order_number,
                    notes={
                        'order_number': order.order_number,
                        'customer_email': order.customer_email,
                    },
                )
            except (RazorpayConfigError, RazorpayOrderError):
                order.delete()
                form_errors.append('Unable to start payment. Please try again in a moment.')
            else:
                order.razorpay_order_id = razorpay_order['id']
                order.save(update_fields=['razorpay_order_id'])
                return redirect('checkout_payment', order_number=order.order_number)

    return render(request, 'core/checkout.html', {
        'product_name': PRODUCT_NAME,
        'unit_price': pricing['unit_price'],
        'quantity': pricing['quantity'],
        'subtotal': pricing['subtotal'],
        'discount': pricing['discount'],
        'total': pricing['total'],
        'coupon': pricing['coupon'],
        'coupon_code': pricing['coupon'].code if pricing['coupon'] else coupon_code,
        'delivery_locations': delivery_locations,
        'has_delivery_locations': bool(active_location_names),
        'form_values': form_values,
        'form_errors': form_errors,
    })


def checkout_payment(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)

    if order.status != Order.Status.PENDING or not order.razorpay_order_id:
        return redirect('shop')

    amount_paise = int(order.total * 100)

    return render(request, 'core/checkout_payment.html', {
        'order': order,
        'product_name': PRODUCT_NAME,
        'razorpay_key_id': settings.RAZORPAY_KEY_ID,
        'razorpay_order_id': order.razorpay_order_id,
        'amount_paise': amount_paise,
        'payment_verify_url': reverse('payment_verify'),
    })


def confirm_order_payment(order, *, razorpay_payment_id):
    with transaction.atomic():
        locked_order = Order.objects.select_for_update().get(pk=order.pk)

        if locked_order.status == Order.Status.CONFIRMED:
            if locked_order.transaction_id == razorpay_payment_id:
                return locked_order
            raise ValueError('This order has already been paid with a different transaction.')

        if locked_order.status != Order.Status.PENDING:
            raise ValueError('This order cannot be marked as paid.')

        previous_status = locked_order.status
        locked_order.transaction_id = razorpay_payment_id
        locked_order.status = Order.Status.CONFIRMED
        locked_order.save(update_fields=['transaction_id', 'status'])

        OrderStatusHistory.objects.create(
            order=locked_order,
            previous_status=previous_status,
            new_status=Order.Status.CONFIRMED,
            note=f'Payment verified via Razorpay ({razorpay_payment_id}).',
        )

        return locked_order


@require_POST
def payment_verify(request):
    try:
        payload = json.loads(request.body.decode('utf-8'))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({'success': False, 'message': 'Invalid request.'}, status=400)

    order_number = str(payload.get('order_number', '')).strip()
    razorpay_order_id = str(payload.get('razorpay_order_id', '')).strip()
    razorpay_payment_id = str(payload.get('razorpay_payment_id', '')).strip()
    razorpay_signature = str(payload.get('razorpay_signature', '')).strip()

    if not all([order_number, razorpay_order_id, razorpay_payment_id, razorpay_signature]):
        return JsonResponse({'success': False, 'message': 'Missing payment details.'}, status=400)

    order = get_object_or_404(Order, order_number=order_number)

    if order.razorpay_order_id != razorpay_order_id:
        return JsonResponse({'success': False, 'message': 'Payment order mismatch.'}, status=400)

    if order.status == Order.Status.CONFIRMED:
        if order.transaction_id == razorpay_payment_id:
            return JsonResponse({
                'success': True,
                'redirect_url': reverse('order_confirmation', kwargs={'order_number': order.order_number}),
            })
        return JsonResponse({'success': False, 'message': 'This order has already been processed.'}, status=400)

    if order.status != Order.Status.PENDING:
        return JsonResponse({'success': False, 'message': 'This order cannot be paid.'}, status=400)

    try:
        verify_payment_signature(
            razorpay_order_id=razorpay_order_id,
            razorpay_payment_id=razorpay_payment_id,
            razorpay_signature=razorpay_signature,
        )
    except RazorpaySignatureError:
        return JsonResponse({'success': False, 'message': 'Payment verification failed.'}, status=400)

    try:
        confirmed_order = confirm_order_payment(order, razorpay_payment_id=razorpay_payment_id)
    except ValueError as exc:
        return JsonResponse({'success': False, 'message': str(exc)}, status=400)

    return JsonResponse({
        'success': True,
        'redirect_url': reverse('order_confirmation', kwargs={'order_number': confirmed_order.order_number}),
    })


def order_confirmation(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)

    if order.status == Order.Status.PENDING:
        return redirect('checkout_payment', order_number=order.order_number)

    if order.status == Order.Status.CANCELLED:
        return redirect('shop')

    return render(request, 'core/order_confirmation.html', {
        'order': order,
        'product_name': PRODUCT_NAME,
    })


def admin_login(request):
    if request.session.get(ADMIN_SESSION_KEY):
        return redirect('admin_portal')

    error_message = ''
    entered_email = ''

    if request.method == 'POST':
        entered_email = str(request.POST.get('email', '')).strip()
        password = str(request.POST.get('password', ''))

        is_valid_login = (
            entered_email.lower() == ADMIN_LOGIN_EMAIL
            and password == ADMIN_LOGIN_PASSWORD
        )
        if is_valid_login:
            request.session[ADMIN_SESSION_KEY] = True
            return redirect('admin_portal')

        error_message = 'Invalid email or password.'

    return render(request, 'core/admin_login.html', {
        'error_message': error_message,
        'entered_email': entered_email,
    })


def get_order_filter_params(request):
    per_page = ORDERS_PER_PAGE
    per_page_raw = request.GET.get('per_page', '').strip()
    if per_page_raw:
        try:
            per_page_candidate = int(per_page_raw)
            if per_page_candidate in ORDERS_PER_PAGE_CHOICES:
                per_page = per_page_candidate
        except ValueError:
            pass

    return {
        'section': request.GET.get('section', 'orders').strip() or 'orders',
        'q': request.GET.get('q', '').strip(),
        'status': request.GET.get('status', '').strip(),
        'date_from': request.GET.get('date_from', '').strip(),
        'date_to': request.GET.get('date_to', '').strip(),
        'per_page': per_page,
    }


def is_admin_authenticated(request):
    return bool(request.session.get(ADMIN_SESSION_KEY))


def parse_coupon_expiry_date(date_str):
    if not date_str:
        return None

    try:
        expiry_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        return None

    expiry_datetime = datetime.combine(expiry_date, time(23, 59, 59))
    if timezone.is_naive(expiry_datetime):
        return timezone.make_aware(expiry_datetime)
    return expiry_datetime


def build_orders_query_string(filter_params, page=None):
    query_data = {
        'section': 'orders',
        'q': filter_params.get('q', ''),
        'status': filter_params.get('status', ''),
        'date_from': filter_params.get('date_from', ''),
        'date_to': filter_params.get('date_to', ''),
        'per_page': filter_params.get('per_page', ORDERS_PER_PAGE),
    }
    query_data = {key: value for key, value in query_data.items() if value}
    if page is not None:
        query_data['page'] = page
    return urlencode(query_data)


def get_coupon_filter_params(request):
    return {
        'cq': request.GET.get('cq', '').strip(),
        'cstatus': request.GET.get('cstatus', '').strip(),
        'cdate_from': request.GET.get('cdate_from', '').strip(),
        'cdate_to': request.GET.get('cdate_to', '').strip(),
    }


def get_delivery_location_filter_params(request):
    return {
        'dlq': request.GET.get('dlq', '').strip(),
    }


def build_coupons_query_string(filter_params):
    query_data = {
        'section': 'coupons',
        'cq': filter_params.get('cq', ''),
        'cstatus': filter_params.get('cstatus', ''),
        'cdate_from': filter_params.get('cdate_from', ''),
        'cdate_to': filter_params.get('cdate_to', ''),
    }
    query_data = {key: value for key, value in query_data.items() if value}
    return urlencode(query_data)


def build_delivery_locations_query_string(filter_params):
    query_data = {
        'section': 'delivery_locations',
        'dlq': filter_params.get('dlq', ''),
    }
    query_data = {key: value for key, value in query_data.items() if value}
    return urlencode(query_data)


def get_filtered_coupons_queryset(filter_params):
    queryset = Coupon.objects.annotate(
        discount_value_text=Cast('discount_value', output_field=CharField()),
        min_order_value_text=Cast('min_order_value', output_field=CharField()),
    )

    status_filter = filter_params['cstatus']
    if status_filter == 'active':
        queryset = queryset.filter(is_active=True)
    elif status_filter == 'deactive':
        queryset = queryset.filter(is_active=False)

    if filter_params['cdate_from']:
        queryset = queryset.filter(created_at__date__gte=filter_params['cdate_from'])
    if filter_params['cdate_to']:
        queryset = queryset.filter(created_at__date__lte=filter_params['cdate_to'])

    query = filter_params['cq']
    if query:
        search_filter = (
            Q(code__icontains=query)
            | Q(discount_value_text__icontains=query)
            | Q(min_order_value_text__icontains=query)
            | Q(discount_type__icontains=query)
        )
        query_lc = query.lower()
        if 'active' in query_lc:
            search_filter |= Q(is_active=True)
        if 'deactive' in query_lc or 'inactive' in query_lc:
            search_filter |= Q(is_active=False)
        queryset = queryset.filter(search_filter)

    return queryset


def get_filtered_orders_queryset(filter_params):
    queryset = Order.objects.select_related('coupon').all()

    status = filter_params['status']
    valid_statuses = {choice[0] for choice in Order.Status.choices}
    if status in valid_statuses:
        queryset = queryset.filter(status=status)

    if filter_params['date_from']:
        queryset = queryset.filter(created_at__date__gte=filter_params['date_from'])
    if filter_params['date_to']:
        queryset = queryset.filter(created_at__date__lte=filter_params['date_to'])

    query = filter_params['q']
    if query:
        search_filter = (
            Q(order_number__icontains=query)
            | Q(transaction_id__icontains=query)
            | Q(customer_name__icontains=query)
            | Q(customer_phone__icontains=query)
            | Q(location__icontains=query)
            | Q(coupon__code__icontains=query)
        )
        matching_statuses = [
            value
            for value, label in Order.Status.choices
            if query.lower() in label.lower() or query.lower() in value
        ]
        if matching_statuses:
            search_filter |= Q(status__in=matching_statuses)

        queryset = queryset.filter(search_filter).distinct()

    return queryset


def admin_portal(request):
    if not is_admin_authenticated(request):
        return redirect('admin_login')

    filter_params = get_order_filter_params(request)
    orders_queryset = get_filtered_orders_queryset(filter_params)
    paginator = Paginator(orders_queryset, filter_params['per_page'])
    orders_page = paginator.get_page(request.GET.get('page'))

    coupon_filter_params = get_coupon_filter_params(request)
    coupons = get_filtered_coupons_queryset(coupon_filter_params)
    delivery_location_filter_params = get_delivery_location_filter_params(request)
    order_location_counts = (
        Order.objects.exclude(location='')
        .values('location')
        .annotate(order_count=Count('id'))
    )
    for location_name in order_location_counts.values_list('location', flat=True):
        DeliveryLocation.objects.get_or_create(name=location_name)

    order_count_by_location = {
        item['location']: item['order_count']
        for item in order_location_counts
    }
    delivery_location_rows = []
    for location in DeliveryLocation.objects.all():
        delivery_location_rows.append({
            'id': location.id,
            'location': location.name,
            'order_count': order_count_by_location.get(location.name, 0),
            'is_active': location.is_active,
        })

    delivery_locations = sorted(
        delivery_location_rows,
        key=lambda item: (-item['order_count'], item['location'].lower()),
    )
    delivery_location_query = delivery_location_filter_params['dlq']
    if delivery_location_query:
        query_lc = delivery_location_query.lower()
        delivery_locations = [
            location
            for location in delivery_locations
            if query_lc in location['location'].lower()
        ]
    has_active_order_filters = any(
        filter_params[key]
        for key in ('q', 'status', 'date_from', 'date_to')
    )
    has_active_coupon_filters = any(
        coupon_filter_params[key]
        for key in ('cq', 'cstatus', 'cdate_from', 'cdate_to')
    )
    has_active_delivery_location_filters = bool(
        delivery_location_filter_params['dlq'],
    )

    return render(request, 'core/admin_portal.html', {
        'admin_email': ADMIN_LOGIN_EMAIL,
        'orders_page': orders_page,
        'orders_total_count': paginator.count,
        'orders_per_page': filter_params['per_page'],
        'orders_per_page_choices': ORDERS_PER_PAGE_CHOICES,
        'order_status_choices': Order.Status.choices,
        'order_filters': filter_params,
        'has_active_order_filters': has_active_order_filters,
        'orders_query': build_orders_query_string(filter_params),
        'current_orders_query': request.GET.urlencode(),
        'active_section': filter_params['section'],
        'coupons': coupons,
        'coupon_filters': coupon_filter_params,
        'has_active_coupon_filters': has_active_coupon_filters,
        'coupons_query': build_coupons_query_string(coupon_filter_params),
        'current_coupons_query': build_coupons_query_string(coupon_filter_params),
        'delivery_location_filters': delivery_location_filter_params,
        'has_active_delivery_location_filters': has_active_delivery_location_filters,
        'current_delivery_locations_query': build_delivery_locations_query_string(delivery_location_filter_params),
        'delivery_locations': delivery_locations,
        'unit_price': PRODUCT_UNIT_PRICE,
    })


@require_POST
def admin_update_order_status(request, order_id):
    if not is_admin_authenticated(request):
        return redirect('admin_login')

    order = get_object_or_404(Order, id=order_id)
    new_status = str(request.POST.get('status', '')).strip()
    note = str(request.POST.get('note', '')).strip()
    return_query = str(request.POST.get('return_query', '')).strip()

    valid_statuses = {choice[0] for choice in Order.Status.choices}
    if new_status and new_status in valid_statuses and new_status != order.status:
        previous_status = order.status
        order.status = new_status
        order.save(update_fields=['status'])

        OrderStatusHistory.objects.create(
            order=order,
            previous_status=previous_status,
            new_status=new_status,
            note=note,
        )

    redirect_url = '/admin-portal/'
    if return_query:
        redirect_url = f'{redirect_url}?{return_query}'
    return redirect(redirect_url)


def admin_order_history(request, order_id):
    if not is_admin_authenticated(request):
        return JsonResponse({'success': False, 'message': 'Unauthorized.'}, status=403)

    order = get_object_or_404(Order, id=order_id)
    history_items = [
        {
            'previous_status': item.get_previous_status_display(),
            'new_status': item.get_new_status_display(),
            'note': item.note,
            'created_at': item.created_at.strftime('%d %b %Y, %I:%M %p'),
        }
        for item in order.status_history.all()
    ]
    return JsonResponse({
        'success': True,
        'order_number': order.order_number,
        'history': history_items,
    })


@require_POST
def admin_create_delivery_location(request):
    if not is_admin_authenticated(request):
        return redirect('admin_login')

    location_name = str(request.POST.get('location_name', '')).strip()
    if location_name:
        DeliveryLocation.objects.get_or_create(name=location_name)

    return redirect('/admin-portal/?section=delivery_locations')


@require_POST
def admin_delete_delivery_location(request, location_id):
    if not is_admin_authenticated(request):
        return redirect('admin_login')

    location = get_object_or_404(DeliveryLocation, id=location_id)
    location.delete()

    return_query = str(request.POST.get('return_query', '')).strip()
    redirect_url = '/admin-portal/?section=delivery_locations'
    if return_query:
        redirect_url = f'/admin-portal/?{return_query}'
    return redirect(redirect_url)


@require_POST
def admin_update_delivery_location_status(request, location_id):
    if not is_admin_authenticated(request):
        return redirect('admin_login')

    location = get_object_or_404(DeliveryLocation, id=location_id)
    status_value = str(request.POST.get('location_status', '')).strip()
    return_query = str(request.POST.get('return_query', '')).strip()

    if status_value in {'active', 'deactive'}:
        location.is_active = status_value == 'active'
        location.save(update_fields=['is_active'])

    redirect_url = '/admin-portal/?section=delivery_locations'
    if return_query:
        redirect_url = f'/admin-portal/?{return_query}'
    return redirect(redirect_url)


@require_POST
def admin_create_coupon(request):
    if not is_admin_authenticated(request):
        return redirect('admin_login')

    code = str(request.POST.get('code', '')).strip().upper()
    discount_type = str(request.POST.get('discount_type', '')).strip()
    discount_value_raw = str(request.POST.get('discount_value', '')).strip()
    min_order_raw = str(request.POST.get('min_order_value', '0')).strip()
    min_order_quantity_raw = str(request.POST.get('min_order_quantity', '')).strip()
    valid_until_raw = str(request.POST.get('valid_until', '')).strip()
    valid_until = parse_coupon_expiry_date(valid_until_raw)

    valid_discount_types = {choice[0] for choice in Coupon.DiscountType.choices}
    if not code or discount_type not in valid_discount_types:
        return redirect('/admin-portal/?section=coupons')

    try:
        discount_value = Decimal(discount_value_raw)
        if min_order_quantity_raw:
            min_order_quantity = max(0, int(min_order_quantity_raw))
            min_order_value = Decimal(min_order_quantity * PRODUCT_UNIT_PRICE)
        else:
            min_order_value = Decimal(min_order_raw or '0')
    except InvalidOperation:
        return redirect('/admin-portal/?section=coupons')
    except ValueError:
        return redirect('/admin-portal/?section=coupons')

    if discount_value <= 0 or min_order_value < 0:
        return redirect('/admin-portal/?section=coupons')

    Coupon.objects.update_or_create(
        code=code,
        defaults={
            'discount_type': discount_type,
            'discount_value': discount_value,
            'min_order_value': min_order_value,
            'is_active': True,
            'valid_until': valid_until,
        },
    )
    return redirect('/admin-portal/?section=coupons')


@require_POST
def admin_update_coupon_expiry(request, coupon_id):
    if not is_admin_authenticated(request):
        return redirect('admin_login')

    coupon = get_object_or_404(Coupon, id=coupon_id)
    return_query = str(request.POST.get('return_query', '')).strip()
    remove_expiry = request.POST.get('remove_expiry') == 'on'
    valid_until_raw = str(request.POST.get('valid_until', '')).strip()

    if remove_expiry:
        coupon.valid_until = None
    else:
        valid_until = parse_coupon_expiry_date(valid_until_raw)
        if valid_until:
            coupon.valid_until = valid_until

    coupon.save(update_fields=['valid_until'])

    redirect_url = '/admin-portal/?section=coupons'
    if return_query:
        redirect_url = f'/admin-portal/?{return_query}'
    return redirect(redirect_url)


@require_POST
def admin_update_coupon_status(request, coupon_id):
    if not is_admin_authenticated(request):
        return redirect('admin_login')

    coupon = get_object_or_404(Coupon, id=coupon_id)
    status_value = str(request.POST.get('coupon_status', '')).strip()
    return_query = str(request.POST.get('return_query', '')).strip()

    if status_value in {'active', 'deactive'}:
        coupon.is_active = status_value == 'active'
        coupon.save(update_fields=['is_active'])

    redirect_url = '/admin-portal/?section=coupons'
    if return_query:
        redirect_url = f'/admin-portal/?{return_query}'
    return redirect(redirect_url)


@require_POST
def admin_delete_coupon(request, coupon_id):
    if not is_admin_authenticated(request):
        return redirect('admin_login')

    coupon = get_object_or_404(Coupon, id=coupon_id)
    coupon.delete()

    return_query = str(request.POST.get('return_query', '')).strip()
    redirect_url = '/admin-portal/?section=coupons'
    if return_query:
        redirect_url = f'/admin-portal/?{return_query}'
    return redirect(redirect_url)


@require_POST
def admin_logout(request):
    request.session.flush()
    return redirect('admin_login')


@require_POST
def apply_coupon(request):
    try:
        payload = json.loads(request.body.decode('utf-8'))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({'success': False, 'message': 'Invalid request.'}, status=400)

    code = str(payload.get('code', '')).strip()
    try:
        quantity = int(payload.get('quantity', 1))
    except (TypeError, ValueError):
        quantity = 1

    quantity = max(1, min(quantity, 10))
    subtotal = PRODUCT_UNIT_PRICE * quantity

    coupon = Coupon.get_valid_coupon(code)
    if not coupon:
        return JsonResponse({
            'success': False,
            'message': 'Invalid or expired coupon code.',
        })

    try:
        discount = coupon.calculate_discount(subtotal)
    except ValidationError as exc:
        return JsonResponse({
            'success': False,
            'message': exc.messages[0],
        })

    total = subtotal - discount
    discounted_unit = round(total / quantity)

    return JsonResponse({
        'success': True,
        'code': coupon.code,
        'discount_type': coupon.discount_type,
        'discount_value': float(coupon.discount_value),
        'subtotal': subtotal,
        'discount': discount,
        'total': total,
        'unit_price': PRODUCT_UNIT_PRICE,
        'discounted_unit_price': discounted_unit,
        'quantity': quantity,
        'message': f'Coupon {coupon.code} applied. You save ₹{discount}.',
    })
