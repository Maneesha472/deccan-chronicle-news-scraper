import pymysql
from datetime import datetime
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

# -------------------------------
# MySQL కనెక్షన్
# -------------------------------
conn = pymysql.connect(
    host="localhost",
    user="root",
    passwd="",
    db="news_scraper_db"
)
cur = conn.cursor()

# -------------------------------
# Selenium స్క్రాపర్
# -------------------------------
def get_news():
    service = Service("chromedriver.exe")  # మీ folder లో chromedriver.exe ఉండాలి
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    driver = webdriver.Chrome(service=service, options=options)

    driver.get("https://www.deccanchronicle.com/")
    WebDriverWait(driver, 10).until(
    EC.presence_of_element_located((By.CLASS_NAME, "m-0"))
    )
    time.sleep(2)

    soup = BeautifulSoup(driver.page_source, "html.parser")
    driver.quit()
    print(soup.prettify()[:5000])  # Debugging కోసం HTML structure చూపించండి

    # ✅ Deprecated method findAll() ను find_all() తో మార్చాం
    containers = soup.find_all("h5", class_="m-0 font-weight-bold")
    print(f"Found {len(containers)} news items")

    for container in containers:
        try:
            a_tag = container.find("a")
            title = a_tag.get_text(strip=True) if a_tag else "No Title"
            link = "https://www.deccanchronicle.com" + a_tag["href"] if a_tag and a_tag.has_attr("href") else "#"

            # Description structure లేకపోతే fallback
            detail_tag = container.find("p")
            detail = detail_tag.get_text(strip=True) if detail_tag else "No Details"

            category = "Urban"
            sdate = datetime.now().strftime("%Y-%m-%d")
            edate = datetime.now().strftime("%Y-%m-%d")

            print(f"Inserting: {title} | {link} | {category}")

            cur.execute("""
                INSERT INTO kf_docmnt (DOC_TITL, DOC_DET, DOC_URL, DOC_SDATE, DOC_EDATE, DOC_CATEGRY)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (title, detail, link, sdate, edate, category))
            conn.commit()

        except Exception as e:
            print("Error:", e)

# -------------------------------
# రన్
# -------------------------------
if __name__ == "__main__":
    get_news()
    print("Scraping completed!")
    conn.close()