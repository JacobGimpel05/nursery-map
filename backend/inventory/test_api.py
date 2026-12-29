from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase

from .models import Area, Plant, Row, Stock, StockMovement


class ApiTests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("staff", password="test-only")
        self.area_1 = Area.objects.create(name="Area 1")
        self.area_2 = Area.objects.create(name="Area 2")
        self.row_1 = Row.objects.create(area=self.area_1, number=1)
        self.row_2 = Row.objects.create(area=self.area_2, number=1)
        self.azalea = Plant.objects.create(common_name="Azalea", pot_size_mm=140)
        self.lavender = Plant.objects.create(common_name="Lavender", pot_size_mm=140)
        Stock.objects.create(row=self.row_1, plant=self.azalea, quantity=100)
        Stock.objects.create(row=self.row_1, plant=self.lavender, quantity=50)

    def move(self, **changes):
        data = {
            "plant": self.azalea.pk,
            "from_row": self.row_1.pk,
            "to_row": self.row_2.pk,
            "quantity": 30,
            **changes,
        }
        return self.client.post(reverse("stock-move"), data, format="json")

    def quantity(self, row):
        stock = Stock.objects.filter(row=row, plant=self.azalea).first()
        return stock.quantity if stock else None

    def test_area_list_has_correct_totals(self):
        areas = self.client.get(reverse("area-list")).json()
        self.assertEqual(areas[0]["row_count"], 1)
        self.assertEqual(areas[0]["plant_count"], 2)
        self.assertEqual(areas[0]["total_quantity"], 150)
        self.assertEqual(areas[1]["total_quantity"], 0)

    def test_area_detail_lists_plants_by_row(self):
        area = self.client.get(reverse("area-detail", args=[self.area_1.pk])).json()
        names = [stock["plant"]["common_name"] for stock in area["rows"][0]["stock"]]
        self.assertCountEqual(names, ["Azalea", "Lavender"])

    def test_plant_search_shows_locations(self):
        plants = self.client.get(reverse("plant-list"), {"search": "azal"}).json()
        self.assertEqual(len(plants), 1)
        self.assertEqual(plants[0]["locations"][0]["area_name"], "Area 1")

    def test_move_needs_login(self):
        self.assertEqual(self.move().status_code, 403)
        self.assertEqual(self.quantity(self.row_1), 100)

    def test_move_updates_both_rows_and_history(self):
        self.client.force_authenticate(self.user)
        self.assertEqual(self.move().status_code, 201)
        self.assertEqual(self.quantity(self.row_1), 70)
        self.assertEqual(self.quantity(self.row_2), 30)
        self.assertEqual(StockMovement.objects.get().moved_by, self.user)

    def test_moving_everything_removes_plant_from_old_row(self):
        self.client.force_authenticate(self.user)
        self.move(quantity=100)
        self.assertIsNone(self.quantity(self.row_1))
        self.assertEqual(self.quantity(self.row_2), 100)

    def test_invalid_moves_change_nothing(self):
        self.client.force_authenticate(self.user)
        for changes in (
            {"quantity": 101},
            {"quantity": 0},
            {"quantity": -5},
            {"to_row": self.row_1.pk},
            {"to_row": 9999},
        ):
            with self.subTest(changes):
                self.assertEqual(self.move(**changes).status_code, 400)
        self.assertEqual(self.quantity(self.row_1), 100)
        self.assertFalse(StockMovement.objects.exists())
