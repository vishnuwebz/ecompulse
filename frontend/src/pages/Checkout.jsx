import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { useCart } from '../context/CartContext';
import { useAuth } from '../context/AuthContext';
import { ordersAPI } from '../api/auth';
import { formatINR } from '../utils/currency';
import toast from 'react-hot-toast';

// Load RazorPay script
const loadRazorPayScript = () => {
  return new Promise((resolve) => {
    const script = document.createElement('script');
    script.src = 'https://checkout.razorpay.com/v1/checkout.js';
    script.onload = () => resolve(true);
    script.onerror = () => resolve(false);
    document.body.appendChild(script);
  });
};

const Checkout = () => {
  const navigate = useNavigate();
  const { cart } = useCart();
  const { user } = useAuth();
  const [loading, setLoading] = useState(false);
  const [razorpayLoaded, setRazorpayLoaded] = useState(false);
  const { register, handleSubmit, formState: { errors } } = useForm({
    defaultValues: {
      first_name: user?.first_name || '',
      last_name: user?.last_name || '',
      email: user?.email || '',
      phone: user?.phone || '',
      address: user?.address || '',
      city: user?.city || '',
      state: user?.state || '',
      postal_code: user?.postal_code || '',
      country: 'India',
    }
  });

  useEffect(() => {
    // Load RazorPay script
    loadRazorPayScript().then((loaded) => {
      setRazorpayLoaded(loaded);
      if (!loaded) {
        toast.error('Failed to load payment gateway');
      }
    });
  }, []);

  const onSubmit = async (data) => {
    if (!razorpayLoaded) {
      toast.error('Payment gateway not loaded. Please refresh the page.');
      return;
    }

    setLoading(true);

    try {
      // Step 1: Create RazorPay order on backend
      const orderResponse = await ordersAPI.createRazorPayOrder();
      const { razorpay_order_id, formatted_amount } = orderResponse.data;

      // Step 2: Configure RazorPay options
      const options = {
        key: import.meta.env.VITE_RAZORPAY_KEY_ID,
        amount: orderResponse.data.amount * 100,
        currency: 'INR',
        name: 'EcomPulse',
        description: `Order Payment`,
        order_id: razorpay_order_id,
        handler: async (response) => {
          // Step 3: Payment successful - create order
          const orderData = {
            ...data,
            payment_method: 'razorpay',
            razorpay_order_id: response.razorpay_order_id,
            razorpay_payment_id: response.razorpay_payment_id,
            razorpay_signature: response.razorpay_signature,
          };

          const createOrderResponse = await ordersAPI.createOrder(orderData);
          toast.success('Order placed successfully!');
          navigate(`/order-confirmation/${createOrderResponse.data.order_number}`);
        },
        prefill: {
          name: `${data.first_name} ${data.last_name}`,
          email: data.email,
          contact: data.phone,
        },
        notes: {
          address: data.address,
          city: data.city,
          state: data.state,
          pincode: data.postal_code,
        },
        theme: {
          color: '#2563eb',
        },
        modal: {
          ondismiss: () => {
            setLoading(false);
            toast.error('Payment cancelled');
          }
        }
      };

      // Step 4: Open RazorPay checkout
      const razorpay = new window.Razorpay(options);
      razorpay.open();

    } catch (error) {
      console.error('Checkout error:', error);
      toast.error(error.response?.data?.error || 'Checkout failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  if (cart.total_items === 0) {
    navigate('/cart');
    return null;
  }

  return (
    <div className="max-w-3xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold text-gray-900 mb-2">Checkout</h1>
      <p className="text-gray-600 mb-8">Complete your purchase with RazorPay</p>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
        {/* Personal Information */}
        <div className="bg-white rounded-lg shadow-sm p-6">
          <h2 className="text-lg font-semibold mb-4">Personal Information</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">First Name *</label>
              <input
                {...register('first_name', { required: 'First name is required' })}
                className="input-field"
              />
              {errors.first_name && <p className="text-red-500 text-xs mt-1">{errors.first_name.message}</p>}
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Last Name *</label>
              <input
                {...register('last_name', { required: 'Last name is required' })}
                className="input-field"
              />
              {errors.last_name && <p className="text-red-500 text-xs mt-1">{errors.last_name.message}</p>}
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Email *</label>
              <input
                type="email"
                {...register('email', { required: 'Email is required', pattern: /^\S+@\S+$/i })}
                className="input-field"
              />
              {errors.email && <p className="text-red-500 text-xs mt-1">{errors.email.message}</p>}
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Phone *</label>
              <input
                {...register('phone', { required: 'Phone is required' })}
                className="input-field"
                placeholder="+91 98765 43210"
              />
              {errors.phone && <p className="text-red-500 text-xs mt-1">{errors.phone.message}</p>}
            </div>
          </div>
        </div>

        {/* Shipping Address */}
        <div className="bg-white rounded-lg shadow-sm p-6">
          <h2 className="text-lg font-semibold mb-4">Shipping Address</h2>
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Address *</label>
              <input
                {...register('address', { required: 'Address is required' })}
                className="input-field"
                placeholder="Street address, apartment, etc."
              />
              {errors.address && <p className="text-red-500 text-xs mt-1">{errors.address.message}</p>}
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">City *</label>
                <input
                  {...register('city', { required: 'City is required' })}
                  className="input-field"
                />
                {errors.city && <p className="text-red-500 text-xs mt-1">{errors.city.message}</p>}
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">State *</label>
                <input
                  {...register('state', { required: 'State is required' })}
                  className="input-field"
                />
                {errors.state && <p className="text-red-500 text-xs mt-1">{errors.state.message}</p>}
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Postal Code *</label>
                <input
                  {...register('postal_code', { required: 'Postal code is required' })}
                  className="input-field"
                  placeholder="6 digit PIN code"
                />
                {errors.postal_code && <p className="text-red-500 text-xs mt-1">{errors.postal_code.message}</p>}
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Country *</label>
                <input
                  {...register('country', { required: 'Country is required' })}
                  className="input-field"
                  defaultValue="India"
                />
                {errors.country && <p className="text-red-500 text-xs mt-1">{errors.country.message}</p>}
              </div>
            </div>
          </div>
        </div>

        {/* Order Summary */}
        <div className="bg-white rounded-lg shadow-sm p-6">
          <h2 className="text-lg font-semibold mb-4">Order Summary</h2>
          <div className="space-y-2 border-b border-gray-200 pb-4">
            <div className="flex justify-between">
              <span>Subtotal ({cart.total_items} items)</span>
              <span>{formatINR(cart.subtotal)}</span>
            </div>
            {cart.discount_total > 0 && (
              <div className="flex justify-between text-green-600">
                <span>Discount</span>
                <span>-{formatINR(cart.discount_total)}</span>
              </div>
            )}
          </div>
          <div className="flex justify-between mt-4 text-lg font-bold">
            <span>Total</span>
            <span className="text-primary-600">{formatINR(cart.total)}</span>
          </div>
        </div>

        <button
          type="submit"
          disabled={loading || !razorpayLoaded}
          className="btn-primary w-full py-3 text-lg disabled:opacity-50"
        >
          {loading ? 'Processing...' : `Pay ${formatINR(cart.total)} with RazorPay`}
        </button>

        <p className="text-xs text-gray-500 text-center">
          Payments are processed securely by RazorPay. Test card: 4242 4242 4242 4242
        </p>
      </form>
    </div>
  );
};

export default Checkout;