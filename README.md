# YKWHAT Proof Media Library

Automatic collection and organization of **photos** and **short video clips** (proofs) related to news stories for reel making.

## Goal

When new news appears in the **YKWHAT - News Monitor** sheet, this system helps collect related visual proofs from the internet and saves them cleanly into Google Drive so Arena AI (or you) can use them while making reels.

## Google Drive Structure (Already Created)

```
POLITICAL MEDIA SYSTEM/
└── 10 - Proof Media Library/
    ├── Proof Media INDEX          ← Master tracker sheet
    ├── 01_Photos/
    ├── 02_Video_Clips/
    └── 03_Inbox/                  ← Temporary drop zone
```

**Folder links:**
- Proof Media Library: https://drive.google.com/drive/folders/1K07F9VYiJ7gPJg9aQ41e8lFyi5kgJdE4
- INDEX sheet: https://docs.google.com/spreadsheets/d/1187pm0OYz7J0JDJFiKsIGdxZ7i_6vmO2GCO2ae1tUE8/edit

## Naming Convention (Strict)

Every file must follow this format:

```
Proof_YYYY-MM-DD_Topic_ShortTitle_###.ext
```

Examples:
- `Proof_2026-11-27_Parliament_SpecialSitting_001.jpg`
- `Proof_2026-11-27_Parliament_SpecialSitting_clip_15s.mp4`
- `Proof_2026-11-27_Modi_Rally_Delhi_002.jpg`

Rules:
- Date in ISO format
- Topic in PascalCase or short English
- ShortTitle = 1-3 words max
- Sequential number 001, 002...
- Photos go to `01_Photos/`
- Video clips go to `02_Video_Clips/`

## How the System Works (Recommended Flow)

1. News comes into **YKWHAT - News Monitor** sheet (already working).
2. You (or Arena) decide which stories need visual proofs.
3. Collect images / short clips from reliable sources (news sites, official accounts, X, public Instagram posts).
4. Rename using the convention above.
5. Upload to the correct folder (`01_Photos` or `02_Video_Clips`).
6. Immediately log the row in **Proof Media INDEX** sheet.

### Semi-automatic helpers (coming next)
- Browser bookmarklet / extension that sends selected media to Drive
- GitHub Action that can be triggered to process a list of source URLs
- Later: scheduled job that reads latest headlines and suggests search queries

## Important Reality about Full Automation

Fully automatic high-quality collection from **Instagram** + all websites is difficult because:
- Instagram actively blocks scrapers
- Copyright and fair-use issues
- Quality of auto-downloaded media is often poor

Best long-term approach:
- Keep the INDEX + clean folders (done)
- Use this repo for scripts and automation
- Start semi-manual (highest quality)
- Add automation step-by-step

## Next Steps

1. Share the **Proof Media INDEX** sheet with the same account Arena uses (Viewer is enough).
2. When you want, we can add a Python script + GitHub Action that:
   - Reads latest rows from News Monitor
   - Generates good search queries
   - Uses public image search APIs where possible
   - Logs everything properly

---
Created for YKWHAT political reels pipeline.
