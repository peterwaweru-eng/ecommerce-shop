"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from store.views import ProductListPage, ProductDetailPage, CartPage, CheckoutSuccessPage
from rest_framework.routers import DefaultRouter
from store.views import (
    ProductViewSet,
    UnitOfMeasureViewSet,
    CategoryViewSet,
    CartViewSet,
    CartItemViewSet,
    OrderViewSet,
    OrderItemViewSet,
    StockMovementViewSet,
    ProductImageViewSet,
)

router = DefaultRouter()
router.register(r'products', ProductViewSet, basename='product')
router.register(r'units', UnitOfMeasureViewSet, basename='unit')
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'carts', CartViewSet, basename='cart')
router.register(r'cart-items', CartItemViewSet, basename='cart-item')
router.register(r'orders', OrderViewSet, basename='order')
router.register(r'order-items', OrderItemViewSet, basename='order-item')
router.register(r'stock-movements', StockMovementViewSet, basename='stock-movement')
router.register(r'product-images', ProductImageViewSet, basename='product-image')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', ProductListPage.as_view(), name='home'),
    path('products/', ProductListPage.as_view(), name='products'),
    path('products/<int:pk>/', ProductDetailPage.as_view(), name='product-detail'),
    path('cart/', CartPage.as_view(), name='cart'),
    path('checkout/success/', CheckoutSuccessPage.as_view(), name='checkout-success'),
    path('about/', lambda request: __import__('django').shortcuts.render(request, 'about.html'), name='about'),
    path('orders/', include([
        path('', lambda request: __import__('django').shortcuts.render(request, 'store/orders.html'), name='orders'),
    ])),
    path('accounts/', include('accounts.urls')),
    path('api/', include(router.urls)),
    path('api/auth/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
