# JSON storage handler - save/load emails, users, settings
import json
import os
import sys
import hashlib
from datetime import datetime


def get_base_path():
    """Get base path for resources (works for both Python and EXE)."""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    else:
        return os.path.dirname(os.path.abspath(__file__))


DATA_DIR = os.path.join(get_base_path(), 'data')

def ensure_data_dir():
    """
    Ensure the data directory exists.
    """
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

def get_file_path(email):
    """
    Get the file path for the email's JSON file.
    """
    hash_obj = hashlib.sha1(email.encode('utf-8'))
    return os.path.join(DATA_DIR, hash_obj.hexdigest() + '.json')

def load_data(email):
    """
    Load data for the given email.
    """
    file_path = get_file_path(email)
    if os.path.exists(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

def save_data(data):
    """
    Save data for the email.
    """
    ensure_data_dir()
    file_path = get_file_path(data['original_email'])
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def get_all_emails():
    """
    Get all original emails from the data directory.
    """
    ensure_data_dir()
    emails = []
    for file in os.listdir(DATA_DIR):
        if file.endswith('.json') and file != 'saved_users.json':
            file_path = os.path.join(DATA_DIR, file)
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # Only process if it's a dict with original_email key (mail data)
                    if isinstance(data, dict) and 'original_email' in data:
                        emails.append(data['original_email'])
            except (json.JSONDecodeError, KeyError, TypeError):
                pass  # Skip invalid files
    return emails

def load_settings():
    """
    Load simple app settings from data/settings.json. Returns a dict.
    """
    ensure_data_dir()
    path = os.path.join(DATA_DIR, 'settings.json')
    if os.path.exists(path):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {}
    return {}

def save_settings(settings):
    """
    Save simple settings dict to data/settings.json.
    """
    ensure_data_dir()
    path = os.path.join(DATA_DIR, 'settings.json')
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(settings, f, indent=4, ensure_ascii=False)