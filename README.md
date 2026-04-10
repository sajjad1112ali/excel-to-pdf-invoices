# Invoice PDF Generator

A reusable, idempotent Python script that generates pixel-perfect PDF invoices from CSV data using HTML + CSS templates rendered via WeasyPrint.

## Project Structure

```
invoice-generator/
├── data/
│   └── sample_invoices.csv     # Invoice data source
├── src/
│   ├── __init__.py
│   ├── config.py                # Centralized settings
│   ├── data_loader.py           # CSV parsing & validation
│   ├── template_renderer.py    # Jinja2 HTML rendering
│   └── pdf_generator.py         # HTML → PDF via WeasyPrint
├── templates/
│   └── invoice.html             # Invoice layout (CSS-styled)
├── output/                      # Generated PDFs (organized by year/category)
├── generate.py                   # CLI entry point
├── requirements.txt
└── README.md
```

## Setup

```bash
pip install -r requirements.txt
```

### Requirements

- **Python 3.10+**
- **weasyprint** — HTML/CSS → PDF rendering
- **jinja2** — Template engine
- **pandas** — CSV parsing

### System Dependencies

WeasyPrint requires GTK3. On Ubuntu/Debian:

```bash
sudo apt-get install python3-gi gir1.2-gtk-3.0 libpango-1.0-0 libpangocairo-1.0-0
```

On macOS:

```bash
brew install pygobject3 gtk3
```

## CSV Format

Your invoice data CSV must contain these columns:

| Column | Description | Required |
|--------|-------------|----------|
| `invoice_number` | Unique invoice identifier | Yes |
| `date` | Invoice date (YYYY-MM-DD) | Yes |
| `year` | Year (e.g. 2022) | Yes |
| `category` | FR or HorsFR | Yes |
| `client_name` | Client's full name | Yes |
| `company_name` | Client's company | Yes |
| `address` | Client's address | Yes |
| `vat_number` | Client's VAT number | Yes |
| `amount` | Invoice amount (decimal) | Yes |
| `currency` | EUR or USD | Yes |
| `legal_mention` | VAT/legal text | Yes |

## Usage

```bash
# Generate all invoices
python generate.py

# Generate first 5 invoices (test mode)
python generate.py --limit 5

# Generate only 2022 invoices
python generate.py --year 2022

# Generate only French invoices
python generate.py --category FR

# Generate a specific invoice
python generate.py --invoice 10101

# Validate data without generating PDFs
python generate.py --dry-run

# Skip invoices with existing PDFs
python generate.py --skip-existing

# Custom CSV path
python generate.py --csv ./data/my_invoices.csv

# Custom output directory
python generate.py --output ./my_output

# Verbose logging
python generate.py -v
```

## Output Structure

```
output/
├── 2021_FR/
│   ├── 10103.pdf
│   └── ...
├── 2021_HorsFR/
│   └── 10104.pdf
├── 2022_FR/
│   └── 10101.pdf
└── 2022_HorsFR/
    └── 10102.pdf
```

## Error Handling

Invalid rows are skipped and logged to `output/errors.csv`:

```
invoice_number,row,field,error
99999,2,amount,Invalid amount: invalid_amount
```

## Customizing the Template

Edit `templates/invoice.html` to change the invoice layout. The following Jinja2 variables are available:

| Variable | Description |
|----------|-------------|
| `{{ invoice_number }}` | Invoice number |
| `{{ date }}` | Invoice date |
| `{{ client_name }}` | Client name |
| `{{ company_name }}` | Client company |
| `{{ address }}` | Client address |
| `{{ vat_number }}` | Client VAT number |
| `{{ amount }}` | Formatted amount with currency |
| `{{ currency }}` | Currency code (EUR/USD) |
| `{{ legal_mention }}` | Legal VAT mention |
| `{{ category }}` | FR or HorsFR |
| `{{ year }}` | Invoice year |

To add a logo, place your image file in the project root and reference it in the HTML template:

```html
<img src="file:///absolute/path/to/logo.png" />
```

## Regenerating Invoices

The script is idempotent — re-running it safely overwrites existing PDFs. Use `--skip-existing` to skip already-generated invoices.
