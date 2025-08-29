from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="shopHome"),
    path("about/", views.about, name="AboutUs"),
    path("contact/", views.contact, name="ContactUs"),
    path("tracker/", views.tracker, name="TrackingStatus"),
    path("search/", views.search, name="Search"),
    path("productview/", views.productView, name="ProductView"),
    path("checkout/", views.checkout, name="Checkout"),
    path("cart/", views.cart_view, name="Cart"),
    path("cart/add/", views.cart_add, name="CartAdd"),
    path("cart/update/", views.cart_update, name="CartUpdate"),
    path("cart/clear/", views.cart_clear, name="CartClear"),
    path("place-order/", views.place_order, name="PlaceOrder"),
    path("order-success/<int:order_id>/", views.order_success, name="OrderSuccess"),
    path("pay/nepal/<int:order_id>/", views.pay_nepal, name="PayNepal"),
    
    # Development Test Payment URLs
    path("payment/test/<int:order_id>/", views.test_payment_page, name="TestPayment"),
    path("payment/test/success/", views.test_payment_success, name="TestPaymentSuccess"),
    
    # Payment Gateway URLs
    path("payment/khalti/<int:order_id>/initiate/", views.initiate_khalti_payment, name="InitiateKhalti"),
    path("payment/khalti/verify/", views.khalti_verify, name="KhaltiVerify"),
    path("payment/khalti/cancel/", views.khalti_cancel, name="KhaltiCancel"),
    path("payment/esewa/<int:order_id>/", views.initiate_esewa_payment, name="InitiateEsewa"),
    path("payment/esewa/success/", views.esewa_success, name="EsewaSuccess"),
    path("payment/esewa/failure/", views.esewa_failure, name="EsewaFailure"),
]
