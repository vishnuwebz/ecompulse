import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { ordersAPI } from '../api/auth';
import { formatINR } from '../utils/currency';
import toast from 'react-hot-toast';

// Helper to format currency
const formatCurrency = (amount) => {
  const num = parseFloat(amount);
  if (isNaN(num)) return '₹0.00';
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    minimumFractionDigits: 2,
  }).format(num);
};

const Orders = () => {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('all');
  const [selectedOrder, setSelectedOrder] = useState(null);
  const [orderDetails, setOrderDetails] = useState({});
  const [loadingDetails, setLoadingDetails] = useState({});
  const [pagination, setPagination] = useState({ count: 0, next: null, previous: null, currentPage: 1 });
  const [loadingMore, setLoadingMore] = useState(false);

  useEffect(() => {
    fetchOrders(pagination.currentPage);
  }, [filter]);

  const fetchOrders = async (page = 1) => {
    setLoading(true);
    try {
      const params = { page };
      if (filter !== 'all') {
        params.status = filter;
      }

      const response = await ordersAPI.getOrders(params);
      console.log('Orders API response:', response.data);

      let ordersData = [];
      let count = 0;
      let next = null;
      let previous = null;

      if (Array.isArray(response.data)) {
        ordersData = response.data;
        count = response.data.length;
      } else if (response.data && typeof response.data === 'object') {
        ordersData = response.data.results || [];
        count = response.data.count || 0;
        next = response.data.next;
        previous = response.data.previous;
      }

      setOrders(ordersData);
      setPagination({
        count: count,
        next: next,
        previous: previous,
        currentPage: page,
      });
    } catch (error) {
      console.error('Failed to load orders:', error);
      toast.error('Failed to load orders');
    } finally {
      setLoading(false);
    }
  };

  const fetchOrderDetails = async (orderNumber) => {
    if (orderDetails[orderNumber]) return; // Already loaded

    setLoadingDetails(prev => ({ ...prev, [orderNumber]: true }));
    try {
      const response = await ordersAPI.getOrder(orderNumber);
      setOrderDetails(prev => ({ ...prev, [orderNumber]: response.data }));
    } catch (error) {
      console.error('Failed to load order details:', error);
      toast.error('Failed to load order details');
    } finally {
      setLoadingDetails(prev => ({ ...prev, [orderNumber]: false }));
    }
  };

  const handleViewDetails = (orderNumber) => {
    if (selectedOrder === orderNumber) {
      setSelectedOrder(null);
    } else {
      setSelectedOrder(orderNumber);
      fetchOrderDetails(orderNumber);
    }
  };

  const handlePageChange = (newPage) => {
    if (newPage < 1) return;
    if (newPage > Math.ceil(pagination.count / 12) && pagination.next) {
      fetchOrders(newPage);
    } else {
      fetchOrders(newPage);
    }
  };

  const handleCancelOrder = async (orderNumber) => {
    if (!window.confirm('Are you sure you want to cancel this order?')) return;

    try {
      await ordersAPI.cancelOrder(orderNumber);
      toast.success('Order cancelled successfully');
      fetchOrders(pagination.currentPage);
    } catch (error) {
      toast.error(error.response?.data?.error || 'Failed to cancel order');
    }
  };

  const getStatusColor = (status) => {
    const colors = {
      pending: 'bg-yellow-100 text-yellow-800',
      processing: 'bg-blue-100 text-blue-800',
      confirmed: 'bg-green-100 text-green-800',
      shipped: 'bg-purple-100 text-purple-800',
      delivered: 'bg-green-100 text-green-800',
      cancelled: 'bg-red-100 text-red-800',
      refunded: 'bg-gray-100 text-gray-800',
    };
    return colors[status] || 'bg-gray-100 text-gray-800';
  };

  const filteredOrders = filter === 'all'
    ? orders
    : orders.filter(order => order.order_status === filter);

  const getOrderStats = () => {
    const total = orders.length;
    const delivered = orders.filter(o => o.order_status === 'delivered').length;
    const pending = orders.filter(o => o.order_status === 'pending').length;
    const cancelled = orders.filter(o => o.order_status === 'cancelled').length;
    return { total, delivered, pending, cancelled };
  };

  const stats = getOrderStats();
  const totalPages = Math.ceil(pagination.count / 12);

  if (loading) {
    return (
      <div className="flex justify-center items-center min-h-[60vh]">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold text-gray-900 mb-2">My Orders</h1>
      <p className="text-gray-600 mb-8">Track and manage your orders</p>

      {/* Order Statistics */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        <div className="bg-white rounded-lg shadow-sm p-4 text-center">
          <div className="text-2xl font-bold text-gray-900">{stats.total}</div>
          <div className="text-sm text-gray-600">Total Orders</div>
        </div>
        <div className="bg-white rounded-lg shadow-sm p-4 text-center">
          <div className="text-2xl font-bold text-green-600">{stats.delivered}</div>
          <div className="text-sm text-gray-600">Delivered</div>
        </div>
        <div className="bg-white rounded-lg shadow-sm p-4 text-center">
          <div className="text-2xl font-bold text-yellow-600">{stats.pending}</div>
          <div className="text-sm text-gray-600">Pending</div>
        </div>
        <div className="bg-white rounded-lg shadow-sm p-4 text-center">
          <div className="text-2xl font-bold text-red-600">{stats.cancelled}</div>
          <div className="text-sm text-gray-600">Cancelled</div>
        </div>
      </div>

      {/* Filter Tabs */}
      <div className="flex flex-wrap gap-2 mb-6">
        <button
          onClick={() => setFilter('all')}
          className={`px-4 py-2 rounded-lg transition-colors ${
            filter === 'all'
              ? 'bg-primary-600 text-white'
              : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
          }`}
        >
          All Orders ({stats.total})
        </button>
        <button
          onClick={() => setFilter('pending')}
          className={`px-4 py-2 rounded-lg transition-colors ${
            filter === 'pending'
              ? 'bg-primary-600 text-white'
              : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
          }`}
        >
          Pending ({stats.pending})
        </button>
        <button
          onClick={() => setFilter('processing')}
          className={`px-4 py-2 rounded-lg transition-colors ${
            filter === 'processing'
              ? 'bg-primary-600 text-white'
              : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
          }`}
        >
          Processing
        </button>
        <button
          onClick={() => setFilter('shipped')}
          className={`px-4 py-2 rounded-lg transition-colors ${
            filter === 'shipped'
              ? 'bg-primary-600 text-white'
              : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
          }`}
        >
          Shipped
        </button>
        <button
          onClick={() => setFilter('delivered')}
          className={`px-4 py-2 rounded-lg transition-colors ${
            filter === 'delivered'
              ? 'bg-primary-600 text-white'
              : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
          }`}
        >
          Delivered ({stats.delivered})
        </button>
        <button
          onClick={() => setFilter('cancelled')}
          className={`px-4 py-2 rounded-lg transition-colors ${
            filter === 'cancelled'
              ? 'bg-primary-600 text-white'
              : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
          }`}
        >
          Cancelled ({stats.cancelled})
        </button>
      </div>

      {filteredOrders.length === 0 ? (
        <div className="bg-white rounded-lg shadow-sm p-12 text-center">
          <div className="text-6xl mb-4">📦</div>
          <h2 className="text-xl font-semibold text-gray-900 mb-2">No orders found</h2>
          <p className="text-gray-600 mb-6">
            {filter !== 'all' ? `You have no ${filter} orders.` : 'You haven\'t placed any orders yet.'}
          </p>
          {filter === 'all' && (
            <Link to="/products" className="btn-primary inline-block">
              Start Shopping
            </Link>
          )}
        </div>
      ) : (
        <div className="space-y-4">
          {filteredOrders.map((order) => (
            <div key={order.id} className="bg-white rounded-lg shadow-sm overflow-hidden">
              <div className="p-4 border-b border-gray-200 flex flex-wrap justify-between items-center gap-4">
                <div>
                  <div className="text-sm text-gray-500">Order #{order.order_number}</div>
                  <div className="text-sm text-gray-500">
                    {new Date(order.created_at).toLocaleDateString()}
                  </div>
                </div>
                <div className="flex items-center gap-4">
                  <span className={`px-3 py-1 rounded-full text-xs font-medium ${getStatusColor(order.order_status)}`}>
                    {order.order_status.toUpperCase()}
                  </span>
                  <span className="text-lg font-bold text-primary-600">{formatCurrency(order.total)}</span>
                </div>
              </div>
              <div className="p-4 flex justify-between items-center">
                <div>
                  <span className="text-sm text-gray-600">{order.total_items || 0} items</span>
                </div>
                <div className="flex gap-3">
                  <button
                    onClick={() => handleViewDetails(order.order_number)}
                    className="text-primary-600 hover:text-primary-700 font-medium"
                  >
                    {selectedOrder === order.order_number ? 'Hide Details' : 'View Details'}
                  </button>
                  {order.order_status === 'pending' && (
                    <button
                      onClick={() => handleCancelOrder(order.order_number)}
                      className="text-red-600 hover:text-red-700 font-medium"
                    >
                      Cancel Order
                    </button>
                  )}
                </div>
              </div>

              {/* Order Details Expand */}
              {selectedOrder === order.order_number && (
                <div className="border-t border-gray-200 p-4 bg-gray-50">
                  <h3 className="font-semibold mb-3">Order Items</h3>
                  {loadingDetails[order.order_number] ? (
                    <div className="flex justify-center py-4">
                      <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-primary-600"></div>
                    </div>
                  ) : orderDetails[order.order_number] ? (
                    <div className="space-y-2">
                      {orderDetails[order.order_number].items?.map((item) => (
                        <div key={item.id} className="flex justify-between items-center py-2 border-b border-gray-200 last:border-0">
                          <div>
                            <span className="font-medium">{item.quantity}x </span>
                            <span className="text-gray-700">{item.product_name}</span>
                          </div>
                          <div className="text-right">
                            <div className="font-medium">{formatCurrency(item.product_price)} each</div>
                            <div className="text-sm text-gray-500">Subtotal: {formatCurrency(item.subtotal)}</div>
                          </div>
                        </div>
                      ))}
                      <div className="pt-3 mt-2 border-t border-gray-300">
                        <div className="flex justify-between">
                          <span className="font-semibold">Subtotal:</span>
                          <span>{formatCurrency(orderDetails[order.order_number].subtotal)}</span>
                        </div>
                        {orderDetails[order.order_number].discount_total > 0 && (
                          <div className="flex justify-between text-green-600">
                            <span>Discount:</span>
                            <span>-{formatCurrency(orderDetails[order.order_number].discount_total)}</span>
                          </div>
                        )}
                        <div className="flex justify-between font-bold mt-2">
                          <span>Total:</span>
                          <span className="text-primary-600">{formatCurrency(orderDetails[order.order_number].total)}</span>
                        </div>
                      </div>

                      {/* Shipping Address */}
                      <div className="mt-4 pt-3 border-t border-gray-200">
                        <h4 className="font-medium mb-2">Shipping Address</h4>
                        <p className="text-sm text-gray-600">{orderDetails[order.order_number].first_name} {orderDetails[order.order_number].last_name}</p>
                        <p className="text-sm text-gray-600">{orderDetails[order.order_number].address}</p>
                        <p className="text-sm text-gray-600">{orderDetails[order.order_number].city}, {orderDetails[order.order_number].state} {orderDetails[order.order_number].postal_code}</p>
                        <p className="text-sm text-gray-600">{orderDetails[order.order_number].country}</p>
                        <p className="text-sm text-gray-600 mt-1">Phone: {orderDetails[order.order_number].phone}</p>
                      </div>
                    </div>
                  ) : (
                    <p className="text-gray-500 text-sm">Failed to load order details</p>
                  )}
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Pagination */}
      {pagination.count > 12 && (
        <div className="flex justify-center gap-2 mt-8">
          <button
            onClick={() => handlePageChange(pagination.currentPage - 1)}
            disabled={pagination.currentPage === 1}
            className="btn-secondary disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Previous
          </button>
          <span className="px-4 py-2 text-gray-700">
            Page {pagination.currentPage} of {totalPages}
          </span>
          <button
            onClick={() => handlePageChange(pagination.currentPage + 1)}
            disabled={pagination.currentPage === totalPages}
            className="btn-secondary disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Next
          </button>
        </div>
      )}

      <div className="text-center text-sm text-gray-500 mt-4">
        Showing {filteredOrders.length} of {pagination.count} orders
      </div>
    </div>
  );
};

export default Orders;