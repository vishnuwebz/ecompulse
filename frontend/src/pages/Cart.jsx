import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useCart } from '../context/CartContext';
import { useAuth } from '../context/AuthContext';
import { formatINR } from '../utils/currency';

// Helper function to safely convert to number
const toNumber = (value) => {
  const num = parseFloat(value);
  return isNaN(num) ? 0 : num;
};

const Cart = () => {
  const { cart, loading, updatingItem, updateQuantity, removeItem, clearCart } = useCart();
  const { isAuthenticated } = useAuth();
  const navigate = useNavigate();

  const subtotal = toNumber(cart?.subtotal);
  const discountTotal = toNumber(cart?.discount_total);
  const total = toNumber(cart?.total);
  const totalItems = cart?.total_items || 0;
  const items = cart?.items || [];

  const handleCheckout = () => {
    if (!isAuthenticated) {
      navigate('/login', { state: { from: '/checkout' } });
    } else {
      navigate('/checkout');
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center min-h-[60vh]">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  if (totalItems === 0) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-16 text-center">
        <div className="text-6xl mb-4">🛒</div>
        <h2 className="text-2xl font-bold text-gray-900 mb-2">Your cart is empty</h2>
        <p className="text-gray-600 mb-6">Looks like you haven't added anything to your cart yet.</p>
        <Link to="/products" className="btn-primary inline-block">
          Continue Shopping
        </Link>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold text-gray-900 mb-8">Shopping Cart</h1>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Cart Items */}
        <div className="lg:col-span-2">
          <div className="bg-white rounded-lg shadow-sm overflow-hidden">
            <div className="divide-y divide-gray-200">
              {items.map((item) => {
                const itemPrice = toNumber(item?.unit_price);
                const itemTotal = toNumber(item?.total);
                const itemDiscount = toNumber(item?.discount_amount);
                const comparePrice = toNumber(item?.compare_price);
                const discountPercent = toNumber(item?.discount_percentage);

                return (
                  <div key={item.id} className="p-4 sm:p-6 flex flex-col sm:flex-row gap-4">
                    {/* Product Image */}
                    <div className="w-24 h-24 bg-gray-100 rounded-lg overflow-hidden flex-shrink-0">
                      {item.product_detail?.images?.[0] ? (
                        <img
                          src={item.product_detail.images[0]}
                          alt={item.product_detail.name}
                          className="w-full h-full object-cover"
                        />
                      ) : (
                        <div className="w-full h-full flex items-center justify-center text-gray-400 text-xs">
                          No image
                        </div>
                      )}
                    </div>

                    {/* Product Info */}
                    <div className="flex-1">
                      <Link to={`/product/${item.product_detail?.slug}`} className="font-semibold text-gray-900 hover:text-primary-600">
                        {item.product_detail?.name || 'Product'}
                      </Link>
                      <p className="text-sm text-gray-500 mt-1">{item.product_detail?.category_name}</p>
                      <div className="flex items-center gap-2 mt-2">
                        {discountPercent > 0 && comparePrice > 0 && (
                          <span className="text-sm text-gray-400 line-through">
                            {formatINR(comparePrice)}
                          </span>
                        )}
                        <span className="text-lg font-bold text-primary-600">
                          {formatINR(itemPrice)}
                        </span>
                        {discountPercent > 0 && (
                          <span className="text-xs bg-red-100 text-red-600 px-2 py-0.5 rounded">
                            -{discountPercent}%
                          </span>
                        )}
                      </div>
                    </div>

                    {/* Quantity Controls */}
                    <div className="flex items-center gap-3">
                      <button
                        onClick={() => updateQuantity(item.id, (item.quantity || 1) - 1)}
                        disabled={updatingItem === item.id}
                        className="w-8 h-8 rounded-full border border-gray-300 flex items-center justify-center hover:bg-gray-100 disabled:opacity-50"
                      >
                        -
                      </button>
                      <span className="w-8 text-center font-medium">{item.quantity || 1}</span>
                      <button
                        onClick={() => updateQuantity(item.id, (item.quantity || 1) + 1)}
                        disabled={updatingItem === item.id}
                        className="w-8 h-8 rounded-full border border-gray-300 flex items-center justify-center hover:bg-gray-100 disabled:opacity-50"
                      >
                        +
                      </button>
                    </div>

                    {/* Item Total */}
                    <div className="text-right min-w-[100px]">
                      <div className="font-semibold text-gray-900">{formatINR(itemTotal)}</div>
                      {itemDiscount > 0 && (
                        <div className="text-xs text-green-600">Saved: {formatINR(itemDiscount)}</div>
                      )}
                    </div>

                    {/* Remove Button */}
                    <button
                      onClick={() => removeItem(item.id)}
                      disabled={updatingItem === item.id}
                      className="text-gray-400 hover:text-red-500 transition-colors"
                    >
                      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                      </svg>
                    </button>
                  </div>
                );
              })}
            </div>
          </div>

          <div className="mt-4 flex justify-between">
            <Link to="/products" className="text-primary-600 hover:text-primary-700 font-medium">
              ← Continue Shopping
            </Link>
            <button onClick={clearCart} className="text-red-600 hover:text-red-700 font-medium">
              Clear Cart
            </button>
          </div>
        </div>

        {/* Order Summary */}
        <div className="lg:col-span-1">
          <div className="bg-white rounded-lg shadow-sm p-6 sticky top-24">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Order Summary</h2>

            <div className="space-y-3 border-b border-gray-200 pb-4">
              <div className="flex justify-between">
                <span className="text-gray-600">Subtotal ({totalItems} items)</span>
                <span className="font-medium">{formatINR(subtotal)}</span>
              </div>
              {discountTotal > 0 && (
                <div className="flex justify-between text-green-600">
                  <span>Discount</span>
                  <span>-{formatINR(discountTotal)}</span>
                </div>
              )}
              <div className="flex justify-between">
                <span className="text-gray-600">Shipping</span>
                <span className="text-gray-600">Calculated at checkout</span>
              </div>
            </div>

            <div className="flex justify-between mt-4 pt-2 text-lg font-bold">
              <span>Total</span>
              <span className="text-primary-600">{formatINR(total)}</span>
            </div>

            <button
              onClick={handleCheckout}
              className="btn-primary w-full mt-6 py-3 text-lg"
            >
              Proceed to Checkout
            </button>

            <p className="text-xs text-gray-500 text-center mt-4">
              Shipping and taxes calculated at checkout
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Cart;