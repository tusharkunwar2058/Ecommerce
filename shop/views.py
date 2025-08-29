from django.shortcuts import render
from django.http import HttpResponse, JsonResponse
from .models import Product, Order, OrderItem
from math import ceil
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from .payment_gateways import KhaltiGateway, EsewaGateway
from django.shortcuts import redirect
from django.urls import reverse

# Create your views here.


def index(request):
    products = Product.objects.all()
    n = len(products)
    nSlides = n // 4 + ceil((n / 4) - (n // 4))

    # Group products into slides of 4
    product_groups = [products[i:i + 4] for i in range(0, n, 4)]

    params = {
        'product_groups': product_groups,
        'no_of_slides': nSlides,
        'range': range(nSlides)
    }
    return render(request, 'shop/index.html', params)



def about(request):
    return render(request, 'shop/about.html')

def contact(request):
    return HttpResponse("we are at contact")

def tracker(request):
    return HttpResponse("we are at tracker")

def search(request):
    return HttpResponse("we are at search")

def productView(request):
    return HttpResponse("we are at product view")

def checkout(request):
    cart = _get_cart(request.session)
    product_ids = [int(pid) for pid in cart.keys()]
    products = Product.objects.filter(id__in=product_ids)
    items = []
    subtotal = 0
    for product in products:
        quantity = cart.get(str(product.id), 0)
        line_total = product.price * quantity
        subtotal += line_total
        items.append({
            'product': product,
            'quantity': quantity,
            'line_total': line_total,
        })
    context = {
        'items': items,
        'subtotal': subtotal,
        'shipping': 0,
        'total': subtotal,
        'payment_methods': [
            {'id': 'cod', 'label': 'Cash on Delivery'},
            {'id': 'nepal', 'label': 'eSewa/Khalti'},
        ],
    }
    return render(request, 'shop/checkout.html', context)


@require_POST
def place_order(request):
    payment_method = request.POST.get('payment_method', 'cod')
    cart = _get_cart(request.session)
    if not cart:
        return JsonResponse({'success': False, 'error': 'Cart is empty'}, status=400)

    # Build totals
    product_ids = [int(pid) for pid in cart.keys()]
    products = Product.objects.filter(id__in=product_ids)
    subtotal = 0
    order = Order.objects.create(payment_method=payment_method, total_amount=0, is_paid=(payment_method == 'cod'))
    for product in products:
        quantity = cart.get(str(product.id), 0)
        line_total = product.price * quantity
        subtotal += line_total
        OrderItem.objects.create(order=order, product=product, quantity=quantity, line_total=line_total)
    order.total_amount = subtotal
    order.save()

    if payment_method == 'nepal':
        # For real integration, redirect to payment gateway selection
        return JsonResponse({'success': True, 'redirect': f"/shop/pay/nepal/{order.id}/"})
    
    # COD: clear cart and show success
    request.session['cart'] = {}
    return JsonResponse({'success': True, 'redirect': f"/shop/order-success/{order.id}/"})


def order_success(request, order_id):
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        return HttpResponse("Order not found", status=404)
    items = order.items.select_related('product').all()
    eta_days = 3
    return render(request, 'shop/order_success.html', {
        'order': order,
        'items': items,
        'eta_days': eta_days,
    })


def pay_nepal(request, order_id):
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        return HttpResponse("Order not found", status=404)
    
    return render(request, 'shop/pay_nepal.html', {
        'order': order,
        'errors': [],
    })


@require_POST
def test_payment_success(request):
    """Test endpoint for simulating successful payments in development mode"""
    order_id = request.POST.get('order_id')
    gateway = request.POST.get('gateway')
    transaction_id = request.POST.get('transaction_id')
    
    try:
        order = Order.objects.get(id=order_id)
        order.is_paid = True
        order.save()
        
        # Clear cart
        request.session['cart'] = {}
        
        return JsonResponse({
            'success': True,
            'message': f'{gateway.title()} payment simulated successfully'
        })
    except Order.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Order not found'
        }, status=404)


def test_payment_page(request, order_id):
    """Development mode test payment page"""
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        return HttpResponse("Order not found", status=404)
    
    return render(request, 'shop/test_payment.html', {
        'order': order,
    })


def initiate_khalti_payment(request, order_id):
    """Initiate Khalti payment"""
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Order not found'}, status=404)
    
    khalti = KhaltiGateway()
    customer_info = {
        "name": "Customer",
        "email": "customer@example.com",
        "phone": "9800000000"
    }
    
    result = khalti.initiate_payment(order.id, order.total_amount, customer_info)
    
    if result['success']:
        # Store pidx in session for verification
        request.session[f'khalti_pidx_{order.id}'] = result['pidx']
        return JsonResponse({
            'success': True,
            'payment_url': result['payment_url']
        })
    else:
        return JsonResponse({
            'success': False,
            'error': result['error']
        })


