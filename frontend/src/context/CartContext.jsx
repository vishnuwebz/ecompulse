import React, { createContext, useState, useContext, useEffect } from 'react';
import { cartAPI } from '../api/auth';
import toast from 'react-hot-toast';

const CartContext = createContext(null);

export const useCart = () => {
  const context = useContext(CartContext);
  if (!context) {
    throw new Error('useCart must be used within a CartProvider');
  }
  return context;
};

// Helper to convert string to number
const toNumber = (value) => {
  const num = parseFloat(value);
  return isNaN(num) ? 0 : num;
};

export const CartProvider = ({ children }) => {
  const [cart, setCart] = useState({
    items: [],
    total_items: 0,
    subtotal: 0,
    total: 0,
    discount_total: 0
  });
  const [loading, setLoading] = useState(true);
  const [updatingItem, setUpdatingItem] = useState(null);

  useEffect(() => {
    fetchCart();
  }, []);

  const fetchCart = async () => {
    try {
      const response = await cartAPI.getCart();
      const data = response.data;
      setCart({
        ...data,
        total_items: toNumber(data?.total_items),
        subtotal: toNumber(data?.subtotal),
        total: toNumber(data?.total),
        discount_total: toNumber(data?.discount_total),
        items: (data?.items || []).map(item => ({
          ...item,
          quantity: toNumber(item?.quantity),
          unit_price: toNumber(item?.unit_price),
          subtotal: toNumber(item?.subtotal),
          total: toNumber(item?.total),
          discount_amount: toNumber(item?.discount_amount),
          discount_percentage: toNumber(item?.discount_percentage),
          compare_price: toNumber(item?.compare_price),
        }))
      });
    } catch (error) {
      console.error('Error fetching cart:', error);
    } finally {
      setLoading(false);
    }
  };

  const addToCart = async (productId, quantity = 1) => {
    try {
      const response = await cartAPI.addItem(productId, quantity);
      const data = response.data;
      setCart({
        ...data,
        total_items: toNumber(data?.total_items),
        subtotal: toNumber(data?.subtotal),
        total: toNumber(data?.total),
        discount_total: toNumber(data?.discount_total),
        items: (data?.items || []).map(item => ({
          ...item,
          quantity: toNumber(item?.quantity),
          unit_price: toNumber(item?.unit_price),
          subtotal: toNumber(item?.subtotal),
          total: toNumber(item?.total),
          discount_amount: toNumber(item?.discount_amount),
          discount_percentage: toNumber(item?.discount_percentage),
          compare_price: toNumber(item?.compare_price),
        }))
      });
      toast.success('Added to cart!');
      return { success: true };
    } catch (error) {
      const errorMsg = error.response?.data?.error || 'Failed to add item';
      toast.error(errorMsg);
      return { success: false, error: errorMsg };
    }
  };

  const updateQuantity = async (itemId, quantity) => {
    setUpdatingItem(itemId);
    try {
      const response = await cartAPI.updateItem(itemId, quantity);
      const data = response.data;
      setCart({
        ...data,
        total_items: toNumber(data?.total_items),
        subtotal: toNumber(data?.subtotal),
        total: toNumber(data?.total),
        discount_total: toNumber(data?.discount_total),
        items: (data?.items || []).map(item => ({
          ...item,
          quantity: toNumber(item?.quantity),
          unit_price: toNumber(item?.unit_price),
          subtotal: toNumber(item?.subtotal),
          total: toNumber(item?.total),
          discount_amount: toNumber(item?.discount_amount),
          discount_percentage: toNumber(item?.discount_percentage),
          compare_price: toNumber(item?.compare_price),
        }))
      });
      if (quantity === 0) {
        toast.success('Item removed from cart');
      }
    } catch (error) {
      const errorMsg = error.response?.data?.error || 'Failed to update quantity';
      toast.error(errorMsg);
    } finally {
      setUpdatingItem(null);
    }
  };

  const removeItem = async (itemId) => {
    setUpdatingItem(itemId);
    try {
      const response = await cartAPI.removeItem(itemId);
      const data = response.data;
      setCart({
        ...data,
        total_items: toNumber(data?.total_items),
        subtotal: toNumber(data?.subtotal),
        total: toNumber(data?.total),
        discount_total: toNumber(data?.discount_total),
        items: (data?.items || []).map(item => ({
          ...item,
          quantity: toNumber(item?.quantity),
          unit_price: toNumber(item?.unit_price),
          subtotal: toNumber(item?.subtotal),
          total: toNumber(item?.total),
          discount_amount: toNumber(item?.discount_amount),
          discount_percentage: toNumber(item?.discount_percentage),
          compare_price: toNumber(item?.compare_price),
        }))
      });
      toast.success('Item removed');
    } catch (error) {
      toast.error('Failed to remove item');
    } finally {
      setUpdatingItem(null);
    }
  };

  const clearCart = async () => {
    try {
      await cartAPI.clearCart();
      setCart({ items: [], total_items: 0, subtotal: 0, total: 0, discount_total: 0 });
      toast.success('Cart cleared');
    } catch (error) {
      toast.error('Failed to clear cart');
    }
  };

  const value = {
    cart,
    loading,
    updatingItem,
    addToCart,
    updateQuantity,
    removeItem,
    clearCart,
    refreshCart: fetchCart,
  };

  return (
    <CartContext.Provider value={value}>
      {children}
    </CartContext.Provider>
  );
};