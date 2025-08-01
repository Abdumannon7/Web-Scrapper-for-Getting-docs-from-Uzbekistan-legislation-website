import requests
from bs4 import BeautifulSoup
import os
import re
import time

# Step 1: Scrape all (name, link) pairs from the main page
url_for_sections = "https://lex.uz/uz/classifiers/7300"
session = requests.Session()
response = session.get(url_for_sections)
soup = BeautifulSoup(response.text, 'html.parser')

results = []

for div in soup.find_all("div", class_="lx_link"):
    onclick = div.get("onclick", "")
    if "lxOpenUrl" in onclick:
        start = onclick.find("('") + 2
        end = onclick.find("')", start)
        link = onclick[start:end].strip()
        name = div.get_text(strip=True)
        results.append((name, link))

# Step 2: Loop through each result and trigger Word export
BASE_URL = "https://lex.uz"
os.makedirs("downloads", exist_ok=True)

def sanitize_filename(text):
    return re.sub(r'[\\/*?:"<>|]', "_", text)

for name, relative_url in results:
    try:
        full_url = BASE_URL + relative_url
        print(f"Processing: {name} -> {full_url}")

        # Step 1: Load the target page
        response = session.get(full_url)
        soup = BeautifulSoup(response.text, 'html.parser')

        # Extract postback form fields
        def get_value(field):
            tag = soup.find('input', {'name': field})
            return tag['value'] if tag else ''

        viewstate = get_value('__VIEWSTATE')
        viewstategenerator = get_value('__VIEWSTATEGENERATOR')
        eventvalidation = get_value('__EVENTVALIDATION')

        if not viewstate:
            print(f"❌ Skipping {name} — __VIEWSTATE not found")
            continue

        # Step 2: Create the postback payload
        post_data = {
            '__EVENTTARGET': 'ucFoundActsControl$ctl00',
            '__EVENTARGUMENT': '',
            '__VIEWSTATE': viewstate,
            '__VIEWSTATEGENERATOR': viewstategenerator,
            '__EVENTVALIDATION': eventvalidation,
        }

        # Step 3: Trigger download
        download_response = session.post(full_url, data=post_data)

        # Step 4: Save the file
        filename = sanitize_filename(name) + ".doc"
        filepath = os.path.join("downloads", filename)

        with open(filepath, "wb") as f:
            f.write(download_response.content)

        print(f"✅ Saved: {filepath}")
        time.sleep(1)  # avoid hammering server

    except Exception as e:
        print(f"❌ Failed for {name}: {e}")
