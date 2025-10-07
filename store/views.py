from rest_framework import viewsets, filters, status, permissions
from django.views.generic import ListView, DetailView
from django.views.generic.base import TemplateView
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Product, UnitOfMeasure, Category, Cart, CartItem, Order, OrderItem, StockMovement, ProductImage
from .serializers import (
    ProductSerializer,
    UnitOfMeasureSerializer,
    CategorySerializer,
    CartSerializer,
    CartItemSerializer,
    OrderSerializer,
    OrderItemSerializer,
    StockMovementSerializer,
    ProductImageSerializer,
)


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all().order_by("-created_at")
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filterset_fields = {
        'category': ['exact'],
        'unit': ['exact'],
        'is_active': ['exact'],
        'price': ['gte', 'lte'],
        'created_at': ['date', 'date__gte', 'date__lte'],
    }
    search_fields = ['name', 'description', 'sku']
    ordering_fields = ['created_at', 'price', 'name', 'stock']


class UnitOfMeasureViewSet(viewsets.ModelViewSet):
    queryset = UnitOfMeasure.objects.all().order_by("name")
    serializer_class = UnitOfMeasureSerializer
    permission_classes = [permissions.IsAdminUser]


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all().order_by("name")
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAdminUser]


class CartViewSet(viewsets.ModelViewSet):
    serializer_class = CartSerializer
    permission_classes = [permissions.AllowAny]  # Allow anonymous access

    def get_queryset(self):
        if self.request.user.is_authenticated:
            return Cart.objects.filter(user=self.request.user).order_by("-created_at")
        # For anonymous users, allow access to all carts (they'll be filtered by ID)
        return Cart.objects.all().order_by("-created_at")

    def perform_create(self, serializer):
        if self.request.user.is_authenticated:
            serializer.save(user=self.request.user)
        else:
            serializer.save(user=None)  # Anonymous cart

    def get_object(self):
        """Override to handle anonymous cart access"""
        if self.request.user.is_authenticated:
            return super().get_object()
        else:
            # For anonymous users, get cart by ID without user filtering
            cart_id = self.kwargs.get('pk')
            try:
                return Cart.objects.get(id=cart_id, user=None)
            except Cart.DoesNotExist:
                from rest_framework.exceptions import NotFound
                raise NotFound("Cart not found")

    @action(detail=True, methods=['post'])
    def add_item(self, request, pk=None):
        cart = self.get_object()
        product_id = request.data.get('product')
        quantity = int(request.data.get('quantity', 1))
        if not product_id:
            return Response({"detail": "product is required"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            product = Product.objects.get(pk=product_id)
        except Product.DoesNotExist:
            return Response({"detail": "product not found"}, status=status.HTTP_404_NOT_FOUND)
        item, created = CartItem.objects.get_or_create(
            cart=cart, product=product,
            defaults={"quantity": quantity, "unit_price": product.price}
        )
        if not created:
            item.quantity += quantity
        item.unit_price = product.price
        item.save()
        return Response(CartSerializer(cart).data)

    @action(detail=True, methods=['post'])
    def remove_item(self, request, pk=None):
        cart = self.get_object()
        product_id = request.data.get('product')
        try:
            item = CartItem.objects.get(cart=cart, product_id=product_id)
        except CartItem.DoesNotExist:
            return Response({"detail": "item not in cart"}, status=status.HTTP_404_NOT_FOUND)
        item.delete()
        return Response(CartSerializer(cart).data)

    @action(detail=True, methods=['post'])
    def checkout(self, request, pk=None):
        # Require authentication for checkout
        if not request.user.is_authenticated:
            return Response(
                {"detail": "Authentication required for checkout. Please log in or register."}, 
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        cart = self.get_object()
        if not cart.items.exists():
            return Response({"detail": "cart is empty"}, status=status.HTTP_400_BAD_REQUEST)
        
        # Get default shipping address for the user
        shipping_address = request.user.addresses.filter(address_type='shipping', is_default=True).first()
        
        order = Order.objects.create(
            user=request.user,
            customer_name=cart.owner_name or f"{request.user.first_name} {request.user.last_name}".strip(),
            shipping_address=shipping_address
        )
        
        for item in cart.items.select_related('product'):
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                unit_price=item.unit_price,
            )
        cart.items.all().delete()
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def set_item(self, request, pk=None):
        cart = self.get_object()
        product_id = request.data.get('product')
        quantity = int(request.data.get('quantity', 1))
        if not product_id:
            return Response({"detail": "product is required"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            product = Product.objects.get(pk=product_id)
        except Product.DoesNotExist:
            return Response({"detail": "product not found"}, status=status.HTTP_404_NOT_FOUND)
        if quantity <= 0:
            CartItem.objects.filter(cart=cart, product=product).delete()
            return Response(CartSerializer(cart).data)
        item, _ = CartItem.objects.get_or_create(
            cart=cart, product=product,
            defaults={"quantity": quantity, "unit_price": product.price}
        )
        item.quantity = quantity
        item.unit_price = product.price
        item.save()
        return Response(CartSerializer(cart).data)

    @action(detail=False, methods=['post'])
    def store_cart_session(self, request):
        """Store cart ID in session for anonymous users"""
        cart_id = request.data.get('cart_id')
        if cart_id:
            request.session['anonymous_cart_id'] = cart_id
            return Response({"detail": "Cart ID stored in session"})
        return Response({"detail": "No cart ID provided"}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def get_anonymous_cart(self, request):
        """Get cart by ID for anonymous users"""
        cart_id = request.GET.get('cart_id')
        if not cart_id:
            return Response({"detail": "Cart ID required"}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            cart = Cart.objects.get(id=cart_id, user=None)
            return Response(CartSerializer(cart).data)
        except Cart.DoesNotExist:
            return Response({"detail": "Cart not found"}, status=status.HTTP_404_NOT_FOUND)


class CartItemViewSet(viewsets.ModelViewSet):
    queryset = CartItem.objects.select_related('cart', 'product').all().order_by("-created_at")
    serializer_class = CartItemSerializer
    permission_classes = [permissions.AllowAny]


class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.is_authenticated:
            return Order.objects.filter(user=self.request.user).order_by("-created_at")
        return Order.objects.none()

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class OrderItemViewSet(viewsets.ModelViewSet):
    queryset = OrderItem.objects.select_related('order', 'product').all().order_by("-created_at")
    serializer_class = OrderItemSerializer
    permission_classes = [permissions.IsAuthenticated]


class StockMovementViewSet(viewsets.ModelViewSet):
    queryset = StockMovement.objects.select_related('product').all()
    serializer_class = StockMovementSerializer
    permission_classes = [permissions.IsAdminUser]

    def perform_create(self, serializer):
        movement = serializer.save()
        if movement.movement_type == StockMovement.MOVEMENT_IN:
            movement.product.stock = (movement.product.stock or 0) + movement.quantity
        else:
            if movement.product.stock < movement.quantity:
                # revert save by raising and let DRF handle transaction rollback if enabled
                raise ValueError("Insufficient stock for OUT movement")
            movement.product.stock = movement.product.stock - movement.quantity
        movement.product.save()


class ProductImageViewSet(viewsets.ModelViewSet):
    queryset = ProductImage.objects.select_related('product').all()
    serializer_class = ProductImageSerializer
    permission_classes = [permissions.IsAdminUser]


class ProductListPage(ListView):
    model = Product
    template_name = 'store/product_list.html'
    context_object_name = 'products'
    paginate_by = 20

    def get_queryset(self):
        qs = super().get_queryset().order_by('name')
        category_id = self.request.GET.get('category')
        search = self.request.GET.get('q')
        if category_id:
            qs = qs.filter(category_id=category_id)
        if search:
            qs = qs.filter(name__icontains=search)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['categories'] = Category.objects.all().order_by('name')
        ctx['current_category'] = self.request.GET.get('category') or ''
        ctx['q'] = self.request.GET.get('q') or ''
        return ctx


class ProductDetailPage(DetailView):
    model = Product
    template_name = 'store/product_detail.html'
    context_object_name = 'product'


from django.contrib.auth.mixins import LoginRequiredMixin

class CartPage(TemplateView):
    template_name = 'store/cart.html'


class CheckoutSuccessPage(TemplateView):
    template_name = 'store/checkout_success.html'
