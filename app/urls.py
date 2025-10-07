from django. urls import path # type: ignore
from . import views
from .views import InventoryListView, VehicleDetailView
from .views import ContactView, ContactThanksView
app_name = 'app'

urlpatterns = [
    path('', views.base, name='index'),
    path('', views.home_view, name='home'),
    path('accounts/login/', views.login_view, name='login'),  # Updated here
    path('accounts/logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),  # ✅ This is required
    path('products/', views.products, name='products'),
    path('products/<int:products_id>/', views.details, name='details'),
    path('mycart/', views.mycart, name='mycart'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('remove-from-cart/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('increase/<int:product_id>/', views.increase_quantity, name='increase_quantity'),
    path('decrease/<int:products_id>/', views.decrease_quantity, name='decrease_quantity'),
    path('search/', views.search, name='search'),
    path('inventory/', InventoryListView.as_view(), name='inventory'),
    path('inventory/<int:pk>/', VehicleDetailView.as_view(), name='vehicle_detail'),
    path('contact/', ContactView.as_view(), name='contact'),
    path('contact/thanks/', ContactThanksView.as_view(), name='contact_thanks'),
    path('checkout/', views.checkout, name='checkout'),
    path('order-confirmation/', views.order_confirmation, name='order_confirmation'),
]
