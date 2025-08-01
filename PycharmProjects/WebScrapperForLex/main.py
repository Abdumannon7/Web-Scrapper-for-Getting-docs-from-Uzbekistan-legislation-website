import requests
from bs4 import BeautifulSoup


# Replace with the actual target URL
url_for_sections = "https://lex.uz/uz/classifiers/7300"  # <-- change this to the real URL

# Start a session and get the page
session = requests.Session()
response = session.get(url_for_sections)
soup = BeautifulSoup(response.text, 'html.parser')

# List to store (name, relative_url) pairs
results = []

# All clickable elements with lx_link class
for div in soup.find_all("div", class_="lx_link"):
    onclick = div.get("onclick", "")
    if "lxOpenUrl" in onclick:
        # Extract URL and text
        start = onclick.find("('") + 2
        end = onclick.find("')", start)
        link = onclick[start:end].strip()
        name = div.get_text(strip=True)
        results.append((name, link))


BASE_URL = "https://lex.uz"
full_link = BASE_URL + link
# Output results
for name, link in results:
    print(f"{name} => {full_link}")

print(results)
#
# # Session to maintain cookies
# session = requests.Session()
#
# # Step 1: Load the page to get VIEWSTATE and EVENTVALIDATION
# url = "https://lex.uz/uz/search/ext?&lang=4&okoz=22708"  # <-- Replace this with actual page URL
# response = session.get(url)
# soup = BeautifulSoup(response.text, 'html.parser')
#
# # Extract hidden fields needed for postback
# def get_value(name):
#     tag = soup.find('input', {'name': name})
#     return tag['value'] if tag else ''
#
# viewstate = get_value('__VIEWSTATE')
# viewstategenerator = get_value('__VIEWSTATEGENERATOR')
# eventvalidation = get_value('__EVENTVALIDATION')
#
# # Step 2: Create the post data to simulate __doPostBack
# post_data = {
#     '__EVENTTARGET': 'ucFoundActsControl$ctl00',
#     '__EVENTARGUMENT': '',
#     '__VIEWSTATE': viewstate,
#     '__VIEWSTATEGENERATOR': viewstategenerator,
#     '__EVENTVALIDATION': eventvalidation,
# }
#
# # Step 3: Send the POST request to trigger download
# download_response = session.post(url, data=post_data)
#
# # Step 4: Save the resulting file
# with open("output.doc", "wb") as f:
#     f.write(download_response.content)

import os
import re

# Base domain to construct full URLs
BASE_URL = "https://lex.uz"

# Your list of (name, relative_url)
entries = [
    ("Audio va video yozuvlar", "/uz/search/ext?&lang=4&okoz=9402"),
    ("Umumiy qoidalar", "/uz/search/ext?&lang=4&okoz=7302"),
    # ... Add all other entries here ...
]

# Helper to clean filenames
def sanitize_filename(text):
    return re.sub(r'[\\/*?:"<>|]', "_", text)

# Directory to save downloaded files
os.makedirs("downloads", exist_ok=True)

for name, relative_url in entries:
    try:
        url = BASE_URL + relative_url
        print(f"Processing: {name} => {url}")

        session = requests.Session()
        response = session.get(url)
        soup = BeautifulSoup(response.text, 'html.parser')

        # Extract form fields
        def get_value(field_name):
            tag = soup.find('input', {'name': field_name})
            return tag['value'] if tag else ''

        viewstate = get_value('__VIEWSTATE')
        viewstategenerator = get_value('__VIEWSTATEGENERATOR')
        eventvalidation = get_value('__EVENTVALIDATION')

        # Simulate __doPostBack for Word export
        post_data = {
            '__EVENTTARGET': 'ucFoundActsControl$ctl00',
            '__EVENTARGUMENT': '',
            '__VIEWSTATE': viewstate,
            '__VIEWSTATEGENERATOR': viewstategenerator,
            '__EVENTVALIDATION': eventvalidation,
        }

        download_response = session.post(url, data=post_data)

        # Save as .doc with sanitized name
        filename = sanitize_filename(name) + ".doc"
        filepath = os.path.join("downloads", filename)

        with open(filepath, "wb") as f:
            f.write(download_response.content)

        print(f"✅ Saved to {filepath}")

    except Exception as e:
        print(f"❌ Failed for {name}: {e}")