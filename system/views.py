from decimal import Decimal, InvalidOperation
from urllib.parse import quote, unquote

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import Group
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth import get_user_model
from django.conf import settings
from django.db.models import ProtectedError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from .forms import (
    CheckoutForm,
    ConversationForm,
    MessageForm,
    AdminOrderStatusForm,
    AdminProductForm,
    StaffOwnerCreationForm,
)
from .models import (
    Category,
    Conversation,
    Message,
    Order,
    OrderItem,
    Product,
    StoreSetting,
)


ALLOWED_IMAGE_EXTENSIONS = ('.jpg', '.jpeg', '.png', '.webp', '.gif', '.heic', '.heif')
GCASH_NUMBER_KEY = 'owner_gcash_number'
ADMIN_GROUP = 'Admin'
STAFF_GROUP = 'Staff'


def _is_allowed_image_upload(uploaded_file):
    return uploaded_file.name.lower().endswith(ALLOWED_IMAGE_EXTENSIONS)


def _get_owner_gcash_number():
    setting = StoreSetting.objects.filter(key=GCASH_NUMBER_KEY).first()
    if setting and setting.value:
        return setting.value
    return settings.OWNER_GCASH_NUMBER


def _in_group(user, group_name):
    return user.is_authenticated and user.groups.filter(name=group_name).exists()


def _is_admin_manager(user):
    return user.is_active and user.is_staff and not user.is_superuser and _in_group(user, ADMIN_GROUP)


def _is_staff_worker(user):
    return user.is_active and user.is_staff and not user.is_superuser and _in_group(user, STAFF_GROUP)


def _can_edit_operations(user):
    return user.is_active and (user.is_superuser or _is_staff_worker(user))


def _get_cart(request):
    return request.session.get('cart', {})


def _save_cart(request, cart):
    request.session['cart'] = cart
    request.session.modified = True


def _cart_key(product_id, flavor=''):
    flavor = (flavor or '').strip()
    if flavor:
        return f'{product_id}|{quote(flavor, safe="")}'
    return str(product_id)


def _parse_cart_key(key):
    product_id, separator, flavor = str(key).partition('|')
    return product_id, unquote(flavor) if separator else ''


def _cart_product_quantity(cart, product_id):
    total = 0
    for key, quantity in cart.items():
        cart_product_id, _flavor = _parse_cart_key(key)
        if str(cart_product_id) == str(product_id):
            total += int(quantity)
    return total


def _positive_int(value, default=0):
    try:
        amount = int(value)
    except (TypeError, ValueError):
        return default
    return max(amount, 0)


def _selected_flavor_quantities(request, product):
    flavor_options = product.flavor_options
    selected = []

    flavor_names = request.POST.getlist('flavor_name')
    flavor_quantities = request.POST.getlist('flavor_quantity')
    if flavor_names or flavor_quantities:
        for flavor, quantity in zip(flavor_names, flavor_quantities):
            flavor = flavor.strip()
            amount = _positive_int(quantity)
            if amount and flavor in flavor_options:
                selected.append((flavor, amount))
        return selected

    flavor = request.POST.get('flavor', '').strip()
    quantity = _positive_int(request.POST.get('quantity'), default=1)
    if flavor and quantity:
        selected.append((flavor, quantity))
    return selected


def _add_to_cart_error_redirect(request, product):
    next_url = request.POST.get('next', '').strip()
    if next_url:
        return redirect(next_url)
    return redirect('product_detail', product_id=product.id)


def _cart_items(request):
    cart = _get_cart(request)
    items = []
    total = 0
    for key, quantity in cart.items():
        product_id, flavor = _parse_cart_key(key)
        product = Product.objects.filter(id=product_id, is_active=True).first()
        if not product:
            continue
        quantity = int(quantity)
        item_total = product.price * quantity
        total += item_total
        items.append(
            {
                'cart_key': key,
                'product': product,
                'flavor': flavor,
                'quantity': quantity,
                'item_total': item_total,
                'subtotal': item_total,
            }
        )
    return items, total


def _absolute_url(request, url):
    if not url:
        return ''
    return request.build_absolute_uri(url)


