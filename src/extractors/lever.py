import httpx
from src.extractors.base import BaseExtractor


class LeverExtractor(BaseExtractor):
    def fetch_jobs(self) -> list[dict]:
        response = httpx.get(self.career_url, timeout=15.0)
        response.raise_for_status()
        jobs_data = response.json()

        jobs = []
        for job in jobs_data:
            categories = job.get("categories") or {}
            location_name = categories.get("location", "Unknown")
            is_remote = (
                "remote" in location_name.lower()
                or job.get("workplaceType") == "remote"
            )
            jobs.append({
                "company_id": self.company_id,
                "external_id": str(job["id"]),
                "title": job.get("text", "No title"),
                "location": location_name,
                "is_remote": is_remote,
                "url": job.get("hostedUrl", ""),
            })
        return jobs


if __name__ == "__main__":
    extractor = LeverExtractor(
        company_id=2,
        career_url="https://api.lever.co/v0/postings/kavak",
    )
    resultados = extractor.fetch_jobs()
    print(f"Total vacantes encontradas: {len(resultados)}")
    print("Primeras 3 vacantes:", resultados[:3])