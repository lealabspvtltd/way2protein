from decimal import Decimal

from django.db import migrations


def seed_orders(apps, schema_editor):
    Order = apps.get_model('core', 'Order')
    Coupon = apps.get_model('core', 'Coupon')

    welcome_coupon = Coupon.objects.filter(code='WELCOME10').first()
    save_coupon = Coupon.objects.filter(code='SAVE50').first()

    orders = [
        {
            'order_number': 'W2P-1001',
            'customer_name': 'Jerry V.',
            'customer_email': 'jerry.v@example.com',
            'customer_phone': '+91 9876543210',
            'quantity': 2,
            'unit_price': Decimal('499'),
            'subtotal': Decimal('998'),
            'discount': Decimal('99'),
            'total': Decimal('899'),
            'coupon': welcome_coupon,
            'status': 'delivered',
        },
        {
            'order_number': 'W2P-1002',
            'customer_name': 'Deepak M.',
            'customer_email': 'deepak.m@example.com',
            'customer_phone': '+91 9123456789',
            'quantity': 1,
            'unit_price': Decimal('499'),
            'subtotal': Decimal('499'),
            'discount': Decimal('50'),
            'total': Decimal('449'),
            'coupon': save_coupon,
            'status': 'shipped',
        },
        {
            'order_number': 'W2P-1003',
            'customer_name': 'Lakshmi Suresh',
            'customer_email': 'lakshmi.s@example.com',
            'customer_phone': '+91 9988776655',
            'quantity': 3,
            'unit_price': Decimal('499'),
            'subtotal': Decimal('1497'),
            'discount': Decimal('0'),
            'total': Decimal('1497'),
            'coupon': None,
            'status': 'confirmed',
        },
        {
            'order_number': 'W2P-1004',
            'customer_name': 'Sneha T.',
            'customer_email': 'sneha.t@example.com',
            'customer_phone': '',
            'quantity': 1,
            'unit_price': Decimal('499'),
            'subtotal': Decimal('499'),
            'discount': Decimal('0'),
            'total': Decimal('499'),
            'coupon': None,
            'status': 'pending',
        },
    ]

    for order_data in orders:
        Order.objects.update_or_create(
            order_number=order_data['order_number'],
            defaults=order_data,
        )


def remove_orders(apps, schema_editor):
    Order = apps.get_model('core', 'Order')
    Order.objects.filter(
        order_number__in=['W2P-1001', 'W2P-1002', 'W2P-1003', 'W2P-1004'],
    ).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0003_order'),
    ]

    operations = [
        migrations.RunPython(seed_orders, remove_orders),
    ]
