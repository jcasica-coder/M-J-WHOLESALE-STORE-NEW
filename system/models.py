from django.conf import settings
from django.db import models
from django.core.validators import FileExtensionValidator
from django.utils.crypto import get_random_string


class Category(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = 'categories'

    def __str__(self):
        return self.name


class Product(models.Model):
    UNIT_CHOICES = [
        ('pack', 'Pack'),
        ('sack', 'Sack'),
        ('can', 'Can'),
        ('bottle', 'Bottle'),
        ('individual', 'Individual'),
    ]

    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='products',
    )
    name = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    flavors = models.TextField(
        blank=True,
        help_text='Optional. Enter one flavor per line or separate flavors with commas.',
    )
    price = models.DecimalField(max_digits=10, decimal_places=2)
    package_unit = models.CharField(max_length=12, choices=UNIT_CHOICES, default='pack')
    pack_size = models.PositiveIntegerField(default=1)
    stock = models.PositiveIntegerField(default=0)
    image_file = models.FileField(
        upload_to='products/',
        blank=True,
        validators=[
            FileExtensionValidator(
                allowed_extensions=['jpg', 'jpeg', 'png', 'webp', 'gif', 'heic', 'heif']
            )
        ],
    )
    image_url = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)

    @property
    def browser_image_url(self):
        if self.image_file and self.image_is_browser_supported:
            return self.image_file.url
        if self.image_url:
            return self.image_url
        return ''

    @property
    def image_is_browser_supported(self):
        if not self.image_file:
            return True
        return self.image_file.name.lower().endswith(
            ('.jpg', '.jpeg', '.png', '.webp', '.gif')
        )

    @property
    def unit_label(self):
        return self.get_package_unit_display().lower()

    @property
    def unit_label_plural(self):
        if self.package_unit == 'individual':
            return 'individual items'
        return f'{self.unit_label}s'

    @property
    def pack_label(self):
        if self.package_unit == 'individual':
            return 'Sold individually'
        if self.pack_size == 1:
            return f'1 pc {self.unit_label}'
        return f'{self.pack_size} pcs per {self.unit_label}'

    @property
    def flavor_options(self):
        options = []
        for raw_value in self.flavors.replace(',', '\n').splitlines():
            flavor = raw_value.strip()
            if flavor and flavor not in options:
                options.append(flavor)
        return options

    def __str__(self):
        return self.name


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('preparing', 'Preparing'),
        ('ready', 'Ready'),
        ('picked_up', 'Picked Up'),
    ]

    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
    ]

    PAYMENT_METHOD_CHOICES = [
        ('cash', 'Cash'),
        ('card', 'Card'),
        ('gcash', 'Gcash'),
        ('bank_transfer', 'Bank Transfer'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='orders',
    )
    customer_name = models.CharField(max_length=120)
    customer_phone = models.CharField(max_length=30)
    pickup_time = models.DateTimeField(null=True, blank=True)
    pickup_code = models.CharField(max_length=12, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, default='cash')
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.pickup_code:
            self.pickup_code = self.generate_pickup_code()
        super().save(*args, **kwargs)

    def generate_pickup_code(self):
        return get_random_string(length=8, allowed_chars='ABCDEFGHJKLMNPQRSTUVWXYZ23456789')

    @property
    def total(self):
        return sum(item.total_price for item in self.items.all())

    def get_total(self):
        return self.total

    def __str__(self):
        return f'Order #{self.id} - {self.customer_name}'


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    flavor = models.CharField(max_length=120, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def total_price(self):
        return self.quantity * self.price

    def get_subtotal(self):
        return self.total_price

    def __str__(self):
        return f'{self.quantity} x {self.product.name}'


class Conversation(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='conversations',
    )
    order = models.ForeignKey(Order, on_delete=models.SET_NULL, null=True, blank=True, related_name='conversations')
    subject = models.CharField(max_length=180)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.subject


class Message(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    content = models.TextField()
    read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Message by {self.sender} on {self.created_at:%Y-%m-%d %H:%M}'


class StoreSetting(models.Model):
    key = models.CharField(max_length=80, unique=True)
    value = models.CharField(max_length=255, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.key
