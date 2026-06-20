import os
import requests
from dotenv import load_dotenv

load_dotenv()

SPOTIFY_CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
SPOTIFY_CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")

def obtener_token():
    auth_response = requests.post('https://accounts.spotify.com/api/token', {
        'grant_type': 'client_credentials',
        'client_id': SPOTIFY_CLIENT_ID,
        'client_secret': SPOTIFY_CLIENT_SECRET,
    }, headers={'Content-Type': 'application/x-www-form-urlencoded'})

    if auth_response.status_code != 200:
        return None
    return auth_response.json().get('access_token')

token = obtener_token()
print("Token:", token[:10] if token else "Failed")

if token:
    headers = {"Authorization": f"Bearer {token}"}
    track_id = "3e9zgP2N318DmC6qP7kdNj" # El Baifo
    url = f"https://api.spotify.com/v1/audio-features/{track_id}"
    res = requests.get(url, headers=headers)
    print("Audio features status:", res.status_code)
    print("Response:", res.text[:200])
