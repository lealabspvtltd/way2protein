from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0009_deliverylocation_is_active'),
    ]

    operations = [
        migrations.AddField(
            model_name='order',
            name='razorpay_order_id',
            field=models.CharField(blank=True, max_length=64),
        ),
    ]
