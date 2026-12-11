-- companies table
CREATE TABLE IF NOT EXISTS companies (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    career_url TEXT NOT NULL UNIQUE,
    ats_type VARCHAR(50) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- jobs table (with an anti-duplication lock on company_id + external_id)
CREATE TABLE IF NOT EXISTS jobs (
    id SERIAL PRIMARY KEY,
    company_id INTEGER NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
    external_id VARCHAR(255) NOT NULL,
    title VARCHAR(255) NOT NULL,
    location VARCHAR (150),
    is_remote BOOLEAN DEFAULT FALSE,
    url TEXT NOT NULL,
    match_score INTEGER DEFAULT 0,
    first_seen_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    notified_at TIMESTAMP WITH TIME ZONE,
    CONSTRAINT unique_company_job UNIQUE (company_id, external_id)
);

-- scraper runs table
CREATE TABLE IF NOT EXISTS scraper_runs (
    id SERIAL PRIMARY KEY,
    company_id INTEGER NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
    status VARCHAR(20) NOT NULL, -- SUCCESS OR FAILED
    jobs_found INTEGER DEFAULT 0,
    new_jobs_inserted INTEGER DEFAULT 0,
    error_message TEXT,
    executed_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- index to speed up searches for new, unadvertised job openings
CREATE INDEX IF NOT EXISTS idx_jobs_unnotified ON jobs (notified_at) WHERE notified_at IS NULL;