def _category_to_dict(category):
    return {
        'id': category.id,
        'name': category.name,
        'slug': category.slug,
        'description': category.description,
        'product_count': category.products.filter(is_active=True).count(),
    }


def _product_to_dict(request, product):
    return {
        'id': product.id,
        'category': _category_to_dict(product.category),
        'name': product.name,
        'description': product.description,
        'price': str(product.price),
        'package_unit': product.package_unit,
        'unit_label': product.unit_label,
        'unit_label_plural': product.unit_label_plural,
        'pack_size': product.pack_size,
        'pack_label': product.pack_label,
        'flavors': product.flavor_options,
        'stock': product.stock,
        'is_active': product.is_active,
        'image_url': _absolute_url(request, product.browser_image_url),
        'detail_url': _absolute_url(request, reverse('api_product_detail', args=[product.id])),
    }


def _order_to_dict(order):
    return {
        'id': order.id,
        'customer_name': order.customer_name,
        'customer_phone': order.customer_phone,
        'pickup_time': order.pickup_time.isoformat() if order.pickup_time else None,
        'pickup_code': order.pickup_code,
        'status': order.status,
        'payment_status': order.payment_status,
        'payment_method': order.payment_method,
        'created_at': order.created_at.isoformat(),
        'total': str(order.total),
        'items': [
            {
                'id': item.id,
                'product_id': item.product_id,
                'product_name': item.product.name,
                'flavor': item.flavor,
                'quantity': item.quantity,
                'price': str(item.price),
                'package_unit': item.product.package_unit,
                'unit_label': item.product.unit_label,
                'unit_label_plural': item.product.unit_label_plural,
                'pack_size': item.product.pack_size,
                'pack_label': item.product.pack_label,
                'total_price': str(item.total_price),
            }
            for item in order.items.select_related('product')
        ],
    }


def api_root(request):
    return JsonResponse(
        {
            'name': 'M&J Wholesale Store API',
            'endpoints': {
                'categories': _absolute_url(request, reverse('api_category_list')),
                'products': _absolute_url(request, reverse('api_product_list')),
                'orders': _absolute_url(request, reverse('api_order_list')),
            },
        }
    )


def api_category_list(request):
    categories = Category.objects.all().order_by('name')
    return JsonResponse({'categories': [_category_to_dict(category) for category in categories]})


def api_product_list(request):
    products = Product.objects.select_related('category').filter(is_active=True)
    search = request.GET.get('q')
    category_slug = request.GET.get('category')
    in_stock = request.GET.get('in_stock')

    if search:
        products = products.filter(name__icontains=search) | products.filter(description__icontains=search)
    if category_slug:
        products = products.filter(category__slug=category_slug)
    if in_stock:
        products = products.filter(stock__gt=0)

    sort = request.GET.get('sort', 'name')
    if sort in {'name', '-price', 'price'}:
        products = products.order_by(sort)
    else:
        products = products.order_by('name')

    return JsonResponse(
        {
            'count': products.count(),
            'products': [_product_to_dict(request, product) for product in products],
        }
    )


def api_product_detail(request, product_id):
    product = get_object_or_404(
        Product.objects.select_related('category'),
        id=product_id,
        is_active=True,
    )
    return JsonResponse({'product': _product_to_dict(request, product)})


def api_order_list(request):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication is required.'}, status=401)
    orders = Order.objects.filter(user=request.user).prefetch_related('items__product').order_by('-created_at')
    return JsonResponse({'orders': [_order_to_dict(order) for order in orders]})


def api_order_detail(request, order_id):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication is required.'}, status=401)
    order = get_object_or_404(
        Order.objects.prefetch_related('items__product'),
        id=order_id,
        user=request.user,
    )
    return JsonResponse({'order': _order_to_dict(order)})


def product_list(request):
    categories = Category.objects.all()
    products = Product.objects.filter(is_active=True)
    search = request.GET.get('q')
    category_slug = request.GET.get('category')

    if search:
        products = products.filter(name__icontains=search) | products.filter(description__icontains=search)
    if category_slug:
        products = products.filter(category__slug=category_slug)

    return render(
        request,
        'system/product_list.html',
        {
            'categories': categories,
            'products': products,
            'search': search,
            'category_slug': category_slug,
        },
    )


