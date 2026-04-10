#!/usr/bin/env python3
"""
Invoice PDF Generator CLI

Usage:
    python generate.py                     # Generate all invoices
    python generate.py --limit 5           # Generate first 5 invoices
    python generate.py --year 2022         # Filter by year
    python generate.py --category FR        # Filter by category
    python generate.py --invoice 10101      # Generate single invoice
    python generate.py --dry-run            # Validate data without generating PDFs
    python generate.py --skip-existing      # Skip invoices with existing PDFs
"""

import argparse
import logging
import sys
import time
from pathlib import Path

from src import DataLoader, PDFGenerator
from src import config

root = logging.getLogger()
root.setLevel(logging.WARNING)
for h in root.handlers[:]:
    root.removeHandler(h)
sh = logging.StreamHandler()
sh.setLevel(logging.WARNING)
sh.setFormatter(logging.Formatter("%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S"))
root.addHandler(sh)

for _lib in ("fontTools", "fonttools", "weasyprint", "PIL"):
    logging.getLogger(_lib).setLevel(logging.CRITICAL)

logger = logging.getLogger("invoice_gen")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate PDF invoices from CSV data."
    )
    parser.add_argument(
        "--csv",
        type=Path,
        default=config.CSV_FILE,
        help=f"Path to invoice CSV (default: {config.CSV_FILE})",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=config.OUTPUT_DIR,
        help=f"Output directory (default: {config.OUTPUT_DIR})",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Limit number of invoices to generate",
    )
    parser.add_argument(
        "--year",
        type=str,
        default=None,
        help="Filter by year (e.g., 2022)",
    )
    parser.add_argument(
        "--category",
        type=str,
        default=None,
        choices=["FR", "HorsFR"],
        help="Filter by category (FR or HorsFR)",
    )
    parser.add_argument(
        "--invoice",
        type=str,
        default=None,
        help="Generate a specific invoice by number",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate data without generating PDFs",
    )
    parser.add_argument(
        "--skip-existing",
        action="store_true",
        help="Skip invoices with existing PDF files",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose (debug) logging",
    )
    return parser.parse_args()


def filter_invoices(
    invoices: list[dict],
    year: str | None,
    category: str | None,
    invoice_number: str | None,
    limit: int | None,
) -> list[dict]:
    filtered = invoices

    if invoice_number:
        filtered = [inv for inv in filtered if inv["invoice_number"] == invoice_number]
        if not filtered:
            logger.warning("Invoice %s not found in data.", invoice_number)

    if year:
        filtered = [inv for inv in filtered if inv["year"] == year]

    if category:
        filtered = [inv for inv in filtered if inv["category"] == category]

    if limit:
        filtered = filtered[:limit]

    return filtered


def print_summary(
    total: int,
    successful: list[Path],
    failed: list[tuple],
    skipped: int,
    elapsed: float,
) -> None:
    print("\n" + "=" * 50)
    print("  INVOICE GENERATION SUMMARY")
    print("=" * 50)
    print(f"  Total in dataset    : {total}")
    print(f"  Successful          : {len(successful)}")
    print(f"  Failed              : {len(failed)}")
    if skipped:
        print(f"  Skipped (existing)  : {skipped}")
    print(f"  Time elapsed        : {elapsed:.2f}s")
    print("=" * 50)

    if failed:
        print("\nFailed invoices:")
        for invoice, error in failed:
            print(f"  [{invoice.get('invoice_number', '?')}] {error}")


def main() -> int:
    args = parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    logger.info("Starting invoice generation...")
    start_time = time.time()

    # 1. Load data
    loader = DataLoader(csv_path=args.csv)
    try:
        all_invoices = loader.load()
    except FileNotFoundError as e:
        logger.error(e)
        return 1

    # 2. Write validation errors
    loader.write_errors()

    # 3. Filter
    filtered = filter_invoices(
        all_invoices,
        year=args.year,
        category=args.category,
        invoice_number=args.invoice,
        limit=args.limit,
    )

    if not filtered:
        logger.warning("No invoices match the given filters.")
        return 0

    logger.info(
        "Processing %d invoice(s) (%s)",
        len(filtered),
        "DRY RUN" if args.dry_run else "LIVE",
    )

    if args.dry_run:
        print(f"\n[DRY RUN] Would generate {len(filtered)} invoice(s):")
        for inv in filtered:
            print(f"  - {inv['invoice_number']} | {inv['year']}_{inv['category']} | {inv['company_name']}")
        return 0

    # 4. Generate PDFs
    generator = PDFGenerator(output_dir=args.output)

    skipped_count = 0
    if args.skip_existing:
        output_paths = [generator._get_output_path(inv) for inv in filtered]
        filtered_with_paths = []
        for inv, path in zip(filtered, output_paths):
            if path.exists():
                skipped_count += 1
                logger.info("Skipping existing: %s", path)
            else:
                filtered_with_paths.append((inv, path))
        invoices_to_generate = [inv for inv, _ in filtered_with_paths]
    else:
        invoices_to_generate = filtered

    successful, failed = generator.generate_batch(invoices_to_generate)

    elapsed = time.time() - start_time
    print_summary(
        total=len(all_invoices),
        successful=successful,
        failed=failed,
        skipped=skipped_count,
        elapsed=elapsed,
    )

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
