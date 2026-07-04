from invoice import ensure_invoice_dir, unique_filename

STRIP_DISCOUNT_THRESHOLD = 2   # more than this many strips → discount applies
STRIP_DISCOUNT_RATE      = 0.05  # 5% discount


def apply_strip_discount(amount, strip_qty):
    """
    Returns (final_amount, discount_amount).
    5% discount is applied when the customer buys more than 2 strips.
    """
    if strip_qty > STRIP_DISCOUNT_THRESHOLD:
        discount = amount * STRIP_DISCOUNT_RATE
        return round(amount - discount, 2), round(discount, 2)
    return round(amount, 2), 0.0


def sell_medicine(medicines, save_inventory):
    """
    Sells either tablets or strips from `medicines` and records an invoice.

    Assumption: `medicines[i]["quantity"]` stores the number of tablets currently in stock.
    If selling strips, we convert strip count to tablets using `tablets_strip`.

    Discount: 5% off when selling more than 2 strips in one transaction.
    """
    ensure_invoice_dir()
    print("\n--- SELL ---")

    if not medicines:
        print("[ERROR] Inventory is empty. Add stock first.")
        return

    customer = input("Customer name: ").strip()

    # Pick medicine
    print("\nAvailable Medicines:")
    for i, m in enumerate(medicines):
        print(f"  {i + 1}. {m['name']} (in stock: {m['quantity']} tablets)")

    while True:
        try:
            choice = int(input("Select medicine: ")) - 1
            if 0 <= choice < len(medicines):
                med = medicines[choice]
                break
            print("[ERROR] Invalid medicine selection.")
        except ValueError:
            print("[ERROR] Please enter a valid number.")

    # Choose type
    sell_type = input("Sell as (1=Tablets, 2=Strips): ").strip()

    if sell_type == "2":
        # Selling strips
        while True:
            try:
                strip_qty = int(input("Quantity (strips): "))
                if strip_qty <= 0:
                    print("[ERROR] Quantity must be > 0.")
                    continue
                tablets_per_strip = int(med.get("tablets_strip", 1))
                sold_tablets = strip_qty * tablets_per_strip
                if sold_tablets > med["quantity"]:
                    available_strips = med["quantity"] // tablets_per_strip
                    print(f"[ERROR] Not enough stock. Available: ~{available_strips} strips.")
                    continue
                break
            except ValueError:
                print("[ERROR] Please enter a valid number.")

        med["quantity"] -= sold_tablets
        base_amount = strip_qty * med["rate_strip"]
        final_amount, discount_amount = apply_strip_discount(base_amount, strip_qty)
        sold_display = f"{strip_qty} strips"

    else:
        # Default: sell tablets
        while True:
            try:
                tablet_qty = int(input("Quantity (tablets): "))
                if tablet_qty <= 0:
                    print("[ERROR] Quantity must be > 0.")
                    continue
                if tablet_qty > med["quantity"]:
                    print(f"[ERROR] Not enough stock. Available: {med['quantity']} tablets.")
                    continue
                break
            except ValueError:
                print("[ERROR] Please enter a valid number.")

        med["quantity"] -= tablet_qty
        final_amount = round(tablet_qty * med["rate_tablet"], 2)
        discount_amount = 0.0
        sold_display = f"{tablet_qty} tablets"

    save_inventory("inventory.txt", medicines)

    fname = unique_filename("SELL")
    with open(fname, "w") as f:
        f.write(f"Customer  : {customer}\n")
        f.write(f"Medicine  : {med['name']} ({med['brand']})\n")
        f.write(f"Sold      : {sold_display}\n")
        if discount_amount > 0:
            base_amount = round(final_amount + discount_amount, 2)
            f.write(f"Subtotal  : {base_amount}\n")
            f.write(f"Discount  : -{discount_amount} (5% strip discount)\n")
        f.write(f"Total Earned: {final_amount}\n")

    # Show summary on screen
    print("\n--- SELL SUMMARY ---")
    print(f"  Medicine : {med['name']}")
    print(f"  Sold     : {sold_display}")
    if discount_amount > 0:
        print(f"  Discount : -Rs. {discount_amount} (5% for >2 strips)")
    print(f"  Total    : Rs. {final_amount}")
    print("Sell complete.")
    