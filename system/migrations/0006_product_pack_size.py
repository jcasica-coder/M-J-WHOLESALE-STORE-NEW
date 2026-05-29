from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('system', '0005_storesetting'),
    ]

    operations = [
        migrations.AddField(
            model_name='product',
            name='pack_size',
            field=models.PositiveIntegerField(default=1),
        ),
    ]
