# Drishya Store - E-commerce Project

A Django-based e-commerce platform with integrated Nepal payment gateways (Khalti and eSewa).

## Features

- Product catalog with carousel display
- Shopping cart functionality
- Order management
- Payment integration with:
  - Cash on Delivery (COD)
  - Khalti (Nepal digital wallet)
  - eSewa (Nepal payment gateway)
- Responsive Bootstrap 5 UI
- Session-based cart system

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Database Setup

```bash
python manage.py makemigrations
python manage.py migrate
```

### 3. Payment Gateway Configuration

#### Khalti Integration

1. Sign up for a Khalti merchant account at [Khalti Business](https://business.khalti.com/)
2. Get your API credentials (Public Key and Secret Key)
3. Update `ecommerce/settings.py`:

```python
KHALTI_PUBLIC_KEY = 'your_actual_public_key'
KHALTI_SECRET_KEY = 'your_actual_secret_key'
```

#### eSewa Integration

1. Sign up for an eSewa merchant account at [eSewa Business](https://esewa.com.np/business)
2. Get your Merchant ID and Secret Key
3. Update `ecommerce/settings.py`:

```python
ESEWA_MERCHANT_ID = 'your_actual_merchant_id'
ESEWA_SECRET_KEY = 'your_actual_secret_key'
```

### 4. Environment Variables (Optional)

For production, consider using environment variables:

```bash
export KHALTI_PUBLIC_KEY="your_key"
export KHALTI_SECRET_KEY="your_secret"
export ESEWA_MERCHANT_ID="your_merchant_id"
export ESEWA_SECRET_KEY="your_secret"
```

### 5. Run the Development Server

```bash
python manage.py runserver
```

Visit: http://127.0.0.1:8000/

## Payment Flow

### Khalti Payment
1. User selects "eSewa/Khalti" at checkout
2. Chooses Khalti from payment options
3. Redirected to Khalti payment gateway
4. After payment, redirected back to success page
5. Order marked as paid

### eSewa Payment
1. User selects "eSewa/Khalti" at checkout
2. Chooses eSewa from payment options
3. Redirected to eSewa payment gateway
4. After payment, redirected back to success page
5. Order marked as paid

## File Structure

```
ecommerce/
├── shop/
│   ├── models.py              # Product, Order, OrderItem models
│   ├── views.py               # Views for shop, cart, checkout, payments
│   ├── payment_gateways.py    # Khalti and eSewa integration classes
│   ├── templates/shop/
│   │   ├── basic.html         # Base template with header/footer
│   │   ├── index.html         # Home page with product carousel
│   │   ├── cart.html          # Shopping cart page
│   │   ├── checkout.html      # Checkout page
│   │   ├── pay_nepal.html     # Payment method selection
│   │   ├── esewa_payment.html # eSewa payment redirect
│   │   └── order_success.html # Order confirmation page
│   └── urls.py                # URL routing
├── ecommerce/
│   ├── settings.py            # Django settings with payment config
│   └── urls.py                # Main URL configuration
└── requirements.txt            # Python dependencies
```

## Testing

### Test Credentials (Development Only)

#### Khalti Test
- Test IDs: 9800000000, 9800000001, 9800000002, 9800000003, 9800000004, 9800000005
- Test MPIN: 1111
- Test OTP: 987654

#### eSewa Test
- Test IDs: 9806800001, 9806800002, 9806800003, 9806800004, 9806800005
- Test Password: Nepal@123
- Test OTP: 123456

## Production Considerations

1. **Security**: Use HTTPS in production
2. **Environment Variables**: Store sensitive keys in environment variables
3. **Database**: Use PostgreSQL or MySQL for production
4. **Static Files**: Configure proper static file serving
5. **Media Files**: Use cloud storage for product images
6. **Payment Verification**: Implement proper server-side verification
7. **Error Handling**: Add comprehensive error handling and logging

## Support

For payment gateway integration issues:
- Khalti: [Khalti Support](https://khalti.com/support)
- eSewa: [eSewa Support](https://esewa.com.np/support)

## License

This project is for educational purposes. Please ensure compliance with payment gateway terms of service.
