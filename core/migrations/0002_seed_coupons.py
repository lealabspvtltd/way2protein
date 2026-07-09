from decimal import Decimal

from django.db import migrations


def seed_coupons(apps, schema_editor):
    Coupon = apps.get_model('core', 'Coupon')
    coupons = [
        {
            'code': 'WELCOME10',
            'discount_type': 'percent',
            'discount_value': Decimal('10'),
            'is_active': True,
            'min_order_value': Decimal('0'),
        },
        {
            'code': 'SAVE50',
            'discount_type': 'fixed',
            'discount_value': Decimal('50'),
            'is_active': True,
            'min_order_value': Decimal('0'),
        },
        {
            'code': 'PROTEIN15',
            'discount_type': 'percent',
            'discount_value': Decimal('15'),
            'is_active': True,
            'min_order_value': Decimal('499'),
        },
    ]

    for coupon_data in coupons:
        Coupon.objects.update_or_create(
            code=coupon_data['code'],
            defaults=coupon_data,
        )


def remove_coupons(apps, schema_editor):
    Coupon = apps.get_model('core', 'Coupon')
    Coupon.objects.filter(code__in=['WELCOME10', 'SAVE50', 'PROTEIN15']).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed_coupons, remove_coupons),
    ]
