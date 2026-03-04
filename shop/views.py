from django.shortcuts import render, redirect
from .models import Product, Order, OrderItem
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.urls import reverse
from .forms import RegisterForm


# ---------------- HOME ----------------
def home(request):
    return render(request, 'shop/Home.html')


# ---------------- MENU ----------------
def product_list(request):
    query = request.GET.get('q')
    tab = request.GET.get('tab')

    products = Product.objects.all()

    if query:
        products = products.filter(name__icontains=query)

    coffees = products.filter(category='coffee')
    teas = products.filter(category='tea')
    colds = products.filter(category='cold')

    # AUTO TAB SWITCH IF SEARCHING
    if query:
        if coffees.exists():
            tab = 'coffee'
        elif teas.exists():
            tab = 'tea'
        elif colds.exists():
            tab = 'cold'
        else:
            tab = 'coffee'

    if not tab:
        tab = 'coffee'

    return render(request, 'shop/product_list.html', {
        'coffees': coffees,
        'teas': teas,
        'colds': colds,
        'active_tab': tab
    })


# ---------------- ADD TO CART ----------------
def add_to_cart(request, product_id):
    cart = request.session.get('cart', {})

    if str(product_id) in cart:
        cart[str(product_id)] += 1
    else:
        cart[str(product_id)] = 1

    request.session['cart'] = cart

    tab = request.GET.get('tab', 'coffee')
    return redirect(f"/menu/?tab={tab}")


# ---------------- CART ----------------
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


# ---------------- REMOVE ITEM ----------------
def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})

    if str(product_id) in cart:
        del cart[str(product_id)]

    request.session['cart'] = cart
    return redirect('cart')


# ---------------- CHECKOUT ----------------
@login_required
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


# ---------------- REGISTER ----------------
def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            User.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password']
            )
            return redirect('userlogin')
    else:
        form = RegisterForm()

    return render(request, 'shop/register.html', {'form': form})


# ---------------- LOGIN ----------------
def userlogin(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            return render(request, 'shop/userlogin.html', {
                'error': 'Invalid username or password'
            })

    return render(request, 'shop/userlogin.html')


# ---------------- LOGOUT ----------------
@login_required
def user_logout(request):
    logout(request)
    return redirect('home')