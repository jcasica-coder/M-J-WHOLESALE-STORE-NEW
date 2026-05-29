from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('system', '0007_product_package_unit'),
    ]

    operations = [
        migrations.AlterField(
            model_name='product',
            name='package_unit',
            field=models.CharField(
                choices=[
                    ('pack', 'Pack'),
                    ('sack', 'Sack'),
                    ('individual', 'Individual'),
                ],
                default='pack',
                max_length=12,
            ),
        ),
    ]
