import psycopg
from src.config import DATABASE_URL 

def get_connection():
    return psycopg.connect(DATABASE_URL, prepare_threshold=None)

def test_connection():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT table_name FROM information_schema.tables WHERE table_schema = 'public';"
            )
            tables = [row[0] for row in cur.fetchall()]
            print("Tablas encontradas:", tables)


if __name__ == "__main__":
    test_connection()
