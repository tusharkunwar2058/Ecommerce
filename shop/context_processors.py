from datetime import datetime


def cart_context(request):
    cart = request.session.get('cart') or {}
    count = sum(cart.values())
    return {
        'cart_count': count,
        'now': datetime.now().year,
    }


