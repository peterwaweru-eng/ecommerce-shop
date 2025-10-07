from django.core.management.base import BaseCommand
from django.utils.text import slugify
from store.models import Category


class Command(BaseCommand):
	help = "Seed common product categories"

	DEFAULT_CATEGORIES = [
		"Cereals & Grains",
		"Legumes & Beans",
		"Flours",
		"Cooking Oils",
		"Drinks & Beverages",
		"Sugar & Sweeteners",
		"Spices & Seasonings",
		"Nuts & Seeds",
		"Dairy",
		"General Groceries",
	]

	def handle(self, *args, **options):
		created_count = 0
		for name in self.DEFAULT_CATEGORIES:
			slug = slugify(name)
			obj, created = Category.objects.get_or_create(slug=slug, defaults={"name": name})
			if created:
				created_count += 1
		self.stdout.write(self.style.SUCCESS(f"Seeded Categories. Created: {created_count}"))
