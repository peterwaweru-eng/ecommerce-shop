from django.core.management.base import BaseCommand
from store.models import UnitOfMeasure


class Command(BaseCommand):
	help = "Seed common Units of Measure for cereals and wholesale items"

	DEFAULT_UOMS = [
		{"name": "Kilogram", "symbol": "kg"},
		{"name": "Gram", "symbol": "g"},
		{"name": "Metric Tonne", "symbol": "t"},
		{"name": "Pound", "symbol": "lb"},
		{"name": "Ounce", "symbol": "oz"},
		{"name": "Bag", "symbol": "bag"},
		{"name": "Sack", "symbol": "sack"},
		{"name": "Carton", "symbol": "ctn"},
		{"name": "Crate", "symbol": "crate"},
		{"name": "Dozen", "symbol": "doz"},
		{"name": "Piece", "symbol": "pc"},
		{"name": "Bucket", "symbol": "bkt"},
	]

	def handle(self, *args, **options):
		created_count = 0
		for item in self.DEFAULT_UOMS:
			obj, created = UnitOfMeasure.objects.get_or_create(
				name=item["name"], defaults={"symbol": item.get("symbol", ""), "description": ""}
			)
			if created:
				created_count += 1
		self.stdout.write(self.style.SUCCESS(f"Seeded Units of Measure. Created: {created_count}"))
