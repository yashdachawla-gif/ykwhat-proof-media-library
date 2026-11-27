#!/usr/bin/env python3
"""
YKWHAT Proof Media Library - Automatic Collector

Reads latest news from YKWHAT - News Monitor sheet,
searches for related images, downloads them,
renames with the strict Proof_ naming convention,
uploads to Drive, and logs into Proof Media INDEX.

Fully automatic once Google Service Account + search API key are configured.
"""

import os
import io
import re
import json
import hashlib
import logging
from datetime import datetime, timezone
from typing import List, Dict, Optional, Tuple

import requests
from PIL import Image
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload
from googleapiclient.errors import HttpError

# Local config
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

# --------------- Logging ---------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger("proof-collector")

# --------------- Google Auth ---------------
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

def get_credentials():
    """Load Service Account credentials from environment or file."""
    # GitHub Actions: secret is stored as JSON string
    sa_json = os.environ.get("GOOGLE_SERVICE_ACCOUNT_JSON")
    if sa_json:
        info = json.loads(sa_json)
        return service_account.Credentials.from_service_account_info(info, scopes=SCOPES)

    # Local testing fallback
    if os.path.exists("service_account.json"):
        return service_account.Credentials.from_service_account_file(
            "service_account.json", scopes=SCOPES
        )

    raise RuntimeError(
        "No Google credentials found. "
        "Set GOOGLE_SERVICE_ACCOUNT_JSON secret or place service_account.json in root."
    )

def get_services():
    creds = get_credentials()
    sheets = build("sheets", "v4", credentials=creds, cache_discovery=False)
    drive = build("drive", "v3", credentials=creds, cache_discovery=False)
    return sheets, drive

# --------------- Helpers ---------------
def clean_topic(text: str, max_words: int = 3) -> str:
    """Create a clean PascalCase short topic from headline."""
    # Remove special chars, keep letters and numbers
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    words = [w for w in text.split() if len(w) > 2][:max_words]
    if not words:
        words = ["News"]
    return "".join(w.capitalize() for w in words)

def make_proof_name(date_str: str, topic: str, idx: int, ext: str = "jpg") -> str:
    """Proof_YYYY-MM-DD_Topic_ShortTitle_001.jpg"""
    return f"Proof_{date_str}_{topic}_{idx:03d}.{ext}"

def is_good_image(content: bytes) -> bool:
    """Quick quality check."""
    try:
        img = Image.open(io.BytesIO(content))
        w, h = img.size
        if w < config.MIN_IMAGE_DIMENSION and h < config.MIN_IMAGE_DIMENSION:
            return False
        if img.format not in ("JPEG", "PNG", "WEBP"):
            return False
        return True
    except Exception:
        return False

# --------------- News Reading ---------------
def get_latest_news(sheets_service, max_items: int = 8) -> List[Dict]:
    """Read the newest rows from the News Monitor sheet."""
    result = sheets_service.spreadsheets().values().get(
        spreadsheetId=config.NEWS_MONITOR_SHEET_ID,
        range=f"{config.NEWS_MONITOR_SHEET_NAME}!A2:G",
        majorDimension="ROWS",
    ).execute()

    rows = result.get("values", [])
    if not rows:
        log.warning("No news rows found in Monitor sheet")
        return []

    # Newest first (sheet appears to append, so reverse)
    rows = list(reversed(rows))[:max_items]

    news = []
    for row in rows:
        if len(row) < 6:
            continue
        news.append({
            "detected": row[0] if len(row) > 0 else "",
            "category": row[1] if len(row) > 1 else "",
            "headline": row[2] if len(row) > 2 else "",
            "publisher": row[3] if len(row) > 3 else "",
            "published": row[4] if len(row) > 4 else "",
            "url": row[5] if len(row) > 5 else "",
            "rss_id": row[6] if len(row) > 6 else "",
        })
    return news

# --------------- Image Search ---------------
def search_images_google(query: str, num: int = 6) -> List[str]:
    """Google Custom Search JSON API for images."""
    api_key = os.environ.get("GOOGLE_CSE_API_KEY")
    cx = os.environ.get("GOOGLE_CSE_CX")
    if not api_key or not cx:
        log.warning("GOOGLE_CSE_API_KEY or GOOGLE_CSE_CX missing — skipping Google search")
        return []

    url = "https://www.googleapis.com/customsearch/v1"
    params = {
        "key": api_key,
        "cx": cx,
        "q": query,
        "searchType": "image",
        "num": min(num, 10),
        "safe": "active",
        "imgSize": "large",
        "fileType": "jpg",
    }
    try:
        r = requests.get(url, params=params, timeout=15)
        r.raise_for_status()
        data = r.json()
        links = []
        for item in data.get("items", []):
            link = item.get("link")
            if link and link.startswith("http"):
                links.append(link)
        return links
    except Exception as e:
        log.error(f"Google CSE error: {e}")
        return []

