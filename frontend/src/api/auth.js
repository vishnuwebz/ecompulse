import api from './config';

export const authAPI = {
  register: (userData) => api.post('/auth/registration/', userData),
  login: (credentials) => api.post('/auth/login/', credentials),
  logout: () => api.post('/auth/logout/'),
  getUser: () => api.get('/auth/user/'),
  updateProfile: (userData) => api.put('/auth/user/', userData),
  changePassword: (passwordData) => api.post('/auth/password/change/', passwordData),
  refreshToken: (refresh) => api.post('/token/refresh/', { refresh }),
};

export const productsAPI = {
  getAll: (params = {}) => api.get('/products/', { params }),
  getFeatured: () => api.get('/products/featured/'),
  getById: (id) => api.get(`/products/${id}/`),
  getBySlug: (slug) => api.get(`/products/${slug}/`),
  search: (query) => api.get('/products/search/', { params: { q: query } }),
};

export const cartAPI = {
  getCart: () => api.get('/cart/'),
  addItem: (productId, quantity) => api.post('/cart/add/', { product_id: productId, quantity }),
  updateItem: (itemId, quantity) => api.put(`/cart/item/${itemId}/`, { quantity }),
  removeItem: (itemId) => api.delete(`/cart/remove/${itemId}/`),
  clearCart: () => api.delete('/cart/'),
  mergeCart: () => api.post('/cart/merge/'),
};

export const ordersAPI = {
  createOrder: (orderData) => api.post('/orders/checkout/', orderData),
  getOrders: (params = {}) => api.get('/orders/', { params }),
  getOrder: (orderNumber) => api.get(`/orders/${orderNumber}/`),
  cancelOrder: (orderNumber) => api.post(`/orders/${orderNumber}/cancel/`),
  createRazorPayOrder: () => api.post('/orders/create-razorpay-order/'),
  verifyPayment: (paymentData) => api.post('/orders/verify-payment/', paymentData),
};