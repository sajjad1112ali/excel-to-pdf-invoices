import os
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
TEMPLATE_DIR = BASE_DIR / "templates"
OUTPUT_DIR = BASE_DIR / "output"
ERRORS_FILE = OUTPUT_DIR / "errors.csv"

CSV_FILE = DATA_DIR / "sample_invoices.csv"
INVOICE_TEMPLATE = TEMPLATE_DIR / "invoice.html"

REQUIRED_FIELDS = [
    "invoice_number",
    "date",
    "year",
    "category",
    "client_name",
    "company_name",
    "address",
    "vat_number",
    "amount",
    "currency",
    "legal_mention",
]

CURRENCY_SYMBOLS = {
    "EUR": "\u20ac",
    "USD": "$",
}

CURRENCY_FORMATS = {
    "EUR": "\u20ac{:,.2f}".replace(",", "X").replace(".", ",").replace("X", ","),
    "USD": "${:,.2f}",
}

CATEGORIES = ["FR", "HorsFR"]

LOGO_PLACEHOLDER = "[LOGO]"
