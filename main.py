from sell import sell_medicine
from purchase import purchase_medicine
import os

def load_inventory(filename):
    medicines = []
    if not os.path.exists(filename):
        with open(filename, "w") as f:
            pass
        return medicines

    with open(filename, "r") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            name, brand, qty, rt, rs, ts = line.split(",")
            medicines.append(
                {
                    "name": name,
                    "brand": brand,
                    "quantity": int(qty),
                    "rate_tablet": float(rt),
                    "rate_strip": float(rs),
                    "tablets_strip": int(ts),
                }
            )
    return medicines

def save_inventory(filename, medicines):
    with open(filename, "w") as f:
        for m in medicines:
            f.write(f"{m['name']},{m['brand']},{m['quantity']},{m['rate_tablet']},{m['rate_strip']},{m['tablets_strip']}\n")

def display(medicines):
    if not medicines:
        print("[INFO] Inventory is empty.")
        return
    print("\n{:<25} {:<20} {:>10}".format("Medicine", "Brand", "Stock (tabs)"))
    print("-" * 58)
    for m in medicines:
        print("{:<25} {:<20} {:>10}".format(m["name"], m["brand"], m["quantity"]))

def main():
    medicines = load_inventory("inventory.txt")

    while True:
        print("\n1. View Inventory\n2. Sell\n3. Purchase / Restock\n4. Exit")
        ch = input("Choice: ").strip()

        if ch == "1":
            display(medicines)
        elif ch == "2":
            sell_medicine(medicines, save_inventory)
        elif ch == "3":
            purchase_medicine(medicines, save_inventory)
        elif ch == "4":
            print("Goodbye.")
            break
        else:
            print("[ERROR] Invalid choice. Enter 1-4.")

if __name__ == "__main__":
    main()