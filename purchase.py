from invoice import ensure_invoice_dir, unique_filename


def _collect_new_medicine_details():
    """Collects all details for a brand-new medicine entry."""
    name = input("Medicine name: ").strip()
    brand = input("Brand: ").strip()

    while True:
        try:
            rate_tablet = float(input("Rate per tablet: "))
            if rate_tablet <= 0:
                print("[ERROR] Rate must be > 0.")
                continue
            break
        except ValueError:
            print("[ERROR] Enter a valid number for rate per tablet.")

    while True:
        try:
            rate_strip = float(input("Rate per strip: "))
            if rate_strip <= 0:
                print("[ERROR] Rate must be > 0.")
                continue
            break
        except ValueError:
            print("[ERROR] Enter a valid number for rate per strip.")

    while True:
        try:
            tablets_strip = int(input("Tablets per strip: "))
            if tablets_strip <= 0:
                print("[ERROR] Tablets per strip must be > 0.")
                continue
            break
        except ValueError:
            print("[ERROR] Enter a valid integer for tablets per strip.")

    while True:
        try:
            qty = int(input("Quantity to add (tablets): "))
            if qty <= 0:
                print("[ERROR] Quantity must be > 0.")
                continue
            break
        except ValueError:
            print("[ERROR] Please enter a valid number.")

    return {
        "name": name,
        "brand": brand,
        "quantity": qty,
        "rate_tablet": rate_tablet,
        "rate_strip": rate_strip,
        "tablets_strip": tablets_strip,
    }


def purchase_medicine(medicines, save_inventory):
    """
    Purchase menu with two options:
      1. Purchase New Medicine  – adds a brand-new medicine to inventory.
      2. Restock Existing       – tops up quantity for an existing medicine.

    Invoice is saved to invoices/ directory.
    """
    ensure_invoice_dir()
    print("\n--- PURCHASE ---")
    supplier = input("Supplier name: ").strip()

    print("\n1. Purchase New Medicine")
    print("2. Restock Existing Medicine")
    while True:
        action = input("Choice: ").strip()
        if action in ("1", "2"):
            break
        print("[ERROR] Enter 1 or 2.")

    # ── Option 1: brand-new medicine ──────────────────────────────────────────
    if action == "1":
        new_med = _collect_new_medicine_details()

        # Check for duplicate name (case-insensitive)
        existing_names = [m["name"].lower() for m in medicines]
        if new_med["name"].lower() in existing_names:
            print(f"[WARNING] '{new_med['name']}' already exists in inventory.")
            confirm = input("Add anyway as a separate entry? (y/n): ").strip().lower()
            if confirm != "y":
                print("Purchase cancelled.")
                return

        medicines.append(new_med)
        amount = new_med["quantity"] * new_med["rate_tablet"]
        save_inventory("inventory.txt", medicines)

        fname = unique_filename("PURCHASE")
        with open(fname, "w") as f:
            f.write(f"Supplier: {supplier}\n")
            f.write(f"NEW MEDICINE ADDED\n")
            f.write(f"Name      : {new_med['name']}\n")
            f.write(f"Brand     : {new_med['brand']}\n")
            f.write(f"Qty Added : {new_med['quantity']} tablets\n")
            f.write(f"Rate/Tab  : {new_med['rate_tablet']}\n")
            f.write(f"Rate/Strip: {new_med['rate_strip']}\n")
            f.write(f"Tabs/Strip: {new_med['tablets_strip']}\n")
            f.write(f"Total Paid: {amount}\n")

        print(f"[SUCCESS] '{new_med['name']}' added to inventory.")

    # ── Option 2: restock existing ────────────────────────────────────────────
    else:
        if not medicines:
            print("[ERROR] Inventory is empty. Use 'Purchase New Medicine' first.")
            return

        print("\nCurrent Inventory:")
        for i, m in enumerate(medicines):
            print(f"  {i + 1}. {m['name']} ({m['brand']}) - {m['quantity']} tablets in stock")

        while True:
            try:
                choice = int(input("Select medicine to restock: ")) - 1
                if 0 <= choice < len(medicines):
                    med = medicines[choice]
                    break
                print("[ERROR] Invalid selection.")
            except ValueError:
                print("[ERROR] Please enter a valid number.")

        while True:
            try:
                qty = int(input("Quantity to add (tablets): "))
                if qty <= 0:
                    print("[ERROR] Quantity must be > 0.")
                    continue
                break
            except ValueError:
                print("[ERROR] Please enter a valid number.")

        med["quantity"] += qty
        amount = qty * med["rate_tablet"]
        save_inventory("inventory.txt", medicines)

        fname = unique_filename("RESTOCK")
        with open(fname, "w") as f:
            f.write(f"Supplier: {supplier}\n")
            f.write(f"RESTOCK\n")
            f.write(f"Medicine  : {med['name']} ({med['brand']})\n")
            f.write(f"Qty Added : +{qty} tablets\n")
            f.write(f"Total Paid: {amount}\n")

        print(f"[SUCCESS] Restocked '{med['name']}' with {qty} tablets.")