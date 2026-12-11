import httpx
from src.extractors.base import BaseExtractor

class GetOnBoardExtractor(BaseExtractor):
    def fetch_jobs(self) -> list[dict]:
        response = httpx.get(self.career_url, timeout=15.0)
        response.raise_for_status()
        jobs_data = response.json().get("data", [])

        jobs = []
        for item in jobs_data:
            attrs = item.get("attributes") or {}
            countries = attrs.get("countries") or []
            location_name = ", ".join(countries) if countries else "LATAM / Remote"
            links = item.get("links") or {}

            jobs.append({
                "company_id": self.company_id,
                "external_id": str(item["id"]),
                "title": attrs.get("title", "No title"),
                "location": location_name,
                "is_remote": bool(attrs.get("remote", False)),
                "url": links.get("public_url", ""),
            })
        return jobs


if __name__ == "__main__":
    extractor = GetOnBoardExtractor(
        company_id=99,
        career_url="https://www.getonbrd.com/api/v0/categories/data-science-analytics/jobs?per_page=20&page=1",
    )
    resultados = extractor.fetch_jobs()
    print(f"Total vacantes Get on Board: {len(resultados)}")
    print("Primeras 3 vacantes:", resultados[:3])