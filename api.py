from fastapi import FastAPI, HTTPException
from datetime import datetime
from db import get_db_connection

app = FastAPI()

@app.get("/books")
def get_all_books():
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, title, price, url, scraped_at FROM books")
            books = cur.fetchall()
    
    return [
        {"id": book[0], "title": book[1], "price": book[2], "url": book[3], "scraped_at": book[4]} 
        for book in books
    ]

@app.get("/books/{id}/history")
def get_book_history_by_id(id: int):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT bph.old_price, bph.new_price, bph.changed_at
                FROM book_price_history bph
                JOIN books b ON bph.book_id = b.id
                WHERE b.id = %s
                ORDER BY bph.changed_at DESC
            """, (id,))
            history = cur.fetchall()

    if history:
        return [{
            "old_price": change[0],
            "new_price": change[1],
            "changed_at": change[2].strftime("%Y-%m-%d %H:%M:%S")
        } for change in history]
    else:
        raise HTTPException(status_code=404, detail="No price history found for this book")

@app.get("/books/{id}")
def get_book_by_id(id: int):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, title, price, url, scraped_at FROM books WHERE id = %s", (id,))
            book = cur.fetchone()

    if book:
        return {"id": book[0], "title": book[1], "price": book[2], "url": book[3], "scraped_at": book[4]}
    else:
        raise HTTPException(status_code=404, detail="Book not found")
