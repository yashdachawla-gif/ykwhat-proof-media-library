#!/usr/bin/env python3
"""
YKWHAT Proof Media Library - Automatic Collector

Reads latest news from YKWHAT - News Monitor sheet,
searches for related images using free DuckDuckGo (ddgs),
downloads them, renames with the strict Proof_ naming convention,
uploads to Drive, and logs into Proof Media INDEX.

Fully automatic once Google Service Account is configured.
No paid API keys required.
"""

import os
import io
import re
import json
import time
import logging
from datetime import datetime, timezone
from typing import List, Dict, Optional

import requests
from PIL import Image
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload
from googleapiclient.errors import HttpError

# DuckDuckGo metasearch (free, no API key)
try:
    from ddgs import DDGS
except ImportError:
    from duckduckgo_search import DDGS  # fallback for older name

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
    sa_json = os.environ.get("GOOGLE_SERVICE_ACCOUNT_JSON")
    if sa_json:
        info = json.loads(sa_json)
        return service_account.Credentials.from_service_account_info(info, scopes=SCOPES)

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
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    words = [w for w in text.split() if len(w) > 2][:max_words]
    if not words:
        words = ["News"]
    return "".join(w.capitalize() for w in words)

def make_proof_name(date_str: str, topic: str, idx: int, ext: str = "jpg") -> str:
    return f"Proof_{date_str}_{topic}_{idx:03d}.{ext}"

def is_good_image(content: bytes) -> bool:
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
def get_latest_news(sheets_service, max_items: int = 6) -> List[Dict]:
    result = sheets_service.spreadsheets().values().get(
        spreadsheetId=config.NEWS_MONITOR_SHEET_ID,
        range=f"{config.NEWS_MONITOR_SHEET_NAME}!A2:G",
        majorDimension="ROWS",
    ).execute()

    rows = result.get("values", [])
    if not rows:
        log.warning("No news rows found in Monitor sheet")
        return []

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

# --------------- Image Search (DuckDuckGo - free) ---------------
def search_images_ddgs(query: str, num: int = 8) -> List[str]:
    """Free image search via ddgs (DuckDuckGo metasearch). No API key needed."""
    links = []
    try:
        with DDGS() as ddgs:
            results = ddgs.images(
                query=query,
                region="in-en",          # India English bias
                safesearch="moderate",
                max_results=num,
            )
            for r in results:
                # Prefer full image URL
                url = r.get("image") or r.get("url") or r.get("thumbnail")
                if url and url.startswith("http"):
                    links.append(url)
        log.info(f"  ddgs returned {len(links)} image candidates")
    except Exception as e:
        log.error(f"ddgs image search failed: {e}")
    return links

def search_images(query: str, num: int = 8) -> List[str]:
    return search_images_ddgs(query, num)

# --------------- Download & Upload ---------------
def download_image(url: str) -> Optional[bytes]:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "image/webp,image/apng,image/*,*/*;q=0.8",
        "Referer": "https://duckduckgo.com/",
    }
    try:
        r = requests.get(url, headers=headers, timeout=18, stream=True)
        r.raise_for_status()
        content = r.content
        if len(content) < 8_000:
            return None
        if not is_good_image(content):
            return None
        return content
    except Exception as e:
        log.debug(f"Download failed {url[:70]}... : {e}")
        return None

def upload_to_drive(drive_service, content: bytes, filename: str, folder_id: str, mime: str = "image/jpeg"):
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
    headline = item.get("headline", "").strip()
    if not headline or len(headline) < 12:
        return 0

    log.info(f"Processing: {headline[:90]}...")

    # Better search query for political news photos
    query = f"{headline} photo"
    topic = clean_topic(headline, max_words=3)

    image_urls = search_images(query, num=config.IMAGES_PER_NEWS + 5)
    time.sleep(config.SEARCH_DELAY)  # polite delay

    if not image_urls:
        log.warning("No images found for this headline")
        return 0

    saved = 0
    for url in image_urls:
        if saved >= config.IMAGES_PER_NEWS:
            break

        content = download_image(url)
        if not content:
            continue

        ext = "jpg"
        if ".png" in url.lower().split("?")[0]:
            ext = "png"

        filename = make_proof_name(date_str, topic, saved + 1, ext)
        file_id, link = upload_to_drive(drive, content, filename, config.PHOTOS_FOLDER_ID)

        if not file_id:
            continue

        proof_id = f"P-{date_str.replace('-', '')}-{saved+1:03d}"
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
        row = [
            proof_id,
            now,
            headline[:140],
            url,
            "Photo",
            filename,
            "01_Photos",
            link or "",
            topic,
            "Auto-collected (ddgs)",
            "No",
            "New",
        ]
        append_to_index(sheets, row)
        saved += 1
        log.info(f"  ✓ Saved {filename}")

    return saved

def main():
    log.info("=== YKWHAT Proof Media Collector started (ddgs free search) ===")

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
