import logging
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader, select_autoescape

from . import config

logger = logging.getLogger(__name__)


class TemplateRenderer:
    def __init__(self, template_path: Path | None = None):
        self.template_path = template_path or config.INVOICE_TEMPLATE
        self.env = Environment(
            loader=FileSystemLoader(self.template_path.parent),
            autoescape=select_autoescape(["html", "xml"]),
            trim_blocks=True,
            lstrip_blocks=True,
        )

    def render(self, invoice: dict[str, Any]) -> str:
        if not self.template_path.exists():
            raise FileNotFoundError(
                f"Template not found: {self.template_path}"
            )

        amount = float(invoice["amount"])
        currency = invoice["currency"]
        symbol = config.CURRENCY_SYMBOLS.get(currency, "")

        if currency == "EUR":
            formatted_amount = f"{symbol}{amount:,.2f}".replace(",", " ")
        else:
            formatted_amount = f"{symbol}{amount:,.2f}"

        context = {
            "invoice_number": invoice["invoice_number"],
            "date": invoice["date"],
            "client_name": invoice["client_name"],
            "company_name": invoice["company_name"],
            "address": invoice["address"],
            "vat_number": invoice["vat_number"],
            "amount": formatted_amount,
            "amount_raw": amount,
            "currency": currency,
            "legal_mention": invoice["legal_mention"],
            "category": invoice["category"],
            "year": invoice["year"],
        }

        template = self.env.get_template(self.template_path.name)
        html = template.render(**context)
        logger.debug("Rendered HTML for invoice %s", invoice["invoice_number"])
        return html
