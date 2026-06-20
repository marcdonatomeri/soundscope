import requests
import urllib.parse
import os
from dotenv import load_dotenv

load_dotenv()

# Credenciales extraídas de variables de entorno
SPOTIFY_CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
SPOTIFY_CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")

def obtener_token():
    if not SPOTIFY_CLIENT_ID or not SPOTIFY_CLIENT_SECRET:
        print("❌ Error: Faltan credenciales de Spotify en el archivo .env")
        return None
        
    auth_response = requests.post('https://accounts.spotify.com/api/token', {
        'grant_type': 'client_credentials',
        'client_id': SPOTIFY_CLIENT_ID,
        'client_secret': SPOTIFY_CLIENT_SECRET,
    }, headers={'Content-Type': 'application/x-www-form-urlencoded'})

    if auth_response.status_code != 200:
        return None
        
    return auth_response.json().get('access_token')

def validar_cancion_spotify(cancion, artista):
    """
    Busca la canción en Spotify.
    Si la encuentra, devuelve un diccionario con el nombre y artista oficial,
    además de los géneros del artista para mejorar las recomendaciones.
    Si no la encuentra, devuelve None.
    """
    print(f"🎵 Verificando existencia en Spotify de '{cancion}' de '{artista}'...")
    token = obtener_token()
    if not token:
        print("❌ Error: No se pudo conectar a la API de Spotify.")
        return None

    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    # Construimos la query (ej: track:Baifo artist:Quevedo)
    query = f"track:{cancion} artist:{artista}"
    query_encoded = urllib.parse.quote(query)
    
    url = f"https://api.spotify.com/v1/search?q={query_encoded}&type=track&limit=1"
    
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        return None
        
    data = response.json()
    tracks = data.get('tracks', {}).get('items', [])
    
    if not tracks:
        print(f"❌ La canción '{cancion}' no existe oficialmente para el artista '{artista}'.")
        return None
        
    track_oficial = tracks[0]
    
    nombre_oficial = track_oficial['name']
    artista_oficial = track_oficial['artists'][0]['name']
    artista_id = track_oficial['artists'][0]['id']
    
    # Obtener géneros del artista (segunda llamada a la API)
    genres = []
    try:
        artist_url = f"https://api.spotify.com/v1/artists/{artista_id}"
        artist_response = requests.get(artist_url, headers=headers)
        if artist_response.status_code == 200:
            artist_data = artist_response.json()
            genres = artist_data.get('genres', [])
            if genres:
                print(f"🎭 Géneros del artista: {', '.join(genres)}")
            else:
                print(f"🎭 Spotify no tiene géneros definidos para '{artista_oficial}'")
    except Exception as e:
        print(f"⚠️ No se pudieron obtener los géneros: {e}")
    
    print(f"✅ Canción validada en Spotify: '{nombre_oficial}' de '{artista_oficial}'")
    
    return {
        "track": nombre_oficial,
        "artist": artista_oficial,
        "spotify_url": track_oficial['external_urls']['spotify'],
        "album_cover": track_oficial['album']['images'][0]['url'] if track_oficial['album']['images'] else None,
        "genres": genres
    }
