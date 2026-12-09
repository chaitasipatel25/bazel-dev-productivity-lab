from services.orders.service import create_order


def main():
    order = create_order(" abc-123 ", 10.50, 3)
    print(f"Order created: {order}")


if __name__ == "__main__":
    main()
