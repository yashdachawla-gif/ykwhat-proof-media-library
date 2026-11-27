# YKWHAT Proof Media Library

**Fully automatic** collection of photos related to the news that appears in your **YKWHAT - News Monitor** sheet.

### How it works

1. News Monitor sheet receives new headlines (already working).
2. Every 4 hours a GitHub Action runs.
3. It reads the latest headlines.
4. It searches for related photos using **free DuckDuckGo search** (`ddgs` – no API key, no limits).
5. Downloads → renames with strict convention → uploads to your Drive.
6. Logs every file in the **Proof Media INDEX** sheet.
7. Arena AI can later pull from this library when making reels.

### Drive Structure (already created)

```
POLITICAL MEDIA SYSTEM/
└── 10 - Proof Media Library/
    ├── Proof Media INDEX          ← Master tracker
    ├── 01_Photos/
    ├── 02_Video_Clips/
    └── 03_Inbox/
```

**Links**
- Library folder: https://drive.google.com/drive/folders/1K07F9VYiJ7gPJg9aQ41e8lFyi5kgJdE4
- INDEX sheet: https://docs.google.com/spreadsheets/d/1187pm0OYz7J0JDJFiKsIGdxZ7i_6vmO2GCO2ae1tUE8/edit

### Naming Convention (enforced by the script)

```
Proof_YYYY-MM-DD_Topic_ShortTitle_001.jpg
```

Example: `Proof_2026-11-28_Parliament_SpecialSitting_001.jpg`

---

## Current Status

Code is ready and uses free unlimited search.

**You only need to add one secret** (see [SETUP.md](SETUP.md)).

After that the system is 100% automatic.

---

## Quick Start

1. Follow **SETUP.md** (add the single secret `GOOGLE_SERVICE_ACCOUNT_JSON`)
2. Go to Actions → Collect Proof Media → Run workflow
3. Check Drive + INDEX sheet

That’s it.
