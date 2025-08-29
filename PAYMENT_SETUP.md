# Payment Gateway Setup Guide

## 🚀 Quick Start (Development Mode)

For immediate testing without real payment gateways:

1. **Use Test Payment Option**:
   - At checkout, choose "eSewa/Khalti"
   - Click "🧪 Test Mode" → "Test Payment"
   - Simulate Khalti or eSewa success
   - Order will be marked as paid

2. **Test the Complete Flow**:
   - Add products to cart
   - Checkout → eSewa/Khalti → Test Mode
   - Simulate payment success
   - View order confirmation

## 🔑 Real Gateway Setup

### Khalti Integration

1. **Get Credentials**:
   - Sign up at [Khalti Business](https://business.khalti.com/)
   - Complete merchant verification
   - Get Public Key and Secret Key

2. **Update Settings** (`ecommerce/settings.py`):
   ```python
   KHALTI_PUBLIC_KEY = 'your_real_public_key_here'
   KHALTI_SECRET_KEY = 'your_real_secret_key_here'
   ```

3. **Test with Real Gateway**:
   - Choose "Khalti" at payment selection
   - Will redirect to real Khalti payment page
   - Use test credentials: ID `9800000000`, MPIN `1111`, OTP `987654`

### eSewa Integration

1. **Get Credentials**:
   - Sign up at [eSewa Business](https://esewa.com.np/business)
   - Complete merchant verification
   - Get Merchant ID and Secret Key

2. **Update Settings** (`ecommerce/settings.py`):
   ```python
   ESEWA_MERCHANT_ID = 'your_real_merchant_id_here'
   ESEWA_SECRET_KEY = 'your_real_secret_key_here'
   ```

3. **Test with Real Gateway**:
   - Choose "eSewa" at payment selection
   - Will redirect to real eSewa payment page
   - Use test credentials: ID `9806800001`, Password `Nepal@123`, OTP `123456`

## 🧪 Development vs Production

### Development Mode (Current)
- ✅ Test payments work immediately
- ✅ No real money involved
- ✅ Simulated success/failure
- ✅ Perfect for development/testing

### Production Mode
- 🔒 Real payment processing
- 🔒 Secure credential management
- 🔒 Proper error handling
- 🔒 Transaction verification

## 🔧 Troubleshooting

### Khalti 401 Error
- **Cause**: Invalid API credentials
- **Solution**: 
  1. Check your Khalti public/secret keys
  2. Ensure merchant account is verified
  3. Use development mode for testing

### eSewa Service Unavailable
- **Cause**: Gateway down or invalid credentials
- **Solution**:
  1. Check eSewa service status
  2. Verify merchant ID and secret
  3. Use development mode for testing

### General Issues
1. **Check Credentials**: Ensure keys are correct
2. **Network Issues**: Check internet connection
3. **Gateway Status**: Verify service availability
4. **Use Test Mode**: For immediate testing

## 📱 Testing Flow

```
1. Add Products → Cart
2. Checkout → Choose "eSewa/Khalti"
3. Payment Selection:
   ├── Khalti (Real Gateway)
   ├── eSewa (Real Gateway)
   └── 🧪 Test Mode (Development)
4. Complete Payment
5. Order Success Page
```

## 🚨 Security Notes

- **Never commit real credentials** to version control
- **Use environment variables** in production
- **Test thoroughly** before going live
- **Monitor transactions** for suspicious activity

## 📞 Support

- **Khalti**: [business.khalti.com/support](https://business.khalti.com/support)
- **eSewa**: [esewa.com.np/support](https://esewa.com.np/support)
- **Project Issues**: Check the README.md file

---

**Current Status**: ✅ Development Mode Ready  
**Next Step**: Configure real gateway credentials for production use
