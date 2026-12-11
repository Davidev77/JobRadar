from abc import ABC, abstractmethod

class BaseExtractor(ABC):
    def __init__(self, company_id: int, career_url: str):
        self.company_id = company_id
        self.career_url = career_url

    @abstractmethod
    def fetch_jobs(self) -> list[dict]:
        pass