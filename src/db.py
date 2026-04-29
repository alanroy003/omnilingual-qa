import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    """Return a live MySQL connection using .env credentials."""
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", 3306)),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
        database=os.getenv("MYSQL_DB", "omnilingual_bridge"),
        charset="utf8mb4",
    )

def is_db_available() -> bool:
    """Check if MySQL is reachable. Returns False gracefully if not."""
    try:
        conn = get_connection()
        conn.close()
        return True
    except Exception:
        return False
    
# Logging functions

def log_query(
    query_text: str,
    detected_language: str,
    selected_language: str,
    llm_backend: str,
    response_time_ms: int,
    num_chunks: int,
) -> int:
    """
    Insert a query record. Returns the new query ID.
    Returns -1 if DB is unavailable (graceful degradation).
    """
    if not is_db_available():
        return -1

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO queries
           (query_text, detected_language, selected_language,
            llm_backend, response_time_ms, num_chunks_retrieved)
           VALUES (%s, %s, %s, %s, %s, %s)""",
        (query_text, detected_language, selected_language,
         llm_backend, response_time_ms, num_chunks),
    )
    conn.commit()
    query_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return query_id

def log_chunks(query_id: int, chunks: list[dict]):
    """Log retrieved chunks for a given query_id."""
    if query_id == -1 or not is_db_available():
        return

    conn = get_connection()
    cursor = conn.cursor()
    for i, chunk in enumerate(chunks):
        cursor.execute(
            """INSERT INTO retrieved_chunks
               (query_id, chunk_rank, source_document, chunk_text,
                similarity_score, chunk_language)
               VALUES (%s, %s, %s, %s, %s, %s)""",
            (query_id, i + 1, chunk["source"], chunk["text"][:2000],
             chunk["similarity_score"], chunk["language"]),
        )
    conn.commit()
    cursor.close()
    conn.close()

def log_answer(query_id: int, answer_text: str):
    """Log the generated answer for a given query_id."""
    if query_id == -1 or not is_db_available():
        return

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO answers (query_id, answer_text) VALUES (%s, %s)",
        (query_id, answer_text),
    )
    conn.commit()
    cursor.close()
    conn.close()