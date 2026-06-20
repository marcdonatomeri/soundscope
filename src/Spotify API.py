import requests
import json
import pandas

ID = "919654899aef448b842eb896802228a9"
KEY = "272367e56ca448feb85a81278526aeba"

def sacar_token():
    auth_response = requests.post('https://accounts.spotify.com/api/token', {
        'grant_type': 'client_credentials',
        'client_id': ID,
        'client_secret': KEY,
    }, headers={'Content-Type': 'application/x-www-form-urlencoded'})

    token = auth_response.json()
    acces_token = token['access_token']
    print("Token de acceso obtenido con exito:\n")
    print(f"{acces_token} \n")
    return acces_token

acces_token = sacar_token()
url = "https://api.spotify.com/v1/search"
cancion = input("Dime la cancion que quieres buscar:")
artista = input("Dime de que artista es: ")

headers = {
    "Authorization": f"Bearer {acces_token}"
}

params = {
    "q": f"track:{cancion} artist:{artista}",
    "type": "track",
    "limit": 1
}

resultado = requests.get(url, headers=headers, params=params)
resultado = resultado.json()

items = resultado["tracks"]
datos = items["items"]

cancion = datos[0] # <--- Esto "abre" los corchetes y entra al primer resultado
track_id = cancion['id']
# Ahora extraemos lo que nos interesa:
nombre_tema = cancion['name']
artistas = []
for i in range(len(cancion['artists'])):
    artista = cancion['artists'][i]['name']
    artistas.append(artista)

nombre_album = cancion['album']['name']
fecha_lanzamiento_album = cancion['album']['release_date']
total = cancion['album']['total_tracks']
imagen_grande = cancion['album']['images'][0]['url']
explicito = cancion["explicit"]
duracion_minutos = (cancion['duration_ms'] / 1000) / 60

print(f"Resultado: {nombre_tema} - {artistas[0]}")
artista = artistas[0]
artistas.pop(0)
print(f"Lenguaje explicito: {explicito}")
if len(artistas) != 0:
    print(f"Otros artistas: {', '.join(artistas)}")
print(f"Álbum: {nombre_album}")
print(f"Fecha de lanzamiento: {fecha_lanzamiento_album}")
print(f"Número de canciones del album: {total}")
print(f"Duración: {duracion_minutos:.2f} min")
print(f"Portada: {imagen_grande}")

# ============================================================
# LAST.FM API - ESTADÍSTICAS Y INFORMACIÓN DE LA CANCIÓN
# ============================================================

LASTFM_KEY = "68d96b347ddb1ea6bc857129383b15e7"
lastfm_url = "http://ws.audioscrobbler.com/2.0/"

# Obtener el nombre del primer artista
artista_nombre = artistas[0] if artistas else cancion['artists'][0]['name']

params_lastfm = {
    "method": "track.getInfo",
    "api_key": LASTFM_KEY,
    "artist": artista_nombre,
    "track": nombre_tema,
    "format": "json",
    "autocorrect": 1
}

try:
    response_lastfm = requests.get(lastfm_url, params=params_lastfm, timeout=5)
    
    if response_lastfm.status_code == 200:
        datos_lastfm = response_lastfm.json()
        
        # Verificar si hay error en la respuesta JSON
        if "error" in datos_lastfm:
            print(f"\n❌ Last.fm error: {datos_lastfm['error']} - {datos_lastfm.get('message', '')}")
        elif "track" in datos_lastfm:
            track_info = datos_lastfm["track"]
            
            # 1. ESTADÍSTICAS DE POPULARIDAD
            print("\n" + "="*50)
            print("ESTADÍSTICAS DE POPULARIDAD (Last.fm)")
            print("="*50)
            
            playcount = track_info.get("playcount", "N/A")
            listeners = track_info.get("listeners", "N/A")
            userplaycount = track_info.get("userplaycount", "N/A")
            
            # Formatear con separadores de miles si es número
            if playcount != "N/A":
                playcount_fmt = f"{int(playcount):,}"
            else:
                playcount_fmt = playcount
            
            if listeners != "N/A":
                listeners_fmt = f"{int(listeners):,}"
            else:
                listeners_fmt = listeners
            
            print(f"📊 Reproducciones totales: {playcount_fmt}")
            print(f"👥 Oyentes únicos: {listeners_fmt}")
            
            if userplaycount != "N/A":
                print(f"🎧 Tus reproducciones: {userplaycount}")
            
            if playcount != "N/A" and listeners != "N/A":
                try:
                    promedio_repeticiones = int(playcount) / int(listeners)
                    print(f"🔁 Promedio de repeticiones por oyente: {promedio_repeticiones:.2f}")
                except:
                    pass
            
            # 2. CLASIFICACIÓN MUSICAL (TOP TAGS)
            print("\n" + "="*50)
            print("CLASIFICACIÓN MUSICAL (Top Tags)")
            print("="*50)
            
            if "toptags" in track_info:
                tags = track_info["toptags"].get("tag", [])
                if tags:
                    if isinstance(tags, list):
                        for idx, tag in enumerate(tags[:10], 1):
                            print(f"{idx}. {tag['name']}")
                    else:
                        print(f"1. {tags['name']}")
                else:
                    print("No hay tags disponibles")
            
            # 3. INFORMACIÓN DE WIKIPEDIA/WIKI
            print("\n" + "="*50)
            print("INFORMACIÓN DE LA CANCIÓN (Wiki)")
            print("="*50)
            
            if "wiki" in track_info:
                wiki = track_info["wiki"]
                
                if "summary" in wiki and wiki["summary"]:
                    resumen = wiki['summary'].replace("<a href=", "").replace("</a>", "").replace(">", "")
                    print(f"\n📖 Resumen:\n{resumen[:500]}...")
                
                if "published" in wiki:
                    print(f"\n📅 Información publicada: {wiki['published']}")
                
                if "content" in wiki and wiki["content"]:
                    print(f"\n📚 Artículo completo disponible: {len(wiki['content'])} caracteres")
            else:
                print("No hay información de wiki disponible para esta canción.")
        else:
            print("\n❌ No se encontró información de la canción en Last.fm")
    else:
        print(f"\n❌ Error de conexión con Last.fm: HTTP {response_lastfm.status_code}")
        print(f"Respuesta: {response_lastfm.text[:200]}")

except requests.exceptions.RequestException as e:
    print(f"\n❌ Error de conexión: {str(e)}")