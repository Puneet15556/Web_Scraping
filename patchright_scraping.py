from patchright.sync_api import sync_playwright
import pandas as pd
import time

def scrape_indeed(playwright):
    # Launch with a persistent context and a real User-Agent to avoid detection
    user_data = r"C:\playwright_session"
    browser = playwright.chromium.launch_persistent_context(
        user_data_dir=user_data,
        channel="chrome",
        headless=False,
        no_viewport=True,
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
    )

    page = browser.new_page()
    jobs = []

    # --- STEP 1: SCRAPE LISTINGS ---
    for page_num in range(2):
        print(f"\n--- SCRAPING LIST PAGE {page_num} ---")
        url = f'https://www.indeed.com/jobs?q=python+developer&start={page_num * 10}'
        
        page.goto(url)
        
        # Wait for the job card container to appear
        try:
            page.wait_for_selector('.job_seen_to_be_clicked', timeout=10000)
        except:
            print("Timeout or CAPTCHA encountered. Please solve it in the browser window.")
            time.sleep(10) # Give you time to solve CAPTCHA manually if it appears

        # Find all job cards
        # Indeed uses 'data-jk' attribute as a unique identifier for every job
        links = page.locator('a[data-jk]')
        count = links.count()
        print(f"Found {count} potential job links")

        for i in range(count):
            try:
                link = links.nth(i)
                job_id = link.get_attribute('data-jk')
                title_elem = link.locator('span[title]')
                
                if job_id:
                    job_url = f"https://www.indeed.com/viewjob?jk={job_id}"
                    title = title_elem.inner_text() if title_elem.count() > 0 else "No Title"
                    
                    # Prevent duplicates
                    if not any(j['URL'] == job_url for j in jobs):
                        jobs.append({"Title": title, "URL": job_url})
                        print(f"  Saved: {title[:30]}...")
            except:
                continue
        
        time.sleep(3) # Small delay between pages

    # --- STEP 2: SCRAPE INDIVIDUAL DETAILS ---
    all_items = []
    print(f"\n--- SCRAPING DETAILS FOR {len(jobs)} JOBS ---")

    for idx, job in enumerate(jobs):
        print(f"Processing {idx + 1}/{len(jobs)}: {job['Title'][:30]}")
        try:
            page.goto(job['URL'], wait_until="domcontentloaded")
            time.sleep(2) # Allow React to hydrate the page

            item = {
                "Title": job['Title'],
                "URL": job["URL"],
                "CompanyName": "N/A",
                "Location": "N/A",
                "Salaryinfo": "N/A"
            }

            # Use more robust data-testid selectors
            company = page.get_by_test_id("inlineHeader-companyName")
            if company.count() > 0:
                item["CompanyName"] = company.first.inner_text()

            loc = page.get_by_test_id("inlineHeader-companyLocation")
            if loc.count() > 0:
                item["Location"] = loc.first.inner_text()

            # Salary is often inside a specific metadata section
            salary = page.locator("#salaryInfoAndJobType")
            if salary.count() > 0:
                item["Salaryinfo"] = salary.first.inner_text()

            all_items.append(item)
        except Exception as e:
            print(f"  Error on job {idx}: {e}")

    browser.close()
    return all_items

if __name__ == "__main__":
    with sync_playwright() as playwright:
        scraped_data = scrape_indeed(playwright)
        
        if scraped_data:
            df = pd.DataFrame(scraped_data)
            df.to_excel("indeed_jobs.xlsx", index=False)
            print(f"\nSuccess! Saved {len(scraped_data)} jobs to indeed_jobs.xlsx")
        else:
            print("No data was collected.")