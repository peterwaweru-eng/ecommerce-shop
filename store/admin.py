from django.contrib import admin
from .models import Product, UnitOfMeasure, Category, StockMovement, ProductImage


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "sku", "category", "price", "unit", "stock", "is_active", "created_at")
    list_filter = ("is_active", "unit", "category")
    search_fields = ("name", "sku")


@admin.register(UnitOfMeasure)
class UnitOfMeasureAdmin(admin.ModelAdmin):
    list_display = ("name", "symbol", "description")
    search_fields = ("name", "symbol")


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("name",)}
    list_display = ("name", "slug")
    search_fields = ("name", "slug")


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ("product", "movement_type", "quantity", "reference", "created_at")
    list_filter = ("movement_type", "product")
    search_fields = ("reference", "note")


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ("product", "is_primary", "sort_order", "created_at")
    list_filter = ("is_primary", "product")
