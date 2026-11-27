# ============== CONFIGURATION ==============
# All IDs are already set for your Drive. Do not change unless you move folders.

# Google Drive / Sheets IDs (already created)
NEWS_MONITOR_SHEET_ID = "1L5CBNjtvqcCx1RzFfzs2aUlHNq9D0CzWDISFAwOjQuM"
NEWS_MONITOR_SHEET_NAME = "RSS_Inbox_v1"          # The tab that contains the news

PROOF_INDEX_SHEET_ID = "1187pm0OYz7J0JDJFiKsIGdxZ7i_6vmO2GCO2ae1tUE8"
PROOF_INDEX_SHEET_NAME = "Sheet1"                 # Default first tab

# === SHARED DRIVE folders (required for Service Account uploads) ===
# Root Shared Drive: https://drive.google.com/drive/folders/1LBuEKN9WEHu54i-nFEMfoZngT9_2jmdC
PHOTOS_FOLDER_ID = "15ROnBvRsdGX91toaFJ1pfhAsNwyD95ce"      # 01_Photos
CLIPS_FOLDER_ID = "1GgBH6A4GnSj1qY3NoFd5CLajQjq21oqT"       # 02_Video_Clips
INBOX_FOLDER_ID = "1iE86UG2p7UrWuufXL4zCHOc5xlFR_5x-"        # 03_Inbox

# How many latest news items to process per run
MAX_NEWS_PER_RUN = 6

# How many images to try to collect per news item
IMAGES_PER_NEWS = 3

# Minimum image size (width or height) to accept
MIN_IMAGE_DIMENSION = 500

# Delay between DuckDuckGo requests (seconds) - be polite
SEARCH_DELAY = 2.5
