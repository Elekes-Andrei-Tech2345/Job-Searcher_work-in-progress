-- Jobs table
CREATE TABLE IF NOT EXISTS jobs (
    job_id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    company TEXT NOT NULL,
    location TEXT,
    url TEXT UNIQUE NOT NULL,
    posting_date TEXT,
    scraped_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolver_status TEXT DEFAULT 'pending',
    website TEXT,
    CONSTRAINT unique_job_url UNIQUE(url)
);



-- Contacts table (Optimized for multiple jobs at the same company)
CREATE TABLE IF NOT EXISTS contacts (
    contact_id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id INTEGER,
    company TEXT NOT NULL,
    name TEXT,
    email TEXT NOT NULL, -- Removed strict global UNIQUE to handle different jobs targeting the same HR contact
    contact_status TEXT DEFAULT 'verified', -- Track email deliverability (verified, risky, bounced)
    job_title TEXT,
    confidence_score INTEGER DEFAULT 0,
    source TEXT DEFAULT 'hunter.io',
    email_sent INTEGER DEFAULT 0,
    email_sent_date TIMESTAMP,
    follow_up_sent INTEGER DEFAULT 0,
    follow_up_date TIMESTAMP,
    replied INTEGER DEFAULT 0,
    reply_date TIMESTAMP,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (job_id) REFERENCES jobs(job_id),
    CONSTRAINT unique_job_contact UNIQUE(job_id, email) -- Ensures you don't send the same email twice for the SAME job opening
);

-- Email log table
CREATE TABLE IF NOT EXISTS email_log (
    email_id INTEGER PRIMARY KEY AUTOINCREMENT,
    contact_id INTEGER,
    subject TEXT,
    body TEXT,
    sent_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status TEXT DEFAULT 'sent',
    template_used TEXT,
    FOREIGN KEY (contact_id) REFERENCES contacts(contact_id)
);

-- Settings table
CREATE TABLE IF NOT EXISTS settings (
    setting_key TEXT PRIMARY KEY,
    setting_value TEXT
);
