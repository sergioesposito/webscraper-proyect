from fastapi import FastAPI, HTTPException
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