def initiate_esewa_payment(request, order_id):
    """Initiate eSewa payment"""
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        return HttpResponse("Order not found", status=404)
    
    esewa = EsewaGateway()
    result = esewa.initiate_payment(order.id, order.total_amount, {})
    
    if result['success']:
        return render(request, 'shop/esewa_payment.html', {
            'order': order,
            'form_data': result['form_data'],
            'action_url': result['action_url']
        })
    else:
        return HttpResponse(f"eSewa payment initiation failed: {result['error']}")


@csrf_exempt
def khalti_verify(request):
    """Khalti payment verification callback"""
    if request.method == 'POST':
        pidx = request.POST.get('pidx')
        order_id = request.POST.get('product_identity')
        
        try:
            order = Order.objects.get(id=order_id)
            khalti = KhaltiGateway()
            result = khalti.verify_payment(pidx)
            
            if result['success'] and result['verified']:
                order.is_paid = True
                order.save()
                # Clear cart
                request.session['cart'] = {}
                return redirect('OrderSuccess', order_id=order.id)
            else:
                return HttpResponse("Payment verification failed", status=400)
        except Order.DoesNotExist:
            return HttpResponse("Order not found", status=404)
    
    return HttpResponse("Invalid request", status=400)


def esewa_success(request):
    """eSewa success callback"""
    order_id = request.GET.get('pid')
    transaction_id = request.GET.get('rid')
    amount = request.GET.get('amt')
    
    try:
        order = Order.objects.get(id=order_id)
        esewa = EsewaGateway()
        result = esewa.verify_payment(order_id, transaction_id, amount)
        
        if result['success'] and result['verified']:
            order.is_paid = True
            order.save()
            # Clear cart
            request.session['cart'] = {}
            return redirect('OrderSuccess', order_id=order.id)
        else:
            return HttpResponse("Payment verification failed", status=400)
    except Order.DoesNotExist:
        return HttpResponse("Order not found", status=404)


def esewa_failure(request):
    """eSewa failure callback"""
    return HttpResponse("Payment failed. Please try again.")


def khalti_cancel(request):
    """Khalti payment cancellation"""
    return HttpResponse("Payment cancelled. Please try again.")


# -------- CART UTILITIES --------
def _get_cart(session):
    cart = session.get('cart')
    if cart is None:
        cart = {}
        session['cart'] = cart
    return cart

def _cart_count(session):
    cart = session.get('cart') or {}
    return sum(cart.values())


def cart_view(request):
    cart = _get_cart(request.session)
    product_ids = [int(pid) for pid in cart.keys()]
    products = Product.objects.filter(id__in=product_ids)
    items = []
    subtotal = 0
    for product in products:
        quantity = cart.get(str(product.id), 0)
        line_total = product.price * quantity
        subtotal += line_total
        items.append({
            'product': product,
            'quantity': quantity,
            'line_total': line_total,
        })
    context = {
        'items': items,
        'subtotal': subtotal,
    }
    return render(request, 'shop/cart.html', context)


@require_POST
def cart_add(request):
    product_id = request.POST.get('product_id')
    try:
        Product.objects.get(id=product_id)
    except Product.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Product not found'}, status=404)
    cart = _get_cart(request.session)
    cart[product_id] = cart.get(product_id, 0) + 1
    request.session['cart'] = cart
    return JsonResponse({'success': True, 'cart_count': _cart_count(request.session)})


@require_POST
def cart_update(request):
    product_id = request.POST.get('product_id')
    action = request.POST.get('action')  # 'inc' | 'dec' | 'remove'
    cart = _get_cart(request.session)
    if product_id not in cart:
        return JsonResponse({'success': False, 'error': 'Item not in cart'}, status=400)
    if action == 'inc':
        cart[product_id] += 1
    elif action == 'dec':
        cart[product_id] -= 1
        if cart[product_id] <= 0:
            cart.pop(product_id, None)
    elif action == 'remove':
        cart.pop(product_id, None)
    else:
        return JsonResponse({'success': False, 'error': 'Invalid action'}, status=400)
    request.session['cart'] = cart
    return JsonResponse({'success': True, 'cart_count': _cart_count(request.session)})


@require_POST
def cart_clear(request):
    request.session['cart'] = {}
    return JsonResponse({'success': True, 'cart_count': 0})
