from django.urls import path

from . import views

urlpatterns = [
    path("areas/", views.AreaListView.as_view(), name="area-list"),
    path("areas/<int:pk>/", views.AreaDetailView.as_view(), name="area-detail"),
    path("plants/", views.PlantListView.as_view(), name="plant-list"),
    path("stock/move/", views.StockMoveView.as_view(), name="stock-move"),
]
