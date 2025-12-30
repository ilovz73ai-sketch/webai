# Personal IT Newsroom (AI Daily Briefing)

This is a serverless AI Newsroom application built with Streamlit, Google Gemini, and GitHub Storage.

## Setup

1.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

2.  **Configure Secrets:**
    Create a file named `.streamlit/secrets.toml` in the project root directory.
    
    ```toml
    GITHUB_TOKEN = "YOUR_GITHUB_TOKEN_HERE"
    REPO_NAME = "ilovz73ai-sketch/webai"
    GOOGLE_API_KEY = "YOUR_GOOGLE_API_KEY_HERE"
    ```
    
    *   **GITHUB_TOKEN**: A GitHub Personal Access Token with `repo` scope.
    *   **REPO_NAME**: The name of the repository where you want to store the data (e.g., `ilovz/rss-news-data`). **Note:** This repository must exist. You can use the current repository or a separate one.
    *   **GOOGLE_API_KEY**: Your Google Gemini API Key.

3.  **Run the App:**
    ```bash
    streamlit run app.py
    ```

## Features
- **Newsroom**: View daily AI-generated summaries of IT news.
- **Admin Dashboard**:
    - Manage RSS feeds.
    - Trigger manual analysis.
    - View basic statistics.
