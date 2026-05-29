from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('system', '0009_add_can_bottle_product_units'),
    ]

    operations = [
        migrations.AddField(
            model_name='product',
            name='flavors',
            field=models.TextField(
                blank=True,
                help_text='Optional. Enter one flavor per line or separate flavors with commas.',
            ),
        ),
        migrations.AddField(
            model_name='orderitem',
            name='flavor',
            field=models.CharField(blank=True, max_length=120),
        ),
    ]
