import os
import re
import pandas as pd
import streamlit as st
import plotly.express as px
import certifi
import httplib2
from googleapiclient.discovery import build
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

st.set_page_config(page_title="YouTube Social Media Analytics", page_icon="ðŸ“Š", layout="wide")
st.title("ðŸ“Š YouTube Social Media Analytics")
st.caption("Mini project â€¢ Analyze video performance, audience engagement, and comment sentiment.")

def youtube_client(api_key):
    http = httplib2.Http(ca_certs=certifi.where(), timeout=30)
    return build(
        "youtube",
        "v3",
        developerKey=api_key,
        http=http,
        client_options={"api_endpoint": "https://www.googleapis.com/"},
    )

def fetch_videos(api, query, max_results):
    ids = []
    page_token = None
    while len(ids) < max_results:
        search = api.search().list(
            part="snippet", q=query, type="video",
            maxResults=min(50, max_results - len(ids)),
            order="relevance", pageToken=page_token
        ).execute()
        ids.extend(item["id"]["videoId"] for item in search.get("items", []))
        page_token = search.get("nextPageToken")
        if not page_token:
            break
    if not ids:
        return pd.DataFrame()
    rows = []
    for start in range(0, len(ids), 50):
        details = api.videos().list(
            part="snippet,statistics,contentDetails",
            id=",".join(ids[start:start + 50])
        ).execute()
        for v in details.get("items", []):
            s, stt = v.get("snippet", {}), v.get("statistics", {})
            rows.append({
                "video_id": v["id"],
                "title": s.get("title", ""),
                "channel": s.get("channelTitle", ""),
                "published_at": s.get("publishedAt", "")[:10],
                "views": int(stt.get("viewCount", 0)),
                "likes": int(stt.get("likeCount", 0)),
                "comments": int(stt.get("commentCount", 0)),
                "url": "https://www.youtube.com/watch?v=" + v["id"]
            })
    return pd.DataFrame(rows).sort_values("views", ascending=False)

def fetch_comments(api, video_id, max_comments=100):
    comments = []
    token = None
    while len(comments) < max_comments:
        response = api.commentThreads().list(
            part="snippet", videoId=video_id, maxResults=min(100, max_comments-len(comments)),
            pageToken=token, textFormat="plainText", order="relevance"
        ).execute()
        for item in response.get("items", []):
            snippet = item["snippet"]["topLevelComment"]["snippet"]
            comments.append({
                "author": snippet.get("authorDisplayName", "Viewer"),
                "comment": snippet.get("textDisplay", ""),
                "likes": int(snippet.get("likeCount", 0)),
                "published_at": snippet.get("publishedAt", "")[:10]
            })
        token = response.get("nextPageToken")
        if not token:
            break
    return pd.DataFrame(comments)

def sentiment_label(text):
    score = analyzer.polarity_scores(str(text))["compound"]
    if score >= 0.05:
        return "Positive"
    if score <= -0.05:
        return "Negative"
    return "Neutral"

analyzer = SentimentIntensityAnalyzer()

with st.sidebar:
    st.header("Project settings")
    api_key = st.text_input("YouTube Data API key", type="password", help="Paste your own Google Cloud API key.")
    query = st.text_input("Search topic across channels", value="technology")
    max_results = st.slider("Maximum videos to fetch", 5, 100, 100, step=5)
    run = st.button("Fetch YouTube data", type="primary", use_container_width=True)
    st.markdown("---")
    st.caption("Your API key is used only for this session. Do not share it or commit it to GitHub.")

if run:
    if not api_key.strip():
        st.error("Enter your YouTube Data API key in the sidebar.")
    else:
        try:
            with st.spinner(f"Fetching up to {max_results} public YouTube videos..."):
                api = youtube_client(api_key.strip())
                videos = fetch_videos(api, query, max_results)
                st.session_state["videos"] = videos
                st.session_state["api_key"] = api_key.strip()
                st.session_state["query"] = query
        except Exception as e:
            st.error("Could not fetch data. Check your API key, API enablement, quota, and internet connection.")
            st.code(str(e))

videos = st.session_state.get("videos")
if videos is None:
    st.info("Enter a YouTube Data API key, choose a search topic, and click **Fetch YouTube data** to search across channels (up to 100 videos). You can also explore the sample data below.")
    sample_path = os.path.join(os.path.dirname(__file__), "sample_data", "sample_videos.csv")
    videos = pd.read_csv(sample_path)

if not videos.empty:
    total_views = int(videos["views"].sum())
    total_likes = int(videos["likes"].sum())
    total_comments = int(videos["comments"].sum())
    engagement = ((total_likes + total_comments) / total_views * 100) if total_views else 0
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Videos analyzed", len(videos))
    c2.metric("Total views", f"{total_views:,}")
    c3.metric("Total likes", f"{total_likes:,}")
    c4.metric("Engagement rate", f"{engagement:.2f}%")
    st.subheader("Video performance")
    st.dataframe(videos, use_container_width=True, hide_index=True,
                 column_config={"url": st.column_config.LinkColumn("Video link")})
    chart = px.bar(videos.head(10), x="title", y="views", color="channel",
                   title="Top videos by views", labels={"title":"Video", "views":"Views"})
    chart.update_layout(xaxis_tickangle=-35)
    st.plotly_chart(chart, use_container_width=True)
    col_a, col_b = st.columns(2)
    with col_a:
        st.plotly_chart(px.scatter(videos, x="views", y="likes", size="comments",
                                   hover_name="title", title="Views vs likes"), use_container_width=True)
    with col_b:
        st.plotly_chart(px.bar(videos.head(10), x="title", y="comments",
                               title="Comments by video"), use_container_width=True)
    st.download_button("Download video analytics CSV", videos.to_csv(index=False).encode("utf-8"),
                       "youtube_video_analytics.csv", "text/csv")

    st.subheader("Comment sentiment analysis")
    if st.session_state.get("api_key"):
        options = {f'{row["title"][:75]} ({row["video_id"]})': row["video_id"] for _, row in videos.iterrows()}
        selected = st.selectbox("Choose a video to analyze its public comments", list(options.keys()))
        limit = st.slider("Maximum comments to analyze", 20, 100, 50, step=10)
        if st.button("Analyze comments"):
            try:
                with st.spinner("Collecting comments..."):
                    comments = fetch_comments(youtube_client(st.session_state["api_key"]), options[selected], limit)
                    if comments.empty:
                        st.warning("No public comments were returned. Comments may be disabled.")
                    else:
                        comments["sentiment"] = comments["comment"].apply(sentiment_label)
                        st.session_state["comments"] = comments
            except Exception as e:
                st.error("Comments could not be retrieved. The video may have comments disabled or API access may be restricted.")
                st.code(str(e))
    comments = st.session_state.get("comments")
    if comments is not None and not comments.empty:
        counts = comments["sentiment"].value_counts().rename_axis("sentiment").reset_index(name="count")
        st.plotly_chart(px.pie(counts, names="sentiment", values="count",
                               title="Viewer comment sentiment"), use_container_width=True)
        st.dataframe(comments, use_container_width=True, hide_index=True)
        st.download_button("Download comments sentiment CSV", comments.to_csv(index=False).encode("utf-8"),
                           "youtube_comment_sentiment.csv", "text/csv")

st.markdown("---")
st.caption("Academic mini-project. Uses public data available through the YouTube Data API. Results depend on API permissions, quota, and video comment settings.")

