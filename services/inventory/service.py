"""Inventory management business logic."""

from common.catalog import normalize_sku


def check_inventory(sku: str, available_quantity: int) -> dict:
    normalized_sku = normalize_sku(sku)

    if available_quantity < 0:
        raise ValueError("Inventory cannot be negative")

    return {
        "sku": normalized_sku,
        "available": available_quantity,
        "status": (
            "IN_STOCK" if available_quantity > 0 else "OUT_OF_STOCK"
        ),
    }