def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    return render(request, 'system/product_detail.html', {'product': product})


def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    if product.stock <= 0:
        messages.error(request, f'{product.name} is out of stock.')
        return redirect('home')
    flavor_options = product.flavor_options
    if flavor_options:
        selected_items = _selected_flavor_quantities(request, product)
        if not selected_items:
            messages.error(request, f'Please choose at least one flavor for {product.name}.')
            return _add_to_cart_error_redirect(request, product)
    else:
        selected_items = [('', _positive_int(request.POST.get('quantity'), default=1))]
        if selected_items[0][1] < 1:
            messages.error(request, 'Please enter a valid quantity.')
            return _add_to_cart_error_redirect(request, product)

    cart = _get_cart(request)
    current_product_quantity = _cart_product_quantity(cart, product_id)
    requested_quantity = sum(quantity for _flavor, quantity in selected_items)
    if current_product_quantity + requested_quantity > product.stock:
        messages.warning(request, f'Only {product.stock} {product.unit_label_plural} of {product.name} available.')
        return redirect('cart_detail')
    for flavor, quantity in selected_items:
        if flavor and flavor not in flavor_options:
            messages.error(request, 'Please choose a valid flavor.')
            return _add_to_cart_error_redirect(request, product)
        key = _cart_key(product_id, flavor)
        cart[key] = int(cart.get(key, 0)) + quantity
    _save_cart(request, cart)
    messages.success(request, f'Added {requested_quantity} {product.unit_label_plural} of {product.name} to your cart.')
    return redirect('cart_detail')


def cart_detail(request):
    items, total = _cart_items(request)
    return render(
        request,
        'system/cart.html',
        {
            'items': items,
            'total': total,
            'cart_items': items,
            'cart_total': total,
        },
    )


def update_cart(request):
    if request.method == 'POST':
        cart = _get_cart(request)
        cart_key = request.POST.get('cart_key')
        product_id = request.POST.get('product_id')
        action = request.POST.get('action')

        if (cart_key or product_id) and action:
            cart_key = cart_key or str(product_id)
            product_id, _current_flavor = _parse_cart_key(cart_key)
            product = Product.objects.filter(id=product_id, is_active=True).first()
            current_quantity = int(cart.get(cart_key, 0))
            if action == 'increase' and product:
                if _cart_product_quantity(cart, product_id) < product.stock:
                    cart[cart_key] = current_quantity + 1
                else:
                    messages.warning(request, f'Only {product.stock} {product.unit_label_plural} of {product.name} available.')
            elif action == 'decrease':
                if current_quantity > 1:
                    cart[cart_key] = current_quantity - 1
                else:
                    cart.pop(cart_key, None)
            elif action == 'remove':
                cart.pop(cart_key, None)
            elif action == 'update_flavor' and product:
                new_flavor = request.POST.get('flavor', '').strip()
                flavor_options = product.flavor_options
                if flavor_options and new_flavor not in flavor_options:
                    messages.error(request, 'Please choose a valid flavor.')
                    return redirect('cart_detail')
                new_key = _cart_key(product_id, new_flavor)
                if new_key != cart_key:
                    cart[new_key] = int(cart.get(new_key, 0)) + current_quantity
                    cart.pop(cart_key, None)
                    messages.success(request, f'Updated flavor for {product.name}.')
        else:
            cart = {}
            for key, value in request.POST.items():
                if key.startswith('quantity_'):
                    product_id = key.split('_', 1)[1]
                    try:
                        amount = int(value)
                    except ValueError:
                        amount = 0
                    if amount > 0:
                        cart[product_id] = amount
        _save_cart(request, cart)
        messages.success(request, 'Your cart has been updated.')
    return redirect('cart_detail')


