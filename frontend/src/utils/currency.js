/**
 * Format Indian Rupee amount
 * @param {number} amount - Amount in rupees
 * @returns {string} Formatted amount with ₹ symbol
 */
export const formatINR = (amount) => {
  const num = parseFloat(amount);
  if (isNaN(num)) return '₹0.00';

  // Format with Indian number system (lakhs, crores)
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(num);
};

/**
 * Format amount without currency symbol
 * @param {number} amount - Amount in rupees
 * @returns {string} Formatted amount
 */
export const formatNumber = (amount) => {
  const num = parseFloat(amount);
  if (isNaN(num)) return '0.00';

  return new Intl.NumberFormat('en-IN', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(num);
};

/**
 * Convert rupees to paise for RazorPay
 * @param {number} amount - Amount in rupees
 * @returns {number} Amount in paise
 */
export const toPaise = (amount) => {
  return Math.round(parseFloat(amount) * 100);
};

/**
 * Convert paise to rupees
 * @param {number} paise - Amount in paise
 * @returns {number} Amount in rupees
 */
export const toRupees = (paise) => {
  return paise / 100;
};

/**
 * Get currency symbol
 * @returns {string} INR symbol
 */
export const getCurrencySymbol = () => '₹';