import json
import os
from github import Github, GithubException
import streamlit as st

class GithubStorage:
    def __init__(self, token, repo_name):
        self.github = Github(token)
        try:
            self.repo = self.github.get_user().get_repo(repo_name)
        except GithubException:
            # Try to get organization repo if user repo fails, or handle error
            try:
                self.repo = self.github.get_repo(repo_name)
            except GithubException as e:
                st.error(f"Error accessing repository {repo_name}: {e}")
                self.repo = None

    def load_json(self, filename, default=None):
        if not self.repo:
            return default if default is not None else {}
        
        try:
            content = self.repo.get_contents(filename)
            json_content = json.loads(content.decoded_content.decode('utf-8'))
            return json_content
        except GithubException:
            # File might not exist yet
            return default if default is not None else {}
        except Exception as e:
            st.error(f"Error loading {filename}: {e}")
            return default if default is not None else {}

    def save_json(self, filename, data, commit_message):
        if not self.repo:
            st.error("Repository not initialized.")
            return False

        try:
            json_str = json.dumps(data, indent=2, ensure_ascii=False)
            
            try:
                # Try to get existing file to get its sha
                contents = self.repo.get_contents(filename)
                self.repo.update_file(contents.path, commit_message, json_str, contents.sha)
            except GithubException:
                # File doesn't exist, create it
                self.repo.create_file(filename, commit_message, json_str)
            return True
        except Exception as e:
            st.error(f"Error saving {filename}: {e}")
            return False
