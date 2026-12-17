from src.database.connection import get_connection


def get_or_create_company(name: str, career_url: str, ats_type: str) -> int:
    query = """
        INSERT INTO companies (name, career_url, ats_type)
        VALUES (%s, %s, %s)
        ON CONFLICT (career_url) DO UPDATE SET name = EXCLUDED.name
        RETURNING id;
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (name, career_url, ats_type))
            company_id = cur.fetchone()[0]
            conn.commit()
            return company_id


def insert_jobs(jobs: list[dict]) -> int:
    query = """
        INSERT INTO jobs (company_id, external_id, title, location, is_remote, url, match_score)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (company_id, external_id) DO NOTHING;
    """
    new_jobs_count = 0
    with get_connection() as conn:
        with conn.cursor() as cur:
            for job in jobs:
                cur.execute(
                    query,
                    (
                        job["company_id"],
                        job["external_id"],
                        job["title"],
                        job["location"],
                        job["is_remote"],
                        job["url"],
                        job.get("match_score", 0),
                    ),
                )
                new_jobs_count += cur.rowcount
            conn.commit()
    return new_jobs_count