from django.core.management.base import BaseCommand
from store.models import Product, Category, UnitOfMeasure
from decimal import Decimal


class Command(BaseCommand):
    help = "Seed sample products for Destiny Store"

    def handle(self, *args, **options):
        # Get or create categories
        cereals_category, _ = Category.objects.get_or_create(
            name="Cereals & Grains",
            defaults={"slug": "cereals-grains", "description": "High-quality cereals and grains"}
        )
        
        legumes_category, _ = Category.objects.get_or_create(
            name="Legumes & Beans",
            defaults={"slug": "legumes-beans", "description": "Fresh legumes and beans"}
        )
        
        flours_category, _ = Category.objects.get_or_create(
            name="Flours",
            defaults={"slug": "flours", "description": "Various types of flour"}
        )

        # Get or create units
        kg_unit, _ = UnitOfMeasure.objects.get_or_create(
            name="Kilogram",
            defaults={"symbol": "kg", "description": "Kilogram unit"}
        )
        
        bag_unit, _ = UnitOfMeasure.objects.get_or_create(
            name="Bag",
            defaults={"symbol": "bag", "description": "Bag unit"}
        )
        
        sack_unit, _ = UnitOfMeasure.objects.get_or_create(
            name="Sack",
            defaults={"symbol": "sack", "description": "Sack unit"}
        )

        # Sample products data
        products_data = [
            {
                "name": "Premium Maize",
                "description": "High-quality white maize, perfect for ugali and other traditional dishes. Sourced from local farmers in Busia region.",
                "price": Decimal("120.00"),
                "sku": "MAIZE-001",
                "stock": 500,
                "unit": kg_unit,
                "category": cereals_category,
                "is_active": True
            },
            {
                "name": "Organic Rice",
                "description": "Premium organic rice, clean and well-processed. Ideal for daily consumption and special occasions.",
                "price": Decimal("180.00"),
                "sku": "RICE-001",
                "stock": 300,
                "unit": kg_unit,
                "category": cereals_category,
                "is_active": True
            },
            {
                "name": "Whole Wheat Flour",
                "description": "Fresh whole wheat flour, perfect for baking bread, chapati, and other wheat-based products.",
                "price": Decimal("150.00"),
                "sku": "WHEAT-001",
                "stock": 200,
                "unit": kg_unit,
                "category": flours_category,
                "is_active": True
            },
            {
                "name": "Red Beans",
                "description": "Fresh red beans, rich in protein and nutrients. Perfect for traditional Kenyan dishes.",
                "price": Decimal("200.00"),
                "sku": "BEANS-001",
                "stock": 150,
                "unit": kg_unit,
                "category": legumes_category,
                "is_active": True
            },
            {
                "name": "Yellow Maize",
                "description": "Quality yellow maize, excellent for animal feed and industrial use. Available in bulk quantities.",
                "price": Decimal("100.00"),
                "sku": "MAIZE-002",
                "stock": 1000,
                "unit": sack_unit,
                "category": cereals_category,
                "is_active": True
            },
            {
                "name": "Sorghum",
                "description": "Traditional sorghum grain, perfect for brewing traditional beer and porridge. Rich in nutrients.",
                "price": Decimal("140.00"),
                "sku": "SORGHUM-001",
                "stock": 250,
                "unit": kg_unit,
                "category": cereals_category,
                "is_active": True
            },
            {
                "name": "Green Grams",
                "description": "Fresh green grams, high in protein and fiber. Perfect for healthy meals and traditional dishes.",
                "price": Decimal("220.00"),
                "sku": "GREENGRAMS-001",
                "stock": 100,
                "unit": kg_unit,
                "category": legumes_category,
                "is_active": True
            },
            {
                "name": "All-Purpose Flour",
                "description": "Versatile all-purpose flour, suitable for various baking needs. Clean and well-packaged.",
                "price": Decimal("130.00"),
                "sku": "FLOUR-001",
                "stock": 180,
                "unit": kg_unit,
                "category": flours_category,
                "is_active": True
            },
            {
                "name": "Millet",
                "description": "Traditional millet grain, rich in minerals and vitamins. Perfect for porridge and traditional dishes.",
                "price": Decimal("160.00"),
                "sku": "MILLET-001",
                "stock": 120,
                "unit": kg_unit,
                "category": cereals_category,
                "is_active": True
            },
            {
                "name": "Cowpeas",
                "description": "Fresh cowpeas, excellent source of protein. Ideal for traditional Kenyan cuisine.",
                "price": Decimal("190.00"),
                "sku": "COWPEAS-001",
                "stock": 80,
                "unit": kg_unit,
                "category": legumes_category,
                "is_active": True
            },
            {
                "name": "Rice Flour",
                "description": "Fine rice flour, perfect for gluten-free baking and traditional rice-based dishes.",
                "price": Decimal("170.00"),
                "sku": "RICEFLOUR-001",
                "stock": 90,
                "unit": kg_unit,
                "category": flours_category,
                "is_active": True
            },
            {
                "name": "Maize Flour",
                "description": "Fine maize flour, perfect for making ugali and other maize-based dishes. Freshly milled.",
                "price": Decimal("110.00"),
                "sku": "MAIZEFLOUR-001",
                "stock": 300,
                "unit": kg_unit,
                "category": flours_category,
                "is_active": True
            }
        ]

        created_count = 0
        for product_data in products_data:
            product, created = Product.objects.get_or_create(
                sku=product_data["sku"],
                defaults=product_data
            )
            if created:
                created_count += 1
                self.stdout.write(f"Created product: {product.name}")

        self.stdout.write(
            self.style.SUCCESS(f"Successfully seeded products. Created: {created_count} new products")
        )
