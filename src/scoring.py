def calculate_match_score(job: dict) -> int:
    title = (job.get("title") or "").lower()
    location = (job.get("location") or "").lower()
    is_remote = bool(job.get("is_remote", False))

    score = 0

    # 1. Bloqueo inmediato para roles senior/liderazgo
    senior_keywords = [
        "senior", "sr.", "sr ", "lead", "staff", "principal",
        "manager", "director", "head", "architect", "iii", "iv",
        "full-stack", "fullstack", "full stack", "frontend", "front-end",
    ]
    if any(word in title for word in senior_keywords):
        return -100

    # 2. Filtro geográfico (remoto válido para Colombia / LATAM)
    valid_geo = [
        "colombia", "latam", "latin america", "americas",
        "south america", "anywhere", "worldwide", "global",
        "chile", "mexico", "argentina", "peru",
    ]

    blocked_geo = [
        "united states", "us only", "u.s.", "united kingdom",
        "uk", "canada", "europe", "emea", "apac",
        "poland", "israel", "germany", "spain", "india", "romania", "ukraine",
    ]

    if any(b in location for b in blocked_geo) and not any(v in location for v in valid_geo):
        return -100

    if is_remote:
        score += 25
    if any(v in location for v in valid_geo):
        score += 20

    # 3. Roles objetivo
    target_roles = [
        "data analyst", "analista de datos", "business intelligence", "bi ",
        "data engineer", "ingeniero de datos", "etl", "sql",
        "backend", "back-end", "python", "java", "spring",
        "automation", "automatización", "operations analyst", "soporte",
    ]
    if any(role in title for role in target_roles):
        score += 35

    # 4. Bono Junior / Entry Level
    junior_keywords = ["junior", "jr", "trainee", "entry", "associate", "practicante", "semillero", " i"]
    if any(jk in title for jk in junior_keywords):
        score += 20

    return score