from rest_framework import serializers
from .models import Product, UnitOfMeasure, Category, Cart, CartItem, Order, OrderItem, StockMovement, ProductImage


class ProductSerializer(serializers.ModelSerializer):
    unit = serializers.PrimaryKeyRelatedField(queryset=UnitOfMeasure.objects.all(), allow_null=True, required=False)
    category = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all(), allow_null=True, required=False)

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "description",
            "price",
            "sku",
            "stock",
            "unit",
            "category",
            "is_active",
            "created_at",
            "updated_at",
        ]


class UnitOfMeasureSerializer(serializers.ModelSerializer):
    class Meta:
        model = UnitOfMeasure
        fields = ["id", "name", "symbol", "description"]


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug", "description"]


class CartItemSerializer(serializers.ModelSerializer):
    product_detail = ProductSerializer(source='product', read_only=True)

    class Meta:
        model = CartItem
        fields = ["id", "product", "product_detail", "quantity", "unit_price", "line_total", "created_at", "updated_at"]
        read_only_fields = ["line_total", "created_at", "updated_at"]


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)

    class Meta:
        model = Cart
        fields = ["id", "owner_name", "items", "created_at", "updated_at"]
        read_only_fields = ["items", "created_at", "updated_at"]


class OrderItemSerializer(serializers.ModelSerializer):
    product_detail = ProductSerializer(source='product', read_only=True)

    class Meta:
        model = OrderItem
        fields = ["id", "product", "product_detail", "quantity", "unit_price", "line_total", "created_at", "updated_at"]
        read_only_fields = ["line_total", "created_at", "updated_at"]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = ["id", "customer_name", "status", "items", "created_at", "updated_at"]
        read_only_fields = ["items", "created_at", "updated_at"]


class StockMovementSerializer(serializers.ModelSerializer):
    product_detail = ProductSerializer(source='product', read_only=True)

    class Meta:
        model = StockMovement
        fields = [
            "id",
            "product",
            "product_detail",
            "movement_type",
            "quantity",
            "reference",
            "note",
            "created_at",
        ]
        read_only_fields = ["created_at"]


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ["id", "product", "image", "alt_text", "is_primary", "sort_order", "created_at"]
        read_only_fields = ["created_at"]

