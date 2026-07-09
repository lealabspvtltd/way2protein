from django.db import migrations, models


def seed_order_locations(apps, schema_editor):
    Order = apps.get_model('core', 'Order')
    location_map = {
        'W2P-1001': 'Fitness4Ever, Kakkanad',
        'W2P-1002': 'PowerHouse Gym, Edappally',
        'W2P-1003': 'Fit Nation, Kaloor',
        'W2P-1004': 'Iron Temple, Panampilly Nagar',
    }

    for order in Order.objects.all():
        order.location = location_map.get(order.order_number, 'Fitness4Ever, Kakkanad')
        order.save(update_fields=['location'])


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0006_orderstatushistory'),
    ]

    operations = [
        migrations.AddField(
            model_name='order',
            name='location',
            field=models.CharField(blank=True, max_length=160),
        ),
        migrations.RunPython(seed_order_locations, migrations.RunPython.noop),
    ]
