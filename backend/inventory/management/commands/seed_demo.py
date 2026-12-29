"""Fills the database with made-up nursery data.

python manage.py seed_demo           add the data to an empty database
python manage.py seed_demo --reset   delete ALL inventory data, then add it again
"""

import random

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from inventory.models import Area, Plant, Row, Stock, StockMovement

AREA_COUNT = 20
AREAS_PER_LINE = 5

PLANTS = [
    ("Azalea", "Rhododendron indicum"),
    ("Bird of Paradise", "Strelitzia reginae"),
    ("Blue Flax Lily", "Dianella caerulea"),
    ("Bottlebrush", "Callistemon viminalis"),
    ("Camellia", "Camellia sasanqua"),
    ("Coastal Rosemary", "Westringia fruticosa"),
    ("Cordyline", "Cordyline fruticosa"),
    ("Gardenia", "Gardenia jasminoides"),
    ("Hibiscus", "Hibiscus rosa-sinensis"),
    ("Kangaroo Paw", "Anigozanthos flavidus"),
    ("Lavender", "Lavandula dentata"),
    ("Lilly Pilly", "Syzygium australe"),
    ("Mat Rush", "Lomandra longifolia"),
    ("Murraya", "Murraya paniculata"),
    ("Star Jasmine", "Trachelospermum jasminoides"),
]
POT_SIZES_MM = [140, 200]


def map_points(index):
    """Lay the areas out in a grid that fits an SVG viewBox of 0 0 1000 800."""
    x = (index % AREAS_PER_LINE) * 200 + 10
    y = (index // AREAS_PER_LINE) * 200 + 10
    size = 180
    return f"{x},{y} {x + size},{y} {x + size},{y + size} {x},{y + size}"


class Command(BaseCommand):
    help = "Fill the database with made-up nursery data."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Delete ALL existing inventory data first.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options["reset"]:
            for model in (StockMovement, Stock, Row, Area, Plant):
                model.objects.all().delete()
        elif Area.objects.exists() or Plant.objects.exists():
            raise CommandError("Data already exists. Use --reset to replace it.")

        rng = random.Random(42)  # Same dummy data every time.

        plants = [
            Plant.objects.create(
                common_name=common, botanical_name=botanical, pot_size_mm=size
            )
            for common, botanical in PLANTS
            for size in POT_SIZES_MM
        ]

        for index in range(AREA_COUNT):
            area = Area.objects.create(
                name=f"Area {index + 1}", map_points=map_points(index)
            )
            for number in range(1, rng.randint(4, 8) + 1):
                row = Row.objects.create(area=area, number=number)
                for plant in rng.sample(plants, rng.randint(1, 4)):
                    Stock.objects.create(
                        row=row, plant=plant, quantity=rng.randint(10, 250)
                    )

        self.stdout.write(
            self.style.SUCCESS(
                f"Created {Area.objects.count()} areas, {Row.objects.count()} rows, "
                f"{Plant.objects.count()} plants and {Stock.objects.count()} stock records."
            )
        )
