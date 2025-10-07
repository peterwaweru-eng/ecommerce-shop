from django.core.management.base import BaseCommand
from store.models import Product, ProductImage
from django.core.files import File
import os


class Command(BaseCommand):
    help = "Assign images to products"

    def handle(self, *args, **options):
        # Image mapping for products
        image_mapping = {
            'maize': 'maize.jpg',
            'Premium Maize': 'maize.jpg',
            'Yellow Maize': 'maize.jpg',
            'Maize Flour': 'maize.jpg',
            'rice': 'rice.jpg',
            'Organic Rice': 'rice.jpg',
            'Rice Flour': 'rice.jpg',
            'beans': 'beans.jpg',
            'Red Beans': 'beans.jpg',
            'Green Grams': 'beans.jpg',
            'Cowpeas': 'beans.jpg',
            'wheat': 'wheat.jpg',
            'Whole Wheat Flour': 'wheat.jpg',
            'All-Purpose Flour': 'wheat.jpg',
            'sorghum': 'sorghum.jpg',
            'Sorghum': 'sorghum.jpg',
            'Millet': 'sorghum.jpg',
        }

        media_dir = 'media/products/'
        
        for product in Product.objects.all():
            # Find matching image
            image_file = None
            for keyword, filename in image_mapping.items():
                if keyword.lower() in product.name.lower():
                    image_path = os.path.join(media_dir, filename)
                    if os.path.exists(image_path):
                        image_file = image_path
                        break
            
            if image_file:
                # Remove existing images for this product
                ProductImage.objects.filter(product=product).delete()
                
                # Create new product image
                with open(image_file, 'rb') as f:
                    product_image = ProductImage.objects.create(
                        product=product,
                        image=File(f, name=os.path.basename(image_file)),
                        alt_text=f"{product.name} - Quality {product.category.name if product.category else 'Product'}"
                    )
                    self.stdout.write(f"Assigned image to {product.name}")
            else:
                self.stdout.write(f"No image found for {product.name}")

        self.stdout.write(
            self.style.SUCCESS("Successfully assigned images to products")
        )
