from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('system', '0008_add_individual_product_unit'),
    ]

    operations = [
        migrations.AlterField(
            model_name='product',
            name='package_unit',
            field=models.CharField(
                choices=[
                    ('pack', 'Pack'),
                    ('sack', 'Sack'),
                    ('can', 'Can'),
                    ('bottle', 'Bottle'),
                    ('individual', 'Individual'),
                ],
                default='pack',
                max_length=12,
            ),
        ),
    ]
