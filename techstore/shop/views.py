from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from .models import Category, Product, Order, OrderItem

def home(request):
    """Bosh sahifa — barcha mahsulotlar"""
    categories = Category.objects.all()
    products = Product.objects.filter(in_stock=True)

    # Kategoriya bo'yicha filter
    cat_slug = request.GET.get('category')
    if cat_slug:
        products = products.filter(category__slug=cat_slug)

    # Qidiruv
    search = request.GET.get('q')
    if search:
        products = products.filter(name__icontains=search)

    return render(request, 'shop/home.html', {
        'categories': categories,
        'products': products,
        'current_cat': cat_slug,
    })


def product_detail(request, slug):
    """Mahsulot sahifasi"""
    product = get_object_or_404(Product, slug=slug)
    related = Product.objects.filter(category=product.category).exclude(id=product.id)[:4]

    return render(request, 'shop/product_detail.html', {
        'product': product,
        'related': related,
    })


def cart_view(request):
    """Savatni ko'rish"""
    cart = request.session.get('cart', {})
    items = []
    total = 0

    for product_id, qty in cart.items():
        try:
            product = Product.objects.get(id=product_id)
            subtotal = product.price * qty
            total += subtotal
            items.append({
                'product': product,
                'quantity': qty,
                'subtotal': subtotal,
            })
        except Product.DoesNotExist:
            pass

    return render(request, 'shop/cart.html', {
        'items': items,
        'total': total,
    })


def add_to_cart(request, product_id):
    """Savatga qo'shish (AJAX)"""
    cart = request.session.get('cart', {})
    pid = str(product_id)
    cart[pid] = cart.get(pid, 0) + 1
    request.session['cart'] = cart

    return JsonResponse({
        'success': True,
        'cart_count': sum(cart.values())
    })


def update_cart(request, product_id, action):
    """Savatni yangilash: + yoki -"""
    cart = request.session.get('cart', {})
    pid = str(product_id)

    if action == 'increase':
        cart[pid] = cart.get(pid, 0) + 1
    elif action == 'decrease':
        if cart.get(pid, 0) > 1:
            cart[pid] -= 1
        else:
            cart.pop(pid, None)
    elif action == 'remove':
        cart.pop(pid, None)

    request.session['cart'] = cart
    return redirect('cart')


def checkout(request):
    """To'lov sahifasi"""
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('home')

    if request.method == 'POST':
        # Buyurtma yaratish
        total = 0
        items_data = []

        for pid, qty in cart.items():
            product = Product.objects.get(id=pid)
            subtotal = product.price * qty
            total += subtotal
            items_data.append((product, qty, product.price))

        order = Order.objects.create(
            full_name=request.POST['full_name'],
            phone=request.POST['phone'],
            address=request.POST['address'],
            total_price=total,
        )

        for product, qty, price in items_data:
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=qty,
                price=price,
            )

        # Savatni tozalash
        request.session['cart'] = {}

        return render(request, 'shop/success.html', {'order': order})

    # GET — to'lov formasi
    items = []
    total = 0
    for pid, qty in cart.items():
        product = Product.objects.get(id=pid)
        subtotal = product.price * qty
        total += subtotal
        items.append({'product': product, 'quantity': qty, 'subtotal': subtotal})

    return render(request, 'shop/checkout.html', {
        'items': items,
        'total': total,
    })