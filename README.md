# YouTube Social Media Analytics – Mini Project

A beginner-friendly Python dashboard that searches YouTube videos and analyzes:
- Video views, likes, and comment counts
- Basic engagement rate: `(likes + comments) / views × 100`
- Views-versus-likes and comments charts
- Sentiment (positive, neutral, negative) of public comments
- CSV downloads for video metrics and comment sentiment

## 1. Requirements
- Windows 10/11
- Python 3.10 or newer
- VS Code
- A Google account and a YouTube Data API v3 key

## 2. Get a YouTube API key
1. Open https://console.cloud.google.com/
2. Create or select a Google Cloud project.
3. Open **APIs & Services → Library**.
4. Search for **YouTube Data API v3** and click **Enable**.
5. Open **APIs & Services → Credentials → Create Credentials → API key**.
6. Copy the key. Restrict it to YouTube Data API v3 where possible. Never publish it.

## 3. Run in VS Code (Windows)
1. Extract this ZIP folder.
2. Open the extracted `youtube_social_media_analytics` folder in VS Code.
3. Open Terminal → New Terminal.
4. Create a virtual environment:

   ```powershell
   py -m venv venv
   ```

5. Activate it:

   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use Command Prompt and run:
   `venv\\Scripts\\activate.bat`

6. Install packages:

   ```powershell
   py -m pip install -r requirements.txt
   ```

7. Start the app:

   ```powershell
   streamlit run app.py
   ```

8. A browser tab opens. Enter your API key in the left sidebar, enter a topic, choose a maximum of 5–100 videos, and click **Fetch YouTube data**. Search results are paginated across channels; larger result counts use more API quota.

## 4. Sample mode
Before entering an API key, the dashboard displays sample video records from `sample_data/sample_videos.csv`. These are illustrative sample values, not live YouTube data.

## 5. Project structure

```text
youtube_social_media_analytics/
├── app.py
├── requirements.txt
├── README.md
└── sample_data/
    └── sample_videos.csv
```

## 6. Important notes
- This project uses the official YouTube Data API v3.
- Only public data returned by the API is analyzed.
- Some videos have hidden like counts or disabled comments.
- Comment retrieval can fail when comments are disabled, restricted, or unavailable.
- API quotas apply. Avoid repeatedly fetching large amounts of data.
- VADER is a simple rule-based sentiment tool; it may misclassify sarcasm, slang, emojis, and mixed-language comments.
- Do not upload your API key to GitHub or share it in screenshots.

## 7. Mini-project modules
1. Data collection – YouTube Data API.
2. Data processing – pandas.
3. Engagement analysis – likes, comments, views, engagement rate.
4. Sentiment analysis – VADER on retrieved comments.
5. Visualization – Streamlit and Plotly.
6. Report/export – CSV downloads.

## 8. Suggested future enhancements
- Date-range filtering
- Channel-level comparison
- Keyword and hashtag analysis
- Multilingual sentiment model
- Store historical results in SQLite
