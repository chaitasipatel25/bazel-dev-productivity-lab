"""Order creation business logic."""

from common.catalog import calculate_total, normalize_sku


def create_order(sku: str, unit_price: float, quantity: int) -> dict:
    normalized_sku = normalize_sku(sku)
    total = calculate_total(unit_price, quantity)

    return {
        "sku": normalized_sku,
        "quantity": quantity,
        "total": total,
        "status": "CREATED",
    }

# Test affected target detection
# BEP execution experiment
