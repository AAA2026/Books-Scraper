# Book Catalog Scraper

A production-ready web scraper that extracts complete product catalogs from e-commerce sites, handles pagination automatically, and exports clean structured data to CSV and Excel.

Built with Playwright for reliable JavaScript-rendered content handling and pandas for data processing.

## What it does

- Scrapes the full catalog of [books.toscrape.com](https://books.toscrape.com/) (1000 books across 50 pages)
- Handles pagination automatically by following "next" links
- Extracts: title, price, rating (1-5 stars), availability, stock status, image URL, product URL
- Exports to both CSV (UTF-8) and Excel formats with timestamps
- Prints summary statistics on completion
- Clean error handling — skips malformed entries instead of crashing

## Sample output

![Sample output](output_preview.png)

Scrapes 1000 books in ~2 minutes:

\`\`\`
Saved 1000 books:
  CSV:   output\books_20260523_222557.csv
  Excel: output\books_20260523_222557.xlsx

Summary:
  Total books:    1000
  In stock:       1000
  Avg price:      £35.07
  Price range:    £10.00 – £59.99
  Avg rating:     2.92 stars
\`\`\`

## Tech stack

- **Python 3.10+**
- **Playwright** — handles JavaScript-rendered pages and modern bot protection
- **pandas + openpyxl** — data processing and Excel export

## Setup

\`\`\`bash
git clone https://github.com/YOUR_USERNAME/book-catalog-scraper.git
cd book-catalog-scraper
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux
pip install -r requirements.txt
python -m playwright install chromium
\`\`\`

## Usage

Scrape the full catalog:

\`\`\`bash
python scraper.py
\`\`\`

Scrape a specific category:

\`\`\`bash
python scraper.py "https://books.toscrape.com/catalogue/category/books/mystery_3/index.html"
\`\`\`

Output files are saved to `output/` with timestamps.

## How it's structured

- `scrape_books()` — top-level orchestrator, handles pagination loop
- `extract_book()` — pulls structured data from a single product card
- `parse_price()` / `parse_rating()` — utility functions for messy text fields
- `save_results()` — writes CSV + Excel with summary stats

The same architecture adapts to any e-commerce site — swap selectors in `extract_book()` and update the pagination logic in `scrape_books()`.

## Real-world use cases

This pattern (catalog scraping + structured export) is commonly used for:

- **Price monitoring** — track competitor prices over time
- **Product catalog migration** — move products between e-commerce platforms
- **Market research** — analyze pricing and ratings across categories
- **Affiliate marketing** — build product feeds for content sites
- **Inventory automation** — sync external catalogs with internal systems

## Limitations and honest notes

- Built on a practice site (books.toscrape.com) for reproducibility — production scrapers for protected sites require proxy rotation, request throttling, and CAPTCHA handling, which I can implement on commission
- Respects standard scraping etiquette: single concurrent session, no aggressive parallelism

## License

MIT