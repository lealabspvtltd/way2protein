from django.db import migrations, models


def populate_transaction_ids(apps, schema_editor):
    Order = apps.get_model('core', 'Order')
    transaction_map = {
        'W2P-1001': 'TXN8F3A2B91C4',
        'W2P-1002': 'TXN7D2E9A15B8',
        'W2P-1003': 'TXN6C1B8F42E7',
        'W2P-1004': 'TXN5A9D3E71C2',
    }

    for order in Order.objects.all():
        order.transaction_id = transaction_map.get(
            order.order_number,
            f"TXN{order.order_number.replace('-', '')}",
        )
        if not order.customer_phone:
            order.customer_phone = '+91 9112233445'
        order.save(update_fields=['transaction_id', 'customer_phone'])


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0004_seed_orders'),
    ]

    operations = [
        migrations.AddField(
            model_name='order',
            name='transaction_id',
            field=models.CharField(blank=True, max_length=64, null=True),
        ),
        migrations.RunPython(populate_transaction_ids, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='order',
            name='transaction_id',
            field=models.CharField(max_length=64, unique=True),
        ),
    ]
