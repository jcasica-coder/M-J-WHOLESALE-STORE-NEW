from django.test import TestCase
from django.urls import reverse

from .models import Category, Product


class AddToCartTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name='Drinks', slug='drinks')

    def test_adds_multiple_flavor_quantities_in_one_request(self):
        product = Product.objects.create(
            category=self.category,
            name='Juice Pack',
            flavors='Mango\nApple\nGrape',
            price='25.00',
            stock=10,
        )

        response = self.client.post(
            reverse('add_to_cart', args=[product.id]),
            {
                'flavor_name': ['Mango', 'Apple', 'Grape'],
                'flavor_quantity': ['2', '0', '3'],
            },
        )

        self.assertRedirects(response, reverse('cart_detail'))
        cart = self.client.session['cart']
        self.assertEqual(cart[f'{product.id}|Mango'], 2)
        self.assertEqual(cart[f'{product.id}|Grape'], 3)
        self.assertNotIn(f'{product.id}|Apple', cart)

    def test_adds_quantity_for_product_without_flavors(self):
        product = Product.objects.create(
            category=self.category,
            name='Rice Sack',
            price='850.00',
            stock=8,
        )

        response = self.client.post(
            reverse('add_to_cart', args=[product.id]),
            {'quantity': '4'},
        )

        self.assertRedirects(response, reverse('cart_detail'))
        self.assertEqual(self.client.session['cart'][str(product.id)], 4)

    def test_rejects_flavor_quantities_over_stock(self):
        product = Product.objects.create(
            category=self.category,
            name='Soda Case',
            flavors='Cola\nOrange',
            price='180.00',
            stock=3,
        )

        response = self.client.post(
            reverse('add_to_cart', args=[product.id]),
            {
                'flavor_name': ['Cola', 'Orange'],
                'flavor_quantity': ['2', '2'],
            },
        )

        self.assertRedirects(response, reverse('cart_detail'))
        self.assertNotIn('cart', self.client.session)