@login_required
def checkout(request):
    cart_items, total = _cart_items(request)
    if not cart_items:
        messages.warning(request, 'Your cart is empty.')
        return redirect('home')

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            for item in cart_items:
                if item['quantity'] > item['product'].stock:
                    messages.error(
                        request,
                        f"Only {item['product'].stock} {item['product'].unit_label_plural} of {item['product'].name} available.",
                    )
                    return redirect('cart_detail')
            order = Order.objects.create(
                user=request.user,
                customer_name=form.cleaned_data['customer_name'],
                customer_phone=form.cleaned_data['customer_phone'],
                pickup_time=form.cleaned_data['pickup_time'],
                payment_method=form.cleaned_data['payment_method'],
                payment_status='pending',
            )
            for item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    product=item['product'],
                    flavor=item['flavor'],
                    quantity=item['quantity'],
                    price=item['product'].price,
                )
                item['product'].stock -= item['quantity']
                item['product'].save(update_fields=['stock'])
            _save_cart(request, {})
            messages.success(request, 'Your order has been placed successfully.')
            return redirect('order_complete', order_id=order.id)
    else:
        form = CheckoutForm(
            initial={
                'customer_name': request.user.get_full_name() or request.user.username,
                'customer_phone': '',
            }
        )
    return render(
        request,
        'system/checkout.html',
        {
            'form': form,
            'items': cart_items,
            'total': total,
            'cart_items': cart_items,
            'cart_total': total,
            'owner_gcash_number': _get_owner_gcash_number(),
        },
    )


@login_required
def payment_confirmation(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if request.method == 'POST':
        order.payment_status = 'paid'
        order.save()
        messages.success(request, 'Payment status updated to paid.')
        return redirect('order_detail', order_id=order.id)
    return render(request, 'system/payment_confirmation.html', {'order': order})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'system/order_detail.html', {'order': order})


@login_required
def order_complete(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'system/order_complete.html', {'order': order})


