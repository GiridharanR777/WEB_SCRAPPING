from selenium import webdriver
from selenium.webdriver.common.by import By
from bs4 import BeautifulSoup
import requests
import pandas as pd
import json
import time
import threading
import asyncio

chrome_options = webdriver.ChromeOptions()
driver = webdriver.Chrome(options=chrome_options)

driver.get("file:///C:/Users/Girid/OneDrive/Desktop/indeed_scrapper/pracjob.html")
time.sleep(2)  # wait for JS rendering

jobs = []

# Dynamically get total pages from JS variable in HTML
total_pages = driver.execute_script("return Math.ceil(jobs.length / pageSize);")
page_size = driver.execute_script("return pageSize;")

for page in range(1, total_pages + 1):
    # Execute JS to render the current page
    driver.execute_script(
        f"currentPage = {page}; renderJobs(jobs.slice(({page}-1)*{page_size}, {page}*{page_size}));"
    )
    time.sleep(1)  # wait for JS to update DOM

    # Scrape all job cards on the page
    job_cards = driver.find_elements(By.CLASS_NAME, "job-card")
    for card in job_cards:
        title = card.find_element(By.TAG_NAME, "a").text
        link = card.find_element(By.TAG_NAME, "a").get_attribute("href")
        spans = card.find_elements(By.TAG_NAME, "span")
        company = spans[0].text.replace("Company: ", "")
        location = spans[1].text.replace("Location: ", "")
        experience = spans[2].text.replace("Experience: ", "")
        salary = spans[3].text.replace("Salary: ", "")
        type_ = spans[4].text.replace("Type: ", "")
        rating = spans[5].text.replace("Rating: ", "").split()[0]
        reviews = spans[5].text.split("(")[1].replace(" reviews)","")

        jobs.append({
            "Title": title,
            "Company": company,
            "Location": location,
            "Experience": experience,
            "Salary": salary,
            "Type": type_,
            "Rating": rating,
            "Reviews": reviews,
            "Link": link
        })

driver.quit()

# Optional: Filter jobs (e.g., salary > 5L)
def parse_salary(s):
    return int(s.replace("₹","").replace(",","").split()[0])

filtered_jobs = [job for job in jobs if parse_salary(job['Salary']) > 500000]

# Save data
df = pd.DataFrame(filtered_jobs)
df.to_csv("jobs_all_pages.csv", index=False, encoding="utf-8-sig")
df.to_excel("jobs_all_pages.xlsx", index=False)
with open("jobs_all_pages.json", "w", encoding="utf-8") as f:
    json.dump(filtered_jobs, f, ensure_ascii=False, indent=4)

print(f"🎉 Scraping complete! {len(filtered_jobs)} jobs saved.")
