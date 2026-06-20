import os
import requests
from flask import Flask, jsonify, request, render_template
from dotenv import load_dotenv

# Carga las variables del archivo .env
load_dotenv()

app = Flask(__name__)

SPOTIFY_CLIENT_ID     = os.getenv("SPOTIFY_CLIENT_ID")
SPOTIFY_CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")
LASTFM_API_KEY        = os.getenv("LASTFM_API_KEY")


# ── Página principal ──────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")


# ── Endpoint: token de Spotify ────────────────────────────────
@app.route("/api/spotify/token")
def spotify_token():
    try:
        r = requests.post(
            "https://accounts.spotify.com/api/token",
            data={
                "grant_type": "client_credentials",
                "client_id": SPOTIFY_CLIENT_ID,
                "client_secret": SPOTIFY_CLIENT_SECRET,
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=10,
        )
        data = r.json()
        if "access_token" not in data:
            return jsonify({"error": "No se pudo obtener el token de Spotify"}), 500
        # Solo devolvemos el token, las claves nunca salen del servidor
        return jsonify({"access_token": data["access_token"]})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ── Endpoint: buscar canción en Spotify ───────────────────────
@app.route("/api/spotify/search")
def spotify_search():
    cancion = request.args.get("cancion", "").strip()
    artista = request.args.get("artista", "").strip()
    if not cancion or not artista:
        return jsonify({"error": "Faltan parámetros: cancion y artista"}), 400

    try:
        # Primero obtenemos el token internamente
        token_r = requests.post(
            "https://accounts.spotify.com/api/token",
            data={
                "grant_type": "client_credentials",
                "client_id": SPOTIFY_CLIENT_ID,
                "client_secret": SPOTIFY_CLIENT_SECRET,
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=10,
        )
        token = token_r.json().get("access_token")
        if not token:
            return jsonify({"error": "Error de autenticación con Spotify"}), 500

        # Buscamos la canción
        search_r = requests.get(
            "https://api.spotify.com/v1/search",
            params={"q": f"track:{cancion} artist:{artista}", "type": "track", "limit": 1},
            headers={"Authorization": f"Bearer {token}"},
            timeout=10,
        )
        data = search_r.json()
        items = data.get("tracks", {}).get("items", [])
        if not items:
            return jsonify({"error": "No se encontró la canción en Spotify"}), 404

        return jsonify({"track": items[0]})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ── Endpoint: info de Last.fm ─────────────────────────────────
@app.route("/api/lastfm")
def lastfm_info():
    artista = request.args.get("artista", "").strip()
    cancion = request.args.get("cancion", "").strip()
    if not artista or not cancion:
        return jsonify({"error": "Faltan parámetros: artista y cancion"}), 400

    try:
        r = requests.get(
            "https://ws.audioscrobbler.com/2.0/",
            params={
                "method": "track.getInfo",
                "api_key": LASTFM_API_KEY,
                "artist": artista,
                "track": cancion,
                "format": "json",
                "autocorrect": 1,
            },
            timeout=10,
        )
        data = r.json()
        if "error" in data:
            return jsonify({"error": data.get("message", "Error de Last.fm")}), 404
        if "track" not in data:
            return jsonify({"error": "Canción no encontrada en Last.fm"}), 404

        return jsonify({"track": data["track"]})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    print("\n🎵 SoundScope corriendo en: http://localhost:5000\n")
    app.run(debug=True, port=5000)