@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'system/orders.html', {'orders': orders})


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            user.first_name = request.POST.get('first_name', '').strip()
            user.last_name = request.POST.get('last_name', '').strip()
            user.is_staff = False
            user.is_superuser = False
            user.save(update_fields=['first_name', 'last_name', 'is_staff', 'is_superuser'])
            login(request, user)
            messages.success(request, 'Your account has been created.')
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'system/signup.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        if user.is_superuser:
            messages.error(request, 'Please use the Owner Login for owner accounts.')
            return render(request, 'system/login.html', {'form': form})
        if user.is_staff:
            messages.error(request, 'Please use the Admin Login for admin accounts.')
            return render(request, 'system/login.html', {'form': form})
        login(request, user)
        messages.success(request, 'You have been logged in.')
        return redirect(request.GET.get('next') or 'home')
    return render(request, 'system/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('home')


def staff_required(user):
    return user.is_active and user.is_staff


def admin_manager_required(user):
    return user.is_active and (user.is_superuser or _is_admin_manager(user))


def owner_required(user):
    return user.is_active and user.is_superuser


def owner_login(request):
    if request.user.is_authenticated and request.user.is_superuser:
        return redirect('owner_dashboard')
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        if user.is_superuser:
            login(request, user)
            return redirect('owner_dashboard')
        messages.error(request, 'Owner access is required to view this page.')
    return render(request, 'system/owner_login.html', {'form': form})


@login_required
@user_passes_test(owner_required)
def owner_dashboard(request):
    if request.method == 'POST':
        gcash_number = request.POST.get('owner_gcash_number', '').strip()
        if not gcash_number:
            messages.error(request, 'GCash number cannot be empty.')
            return redirect('owner_dashboard')
        StoreSetting.objects.update_or_create(
            key=GCASH_NUMBER_KEY,
            defaults={'value': gcash_number},
        )
        messages.success(request, 'Owner GCash number updated.')
        return redirect('owner_dashboard')

    orders = Order.objects.all()
    User = get_user_model()
    stats = {
        'total_orders': orders.count(),
        'pending': orders.filter(status='pending').count(),
        'ready': orders.filter(status='ready').count(),
        'products': Product.objects.count(),
        'customers': User.objects.filter(is_staff=False, is_superuser=False).count(),
        'admins': User.objects.filter(is_staff=True, is_superuser=False).count(),
    }
    recent_orders = orders.order_by('-created_at')[:8]
    return render(
        request,
        'system/owner_dashboard.html',
        {
            'stats': stats,
            'recent_orders': recent_orders,
            'owner_gcash_number': _get_owner_gcash_number(),
        },
    )


@login_required
@user_passes_test(owner_required)
def owner_logout(request):
    logout(request)
    messages.success(request, 'Owner logout successful.')
    return redirect('owner_login')


def admin_login(request):
    if request.user.is_authenticated and request.user.is_superuser:
        return redirect('owner_dashboard')
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('admin_dashboard')
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        if user.is_superuser:
            messages.error(request, 'Please use the Owner Login for owner accounts.')
        elif user.is_staff:
            login(request, user)
            return redirect('admin_dashboard')
        else:
            messages.error(request, 'Admin access is required to view this page.')
    return render(request, 'system/admin_login.html', {'form': form})


@login_required
@user_passes_test(admin_manager_required)
def admin_accounts(request):
    User = get_user_model()
    form = StaffOwnerCreationForm()

    if request.method == 'POST':
        form = StaffOwnerCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            role = form.cleaned_data['role']
            user.first_name = form.cleaned_data.get('first_name', '')
            user.last_name = form.cleaned_data.get('last_name', '')
            user.is_staff = True
            user.is_superuser = role == 'owner'
            user.save()

            if role == 'staff':
                group, _ = Group.objects.get_or_create(name=STAFF_GROUP)
            else:
                group, _ = Group.objects.get_or_create(name=ADMIN_GROUP)
            user.groups.add(group)
            messages.success(request, f'Created {role} account for {user.username}.')
            return redirect('admin_accounts')
        messages.error(request, 'Please check the account form.')

    users = User.objects.filter(is_staff=True).order_by('-is_superuser', 'username')
    return render(request, 'system/admin_accounts.html', {'form': form, 'users': users})


@login_required
@user_passes_test(staff_required)
def admin_logout(request):
    logout(request)
    messages.success(request, 'Admin logout successful.')
    return redirect('admin_login')


@login_required
@user_passes_test(staff_required)
def admin_dashboard(request):
    orders = Order.objects.all()
    stats = {
        'total_orders': orders.count(),
        'pending': orders.filter(status='pending').count(),
        'preparing': orders.filter(status='preparing').count(),
        'ready': orders.filter(status='ready').count(),
        'picked_up': orders.filter(status='picked_up').count(),
        'paid': orders.filter(payment_status='paid').count(),
        'pending_payment': orders.filter(payment_status='pending').count(),
        'total_products': Product.objects.count(),
    }
    recent_orders = orders.order_by('-created_at')[:10]
    return render(
        request,
        'system/admin_dashboard.html',
        {
            'stats': stats,
            'recent_orders': recent_orders,
            'can_manage_accounts': request.user.is_superuser or _is_admin_manager(request.user),
            'can_edit_operations': _can_edit_operations(request.user),
        },
    )


@login_required
@user_passes_test(staff_required)
def admin_order_list(request):
    orders = Order.objects.all().order_by('-created_at')
    if request.method == 'POST':
        if not _can_edit_operations(request.user):
            messages.error(request, 'Admin accounts can view orders but cannot update them.')
            return redirect('admin_order_list')
        order = get_object_or_404(Order, id=request.POST.get('order_id'))
        form = AdminOrderStatusForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            messages.success(request, f'Updated order {order.pickup_code}.')
        else:
            messages.error(request, 'Please check the order update fields.')
        return redirect('admin_order_list')

    status = request.GET.get('status')
    if status:
        orders = orders.filter(status=status)
    return render(
        request,
        'system/admin_orders.html',
        {'orders': orders, 'status': status, 'can_edit_operations': _can_edit_operations(request.user)},
    )


@login_required
@user_passes_test(staff_required)
def admin_order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if request.method == 'POST':
        if not _can_edit_operations(request.user):
            messages.error(request, 'Admin accounts can view orders but cannot update them.')
            return redirect('admin_order_detail', order_id=order.id)
        form = AdminOrderStatusForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            messages.success(request, 'Order status updated.')
            return redirect('admin_order_detail', order_id=order.id)
    else:
        form = AdminOrderStatusForm(instance=order)
    return render(
        request,
        'system/admin_order_detail.html',
        {'order': order, 'form': form, 'can_edit_operations': _can_edit_operations(request.user)},
    )


@login_required
@user_passes_test(staff_required)
def admin_products(request):
    form = AdminProductForm()

    if request.method == 'POST':
        if not _can_edit_operations(request.user):
            messages.error(request, 'Admin accounts can view products but cannot update them.')
            return redirect('admin_products')
        action = request.POST.get('action')
        if action == 'add_product':
            form = AdminProductForm(request.POST, request.FILES)
            if form.is_valid():
                product = form.save()
                if product.image_file and not product.image_is_browser_supported:
                    messages.warning(
                        request,
                        f'Added {product.name}, but HEIC/HEIF pictures may not display in browsers.',
                    )
                else:
                    messages.success(request, f'Added {product.name} to products.')
                return redirect('admin_products')
            messages.error(request, 'Please fix the product form errors.')
        elif action == 'update_stock':
            product = get_object_or_404(Product, id=request.POST.get('product_id'))
            try:
                product.stock = int(request.POST.get('stock', product.stock))
            except (TypeError, ValueError):
                messages.error(request, 'Stock must be a valid number.')
            else:
                product.save(update_fields=['stock'])
                messages.success(request, f'Updated {product.unit_label} stock for {product.name}.')
                return redirect('admin_products')
        elif action == 'update_details':
            product = get_object_or_404(Product, id=request.POST.get('product_id'))
            name = request.POST.get('name', '').strip()
            price_raw = request.POST.get('price', '').strip()
            package_unit = request.POST.get('package_unit', '').strip()
            pack_size_raw = request.POST.get('pack_size', '').strip()
            flavors = request.POST.get('flavors', '').strip()

            if not name:
                messages.error(request, 'Product name cannot be empty.')
                return redirect('admin_products')
            try:
                price = Decimal(price_raw)
            except (InvalidOperation, TypeError):
                messages.error(request, 'Price must be a valid amount.')
                return redirect('admin_products')
            if price < 0:
                messages.error(request, 'Price cannot be negative.')
                return redirect('admin_products')
            valid_units = {choice[0] for choice in Product.UNIT_CHOICES}
            if package_unit not in valid_units:
                messages.error(request, 'Unit must be pack, sack, can, bottle, or individual.')
                return redirect('admin_products')
            try:
                pack_size = int(pack_size_raw)
            except (TypeError, ValueError):
                messages.error(request, 'Unit size must be a valid whole number.')
                return redirect('admin_products')
            if pack_size < 1:
                messages.error(request, 'Unit size must be at least 1.')
                return redirect('admin_products')

            product.name = name
            product.price = price
            product.package_unit = package_unit
            product.pack_size = pack_size
            product.flavors = flavors
            product.save(update_fields=['name', 'price', 'package_unit', 'pack_size', 'flavors'])
            messages.success(request, f'Updated details for {product.name}.')
            return redirect('admin_products')
        elif action == 'update_image':
            product = get_object_or_404(Product, id=request.POST.get('product_id'))
            uploaded_image = request.FILES.get('image_file')
            image_url = request.POST.get('image_url', '').strip()

            if uploaded_image:
                if not _is_allowed_image_upload(uploaded_image):
                    messages.error(
                        request,
                        'Please upload JPG, PNG, WebP, GIF, HEIC, or HEIF.',
                    )
                    return redirect('admin_products')
                product.image_file = uploaded_image
                product.image_url = ''
                product.save(update_fields=['image_file', 'image_url'])
                if product.image_is_browser_supported:
                    messages.success(request, f'Updated picture for {product.name}.')
                else:
                    messages.warning(
                        request,
                        f'Saved {product.name} picture, but HEIC/HEIF may not display in browsers.',
                    )
                return redirect('admin_products')
            if image_url:
                product.image_file = ''
                product.image_url = image_url
                product.save(update_fields=['image_file', 'image_url'])
                messages.success(request, f'Updated picture URL for {product.name}.')
                return redirect('admin_products')

            messages.error(request, 'Choose an image file or enter a picture URL.')
        elif action == 'delete_product':
            product = get_object_or_404(Product, id=request.POST.get('product_id'))
            product_name = product.name
            try:
                product.delete()
            except ProtectedError:
                messages.error(
                    request,
                    f'Cannot delete {product_name} because it is already used in an order.',
                )
            else:
                messages.success(request, f'Deleted {product_name} from products.')
            return redirect('admin_products')

    products = Product.objects.all().order_by('category', 'name')
    return render(
        request,
        'system/admin_products.html',
        {'products': products, 'form': form, 'can_edit_operations': _can_edit_operations(request.user)},
    )


@login_required
def conversation_list(request):
    conversations = Conversation.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'system/messages_list.html', {'conversations': conversations})


