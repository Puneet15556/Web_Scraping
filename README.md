# Web_Scraping
A high-performance Python scraper for Indeed.com using Playwright. Features dual-phase extraction (Job ID discovery + detail parsing) to bypass dynamic content hurdles and exports clean job data to Excel.

## 📝 Project Overview

The scraper is built to be resilient against modern web structures. Instead of relying on fragile CSS classes that change frequently, it targets unique internal attributes like `data-jk` (Job Keys) to identify and visit every listing directly.

### Core Features
* **Persistent Context:** Uses a local browser profile to maintain session data and reduce bot-detection.
* **Dual-Layer Scraping:**
    1.  **List Discovery:** Scans search result pages to find all unique Job IDs.
    2.  **Detail Extraction:** Navigates to the direct "View Job" page for every ID to ensure 100% data accuracy.
* **Data Cleaning:** Automatically filters out duplicate listings and handles missing values (e.g., jobs without salary info).

## 💻 Full Script Architecture

The code follows a modular structure where the browser is launched once, and the same session is used to navigate through both the listings and the specific job descriptions.

python
## --- High-level logic overview ---
 1. Launch Playwright with a real Chrome channel and persistent profile
 2. Navigate through Indeed search result pages
 3. Extract unique job identifiers (data-jk)
 4. Build clean URLs using viewjob?jk=<JOB_ID>
 5. Visit each job page individually
 6. Extract company, location, and salary information
 7. Store results in an Excel (.xlsx) file

## 📊 Data Extraction Table

The following fields are extracted for every job listing:

| Field       | Extraction Method                               | Purpose                              |
|------------|--------------------------------------------------|--------------------------------------|
| Job Title  | `span[title]`                                  | Identifies the role                  |
| Company    | `data-testid="inlineHeader-companyName"`        | Hiring organization                 |
| Location   | `data-testid="inlineHeader-companyLocation"`    | Job location or remote status        |
| Salary     | `#salaryInfoAndJobType`                         | Compensation details (if available) |
| Direct URL | `data-jk`                                      | Clean, reusable job link             |

---

## ⚙️ How It Works

### 1. Bypassing Detection
The script uses a real Chrome browser with a persistent user profile and a custom User-Agent.  
This helps the automation behave like a normal human browsing session instead of a cold bot request.

### 2. Handling Dynamic Content
Indeed is built as a **Single Page Application (SPA)**.  
The scraper waits for key elements to load using `wait_for_selector` and `domcontentloaded` before extracting data.

### 3. Error Resilience
Each job page is processed inside a `try-except` block.  
If a page fails to load or a field is missing, the scraper logs the issue and continues without stopping the entire run.

