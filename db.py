import psycopg2
from psycopg2 import sql
from contextlib import contextmanager
import os
from datetime import datetime

# Environment variables for database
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
                );
            ''')
            conn.commit()


import logging

# Configure logging
logging.basicConfig(level=logging.INFO)

def save_to_db(books):
    create_table()
    inserted_count = 0
    skipped_count = 0
    
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            for title, price, url in books:
                try:
                    cur.execute(
                        sql.SQL("""
                        INSERT INTO books (title, price, url) VALUES (%s, %s, %s)
                        ON CONFLICT (url) DO NOTHING
                        """),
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
