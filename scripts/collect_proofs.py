#!/usr/bin/env python3
"""
YKWHAT Proof Media Library - Automatic Collector (OAuth version)

Works with personal Gmail accounts.
Reads latest news → searches images with ddgs → downloads → renames → uploads to Drive → logs to INDEX.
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
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload
from googleapiclient.errors import HttpError

try:
    from ddgs import DDGS
except ImportError:
    from duckduckgo_search import DDGS

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger("proof-collector")

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

def get_credentials():
    """Build credentials from GitHub secrets (OAuth refresh token)."""
    client_id = os.environ.get("GOOGLE_CLIENT_ID")
    client_secret = os.environ.get("GOOGLE_CLIENT_SECRET")
    refresh_token = os.environ.get("GOOGLE_REFRESH_TOKEN")

    if not all([client_id, client_secret, refresh_token]):
        raise RuntimeError(
            "Missing OAuth secrets. Need GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, GOOGLE_REFRESH_TOKEN"
        )

    creds = Credentials(
        token=None,
        refresh_token=refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=client_id,
        client_secret=client_secret,
        scopes=SCOPES,
    )

    # Refresh the access token
    creds.refresh(Request())
    return creds

def get_services():
    creds = get_credentials()
    sheets = build("sheets", "v4", credentials=creds, cache_discovery=False)
    drive = build("drive", "v3", credentials=creds, cache_discovery=False)
    return sheets, drive

def clean_topic(text: str, max_words: int = 3) -> str:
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
            "headline": row[2] if len(row) > 2 else "",
            "url": row[5] if len(row) > 5 else "",
        })
    return news

def search_images_ddgs(query: str, num: int = 8) -> List[str]:
    links = []
    try:
        with DDGS() as ddgs:
            results = ddgs.images(
                query=query,
                region="in-en",
                safesearch="moderate",
                max_results=num,
            )
            for r in results:
                url = r.get("image") or r.get("url") or r.get("thumbnail")
                if url and url.startswith("http"):
                    links.append(url)
        log.info(f"  ddgs returned {len(links)} image candidates")
    except Exception as e:
        log.error(f"ddgs image search failed: {e}")
    return links

def download_image(url: str) -> Optional[bytes]:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "image/webp,image/apng,image/*,*/*;q=0.8",
        "Referer": "https://duckduckgo.com/",
    }
    try:
        r = requests.get(url, headers=headers, timeout=18)
        r.raise_for_status()
        content = r.content
        if len(content) < 8000:
            return None
        if not is_good_image(content):
            return None
        return content
    except Exception as e:
        log.debug(f"Download failed {url[:70]}... : {e}")
        return None

def upload_to_drive(drive_service, content: bytes, filename: str, folder_id: str, mime: str = "image/jpeg"):
    media = MediaIoBaseUpload(io.BytesIO(content), mimetype=mime, resumable=True)
    meta = {"name": filename, "parents": [folder_id]}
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

def process_news_item(sheets, drive, item: Dict, date_str: str) -> int:
    headline = item.get("headline", "").strip()
    if not headline or len(headline) < 12:
        return 0

    log.info(f"Processing: {headline[:90]}...")

    # Clean query for better English results
    clean_headline = re.sub(r"[^\x00-\x7F]+", " ", headline)  # remove non-ASCII
    query = f"{clean_headline[:80]} photo india"
    topic = clean_topic(clean_headline or headline, max_words=3)

    image_urls = search_images_ddgs(query, num=config.IMAGES_PER_NEWS + 6)
    time.sleep(config.SEARCH_DELAY)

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
            "Auto-collected (ddgs + OAuth)",
            "No",
            "New",
        ]
        append_to_index(sheets, row)
        saved += 1
        log.info(f"  ✓ Saved {filename}")

    return saved

def main():
    log.info("=== YKWHAT Proof Media Collector started (OAuth + ddgs) ===")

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
