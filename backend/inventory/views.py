from django.db.models import Count, Max, Prefetch, Sum
from django.db.models.functions import Coalesce
from rest_framework import filters, generics, serializers
from rest_framework.permissions import IsAuthenticated

from .models import Area, Plant, Stock
from .serializers import (
    AreaDetailSerializer,
    AreaListSerializer,
    PlantSearchSerializer,
    StockMoveSerializer,
)
from .services import StockMoveError, move_stock


class AreaListView(generics.ListAPIView):
    """Every area with its map shape and totals."""

    serializer_class = AreaListSerializer
    queryset = Area.objects.annotate(
        row_count=Count("rows", distinct=True),
        plant_count=Count("rows__stock__plant", distinct=True),
        total_quantity=Coalesce(Sum("rows__stock__quantity"), 0),
        last_updated=Max("rows__stock__updated_at"),
    ).order_by("id")


class AreaDetailView(generics.RetrieveAPIView):
    """One area with its rows and the plants in each row."""

    serializer_class = AreaDetailSerializer
    queryset = Area.objects.prefetch_related(
        Prefetch("rows__stock", queryset=Stock.objects.select_related("plant"))
    )


class PlantListView(generics.ListAPIView):
    """Plants and where they are. Add ?search=azalea to filter."""

    serializer_class = PlantSearchSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["common_name", "botanical_name"]
    queryset = Plant.objects.prefetch_related(
        Prefetch("stock", queryset=Stock.objects.select_related("row__area"))
    )


class StockMoveView(generics.CreateAPIView):
    """Move a plant from one row to another. Staff must be logged in."""

    serializer_class = StockMoveSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        try:
            serializer.instance = move_stock(
                **serializer.validated_data, user=self.request.user
            )
        except StockMoveError as error:
            raise serializers.ValidationError({"detail": str(error)}) from error
