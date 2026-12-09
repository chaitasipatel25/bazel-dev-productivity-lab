"""Shared catalog validation utilities."""


def normalize_sku(sku: str) -> str:
    """Normalize a product SKU."""
    normalized = sku.strip().upper()

    if not normalized:
        raise ValueError("SKU cannot be empty")

    return normalized


def calculate_total(unit_price: float, quantity: int) -> float:
    """Calculate an order total."""
    if unit_price < 0:
        raise ValueError("Unit price cannot be negative")

    if quantity <= 0:
        raise ValueError("Quantity must be positive")

    return round(unit_price * quantity, 2)
# Shared library change experiment
# Validate shared dependency impact
