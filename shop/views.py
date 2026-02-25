from django.shortcuts import render, redirect
from .models import Product, Order, OrderItem


def product_list(request):
    query = request.GET.get('q')
    products = Product.objects.all()

    if query:
        products = products.filter(name__icontains=query)

    coffees = products.filter(category='coffee')
    teas = products.filter(category='tea')
    colds = products.filter(category='cold')

    return render(request, 'shop/product_list.html', {
        'coffees': coffees,
        'teas': teas,
        'colds': colds
    })


def add_to_cart(request, product_id):
    cart = request.session.get('cart', {})

    if str(product_id) in cart:
        cart[str(product_id)] += 1
    else:
        cart[str(product_id)] = 1

    request.session['cart'] = cart

    tab = request.GET.get('tab', 'coffee')
    return redirect(f"/?tab={tab}")


def cart_view(request):
    cart = request.session.get('cart', {})
    items = []
    total = 0

    for product_id, qty in cart.items():
        product = Product.objects.get(id=product_id)
        subtotal = product.price * qty
        total += subtotal

        items.append({
            'product': product,
            'qty': qty,
            'subtotal': subtotal
        })

    return render(request, 'shop/cart.html', {
        'items': items,
        'total': total
    })


def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})

    if str(product_id) in cart:
        del cart[str(product_id)]

    request.session['cart'] = cart
    return redirect('cart')


def checkout(request):
    cart = request.session.get('cart', {})

    if request.method == 'POST':
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')

        order = Order.objects.create(
            customer_name=name,
            phone=phone,
            address=address
        )

        for product_id, qty in cart.items():
            product = Product.objects.get(id=product_id)
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=qty
            )

        request.session['cart'] = {}
        return render(request, 'shop/success.html', {'order': order})

    return render(request, 'shop/checkout.html')