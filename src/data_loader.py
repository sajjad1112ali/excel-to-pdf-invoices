import csv
import logging
from pathlib import Path
from typing import Any

from . import config

logger = logging.getLogger(__name__)


class ValidationError:
    def __init__(self, row: int, invoice_number: str, field: str, message: str):
        self.row = row
        self.invoice_number = invoice_number
        self.field = field
        self.message = message

    def to_dict(self) -> dict[str, Any]:
        return {
            "invoice_number": self.invoice_number,
            "row": self.row,
            "field": self.field,
            "error": self.message,
        }


class DataLoader:
    def __init__(self, csv_path: Path | None = None):
        self.csv_path = csv_path or config.CSV_FILE
        self.errors: list[ValidationError] = []

    def load(self) -> list[dict[str, Any]]:
        if not self.csv_path.exists():
            raise FileNotFoundError(f"CSV file not found: {self.csv_path}")

        invoices = []
        with open(self.csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row_num, row in enumerate(reader, start=2):
                invoice = self._normalize_row(row)
                errors = self._validate(row_num, invoice)
                if errors:
                    self.errors.extend(errors)
                    continue
                invoices.append(invoice)

        logger.info("Loaded %d invoices from %s", len(invoices), self.csv_path)
        return invoices

    def _normalize_row(self, row: dict[str, str]) -> dict[str, Any]:
        return {
            "invoice_number": row.get("invoice_number", "").strip(),
            "date": row.get("date", "").strip(),
            "year": row.get("year", "").strip(),
            "category": row.get("category", "").strip(),
            "client_name": row.get("client_name", "").strip(),
            "company_name": row.get("company_name", "").strip(),
            "address": row.get("address", "").strip(),
            "vat_number": row.get("vat_number", "").strip(),
            "amount": row.get("amount", "").strip(),
            "currency": row.get("currency", "").strip().upper(),
            "legal_mention": row.get("legal_mention", "").strip(),
        }

    def _validate(self, row_num: int, invoice: dict[str, Any]) -> list[ValidationError]:
        errors = []
        invoice_num = invoice["invoice_number"] or "(unknown)"

        for field in config.REQUIRED_FIELDS:
            value = invoice.get(field)
            if not value:
                errors.append(
                    ValidationError(
                        row=row_num,
                        invoice_number=invoice_num,
                        field=field,
                        message=f"Missing required field: {field}",
                    )
                )

        if invoice["currency"] not in config.CURRENCY_SYMBOLS:
            errors.append(
                ValidationError(
                    row=row_num,
                    invoice_number=invoice_num,
                    field="currency",
                    message=f"Unsupported currency: {invoice['currency']} (expected EUR or USD)",
                )
            )

        if invoice["category"] not in config.CATEGORIES:
            errors.append(
                ValidationError(
                    row=row_num,
                    invoice_number=invoice_num,
                    field="category",
                    message=f"Invalid category: {invoice['category']} (expected FR or HorsFR)",
                )
            )

        try:
            float(invoice["amount"])
        except (ValueError, TypeError):
            errors.append(
                ValidationError(
                    row=row_num,
                    invoice_number=invoice_num,
                    field="amount",
                    message=f"Invalid amount: {invoice['amount']}",
                )
            )

        return errors

    def write_errors(self, output_path: Path | None = None) -> None:
        path = output_path or config.ERRORS_FILE
        if not self.errors:
            if path.exists():
                path.unlink()
            logger.info("No validation errors found.")
            return

        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f, fieldnames=["invoice_number", "row", "field", "error"]
            )
            writer.writeheader()
            writer.writerows([e.to_dict() for e in self.errors])
        logger.warning("Wrote %d validation errors to %s", len(self.errors), path)
