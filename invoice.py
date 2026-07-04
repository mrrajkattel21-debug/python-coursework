import os
import datetime

INVOICE_DIR = "invoices"

def ensure_invoice_dir():
    if not os.path.exists(INVOICE_DIR):
        os.makedirs(INVOICE_DIR)

def unique_filename(prefix):
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(INVOICE_DIR, f"{prefix}_{ts}.txt")