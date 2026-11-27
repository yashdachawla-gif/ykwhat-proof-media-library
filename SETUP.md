# YKWHAT Proof Media Library – Final Setup (OAuth)

This version works with **personal Gmail** accounts.

## One-time setup (15 minutes)

### Step 1 – Create OAuth credentials in Google Cloud

1. Go to: https://console.cloud.google.com/
2. Select your project (`ykwhat-proof`) or create a new one
3. Go to **APIs & Services → Credentials**
4. Click **+ CREATE CREDENTIALS → OAuth client ID**
5. Application type: **Desktop app**
6. Name: `YKWHAT Proof Collector`
7. Click **Create**
8. Download the JSON file and rename it to `client_secret.json`

### Step 2 – Enable required APIs

In the same project, enable these two APIs if not already enabled:
- Google Drive API
- Google Sheets API

### Step 3 – Get the Refresh Token (run once on your computer)

1. Put `client_secret.json` in the same folder as `scripts/get_refresh_token.py`
2. Install dependencies:
   ```bash
   pip install google-auth-oauthlib google-auth
   ```
3. Run:
   ```bash
   python scripts/get_refresh_token.py
   ```
4. A browser will open → login with **yashdachawla@gmail.com** → Allow
5. The script will print three values. Copy them.

### Step 4 – Add 3 secrets in GitHub

Go to:  
https://github.com/yashdachawla-gif/ykwhat-proof-media-library/settings/secrets/actions

Add these three secrets exactly:

| Name                    | Value                          |
|-------------------------|--------------------------------|
| `GOOGLE_CLIENT_ID`      | from the script                |
| `GOOGLE_CLIENT_SECRET`  | from the script                |
| `GOOGLE_REFRESH_TOKEN`  | from the script                |

### Step 5 – Run the workflow

1. Go to Actions tab
2. Click **Collect Proof Media** → **Run workflow**
3. Wait 2–3 minutes
4. Check the folder:  
   https://drive.google.com/drive/folders/1sUzgFbRvEQsXNo86RvBctDjiTL-K81OD

Photos should appear with names like:
`Proof_2026-11-28_TopicName_001.jpg`

After the first successful run it will continue every hour automatically.
