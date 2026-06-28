import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

def get_leads(status=None, min_score=None, tech=None):
    params = {}
    if status:
        params["status"] = status
    if min_score is not None:
        params["min_score"] = min_score
    if tech:
        params["tech"] = tech
        
    try:
        response = requests.get(f"{API_URL}/leads", params=params)
        return response.json() if response.status_code == 200 else []
    except Exception as e:
        print(f"Error getting leads: {e}")
        return []

def get_lead_details(lead_id):
    try:
        response = requests.get(f"{API_URL}/leads/{lead_id}")
        return response.json() if response.status_code == 200 else None
    except Exception as e:
        print(f"Error getting lead details: {e}")
        return None

def update_lead(lead_id, status=None, notes=None):
    params = {}
    if status is not None:
        params["status"] = status
    if notes is not None:
        params["notes"] = notes
        
    try:
        response = requests.put(f"{API_URL}/leads/{lead_id}", params=params)
        return response.json() if response.status_code == 200 else None
    except Exception as e:
        print(f"Error updating lead: {e}")
        return None

def get_interactions(lead_id):
    try:
        response = requests.get(f"{API_URL}/leads/{lead_id}/interactions")
        return response.json() if response.status_code == 200 else []
    except Exception as e:
        print(f"Error getting interactions: {e}")
        return []

def add_interaction(lead_id, type_str, details):
    params = {
        "type": type_str,
        "details": details
    }
    try:
        response = requests.post(f"{API_URL}/leads/{lead_id}/interactions", params=params)
        return response.json() if response.status_code == 200 else None
    except Exception as e:
        print(f"Error adding interaction: {e}")
        return None

def get_competitors():
    try:
        response = requests.get(f"{API_URL}/competitors")
        return response.json() if response.status_code == 200 else []
    except Exception as e:
        print(f"Error getting competitors: {e}")
        return []

def add_competitor(name, social_handle=""):
    params = {
        "name": name,
        "social_handle": social_handle
    }
    try:
        response = requests.post(f"{API_URL}/competitors", params=params)
        return response.json() if response.status_code == 200 else None
    except Exception as e:
        print(f"Error adding competitor: {e}")
        return None

def delete_competitor(comp_id):
    try:
        response = requests.delete(f"{API_URL}/competitors/{comp_id}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error deleting competitor: {e}")
        return False

def get_keywords():
    try:
        response = requests.get(f"{API_URL}/keywords")
        return response.json() if response.status_code == 200 else []
    except Exception as e:
        print(f"Error getting keywords: {e}")
        return []

def add_keyword(keyword):
    params = {"keyword": keyword}
    try:
        response = requests.post(f"{API_URL}/keywords", params=params)
        return response.json() if response.status_code == 200 else None
    except Exception as e:
        print(f"Error adding keyword: {e}")
        return None

def delete_keyword(key_id):
    try:
        response = requests.delete(f"{API_URL}/keywords/{key_id}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error deleting keyword: {e}")
        return False

def trigger_simulation(count=10):
    params = {"count": count}
    try:
        response = requests.post(f"{API_URL}/ingest", params=params)
        return response.json() if response.status_code == 200 else None
    except Exception as e:
        print(f"Error triggering simulation: {e}")
        return None

def get_analytics():
    try:
        response = requests.get(f"{API_URL}/analytics")
        return response.json() if response.status_code == 200 else None
    except Exception as e:
        print(f"Error getting analytics: {e}")
        return None
