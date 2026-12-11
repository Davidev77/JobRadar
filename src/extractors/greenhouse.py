import httpx
from src.extractors.base import BaseExtractor

class GreenhouseExtractor(BaseExtractor):
    def fetch_jobs(self) -> list[dict]:
        response = httpx.get(self.career_url, timeout=15.0)
        response.raise_for_status()
        jobs_data = response.json()

        jobs = []
        for job in jobs_data.get("jobs", []):
            location_name = (job.get("location") or {}).get("name", "Unknown")
            jobs.append({
                "company_id": self.company_id,
                "external_id": str(job["id"]),
                "title": job.get("title", "No title"),
                "location": location_name,
                "is_remote": "remote" in location_name.lower(),
                "url": job.get("absolute_url", ""),
            })
        return jobs


if __name__ == "__main__":
    extractor = GreenhouseExtractor(
        company_id=1,
        career_url="https://boards-api.greenhouse.io/v1/boards/gitlab/jobs",
    )
    resultados = extractor.fetch_jobs()
    print(f"Total vacantes encontradas: {len(resultados)}")
    print("Primeras 3 vacantes:", resultados[:3])