@login_required
def conversation_start(request):
    if request.method == 'POST':
        form = ConversationForm(request.POST)
        message_form = MessageForm(request.POST)
        if form.is_valid() and message_form.is_valid():
            conversation = form.save(commit=False)
            conversation.user = request.user
            conversation.save()
            Message.objects.create(
                conversation=conversation,
                sender=request.user,
                content=message_form.cleaned_data['content'],
            )
            messages.success(request, 'Your message has been sent.')
            return redirect('conversation_detail', conversation_id=conversation.id)
    else:
        form = ConversationForm()
        message_form = MessageForm()
    return render(request, 'system/message_start.html', {'form': form, 'message_form': message_form})


@login_required
def conversation_start_with_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if request.method == 'POST':
        message_form = MessageForm(request.POST)
        if message_form.is_valid():
            conversation = Conversation.objects.create(
                user=request.user,
                order=order,
                subject=f'Order {order.id} inquiry',
            )
            Message.objects.create(
                conversation=conversation,
                sender=request.user,
                content=message_form.cleaned_data['content'],
            )
            messages.success(request, 'Your message has been sent.')
            return redirect('conversation_detail', conversation_id=conversation.id)
    else:
        message_form = MessageForm()
    return render(
        request,
        'system/message_start.html',
        {'form': None, 'message_form': message_form, 'order': order},
    )


