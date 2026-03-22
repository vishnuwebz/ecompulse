from django.urls import path
from . import views

urlpatterns = [
    path('', views.CartView.as_view(), name='cart'),
    path('add/', views.CartAddItemView.as_view(), name='cart-add'),
    path('item/<int:item_id>/', views.CartUpdateItemView.as_view(), name='cart-update'),
    path('remove/<int:item_id>/', views.CartRemoveItemView.as_view(), name='cart-remove'),
    path('merge/', views.CartMergeView.as_view(), name='cart-merge'),
]