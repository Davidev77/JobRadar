from src.companies import TARGET_COMPANIES
from src.database.repository import get_or_create_company, insert_jobs
from src.extractors.greenhouse import GreenhouseExtractor
from src.extractors.lever import LeverExtractor
from src.extractors.getonboard import GetOnBoardExtractor
from src.scoring import calculate_match_score
from src.notifier import notify_new_matches

EXTRACTORS = {
    "greenhouse": GreenhouseExtractor,
    "lever": LeverExtractor,
    "getonboard": GetOnBoardExtractor,
}


def run_pipeline():
    total_extracted = 0
    total_inserted = 0

    for comp in TARGET_COMPANIES:
        name = comp["name"]
        ats_type = comp["ats_type"]
        career_url = comp["career_url"]

        extractor_cls = EXTRACTORS.get(ats_type)
        if not extractor_cls:
            print(f"[{name}] ATS no soportado: {ats_type}")
            continue

        try:
            company_id = get_or_create_company(name, career_url, ats_type)
            extractor = extractor_cls(company_id=company_id, career_url=career_url)
            jobs = extractor.fetch_jobs()
            for job in jobs:
                job["match_score"] = calculate_match_score(job)
            new_jobs = insert_jobs(jobs)

            total_extracted += len(jobs)
            total_inserted += new_jobs
            print(f"[{name}] Extraídas: {len(jobs)} | Nuevas guardadas: {new_jobs}")

        except Exception as e:
            print(f"[{name}] Error al procesar ({career_url}): {e}")

    print("-" * 50)
    print(f"RESUMEN TOTAL -> Extraídas: {total_extracted} | Nuevas en Supabase: {total_inserted}")

    notify_new_matches(min_score=55)


if __name__ == "__main__":
    run_pipeline()