def search_images_serpapi(query: str, num: int = 6) -> List[str]:
    """SerpAPI Google Images (more reliable, paid)."""
    api_key = os.environ.get("SERPAPI_KEY")
    if not api_key:
        return []

    url = "https://serpapi.com/search"
    params = {
        "engine": "google_images",
        "q": query,
        "api_key": api_key,
        "num": num,
        "imgsz": "l",
    }
    try:
        r = requests.get(url, params=params, timeout=20)
        r.raise_for_status()
        data = r.json()
        links = []
        for img in data.get("images_results", [])[:num]:
            link = img.get("original") or img.get("thumbnail")
            if link:
                links.append(link)
        return links
    except Exception as e:
        log.error(f"SerpAPI error: {e}")
        return []

def search_images(query: str, num: int = 6) -> List[str]:
    provider = config.SEARCH_PROVIDER.lower()
    if provider == "serpapi":
        return search_images_serpapi(query, num)
    elif provider == "google":
        return search_images_google(query, num)
    else:
        log.warning("No search provider configured")
        return []

# --------------- Download & Upload ---------------
def download_image(url: str) -> Optional[bytes]:
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; YKWHAT-ProofBot/1.0)",
        "Accept": "image/webp,image/apng,image/*,*/*;q=0.8",
    }
    try:
        r = requests.get(url, headers=headers, timeout=20, stream=True)
        r.raise_for_status()
        content = r.content
        if len(content) < 10_000:  # too small
            return None
        if not is_good_image(content):
            return None
        return content
    except Exception as e:
        log.debug(f"Download failed {url[:60]}... : {e}")
        return None

def upload_to_drive(drive_service, content: bytes, filename: str, folder_id: str, mime: str = "image/jpeg") -> Optional[str]:
    """Upload bytes to Drive folder. Returns file ID."""
    media = MediaIoBaseUpload(io.BytesIO(content), mimetype=mime, resumable=True)
    meta = {
        "name": filename,
        "parents": [folder_id],
    }
    try:
        file = drive_service.files().create(
            body=meta,
            media_body=media,
            fields="id, webViewLink",
            supportsAllDrives=True,
        ).execute()
        return file.get("id"), file.get("webViewLink")
    except HttpError as e:
        log.error(f"Upload failed for {filename}: {e}")
        return None, None

def append_to_index(sheets_service, row: List[str]):
    """Append one row to Proof Media INDEX."""
    try:
        sheets_service.spreadsheets().values().append(
            spreadsheetId=config.PROOF_INDEX_SHEET_ID,
            range=f"{config.PROOF_INDEX_SHEET_NAME}!A:L",
            valueInputOption="USER_ENTERED",
            insertDataOption="INSERT_ROWS",
            body={"values": [row]},
        ).execute()
    except Exception as e:
        log.error(f"Failed to log to INDEX: {e}")

# --------------- Main Logic ---------------
def process_news_item(sheets, drive, item: Dict, date_str: str) -> int:
    """Process one news headline. Returns number of proofs saved."""
    headline = item.get("headline", "").strip()
    if not headline or len(headline) < 15:
        return 0

    log.info(f"Processing: {headline[:80]}...")

    # Build search query
    query = f"{headline} India politics news photo"
    topic = clean_topic(headline, max_words=3)

    image_urls = search_images(query, num=config.IMAGES_PER_NEWS + 4)
    if not image_urls:
        log.warning("No images found for this headline")
        return 0

    saved = 0
    for i, url in enumerate(image_urls, start=1):
        if saved >= config.IMAGES_PER_NEWS:
            break

        content = download_image(url)
        if not content:
            continue

        # Decide extension
        ext = "jpg"
        if ".png" in url.lower():
            ext = "png"

        filename = make_proof_name(date_str, topic, saved + 1, ext)
        file_id, link = upload_to_drive(drive, content, filename, config.PHOTOS_FOLDER_ID)

        if not file_id:
            continue

        # Log to INDEX
        proof_id = f"P-{date_str.replace('-', '')}-{saved+1:03d}"
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
        row = [
            proof_id,
            now,
            headline[:120],
            url,
            "Photo",
            filename,
            "01_Photos",
            link or "",
            topic,
            "Auto-collected",
            "No",
            "New",
        ]
        append_to_index(sheets, row)
        saved += 1
        log.info(f"  Saved {filename}")

    return saved

def main():
    log.info("=== YKWHAT Proof Media Collector started ===")

    try:
        sheets, drive = get_services()
    except Exception as e:
        log.error(f"Auth failed: {e}")
        return 1

    news_list = get_latest_news(sheets, max_items=config.MAX_NEWS_PER_RUN)
    if not news_list:
        log.info("No news to process")
        return 0

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    total_saved = 0

    for item in news_list:
        try:
            count = process_news_item(sheets, drive, item, today)
            total_saved += count
        except Exception as e:
            log.error(f"Error processing item: {e}")
            continue

    log.info(f"=== Finished. Total proofs saved this run: {total_saved} ===")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