@login_required
def conversation_detail(request, conversation_id):
    conversation = get_object_or_404(Conversation, id=conversation_id, user=request.user)
    if request.method == 'POST':
        message_form = MessageForm(request.POST)
        if message_form.is_valid():
            Message.objects.create(
                conversation=conversation,
                sender=request.user,
                content=message_form.cleaned_data['content'],
            )
            messages.success(request, 'Message sent.')
            return redirect('conversation_detail', conversation_id=conversation.id)
    else:
        message_form = MessageForm()
    return render(
        request,
        'system/message_detail.html',
        {'conversation': conversation, 'message_form': message_form},
    )


@login_required
@user_passes_test(staff_required)
def admin_conversation_list(request):
    conversations = Conversation.objects.all().order_by('-created_at')
    return render(request, 'system/admin_messages.html', {'conversations': conversations})


@login_required
@user_passes_test(staff_required)
def admin_conversation_detail(request, conversation_id):
    conversation = get_object_or_404(Conversation, id=conversation_id)
    if request.method == 'POST':
        if not _can_edit_operations(request.user):
            messages.error(request, 'Admin accounts can view messages but cannot reply.')
            return redirect('admin_conversation_detail', conversation_id=conversation.id)
        message_form = MessageForm(request.POST)
        if message_form.is_valid():
            Message.objects.create(
                conversation=conversation,
                sender=request.user,
                content=message_form.cleaned_data['content'],
            )
            messages.success(request, 'Reply sent.')
            return redirect('admin_conversation_detail', conversation_id=conversation.id)
    else:
        message_form = MessageForm()
    return render(
        request,
        'system/admin_message_detail.html',
        {
            'conversation': conversation,
            'message_form': message_form,
            'can_edit_operations': _can_edit_operations(request.user),
        },
    )


@login_required
@user_passes_test(staff_required)
def admin_conversation_close(request, conversation_id):
    if not _can_edit_operations(request.user):
        messages.error(request, 'Admin accounts can view messages but cannot close conversations.')
        return redirect('admin_conversation_detail', conversation_id=conversation_id)
    conversation = get_object_or_404(Conversation, id=conversation_id)
    conversation.active = False
    conversation.save()
    messages.success(request, 'Conversation closed.')
    return redirect('admin_conversation_detail', conversation_id=conversation.id)
