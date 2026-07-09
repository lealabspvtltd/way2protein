from django.db import migrations, models


def seed_delivery_locations(apps, schema_editor):
    DeliveryLocation = apps.get_model('core', 'DeliveryLocation')
    locations = [
        'Fitness4Ever, Kakkanad',
        'PowerHouse Gym, Edappally',
        'Fit Nation, Kaloor',
        'Iron Temple, Panampilly Nagar',
    ]
    for location in locations:
        DeliveryLocation.objects.get_or_create(name=location)


def remove_delivery_locations(apps, schema_editor):
    DeliveryLocation = apps.get_model('core', 'DeliveryLocation')
    DeliveryLocation.objects.filter(
        name__in=[
            'Fitness4Ever, Kakkanad',
            'PowerHouse Gym, Edappally',
            'Fit Nation, Kaloor',
            'Iron Temple, Panampilly Nagar',
        ],
    ).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0007_order_location'),
    ]

    operations = [
        migrations.CreateModel(
            name='DeliveryLocation',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=160, unique=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
            options={
                'ordering': ['name'],
            },
        ),
        migrations.RunPython(seed_delivery_locations, remove_delivery_locations),
    ]
