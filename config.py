# ============== CONFIGURATION ==============
# All IDs are already set for your Drive.

# Google Drive / Sheets IDs
NEWS_MONITOR_SHEET_ID = "1L5CBNjtvqcCx1RzFfzs2aUlHNq9D0CzWDISFAwOjQuM"
NEWS_MONITOR_SHEET_NAME = "RSS_Inbox_v1"

PROOF_INDEX_SHEET_ID = "1187pm0OYz7J0JDJFiKsIGdxZ7i_6vmO2GCO2ae1tUE8"
PROOF_INDEX_SHEET_NAME = "Sheet1"

# Original personal Drive folders (inside POLITICAL MEDIA SYSTEM)
# These work with OAuth (your own Gmail account)
PHOTOS_FOLDER_ID = "1sUzgFbRvEQsXNo86RvBctDjiTL-K81OD"      # 01_Photos
CLIPS_FOLDER_ID  = "11o7ZgVksT6kp-0aT6hf0GQbgFltioEid"      # 02_Video_Clips
INBOX_FOLDER_ID  = "1dcp8Q6bUxtuyojdzcR3adUoPym9XFs9X"      # 03_Inbox

# How many latest news items to process per run
MAX_NEWS_PER_RUN = 6

# How many images to try to collect per news item
IMAGES_PER_NEWS = 3

# Minimum image size (width or height) to accept
MIN_IMAGE_DIMENSION = 500

# Delay between DuckDuckGo requests (seconds)
SEARCH_DELAY = 2.5
