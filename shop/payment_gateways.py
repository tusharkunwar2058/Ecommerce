import requests
import json
import hashlib
import hmac
from django.conf import settings


class KhaltiGateway:
    """Khalti Payment Gateway Integration"""
    
    def __init__(self):
        # Test credentials for development
        self.secret_key = getattr(settings, 'KHALTI_SECRET_KEY', 'test_secret_key')
        self.public_key = getattr(settings, 'KHALTI_PUBLIC_KEY', 'test_public_key')
        self.base_url = getattr(settings, 'KHALTI_BASE_URL', 'https://a.khalti.com/api/v2')
        
        # For development/testing, use these test credentials
        if self.public_key == 'test_public_key':
            self.public_key = 'test_public_key_1234567890'
            self.secret_key = 'test_secret_key_1234567890'
    
    def initiate_payment(self, order_id, amount, customer_info):
        """Initiate Khalti payment"""
        payload = {
            "public_key": self.public_key,
            "amount": amount * 100,  # Khalti expects amount in paisa
            "product_identity": str(order_id),
            "product_name": f"Order #{order_id}",
            "customer_info": customer_info,
            "return_url": f"{settings.BASE_URL}/shop/payment/khalti/verify/",
            "cancel_url": f"{settings.BASE_URL}/shop/payment/khalti/cancel/",
        }
        
        try:
            # For development, simulate successful payment initiation
            if self.public_key.startswith('test_'):
                return {
                    'success': True,
                    'payment_url': f"https://a.khalti.com/payment/test?order_id={order_id}",
                    'pidx': f"test_pidx_{order_id}_{int(amount * 100)}"
                }
            
            response = requests.post(
                f"{self.base_url}/epayment/initiate/",
                json=payload,
                headers={'Content-Type': 'application/json'},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'success': True,
                    'payment_url': data.get('payment_url'),
                    'pidx': data.get('pidx')
                }
            elif response.status_code == 401:
                return {
                    'success': False,
                    'error': 'Invalid Khalti credentials. Please check your public key and secret key.'
                }
            else:
                return {
                    'success': False,
                    'error': f"Khalti API error: {response.status_code} - {response.text}"
                }
        except requests.exceptions.Timeout:
            return {
                'success': False,
                'error': 'Khalti API timeout. Please try again.'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f"Network error: {str(e)}"
            }
    
    def verify_payment(self, pidx):
        """Verify Khalti payment using pidx"""
        # For development, simulate successful verification
        if pidx.startswith('test_pidx_'):
            return {
                'success': True,
                'verified': True,
                'amount': 0,
                'transaction_id': f"test_txn_{pidx}"
            }
        
        payload = {
            "public_key": self.public_key,
            "pidx": pidx
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/epayment/lookup/",
                json=payload,
                headers={'Content-Type': 'application/json'},
                timeout=30
            )
            if response.status_code == 200:
                data = response.json()
                return {
                    'success': True,
                    'verified': data.get('status') == 'Completed',
                    'amount': data.get('amount', 0) / 100,  # Convert from paisa
                    'transaction_id': data.get('transaction_id')
                }
            else:
                return {
                    'success': False,
                    'error': f"Verification failed: {response.status_code}"
                }
        except Exception as e:
            return {
                'success': False,
                'error': f"Verification error: {str(e)}"
            }


class EsewaGateway:
    """eSewa Payment Gateway Integration"""
    
    def __init__(self):
        # Test credentials for development
        self.merchant_id = getattr(settings, 'ESEWA_MERCHANT_ID', 'EPAYTEST')
        self.secret_key = getattr(settings, 'ESEWA_SECRET_KEY', 'test_secret_key')
        self.base_url = getattr(settings, 'ESEWA_BASE_URL', 'https://esewa.com.np/epay/main')
        self.verify_url = getattr(settings, 'ESEWA_VERIFY_URL', 'https://esewa.com.np/epay/transrec')
        
        # For development, use test merchant ID
        if self.merchant_id == 'EPAYTEST':
            self.merchant_id = 'EPAYTEST'
    
    def initiate_payment(self, order_id, amount, customer_info):
        """Generate eSewa payment form data"""
        payload = {
            "amt": amount,
            "pdc": 0,  # Delivery charge
            "psc": 0,  # Service charge
            "txAmt": 0,  # Tax amount
            "txnAmt": amount,
            "pid": str(order_id),
            "scd": self.merchant_id,
            "su": f"{settings.BASE_URL}/shop/payment/esewa/success/",
            "fu": f"{settings.BASE_URL}/shop/payment/esewa/failure/",
        }
        
        return {
            'success': True,
            'form_data': payload,
            'action_url': self.base_url
        }
    
    def verify_payment(self, order_id, transaction_id, amount):
        """Verify eSewa payment"""
        # For development, simulate successful verification
        if transaction_id.startswith('test_'):
            return {
                'success': True,
                'verified': True,
                'transaction_id': transaction_id
            }
        
        payload = {
            "pid": str(order_id),
            "rid": transaction_id,
            "amt": amount
        }
        
        try:
            response = requests.post(
                self.verify_url,
                data=payload,
                timeout=30
            )
            if response.status_code == 200:
                # eSewa returns "Success" or "Failure" in response
                return {
                    'success': True,
                    'verified': 'Success' in response.text,
                    'transaction_id': transaction_id
                }
            else:
                return {
                    'success': False,
                    'error': f"Verification failed: {response.status_code}"
                }
        except requests.exceptions.Timeout:
            return {
                'success': False,
                'error': 'eSewa API timeout. Please try again.'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f"Verification error: {str(e)}"
            }
