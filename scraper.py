"""
Book catalog scraper for books.toscrape.com

Scrapes all books from the practice e-commerce site, handles pagination
automatically, and exports to CSV and Excel. Demonstrates Playwright,
pagination handling, structured data extraction, and clean output formatting.

Usage:
    python scraper.py
    python scraper.py "https://books.toscrape.com/catalogue/category/books/mystery_3/index.html"
"""

import asyncio
import sys
import re
from pathlib import Path
from datetime import datetime
from urllib.parse import urljoin

import pandas as pd
from playwright.async_api import async_playwright


RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


async def scrape_books(start_url: str, max_pages: int = 50) -> list[dict]:
    """Scrape all books from books.toscrape.com, following pagination."""
    products = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        )
        page = await context.new_page()

        current_url = start_url
        page_num = 1

        while current_url and page_num <= max_pages:
            print(f"Loading page {page_num}: {current_url}")
            await page.goto(current_url, wait_until="domcontentloaded", timeout=30000)

            try:
                await page.wait_for_selector("article.product_pod", timeout=10000)
            except Exception:
                print("  No products on this page.")
                break

            book_cards = await page.query_selector_all("article.product_pod")
            print(f"  Found {len(book_cards)} books")

            for card in book_cards:
                try:
                    book = await extract_book(card, current_url)
                    if book:
                        products.append(book)
                except Exception as e:
                    print(f"    Skipped a book: {e}")

            # Find the next page link
            next_link = await page.query_selector("li.next > a")
            if next_link:
                next_path = await next_link.get_attribute("href")
                current_url = urljoin(current_url, next_path) if next_path else None
                page_num += 1
            else:
                current_url = None

        await browser.close()

    return products


async def extract_book(card, page_url: str) -> dict | None:
    """Pull structured data from a single book card."""

    async def safe_text(selector: str) -> str:
        el = await card.query_selector(selector)
        return (await el.inner_text()).strip() if el else ""

    async def safe_attr(selector: str, attr: str) -> str:
        el = await card.query_selector(selector)
        return (await el.get_attribute(attr) or "").strip() if el else ""

    # Title is in the img alt or the h3 > a title attribute
    title = await safe_attr("h3 > a", "title")
    if not title:
        return None

    price_text = await safe_text("p.price_color")
    availability_text = await safe_text("p.availability")

    # Rating is encoded in the class, e.g. "star-rating Three"
    rating_class = await safe_attr("p.star-rating", "class")
    rating = parse_rating(rating_class)

    image_path = await safe_attr("img", "src")
    image_url = urljoin(page_url, image_path) if image_path else ""

    product_path = await safe_attr("h3 > a", "href")
    product_url = urljoin(page_url, product_path) if product_path else ""

    return {
        "title": title,
        "price_gbp": parse_price(price_text),
        "rating_stars": rating,
        "availability": availability_text,
        "in_stock": "in stock" in availability_text.lower(),
        "image_url": image_url,
        "product_url": product_url,
        "scraped_at": datetime.now().isoformat(timespec="seconds"),
    }


def parse_price(text: str) -> float | None:
    """Extract numeric price from text like '£51.77'."""
    if not text:
        return None
    cleaned = re.sub(r"[^\d.]", "", text)
    try:
        return float(cleaned) if cleaned else None
    except ValueError:
        return None


def parse_rating(class_attr: str) -> int | None:
    """Convert 'star-rating Three' to 3."""
    for word, num in RATING_MAP.items():
        if word in class_attr:
            return num
    return None


def save_results(products: list[dict], base_name: str = "books") -> None:
    """Save scraped products to both CSV and Excel."""
    if not products:
        print("Nothing to save.")
        return

    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    df = pd.DataFrame(products)

    csv_path = output_dir / f"{base_name}_{timestamp}.csv"
    xlsx_path = output_dir / f"{base_name}_{timestamp}.xlsx"

    df.to_csv(csv_path, index=False, encoding="utf-8-sig")
    df.to_excel(xlsx_path, index=False)

    print(f"\nSaved {len(products)} books:")
    print(f"  CSV:   {csv_path}")
    print(f"  Excel: {xlsx_path}")

    # Quick summary stats
    print(f"\nSummary:")
    print(f"  Total books:    {len(df)}")
    print(f"  In stock:       {df['in_stock'].sum()}")
    print(f"  Avg price:      £{df['price_gbp'].mean():.2f}")
    print(f"  Price range:    £{df['price_gbp'].min():.2f} – £{df['price_gbp'].max():.2f}")
    if df["rating_stars"].notna().any():
        print(f"  Avg rating:     {df['rating_stars'].mean():.2f} stars")


async def main():
    if len(sys.argv) < 2:
        url = "https://books.toscrape.com/"
        print(f"No URL provided. Using full catalog: {url}\n")
    else:
        url = sys.argv[1]

    products = await scrape_books(url)
    save_results(products)


if __name__ == "__main__":
    asyncio.run(main())
