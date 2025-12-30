import streamlit as st


from datetime import datetime
import time
from github_storage import GithubStorage
from rss_manager import fetch_feeds
from ai_analyst import AIAnalyst

# Page Config
st.set_page_config(
    page_title="Personal IT Newsroom",
    page_icon="📰",
    layout="wide"
)

# Initialize Session State
if 'repo_initialized' not in st.session_state:
    st.session_state.repo_initialized = False

# Load Secrets
try:
    GITHUB_TOKEN = st.secrets["GITHUB_TOKEN"]
    REPO_NAME = st.secrets["REPO_NAME"]
    GOOGLE_API_KEY = st.secrets["GOOGLE_API_KEY"]
except FileNotFoundError:
    st.error("Secrets not found. Please create .streamlit/secrets.toml")
    st.stop()
except KeyError as e:
    st.error(f"Missing secret: {e}")
    st.stop()

# Initialize Modules
@st.cache_resource
def get_storage():
    return GithubStorage(GITHUB_TOKEN, REPO_NAME)

@st.cache_resource
def get_ai_analyst():
    return AIAnalyst(GOOGLE_API_KEY)

storage = get_storage()
ai_analyst = get_ai_analyst()

# --- UI Layout ---

st.title("📰 Personal IT Newsroom (AI Daily Briefing)")

# Sidebar
with st.sidebar:
    st.header("Navigation")
    page = st.radio("Go to", ["Newsroom", "Admin Dashboard"])
    
    st.divider()
    st.header("History")
    
    # Load available dates from news_db.json
    news_db = storage.load_json("news_db.json", default={})
    available_dates = sorted(news_db.keys(), reverse=True)
    
    selected_date = None
    if available_dates:
        selected_date = st.selectbox("Select Date", available_dates)
    else:
        st.info("No reports available yet.")

# --- Main Content ---

if page == "Newsroom":
    if selected_date and selected_date in news_db:
        st.markdown(f"### 📅 Report for {selected_date}")
        st.markdown(news_db[selected_date])
        
        # Update stats (simple view counter)
        # Note: In a real high-traffic app, this might hit rate limits or race conditions.
        # For personal use, it's fine.
        stats = storage.load_json("stats.json", default={"total_views": 0, "daily_views": {}})
        stats["total_views"] += 1
        today_str = datetime.now().strftime("%Y-%m-%d")
        stats["daily_views"][today_str] = stats["daily_views"].get(today_str, 0) + 1
        # Only save occasionally or on admin trigger to save API calls? 
        # For now, let's just save it to show functionality, but maybe wrap in a try/except or skip for speed.
        # storage.save_json("stats.json", stats, "Update view stats") 
        # Commented out to avoid excessive commits on every view for this demo.
    else:
        if not available_dates:
            st.info("Welcome! Please go to the Admin Dashboard to generate your first report.")
        else:
            st.warning("Please select a date from the sidebar.")

elif page == "Admin Dashboard":
    st.header("⚙️ Admin Dashboard")
    
    tab1, tab2, tab3 = st.tabs(["RSS Management", "Trigger Analysis", "Statistics"])
    
    with tab1:
        st.subheader("Manage RSS Feeds")
        feeds = storage.load_json("feeds.json", default=[])
        
        # Display current feeds
        if feeds:
            st.dataframe(feeds, use_container_width=True)
        else:
            st.info("No RSS feeds configured.")
            
        # Add new feed
        with st.form("add_feed_form"):
            new_name = st.text_input("Media Name")
            new_url = st.text_input("RSS URL")
            submitted = st.form_submit_button("Add Feed")
            
            if submitted and new_name and new_url:
                feeds.append({"name": new_name, "url": new_url})
                if storage.save_json("feeds.json", feeds, f"Add feed: {new_name}"):
                    st.success(f"Added {new_name}")
                    time.sleep(1)
                    st.rerun()
        
        # Remove feed (Simple implementation: remove by name)
        if feeds:
            feed_to_remove = st.selectbox("Select feed to remove", [f["name"] for f in feeds])
            if st.button("Remove Feed"):
                feeds = [f for f in feeds if f["name"] != feed_to_remove]
                if storage.save_json("feeds.json", feeds, f"Remove feed: {feed_to_remove}"):
                    st.success(f"Removed {feed_to_remove}")
                    time.sleep(1)
                    st.rerun()

    with tab2:
        st.subheader("Trigger AI Analysis")
        st.write("This will fetch the latest news from all configured feeds (last 3 days) and generate a new report.")
        
        if st.button("🚀 Run Analysis Now"):
            with st.status("Running Analysis...", expanded=True) as status:
                st.write("📥 Loading feeds...")
                feeds = storage.load_json("feeds.json", default=[])
                if not feeds:
                    st.error("No feeds configured! Please add feeds in the RSS Management tab.")
                    status.update(label="Analysis Failed", state="error")
                else:
                    st.write(f"🔍 Fetching articles from {len(feeds)} sources...")
                    articles = fetch_feeds(feeds)
                    st.write(f"✅ Found {len(articles)} relevant articles (last 3 days).")
                    
                    if articles:
                        st.write("🤖 Generating AI Report with Gemini...")
                        report = ai_analyst.analyze_news(articles)
                        
                        st.write("💾 Saving report to GitHub...")
                        today_str = datetime.now().strftime("%Y-%m-%d")
                        
                        # Load existing db to append/update
                        news_db = storage.load_json("news_db.json", default={})
                        news_db[today_str] = report
                        
                        if storage.save_json("news_db.json", news_db, f"Add report for {today_str}"):
                            st.success("Analysis Complete & Saved!")
                            status.update(label="Analysis Complete", state="complete")
                            time.sleep(2)
                            st.rerun()
                        else:
                            st.error("Failed to save report to GitHub.")
                            status.update(label="Save Failed", state="error")
                    else:
                        st.warning("No articles found in the last 3 days.")
                        status.update(label="No Data", state="complete")

    with tab3:
        st.subheader("Statistics")
        stats = storage.load_json("stats.json", default={"total_views": 0, "daily_views": {}})
        st.metric("Total Views", stats.get("total_views", 0))
        
        if stats.get("daily_views"):
            st.bar_chart(stats["daily_views"])
