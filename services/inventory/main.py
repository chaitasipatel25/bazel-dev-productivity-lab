from services.inventory.service import check_inventory


def main():
    inventory = check_inventory(" abc-123 ", 25)
    print(f"Inventory status: {inventory}")


if __name__ == "__main__":
    main()
