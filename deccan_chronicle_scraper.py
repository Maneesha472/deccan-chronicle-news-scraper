import os
import csv
import pytz
import requests
from datetime import datetime
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Timezone setup
tz = pytz.timezone('Asia/Kolkata')

# CSV setup
csv_file = "Deccan-Chronicle-Scraped-News.csv"
headers = ["newswebsite", "link", "category", "title", "scraped_date", "published_date", "content"]

# Create CSV with headers if not exists
if not os.path.exists(csv_file):
    with open(csv_file, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(headers)

# Category detection
def isWordPresent(sentence, word):
    return word in sentence.split("/")

def category_scrapednews(link):
    if isWordPresent(link, "sports"):
        return 'sports'
    if isWordPresent(link, "entertainment"):
        return 'entertainment'
    if isWordPresent(link, "world"):
        return 'worldnews'
    if isWordPresent(link, "business"):
        return 'business'
    if isWordPresent(link, "politics"):
        return 'politics'
    if isWordPresent(link, "technology"):
        return 'technology'
    if isWordPresent(link, "nation"):
        return 'nationalnews'
    return 'others'

# Main scraping function
def scrape_deccan_chronicle():
    service = Service("chromedriver.exe")
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    driver = webdriver.Chrome(service=service, options=options)

    try:
        driver.get("https://www.deccanchronicle.com/")
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "m-0"))
        )
        soup = BeautifulSoup(driver.page_source, "html.parser")
    finally:
        driver.quit()

    containers = soup.find_all("h5", class_="m-0 font-weight-bold")
    print(f"Found {len(containers)} news items")

    with open(csv_file, 'a', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)

        for i, container in enumerate(containers, 1):
            try:
                a_tag = container.find("a")
                title = a_tag.get_text(strip=True) if a_tag else "No Title"
                relative_link = a_tag["href"] if a_tag and a_tag.has_attr("href") else "#"
                full_link = "https://www.deccanchronicle.com" + relative_link

                category = category_scrapednews(relative_link)
                scraped_date = datetime.now(tz).strftime("%Y-%m-%d")
                published_date = scraped_date
                content = "Not scraped yet"

                writer.writerow(["Deccan Chronicle", full_link, category, title, scraped_date, published_date, content])
                print(f"[{i}] Saved: {title} | {category}")

            except Exception as e:
                print(f"[{i}] Error: {e}")

# Run the scraper
if __name__ == "__main__":
    scrape_deccan_chronicle()
    print("✅ Scraping completed and saved to CSV.")