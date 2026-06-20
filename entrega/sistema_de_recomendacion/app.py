from flask import Flask, render_template, request, jsonify
import os
import json
import time
import pandas as pd
import numpy as np
from src.recomendador_ia import (
    estimar_features_gemini,
    cargar_y_entrenar_modelo,
    recomendar_similares,
    get_api_key,
    buscar_en_dataframe,
    guardar_cancion_descubierta
)
from src.spotify_api_util import validar_cancion_spotify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder='static', static_url_path='/static')

# Configuración y estado global
gemini_key = os.environ.get("GEMINI_API_KEY")
if not gemini_key:
    gemini_key = get_api_key() # Fallback al método original si no está en .env

# Variables globales para el modelo ML
df_ml = None
scaler = None
kmeans = None
features_list = None
CACHE_FILE = "data/busquedas_cache.json"

def init_app():
    global df_ml, scaler, kmeans, features_list
    print("Cargando modelo ML en memoria...")
    csv_path = "data/datos_limpios.csv"
    if os.path.exists(csv_path):
        df_ml, scaler, kmeans, features_list = cargar_y_entrenar_modelo(csv_path)
    else:
        print(f"❌ Error crítico: No se encontró {csv_path}")

def load_cache():
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_to_cache(cancion, artista, features):
    cache = load_cache()
    key = f"{cancion.lower().strip()}-{artista.lower().strip()}"
    cache[key] = features
    with open(CACHE_FILE, 'w') as f:
        json.dump(cache, f, indent=4)

def get_cached_features(cancion, artista):
    cache = load_cache()
    key = f"{cancion.lower().strip()}-{artista.lower().strip()}"
    return cache.get(key)


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/recomendar', methods=['POST'])
def recomendar():
    global df_ml, scaler, kmeans, features_list
    data = request.json
    cancion_usuario = data.get('cancion', '').strip()
    artista_usuario = data.get('artista', '').strip()
    
    if not cancion_usuario or not artista_usuario:
        return jsonify({"error": "Datos incompletos"}), 400
        
    try:
        # --- PASO 1: VALIDACIÓN ESTRICTA CON SPOTIFY ---
        oficial = validar_cancion_spotify(cancion_usuario, artista_usuario)
        if not oficial:
            return jsonify({"error": f"La canción '{cancion_usuario}' de '{artista_usuario}' no existe en Spotify."}), 404
            
        cancion = oficial['track']
        artista = oficial['artist']

        # 0. Buscar primero en el dataframe local (datos_limpios.csv + descubiertas)
        features = buscar_en_dataframe(cancion, artista, df_ml, features_list)
        es_cancion_nueva = features is None  # Marcar si la canción NO estaba en el dataframe
        genres_spotify = oficial.get('genres', [])
        
        # 1. Si no está en el dataframe, buscar en caché
        if not features:
            features = get_cached_features(cancion, artista)
        
        # 2. Si tampoco está en caché, estimar con Gemini IA
        if not features:
            features = estimar_features_gemini(cancion, artista, gemini_key, df_ml, genres_spotify=genres_spotify)
            if not features:
                return jsonify({"error": "No se pudieron estimar las métricas de la canción. Intenta con otra."}), 500
                
            if "Error" in features:
                return jsonify({"error": features["Error"]}), 404
                
            # Guardar la versión oficial en caché
            save_to_cache(cancion, artista, features)
            
        # Extraer los nombres oficiales para la interfaz
        cancion_corregida = cancion
        artista_corregido = artista
        
        # 2. Generar recomendaciones y datos para el gráfico interactivo
        recomendaciones_df, pca_data = recomendar_similares(features, df_ml, scaler, kmeans, features_list, cancion_corregida, artista_corregido, genres_spotify=genres_spotify)
        
        # 3. Si es canción nueva, guardarla en el dataset de descubiertas y actualizar modelo en memoria
        if es_cancion_nueva:
            cluster_asignado = int(recomendaciones_df.iloc[0]['Cluster'])
            spotify_url = oficial.get('spotify_url', '')
            # Extraer URI de la URL de Spotify
            uri = ''
            if spotify_url and 'track/' in spotify_url:
                track_id = spotify_url.split('track/')[-1].split('?')[0]
                uri = f'spotify:track:{track_id}'
            
            guardada = guardar_cancion_descubierta(
                cancion_corregida, artista_corregido, features,
                cluster_asignado, features_list, spotify_url, uri
            )
            
            # Si se guardó, añadir al dataframe en memoria para que esté disponible inmediatamente
            if guardada:
                new_row_data = {
                    'Track': cancion_corregida,
                    'Artist': artista_corregido,
                    'Url_spotify': spotify_url,
                    'Uri': uri,
                    'Cluster': cluster_asignado,
                    'Source': 'canciones_descubiertas'
                }
                for feat in features_list:
                    new_row_data[feat] = float(features[feat])
                new_row_df = pd.DataFrame([new_row_data])
                df_ml = pd.concat([df_ml, new_row_df], ignore_index=True)
        
        # Formatear resultados para el frontend
        resultados = []
        for _, row in recomendaciones_df.iterrows():
            cluster_val = "N/A"
            if 'Cluster' in row:
                cluster_val = int(row['Cluster'])
                
            resultados.append({
                "track": str(row['Track']),
                "artist": str(row['Artist']),
                "similitud": float(round(row['Similitud'] * 100, 1)),
                "cluster": cluster_val,
                "url": str(row['Uri']).replace("spotify:track:", "https://open.spotify.com/track/") if 'Uri' in row and str(row['Uri']).startswith("spotify:track:") else str(row.get('Url_spotify', '#')),
                "source": str(row.get('Source', 'datos_limpios'))
            })
            
        
        # Filtrar solo las métricas numéricas para el frontend
        features_numericas = {k: float(v) for k, v in features.items() if k in features_list}
        
        return jsonify({
            "success": True,
            "cancion_corregida": cancion_corregida,
            "artista_corregido": artista_corregido,
            "recomendaciones": resultados,
            "features": features_numericas,
            "analisis": features.get("Analisis", ""),
            "pca_data": pca_data,
            "cluster_asignado": str(int(recomendaciones_df.iloc[0]['Cluster'])),
            "spotify_url": oficial.get('spotify_url'),
            "album_cover": oficial.get('album_cover')
        })
        
    except Exception as e:
        import traceback
        print(traceback.format_exc()) # Imprimir error completo en consola para debug
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    init_app()
    print("🚀 Servidor web iniciado. Accesible localmente en http://127.0.0.1:8080 y desde la red usando la IP de tu dispositivo.")
    app.run(host='0.0.0.0', debug=True, port=8080)
