import os
import httpx
from dotenv import load_dotenv
from src.database.connection import get_connection

load_dotenv()


def send_telegram_message(text: str) -> bool:
    token = os.getenv("TELEGRAM_BOT_TOKEN") 
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        print("[Notifier] Faltan TELEGRAM_BOT_TOKEN o TELEGRAM_CHAT_ID en el entorno.")
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "disable_web_page_preview": True,
    }
    response = httpx.post(url, json=payload, timeout=15.0)
    response.raise_for_status()
    return True


def notify_new_matches(min_score: int = 55) -> int:
    select_query = """
        SELECT id, title, location, match_score, url
        FROM jobs
        WHERE notified_at IS NULL
          AND match_score >= %s
        ORDER BY match_score DESC, first_seen_at DESC
        LIMIT 15;
    """
    update_query = """
        UPDATE jobs
        SET notified_at = CURRENT_TIMESTAMP
        WHERE id = ANY(%s);
    """

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(select_query, (min_score,))
            rows = cur.fetchall()

            if not rows:
                print("[Notifier] No hay vacantes nuevas para notificar.")
                return 0

            lines = ["JobRadar - Nuevas vacantes filtradas:\n"]
            ids_to_mark = []

            for job_id, title, location, score, url in rows:
                ids_to_mark.append(job_id)
                lines.append(f"[{score}] {title} | {location}\n{url}\n")

            message = "\n".join(lines)
            if send_telegram_message(message):
                cur.execute(update_query, (ids_to_mark,))
                conn.commit()
                print(f"[Notifier] {len(ids_to_mark)} vacantes enviadas a Telegram.")
                return len(ids_to_mark)

    return 0


if __name__ == "__main__":
    notify_new_matches(min_score=55)