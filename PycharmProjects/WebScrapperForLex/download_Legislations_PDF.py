import requests
from bs4 import BeautifulSoup
import os
import re
import json

# Load URLs and titles from JSON file
def load_links_from_json(json_file_path):
    with open(json_file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

# Load the extracted links
JSON_FILE = "/Users/adon/PycharmProjects/WebScrapperForLex/extracted_links.json"
links_data = load_links_from_json(JSON_FILE)

BASE_URL = "https://lex.uz"
os.makedirs("Legislation list", exist_ok=True)


def sanitize_filename(text):
    # Remove invalid characters and limit length
    sanitized = re.sub(r'[\\/*?:"<>|]', "_", text)
    # Limit filename length to avoid filesystem issues
    if len(sanitized) > 200:
        sanitized = sanitized[:200]
    return sanitized.strip()

print(f"📚 Starting download of {len(links_data)} legislations...")

for i, (page_url, title) in enumerate(links_data.items(), 1):
    try:
        print(f"🔍 [{i}/{len(links_data)}] Checking page: {page_url}")
        response = requests.get(page_url)
        soup = BeautifulSoup(response.text, 'html.parser')

        # First, try to find PDF download link
        pdf_download_div = soup.find('div', onclick=lambda x: x and "openUrl('/uz/pdfs/" in x)
        
        if pdf_download_div:
            # PDF is available - download PDF
            print(f"📄 Found PDF download link")
            onclick = pdf_download_div['onclick']
            start = onclick.find("('") + 2
            end = onclick.find("')", start)
            pdf_path = onclick[start:end]
            download_url = BASE_URL + pdf_path
            
            # Use the title from JSON as filename
            filename = f"{sanitize_filename(title)}.pdf"
            filepath = os.path.join("Legislation list", filename)
            file_extension = "PDF"
            
        else:
            # No PDF available, try to find DOC download link
            doc_download_div = soup.find('div', onclick=lambda x: x and "downloadDoc()" in x) or \
                              soup.find('div', class_="docContentHeader__item-link", title="MS Word ga saqlash")
            
            if doc_download_div:
                print(f"📝 No PDF found, but found DOC download link")
                
                # Use the JavaScript method: page_url + ?type=doc
                download_url = page_url + "?type=doc"
                
                # Use the title from JSON as filename
                filename = f"{sanitize_filename(title)}.doc"
                filepath = os.path.join("Legislation list", filename)
                file_extension = "DOC"
                
            else:
                print(f"❌ No PDF or DOC download link found on {page_url}")
                continue

        # Skip if file already exists
        if os.path.exists(filepath):
            print(f"⏭️  Already exists: {filename}")
            continue

        # Download the file (both PDF and DOC)
        file_response = requests.get(download_url)
        if file_response.status_code == 200:
            with open(filepath, "wb") as f:
                f.write(file_response.content)
            print(f"✅ [{i}/{len(links_data)}] Saved {file_extension}: {filename}")
        else:
            print(f"❌ Failed to download {download_url} (Status: {file_response.status_code})")

    except Exception as e:
        print(f"❌ Error on {page_url}: {e}")

print("📄 Download process completed!")
