from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Area(models.Model):
    """A grow area, drawn as one clickable shape on the map."""

    name = models.CharField(max_length=100, unique=True)
    map_points = models.TextField(
        blank=True,
        help_text='SVG polygon points, e.g. "0,0 180,0 180,160 0,160"',
    )

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.name


class Row(models.Model):
    """A numbered row inside a grow area."""

    area = models.ForeignKey(Area, on_delete=models.CASCADE, related_name="rows")
    number = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    class Meta:
        ordering = ["area_id", "number"]
        constraints = [
            models.UniqueConstraint(
                fields=["area", "number"], name="unique_row_number_per_area"
            )
        ]

    def __str__(self):
        return f"{self.area} - Row {self.number}"


class Plant(models.Model):
    """A plant the nursery grows, in one pot size."""

    common_name = models.CharField(max_length=100)
    botanical_name = models.CharField(max_length=150, blank=True)
    pot_size_mm = models.PositiveIntegerField("pot size (mm)")

    class Meta:
        ordering = ["common_name", "pot_size_mm"]
        constraints = [
            models.UniqueConstraint(
                fields=["common_name", "pot_size_mm"], name="unique_plant_and_pot_size"
            )
        ]

    def __str__(self):
        return f"{self.common_name} ({self.pot_size_mm}mm)"


class Stock(models.Model):
    """How many of one plant are in one row."""

    row = models.ForeignKey(Row, on_delete=models.CASCADE, related_name="stock")
    plant = models.ForeignKey(Plant, on_delete=models.PROTECT, related_name="stock")
    quantity = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField("last updated", auto_now=True)

    class Meta:
        ordering = ["row", "plant"]
        verbose_name_plural = "stock"
        constraints = [
            models.UniqueConstraint(
                fields=["row", "plant"], name="unique_plant_per_row"
            )
        ]

    def __str__(self):
        return f"{self.quantity} x {self.plant} in {self.row}"


class StockMovement(models.Model):
    """History of a plant being moved from one row to another."""

    plant = models.ForeignKey(
        Plant, on_delete=models.PROTECT, related_name="movements"
    )
    from_row = models.ForeignKey(
        Row, on_delete=models.PROTECT, related_name="movements_out"
    )
    to_row = models.ForeignKey(
        Row, on_delete=models.PROTECT, related_name="movements_in"
    )
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    moved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    moved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-moved_at"]

    def __str__(self):
        return f"{self.quantity} x {self.plant}: {self.from_row} to {self.to_row}"


