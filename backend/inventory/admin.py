from django.contrib import admin

from .models import Area, Plant, Row, Stock, StockMovement


class RowInline(admin.TabularInline):
    model = Row
    extra = 1


class StockInline(admin.TabularInline):
    model = Stock
    extra = 1
    autocomplete_fields = ["plant"]


@admin.register(Area)
class AreaAdmin(admin.ModelAdmin):
    search_fields = ["name"]
    inlines = [RowInline]


@admin.register(Row)
class RowAdmin(admin.ModelAdmin):
    list_display = ["area", "number"]
    list_display_links = ["area", "number"]
    list_filter = ["area"]
    list_select_related = ["area"]
    search_fields = ["area__name"]
    inlines = [StockInline]


@admin.register(Plant)
class PlantAdmin(admin.ModelAdmin):
    list_display = ["common_name", "botanical_name", "pot_size_mm"]
    list_filter = ["pot_size_mm"]
    search_fields = ["common_name", "botanical_name"]


@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    list_display = ["plant", "row", "quantity", "updated_at"]
    list_editable = ["quantity"]
    list_filter = ["row__area"]
    list_select_related = ["plant", "row__area"]
    search_fields = ["plant__common_name", "plant__botanical_name"]
    autocomplete_fields = ["plant", "row"]


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    """Read-only: adding a record here would not change the stock itself."""

    list_display = ["plant", "quantity", "from_row", "to_row", "moved_by", "moved_at"]
    list_select_related = ["plant", "from_row__area", "to_row__area", "moved_by"]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
