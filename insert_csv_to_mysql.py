import csv
import pymysql
from datetime import datetime

# MySQL కనెక్షన్
conn = pymysql.connect(
    host="localhost",
    user="root",
    passwd="",
    db="news_scraper_db"
)
cur = conn.cursor()

# CSV file read చేయడం
with open("Deccan-Chronicle-Scraped-News.csv", 'r', encoding='utf-8') as f:
    reader = csv.reader(f)
    next(reader)  # Skip header row

    for row in reader:
        try:
            newswebsite = row[0]
            link = row[1]
            category = row[2]
            title = row[3]
            scraped_date = row[4]
            published_date = row[5]
            content = row[6]

            # MySQL insert
            cur.execute("""
                INSERT INTO kf_docmnt (DOC_TITL, DOC_DET, DOC_URL, DOC_SDATE, DOC_EDATE, DOC_CATEGRY)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (title, content, link, scraped_date, published_date, category))
            conn.commit()
            print(f"✅ Inserted: {title}")

        except Exception as e:
            print("❌ Error:", e)

conn.close()