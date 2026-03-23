import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { ordersAPI } from '../api/auth';
import toast from 'react-hot-toast';

const OrderConfirmation = () => {
  const { orderNumber } = useParams();
  const [order, setOrder] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchOrder();
  }, [orderNumber]);

  const fetchOrder = async () => {
    try {
      const response = await ordersAPI.getOrder(orderNumber);
      setOrder(response.data);
    } catch (error) {
      toast.error('Failed to load order details');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center min-h-[60vh]">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  if (!order) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-16 text-center">
        <h2 className="text-2xl font-bold text-gray-900 mb-2">Order not found</h2>
        <Link to="/" className="btn-primary inline-block">Return to Shop</Link>
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto px-4 py-8">
      <div className="text-center mb-8">
        <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
          <svg className="w-8 h-8 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
          </svg>
        </div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Thank You for Your Order!</h1>
        <p className="text-gray-600">Your order has been placed successfully.</p>
        <p className="text-sm text-gray-500 mt-2">Order #{order.order_number}</p>
      </div>

      <div className="bg-white rounded-lg shadow-sm p-6 mb-6">
        <h2 className="text-lg font-semibold mb-4">Order Summary</h2>
        <div className="divide-y divide-gray-200">
          {order.items.map((item) => (
            <div key={item.id} className="py-3 flex justify-between">
              <div>
                <span className="font-medium">{item.quantity}x </span>
                <span className="text-gray-700">{item.product_name}</span>
              </div>
              <span className="font-medium">${item.subtotal}</span>
            </div>
          ))}
        </div>
        <div className="border-t border-gray-200 mt-4 pt-4 space-y-2">
          <div className="flex justify-between">
            <span className="text-gray-600">Subtotal</span>
            <span>${order.subtotal}</span>
          </div>
          {order.discount_total > 0 && (
            <div className="flex justify-between text-green-600">
              <span>Discount</span>
              <span>-${order.discount_total}</span>
            </div>
          )}
          <div className="flex justify-between text-lg font-bold pt-2">
            <span>Total</span>
            <span className="text-primary-600">${order.total}</span>
          </div>
        </div>
      </div>

      <div className="bg-white rounded-lg shadow-sm p-6 mb-6">
        <h2 className="text-lg font-semibold mb-4">Shipping Information</h2>
        <p>{order.first_name} {order.last_name}</p>
        <p>{order.address}</p>
        <p>{order.city}, {order.state} {order.postal_code}</p>
        <p>{order.country}</p>
        <p className="mt-2">Phone: {order.phone}</p>
        <p>Email: {order.email}</p>
      </div>

      <div className="bg-white rounded-lg shadow-sm p-6 mb-6">
        <h2 className="text-lg font-semibold mb-4">Order Status</h2>
        <div className="flex items-center gap-2">
          <span className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium
            ${order.order_status === 'processing' ? 'bg-yellow-100 text-yellow-800' : ''}
            ${order.order_status === 'confirmed' ? 'bg-blue-100 text-blue-800' : ''}
            ${order.order_status === 'shipped' ? 'bg-purple-100 text-purple-800' : ''}
            ${order.order_status === 'delivered' ? 'bg-green-100 text-green-800' : ''}
            ${order.order_status === 'cancelled' ? 'bg-red-100 text-red-800' : ''}
          `}>
            {order.order_status.toUpperCase()}
          </span>
          <span className="text-gray-500 text-sm">
            {order.payment_status === 'paid' ? '✓ Payment confirmed' : 'Awaiting payment'}
          </span>
        </div>
      </div>

      <div className="text-center">
        <Link to="/orders" className="btn-primary inline-block mr-4">
          View My Orders
        </Link>
        <Link to="/products" className="btn-secondary inline-block">
          Continue Shopping
        </Link>
      </div>
    </div>
  );
};

export default OrderConfirmation;