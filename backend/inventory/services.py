"""Business rules that change stock."""

from django.db import transaction

from .models import Row, Stock, StockMovement


class StockMoveError(Exception):
    """The move isn't possible. The message is safe to show to staff."""


@transaction.atomic
def move_stock(*, plant, from_row, to_row, quantity, user=None):
    """Move a quantity of one plant between rows and record it.

    Either every change is saved or none of them are.
    """
    if quantity < 1:
        raise StockMoveError("Quantity must be at least 1.")
    if from_row == to_row:
        raise StockMoveError("Choose two different rows.")

    # On PostgreSQL this makes simultaneous moves on these rows wait their turn.
    # Locking in id order stops two moves from blocking each other forever.
    list(
        Row.objects.select_for_update()
        .filter(pk__in=[from_row.pk, to_row.pk])
        .order_by("pk")
    )

    source = Stock.objects.filter(row=from_row, plant=plant).first()
    available = source.quantity if source else 0
    if quantity > available:
        raise StockMoveError(f"Only {available} available in {from_row}.")

    if quantity == available:
        source.delete()
    else:
        source.quantity -= quantity
        source.save()

    destination, _ = Stock.objects.get_or_create(row=to_row, plant=plant)
    destination.quantity += quantity
    destination.save()

    return StockMovement.objects.create(
        plant=plant,
        from_row=from_row,
        to_row=to_row,
        quantity=quantity,
        moved_by=user,
    )
