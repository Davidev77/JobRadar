# src/rescore.py
from src.database.connection import get_connection
from src.scoring import calculate_match_score


def rescore_all():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, title, location, is_remote FROM jobs;")
            rows = cur.fetchall()

            for job_id, title, location, is_remote in rows:
                score = calculate_match_score({
                    "title": title,
                    "location": location,
                    "is_remote": is_remote,
                })
                cur.execute(
                    "UPDATE jobs SET match_score = %s WHERE id = %s;",
                    (score, job_id),
                )
        conn.commit()
    print(f"Puntaje actualizado para {len(rows)} vacantes.")


if __name__ == "__main__":
    rescore_all()