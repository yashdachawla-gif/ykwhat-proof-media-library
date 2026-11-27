# ============== CONFIGURATION ==============
# All IDs are already set for your Drive. Do not change unless you move folders.

# Google Drive / Sheets IDs (already created)
NEWS_MONITOR_SHEET_ID = "1L5CBNjtvqcCx1RzFfzs2aUlHNq9D0CzWDISFAwOjQuM"
NEWS_MONITOR_SHEET_NAME = "RSS_Inbox_v1"          # The tab that contains the news

PROOF_INDEX_SHEET_ID = "1187pm0OYz7J0JDJFiKsIGdxZ7i_6vmO2GCO2ae1tUE8"
PROOF_INDEX_SHEET_NAME = "Sheet1"                 # Default first tab

PHOTOS_FOLDER_ID = "1sUzgFbRvEQsXNo86RvBctDjiTL-K81OD"
CLIPS_FOLDER_ID = "11o7ZgVksT6kp-0aT6hf0GQbgFltioEid"
INBOX_FOLDER_ID = "1dcp8Q6bUxtuyojdzcR3adUoPym9XFs9X"

# How many latest news items to process per run
MAX_NEWS_PER_RUN = 8

# How many images to try to collect per news item
IMAGES_PER_NEWS = 4

# Minimum image size (width or height) to accept
MIN_IMAGE_DIMENSION = 600

# Search provider: "google" or "serpapi" or "none"
# You need the corresponding API key in GitHub Secrets
SEARCH_PROVIDER = "google"
