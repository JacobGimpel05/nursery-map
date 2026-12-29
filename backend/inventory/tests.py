from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import TestCase

from .models import Area, Plant, Row, Stock


class StockModelTests(TestCase):
    def setUp(self):
        self.area_1 = Area.objects.create(name="Area 1")
        self.area_2 = Area.objects.create(name="Area 2")
        self.row_1 = Row.objects.create(area=self.area_1, number=1)
        self.row_2 = Row.objects.create(area=self.area_2, number=1)
        self.azalea = Plant.objects.create(common_name="Azalea", pot_size_mm=140)
        self.lavender = Plant.objects.create(common_name="Lavender", pot_size_mm=140)

    def test_row_can_hold_multiple_plants(self):
        Stock.objects.create(row=self.row_1, plant=self.azalea, quantity=10)
        Stock.objects.create(row=self.row_1, plant=self.lavender, quantity=20)
        self.assertEqual(self.row_1.stock.count(), 2)

    def test_plant_can_be_in_multiple_areas(self):
        Stock.objects.create(row=self.row_1, plant=self.azalea, quantity=10)
        Stock.objects.create(row=self.row_2, plant=self.azalea, quantity=20)
        areas = Area.objects.filter(rows__stock__plant=self.azalea).distinct()
        self.assertCountEqual(areas, [self.area_1, self.area_2])

    def test_same_plant_cannot_be_listed_twice_in_a_row(self):
        Stock.objects.create(row=self.row_1, plant=self.azalea, quantity=10)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Stock.objects.create(row=self.row_1, plant=self.azalea, quantity=5)


class SeedDemoTests(TestCase):
    def test_creates_20_areas_and_can_be_reset(self):
        call_command("seed_demo", verbosity=0)
        call_command("seed_demo", reset=True, verbosity=0)
        self.assertEqual(Area.objects.count(), 20)
        self.assertFalse(Row.objects.filter(stock__isnull=True).exists())
