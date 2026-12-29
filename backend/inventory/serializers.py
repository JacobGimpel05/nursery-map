"""Turn models into JSON, and check JSON sent by the frontend."""

from rest_framework import serializers

from .models import Area, Plant, Row, Stock, StockMovement


class AreaListSerializer(serializers.ModelSerializer):
    """One area on the map, with totals."""

    row_count = serializers.IntegerField()
    plant_count = serializers.IntegerField()
    total_quantity = serializers.IntegerField()
    last_updated = serializers.DateTimeField()

    class Meta:
        model = Area
        fields = [
            "id",
            "name",
            "map_points",
            "row_count",
            "plant_count",
            "total_quantity",
            "last_updated",
        ]


class PlantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plant
        fields = ["id", "common_name", "botanical_name", "pot_size_mm"]


class StockSerializer(serializers.ModelSerializer):
    plant = PlantSerializer()

    class Meta:
        model = Stock
        fields = ["id", "plant", "quantity", "updated_at"]


class RowSerializer(serializers.ModelSerializer):
    stock = StockSerializer(many=True)

    class Meta:
        model = Row
        fields = ["id", "number", "stock"]


class AreaDetailSerializer(serializers.ModelSerializer):
    """One area with everything in it, row by row."""

    rows = RowSerializer(many=True)

    class Meta:
        model = Area
        fields = ["id", "name", "map_points", "rows"]


class LocationSerializer(serializers.ModelSerializer):
    """One place a plant can be found."""

    area_id = serializers.IntegerField(source="row.area_id")
    area_name = serializers.CharField(source="row.area.name")
    row_number = serializers.IntegerField(source="row.number")

    class Meta:
        model = Stock
        fields = ["area_id", "area_name", "row_id", "row_number", "quantity"]


class PlantSearchSerializer(PlantSerializer):
    """A plant and every row it's in."""

    locations = LocationSerializer(source="stock", many=True)

    class Meta(PlantSerializer.Meta):
        fields = [*PlantSerializer.Meta.fields, "locations"]


class StockMoveSerializer(serializers.ModelSerializer):
    """A request to move stock, and the saved record that comes back."""

    from_row = serializers.PrimaryKeyRelatedField(
        queryset=Row.objects.select_related("area")
    )
    to_row = serializers.PrimaryKeyRelatedField(
        queryset=Row.objects.select_related("area")
    )

    class Meta:
        model = StockMovement
        fields = ["id", "plant", "from_row", "to_row", "quantity", "moved_at"]
