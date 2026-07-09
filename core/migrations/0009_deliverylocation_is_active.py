from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0008_deliverylocation'),
    ]

    operations = [
        migrations.AddField(
            model_name='deliverylocation',
            name='is_active',
            field=models.BooleanField(default=True),
        ),
    ]
