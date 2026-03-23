import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { productsAPI } from '../api/auth';
import { useCart } from '../context/CartContext';
import { formatINR } from '../utils/currency';
import ImageModal from '../components/ImageModal';
import toast from 'react-hot-toast';

const ProductDetail = () => {
  const { slug } = useParams();
  const [product, setProduct] = useState(null);
  const [loading, setLoading] = useState(true);
  const [quantity, setQuantity] = useState(1);
  const [addingToCart, setAddingToCart] = useState(false);
  const [selectedImage, setSelectedImage] = useState(0);
  const [modalOpen, setModalOpen] = useState(false);
  const { addToCart } = useCart();

  useEffect(() => {
    fetchProduct();
  }, [slug]);

  const fetchProduct = async () => {
    try {
      const response = await productsAPI.getBySlug(slug);
      setProduct(response.data);
      setSelectedImage(0); // Reset to first image when new product loads
    } catch (error) {
      console.error('Error fetching product:', error);
      toast.error('Product not found');
    } finally {
      setLoading(false);
    }
  };

  const handleAddToCart = async () => {
    setAddingToCart(true);
    const result = await addToCart(product.id, quantity);
    setAddingToCart(false);
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center min-h-[60vh]">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  if (!product) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-16 text-center">
        <h2 className="text-2xl font-bold text-gray-900 mb-2">Product not found</h2>
        <Link to="/products" className="btn-primary inline-block">Back to Shop</Link>
      </div>
    );
  }

  // Get all images - ensure we have at least one
  const allImages = product.images && product.images.length > 0
    ? product.images
    : ['https://via.placeholder.com/500x500?text=No+Image'];

  const currentImage = allImages[selectedImage];
  const discount = product.compare_price && product.compare_price > product.price
    ? Math.round(((product.compare_price - product.price) / product.compare_price) * 100)
    : 0;

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Product Images Section */}
        <div className="space-y-4">
          {/* Main Image */}
          <div className="bg-white rounded-lg shadow-sm overflow-hidden">
            <img
              src={currentImage}
              alt={product.name}
              className="w-full h-auto object-cover cursor-pointer transition-transform duration-200 hover:scale-105"
              onClick={() => setModalOpen(true)}
            />
          </div>

          {/* Thumbnail Gallery */}
          {allImages.length > 1 && (
            <div className="flex gap-2 overflow-x-auto pb-2">
              {allImages.map((img, idx) => (
                <button
                  key={idx}
                  onClick={() => setSelectedImage(idx)}
                  className={`relative flex-shrink-0 w-20 h-20 rounded-lg overflow-hidden border-2 transition-all ${
                    selectedImage === idx
                      ? 'border-primary-600 ring-2 ring-primary-200'
                      : 'border-gray-200 hover:border-gray-400'
                  }`}
                >
                  <img
                    src={img}
                    alt={`${product.name} - Image ${idx + 1}`}
                    className="w-full h-full object-cover"
                  />
                  {selectedImage === idx && (
                    <div className="absolute inset-0 bg-primary-600 bg-opacity-10"></div>
                  )}
                </button>
              ))}
            </div>
          )}

          {/* Image Counter */}
          {allImages.length > 1 && (
            <p className="text-sm text-gray-500 text-center">
              {selectedImage + 1} of {allImages.length} images • Click to enlarge
            </p>
          )}
        </div>

        {/* Product Info */}
        <div>
          <nav className="text-sm text-gray-500 mb-4">
            <Link to="/products" className="hover:text-primary-600">Products</Link>
            <span className="mx-2">/</span>
            <span className="text-gray-700">{product.category?.name || product.category_name}</span>
          </nav>

          <h1 className="text-3xl font-bold text-gray-900 mb-4">{product.name}</h1>

          <div className="flex items-center gap-3 mb-4">
            {discount > 0 && (
              <span className="text-2xl text-gray-400 line-through">{formatINR(product.compare_price)}</span>
            )}
            <span className="text-3xl font-bold text-primary-600">{formatINR(product.price)}</span>
            {discount > 0 && (
              <span className="bg-red-100 text-red-600 px-2 py-1 rounded text-sm font-semibold">
                {discount}% OFF
              </span>
            )}
          </div>

          <div className="flex items-center gap-4 mb-6">
            <div className="flex items-center gap-1">
              {[...Array(5)].map((_, i) => (
                <svg key={i} className={`w-5 h-5 ${i < Math.floor(product.rating) ? 'text-yellow-400' : 'text-gray-300'}`} fill="currentColor" viewBox="0 0 20 20">
                  <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                </svg>
              ))}
              <span className="text-gray-600 text-sm ml-2">({product.num_reviews} reviews)</span>
            </div>
            <span className={`text-sm ${product.stock > 0 ? 'text-green-600' : 'text-red-600'}`}>
              {product.stock > 0 ? `${product.stock} in stock` : 'Out of stock'}
            </span>
          </div>

          <p className="text-gray-600 mb-6 leading-relaxed">{product.description}</p>

          {product.stock > 0 && (
            <div className="flex items-center gap-4 mb-6">
              <div className="flex items-center border border-gray-300 rounded-lg">
                <button
                  onClick={() => setQuantity(Math.max(1, quantity - 1))}
                  className="px-3 py-2 hover:bg-gray-100 transition-colors"
                >
                  -
                </button>
                <span className="px-4 py-2 min-w-[50px] text-center font-medium">{quantity}</span>
                <button
                  onClick={() => setQuantity(Math.min(product.stock, quantity + 1))}
                  className="px-3 py-2 hover:bg-gray-100 transition-colors"
                >
                  +
                </button>
              </div>
              <button
                onClick={handleAddToCart}
                disabled={addingToCart}
                className="btn-primary flex-1 py-3 disabled:opacity-50"
              >
                {addingToCart ? 'Adding...' : 'Add to Cart'}
              </button>
            </div>
          )}

          <div className="border-t border-gray-200 pt-6">
            <div className="grid grid-cols-2 gap-4 text-sm">
              <div>
                <p className="text-gray-500">Category</p>
                <p className="font-medium text-gray-700">{product.category?.name || product.category_name}</p>
              </div>
              {product.sku && (
                <div>
                  <p className="text-gray-500">SKU</p>
                  <p className="font-medium text-gray-700">{product.sku}</p>
                </div>
              )}
            </div>
            <p className="text-sm text-gray-500 mt-4">
              Free shipping on orders over ₹500 • 30-day return policy
            </p>
          </div>
        </div>
      </div>

      {/* Image Modal for Full Screen View */}
      <ImageModal
        image={currentImage}
        isOpen={modalOpen}
        onClose={() => setModalOpen(false)}
      />
    </div>
  );
};

export default ProductDetail;