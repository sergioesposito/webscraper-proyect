import psycopg2
from psycopg2 import sql
from contextlib import contextmanager
import os
import logging

logging.basicConfig(level=logging.INFO)

DB_NAME = os.getenv('POSTGRES_DB')
DB_USER = os.getenv('POSTGRES_USER')
DB_PASSWORD = os.getenv('POSTGRES_PASSWORD')
DB_HOST = os.getenv('POSTGRES_HOST')

@contextmanager
def get_db_connection():
    conn = psycopg2.connect(dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD, host=DB_HOST)
    try:
        yield conn
    finally:
        conn.close()

def create_table():
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute('''
                CREATE TABLE IF NOT EXISTS books (
                    id SERIAL PRIMARY KEY,
                    title TEXT NOT NULL,
                    price TEXT NOT NULL,
                    url TEXT UNIQUE NOT NULL,
                    scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            cur.execute('''
                CREATE TABLE IF NOT EXISTS book_price_history (
                    id SERIAL PRIMARY KEY,
                    book_id INTEGER REFERENCES books(id),
                    old_price TEXT NOT NULL,
                    new_price TEXT NOT NULL,
                    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.commit()

def save_to_db(books):
    create_table()
    inserted_count = 0
    skipped_count = 0
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            for title, price, url in books:
                cur.execute("SELECT id, price FROM books WHERE url = %s", (url,))
                existing_book = cur.fetchone()
                if existing_book and existing_book[1] != price:
                    book_id = existing_book[0]
                    old_price = existing_book[1]
                    logging.info(f"Price change detected for {title}: {old_price} -> {price}")
                    cur.execute("UPDATE books SET price = %s WHERE id = %s", (price, book_id))
                    cur.execute(
                        "INSERT INTO book_price_history (book_id, old_price, new_price) VALUES (%s, %s, %s)",
                        (book_id, old_price, price)
                    )
                try:
                    cur.execute(
                        "INSERT INTO books (title, price, url) VALUES (%s, %s, %s) ON CONFLICT (url) DO NOTHING",
                        (title, price, url)
                    )
                    if cur.rowcount == 1:
                        inserted_count += 1
                    else:
                        skipped_count += 1
                except Exception as e:
                    logging.error(f"Failed to insert book {title}. Error: {e}")
            conn.commit()
    logging.info(f"Inserted: {inserted_count}, Skipped: {skipped_count}")
