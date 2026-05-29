from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

from .models import Conversation, Order, Product


class CheckoutForm(forms.ModelForm):
    pickup_time = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        required=False,
        label='Pickup Time',
    )

    class Meta:
        model = Order
        fields = ['customer_name', 'customer_phone', 'pickup_time', 'payment_method']


class ConversationForm(forms.ModelForm):
    class Meta:
        model = Conversation
        fields = ['subject']
        widgets = {
            'subject': forms.TextInput(attrs={'placeholder': 'Subject'}),
        }


class MessageForm(forms.Form):
    content = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 4, 'placeholder': 'Type your message...'}),
        label='Message',
    )


class AdminOrderStatusForm(forms.ModelForm):
    pickup_time = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        required=False,
        label='Pickup Time',
    )

    class Meta:
        model = Order
        fields = ['status', 'payment_status', 'pickup_time']
        widgets = {
            'pickup_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }


class AdminProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['category', 'name', 'description', 'flavors', 'price', 'package_unit', 'pack_size', 'stock', 'image_file', 'image_url', 'is_active']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'flavors': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Chocolate\nVanilla\nStrawberry'}),
            'image_file': forms.FileInput(attrs={'accept': 'image/*'}),
            'image_url': forms.URLInput(attrs={'placeholder': 'https://example.com/product-photo.jpg'}),
        }

    def clean_image_file(self):
        image_file = self.cleaned_data.get('image_file')
        if not image_file:
            return image_file

        if not image_file.name.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.gif', '.heic', '.heif')):
            raise ValidationError('Upload a JPG, PNG, WebP, GIF, HEIC, or HEIF image file.')

        return image_file

    def clean_pack_size(self):
        pack_size = self.cleaned_data.get('pack_size')
        if pack_size is not None and pack_size < 1:
            raise ValidationError('Unit size must be at least 1 piece.')
        return pack_size


class StaffOwnerCreationForm(UserCreationForm):
    ROLE_CHOICES = [
        ('staff', 'Staff'),
        ('owner', 'Owner'),
    ]
    role = forms.ChoiceField(choices=ROLE_CHOICES)
    first_name = forms.CharField(max_length=150, required=False)
    last_name = forms.CharField(max_length=150, required=False)

    class Meta:
        model = get_user_model()
        fields = ['username', 'first_name', 'last_name', 'role', 'password1', 'password2']
