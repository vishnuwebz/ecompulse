from django.urls import path
from . import views

urlpatterns = [
    # Category endpoints
    path('categories/', views.CategoryListCreateView.as_view(), name='category-list'),
    path('categories/<slug:slug>/', views.CategoryDetailView.as_view(), name='category-detail'),

    # Product endpoints
    path('', views.ProductListCreateView.as_view(), name='product-list'),
    path('featured/', views.featured_products, name='featured-products'),
    path('search/', views.search_products, name='search-products'),
    path('<slug:slug>/', views.ProductDetailView.as_view(), name='product-detail'),
]