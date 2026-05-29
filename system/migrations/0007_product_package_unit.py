from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('system', '0006_product_pack_size'),
    ]

    operations = [
        migrations.AddField(
            model_name='product',
            name='package_unit',
            field=models.CharField(
                choices=[('pack', 'Pack'), ('sack', 'Sack')],
                default='pack',
                max_length=12,
            ),
        ),
    ]
