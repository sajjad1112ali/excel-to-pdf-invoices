import logging
from pathlib import Path
from typing import Any

from weasyprint import HTML

from . import config
from .template_renderer import TemplateRenderer

logger = logging.getLogger(__name__)


class PDFGenerator:
    def __init__(self, output_dir: Path | None = None):
        self.output_dir = output_dir or config.OUTPUT_DIR
        self.renderer = TemplateRenderer()
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _get_output_path(self, invoice: dict[str, Any]) -> Path:
        year = invoice["year"]
        category = invoice["category"]
        subdir = self.output_dir / f"{year}_{category}"
        subdir.mkdir(parents=True, exist_ok=True)
        return subdir / f"{invoice['invoice_number']}.pdf"

    def generate(self, invoice: dict[str, Any], overwrite: bool = True) -> Path:
        output_path = self._get_output_path(invoice)

        if output_path.exists() and not overwrite:
            logger.info("Skipping existing: %s", output_path)
            return output_path

        html_content = self.renderer.render(invoice)

        HTML(string=html_content).write_pdf(output_path)
        logger.info("Generated: %s", output_path)
        return output_path

    def generate_batch(
        self,
        invoices: list[dict[str, Any]],
        overwrite: bool = True,
    ) -> tuple[list[Path], list[tuple[Any, str]]]:
        successful: list[Path] = []
        failed: list[tuple[Any, str]] = []

        for invoice in invoices:
            try:
                path = self.generate(invoice, overwrite=overwrite)
                successful.append(path)
            except Exception as e:
                invoice_num = invoice.get("invoice_number", "(unknown)")
                logger.error("Failed to generate invoice %s: %s", invoice_num, e)
                failed.append((invoice, str(e)))

        return successful, failed
