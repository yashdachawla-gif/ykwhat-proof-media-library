# YKWHAT Proof Media Library

Fully automatic proof photo collector for political reels.

## How it works
1. Reads latest headlines from **YKWHAT - News Monitor** sheet
2. Searches free DuckDuckGo for related photos
3. Downloads, renames (`Proof_YYYY-MM-DD_Topic_001.jpg`)
4. Uploads to your Google Drive folder
5. Logs everything in **Proof Media INDEX** sheet

Runs every hour via GitHub Actions.

## Setup
See [SETUP.md](SETUP.md) for the complete one-time OAuth instructions.

## Folders
- Photos go to: `10 - Proof Media Library / 01_Photos`
- INDEX sheet tracks everything
