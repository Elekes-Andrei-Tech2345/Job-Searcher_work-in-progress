# Job Board Scraper & Contact Extraction Pipeline

A multi-stage Python automation pipeline that collects job listings, extracts company metadata, and attempts to resolve official company websites and contact emails using a centralized SQLite database queue.

## System Pipeline Architecture

The application runs sequentially across four stages, using a SQLite tracking database to decouple scraping from parsing and prevent duplicate processing after crashes or timeouts:

### 1. Database Initialization (`setup_db.py`, `update_Corporate_Link_Master_Table.py`)
* Deploys a relational `sqlite3` database using `schemaV2.sql`.
* Tracks processing states and target metrics to prevent redundant queries.

### 2. Feed Ingestion (`feed_scanner.py`)
* Uses `urllib.request` and `BeautifulSoup` to scan configured RSS feeds and job portal directories.
* Extracts job listing URLs and queues them as unparsed entries in the database.

### 3. Company Metadata Extraction (`selenium_harvester.py`)
* Runs a headless browser via `selenium.webdriver` to process queued job links.
* Parses JavaScript-rendered DOM trees to extract company names and metadata into SQLite.

### 4. Domain Resolution & Email Extraction (`resolve_websites4.py`, `email_finder.py`)
* **Domain Resolution:** Queries search results to map extracted company names to their websites.
* **Email Extraction:** Scans resolved target pages using regex and text parsers to extract email addresses (including basic obfuscated formats).

### Lab & Data (`bridge_test2.py`, `smart_harvester.py`, `test_lab`, `view_tables3`)
* Lab environment used to test scraping and results on private setup.
* Script used to view the `sql` table with more easy, displaying a simple interface for the user.

## Tech Stack & Dependencies
* `sqlite3` — Local relational database and state queue
* `urllib` (`parse`, `request`) — HTTP requests and URL sanitization
* `BeautifulSoup` (`bs4`) — Static HTML parsing
* `selenium` — Headless browser automation for dynamic pages

## Status & Known Limitations
* **Working:** Database schema/queuing, RSS feed scanning, and Selenium metadata extraction work reliably.
* **Experimental / In Progress:** Automated company-to-website matching via search results still produces false positives on generic or ambiguous company names, which reduces email extraction accuracy. Email formatting and sending modules are currently paused until resolution precision improves.
