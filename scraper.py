import os
import requests
from bs4 import BeautifulSoup
import logging
import time
from db import save_to_db

# Configure logging
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s [%(levelname)s] %(message)s')

# Retry decorator
def retry(retries=3, backoff=1):
    def decorator(func):
        def wrapper(*args, **kwargs):
            attempt = 0
            while attempt < retries:
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    attempt += 1
                    wait = backoff ** attempt
                    logging.error(f"Error: {e}. Retrying in {wait} seconds...")
                    time.sleep(wait)
            raise Exception(f"Failed after {retries} attempts")
        return wrapper
    return decorator

@retry(retries=3, backoff=2)
def scrape_page(url):
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.content

def extract_books(page_content):
    soup = BeautifulSoup(page_content, 'html.parser')
    books = []
    for article in soup.select("article.product_pod"):
        title = article.h3.a['title']
        price = article.find('p', class_='price_color').text.strip()
        url = article.h3.a['href']
        books.append((title, price, url))
    return books

import psycopg2

def wait_for_db():
    attempts = 0
    while attempts < 30:
        try:
            # Attempt to connect to the PostgreSQL database
            conn = psycopg2.connect(
                dbname=os.getenv('POSTGRES_DB'),
                user=os.getenv('POSTGRES_USER'),
                password=os.getenv('POSTGRES_PASSWORD'),
                host=os.getenv('POSTGRES_HOST')
            )
            conn.close()
            logging.info("Successfully connected to the database.")
            return
        except psycopg2.OperationalError:
            attempts += 1
            logging.warning(f"Database connection failed. Retrying in 2 seconds... ({attempts}/30)")
            time.sleep(2)
    raise Exception("Failed to connect to the database after 30 attempts.")



wait_for_db()

def main():
    base_url = "http://books.toscrape.com/catalogue/page-{}.html"
    all_books = []
    for page_number in range(1, 51):
        url = base_url.format(page_number)
        logging.info(f"Scraping {url}")
        page_content = scrape_page(url)
        books = extract_books(page_content)
        all_books.extend(books)

    logging.info(f"Scraped {len(all_books)} books. Saving to database...")
    save_to_db(all_books)

if __name__ == "__main__":
    main()
