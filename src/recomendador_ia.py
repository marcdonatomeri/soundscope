import os
import json
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.decomposition import PCA
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from dotenv import load_dotenv

# Cargar variables de entorno si existen
load_dotenv()

def get_api_key():
    gemini_key = os.getenv("GEMINI_API_KEY")
    if not gemini_key:
        gemini_key = input("🔑 Introduce tu API Key de Google Gemini: ").strip()
    return gemini_key

import requests

# ============================================================
# 1. GEMINI API: Estimación de Features Musicales (Vía REST)
# ============================================================

# Banco de ejemplos reales de Spotify para calibración (In-Context Learning)
# Valores extraídos directamente de la API de Spotify para canciones conocidas
EJEMPLOS_CALIBRACION = """
=== BANCO DE CALIBRACIÓN: VALORES REALES DE SPOTIFY ===
Usa estos 20 ejemplos reales como referencia para calibrar tus estimaciones.
Formato: Track | Artist | Danceability | Energy | Loudness | Speechiness | Acousticness | Instrumentalness | Liveness | Valence | Tempo

--- POP BAILABLE ---
'Shape of You' de Ed Sheeran:        D=0.825, E=0.652, L=-3.18, S=0.080, A=0.581, I=0.000, Li=0.093, V=0.931, T=95.98
'Con Altura' de ROSALÍA:              D=0.882, E=0.689, L=-4.03, S=0.124, A=0.390, I=0.003, Li=0.050, V=0.746, T=97.96
'Rolling in the Deep' de Adele:       D=0.730, E=0.769, L=-5.11, S=0.030, A=0.138, I=0.000, Li=0.047, V=0.507, T=104.95
'Believer' de Imagine Dragons:        D=0.776, E=0.780, L=-4.37, S=0.128, A=0.062, I=0.000, Li=0.081, V=0.666, T=124.95
'One Dance' de Drake:                 D=0.792, E=0.625, L=-5.61, S=0.054, A=0.008, I=0.002, Li=0.329, V=0.370, T=103.97

--- POP MEDIO / MODERADO ---
'Blinding Lights' de The Weeknd:      D=0.514, E=0.730, L=-5.93, S=0.060, A=0.001, I=0.000, Li=0.090, V=0.334, T=171.01
'Watermelon Sugar' de Harry Styles:   D=0.548, E=0.816, L=-4.21, S=0.047, A=0.122, I=0.000, Li=0.335, V=0.557, T=95.39
'good 4 u' de Olivia Rodrigo:         D=0.563, E=0.664, L=-5.04, S=0.154, A=0.335, I=0.000, Li=0.085, V=0.688, T=166.93
'Thinking out Loud' de Ed Sheeran:    D=0.781, E=0.445, L=-6.06, S=0.030, A=0.474, I=0.000, Li=0.184, V=0.591, T=79.00

--- ROCK / ALTERNATIVO ---
'Smells Like Teen Spirit' de Nirvana: D=0.502, E=0.912, L=-4.56, S=0.056, A=0.000, I=0.000, Li=0.106, V=0.720, T=116.76
'Numb' de Linkin Park:                D=0.496, E=0.863, L=-4.15, S=0.038, A=0.005, I=0.000, Li=0.639, V=0.243, T=110.02
'Take Me to Church' de Hozier:        D=0.566, E=0.664, L=-5.30, S=0.046, A=0.634, I=0.000, Li=0.116, V=0.437, T=128.95

--- BALADAS / LENTO / TRISTE ---
'Someone Like You' de Adele:          D=0.556, E=0.319, L=-8.25, S=0.028, A=0.893, I=0.000, Li=0.100, V=0.294, T=135.19
'Photograph' de Ed Sheeran:           D=0.614, E=0.379, L=-10.48, S=0.048, A=0.607, I=0.000, Li=0.099, V=0.201, T=107.99
'Perfect' de Ed Sheeran:              D=0.599, E=0.448, L=-6.31, S=0.023, A=0.163, I=0.000, Li=0.106, V=0.168, T=95.05
'Shallow' de Lady Gaga:               D=0.572, E=0.385, L=-6.36, S=0.031, A=0.371, I=0.000, Li=0.231, V=0.323, T=95.80
'Summertime Sadness' de Lana Del Rey: D=0.566, E=0.647, L=-6.82, S=0.034, A=0.048, I=0.000, Li=0.121, V=0.220, T=111.96

--- HIP-HOP / RAP ---
'bad guy' de Billie Eilish:           D=0.701, E=0.425, L=-10.97, S=0.375, A=0.328, I=0.130, Li=0.100, V=0.562, T=135.13

=== FIN DEL BANCO DE CALIBRACIÓN ===
"""

def _generar_ejemplos_dinamicos(df_referencia):
    """Extrae canciones extremas del dataframe para dar contexto adicional dinámico."""
    try:
        ejemplos = []
        
        # Extremos en cada feature principal
        extremos = [
            ('Danceability', True, '🕺 Máxima Danceability'),
            ('Danceability', False, '🚶 Mínima Danceability'),
            ('Energy', True, '⚡ Máxima Energy'),
            ('Energy', False, '😴 Mínima Energy'),
            ('Acousticness', True, '🎸 Máxima Acousticness'),
            ('Valence', True, '😄 Máxima Valence (Alegre)'),
            ('Valence', False, '😢 Mínima Valence (Triste)'),
            ('Tempo', True, '🏃 Tempo más alto'),
            ('Tempo', False, '🐢 Tempo más bajo'),
            ('Speechiness', True, '🎤 Máxima Speechiness'),
        ]
        
        seen = set()
        for feat, ascending_order, label in extremos:
            row = df_referencia.sort_values(by=feat, ascending=not ascending_order).iloc[0]
            key = f"{row['Track']}-{row['Artist']}"
            if key not in seen:
                seen.add(key)
                ejemplos.append(
                    f"    {label}: '{row['Track']}' de {row['Artist']} -> "
                    f"D={row['Danceability']}, E={row['Energy']}, L={row['Loudness']}, "
                    f"S={row['Speechiness']}, A={row['Acousticness']}, I={row['Instrumentalness']}, "
                    f"Li={row['Liveness']}, V={row['Valence']}, T={row['Tempo']}"
                )
        
        if ejemplos:
            return "\n=== EXTREMOS DE NUESTRA BASE DE DATOS (contexto adicional) ===\n" + "\n".join(ejemplos) + "\n"
    except Exception:
        pass
    return ""

def estimar_features_gemini(cancion, artista, gemini_key, df_referencia=None, genres_spotify=None):
    print(f"🧠 Consultando a Gemini para estimar las métricas de '{cancion}' de {artista}...")
    
    # Generar ejemplos dinámicos del dataframe
    ejemplos_dinamicos = ""
    if df_referencia is not None and not df_referencia.empty:
        ejemplos_dinamicos = _generar_ejemplos_dinamicos(df_referencia)
    
    # Contexto de género desde Spotify
    genero_contexto = ""
    if genres_spotify:
        genero_contexto = f"""
=== INFORMACIÓN DE GÉNERO DE SPOTIFY ===
Spotify clasifica al artista "{artista}" en los siguientes géneros: {', '.join(genres_spotify)}
ESTO ES CRUCIAL: los valores que estimes DEBEN ser coherentes con estos géneros.
No puedes asignar valores de una balada pop si el género dice "trap" o "reggaeton".
"""
    
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={gemini_key}"
    headers = {"Content-Type": "application/json"}
    
    prompt = f"""Actúa como un experto musicólogo y analista de audio de Spotify con años de experiencia estimando audio features.
El usuario ha buscado la canción "{cancion}" del artista "{artista}".
Esta canción HA SIDO VALIDADA y es un lanzamiento real en Spotify.
{genero_contexto}
{EJEMPLOS_CALIBRACION}
{ejemplos_dinamicos}

=== DEFINICIÓN PRECISA DE CADA FEATURE (según la API de Spotify) ===

1. **Danceability** (0.0-1.0): Qué tan apta es para bailar. Combina tempo, estabilidad rítmica, fuerza del beat y regularidad.
   - 0.0-0.3: Difícil de bailar (baladas lentas, rock progresivo, ambient)
   - 0.3-0.5: Poco bailable (rock alternativo, ballads con ritmo)
   - 0.5-0.7: Moderadamente bailable (pop mainstream, indie pop)
   - 0.7-0.85: Muy bailable (dance pop, R&B, reggaetón suave)
   - 0.85-1.0: Extremadamente bailable (reggaetón puro, house, perreo)

2. **Energy** (0.0-1.0): Intensidad y actividad perceptual. Las pistas energéticas se sienten rápidas, ruidosas y estridentes.
   - 0.0-0.3: Muy baja energía (baladas piano, ASMR, ambient, spoken word)
   - 0.3-0.5: Baja-media (pop tranquilo, folk suave, R&B lento)
   - 0.5-0.7: Media (pop mainstream, indie rock, reggaetón medio)
   - 0.7-0.85: Alta (rock, EDM, trap enérgico)
   - 0.85-1.0: Máxima (death metal, hardcore, punk intenso, EDM peak)

3. **Loudness** (-60.0 a 0.0 dB): Volumen medio general de la pista.
   - -20 a -12 dB: Muy silencioso (ambient, acústico puro, ASMR)
   - -12 a -8 dB: Silencioso (baladas, folk, jazz suave)
   - -8 a -5 dB: Medio (pop, indie, R&B)
   - -5 a -3 dB: Alto (rock, EDM, reggaetón producido)
   - -3 a 0 dB: Muy alto (metal, hardcore punk, EDM mastering agresivo)

4. **Speechiness** (0.0-1.0): Presencia de palabras habladas.
   - 0.0-0.05: Puro canto o instrumental (baladas, rock, electrónica)
   - 0.05-0.15: Predominantemente musical con algo de voz (pop normal)
   - 0.15-0.33: Mezcla canto y rap (trap, reggaetón con flow rapeado)
   - 0.33-0.66: Predominantemente hablado/rapeado (hip-hop, rap)
   - 0.66-1.0: Casi todo hablado (podcast, slam poetry, rap extremo)

5. **Acousticness** (0.0-1.0): Confianza de que la pista es acústica (sin producción electrónica).
   - 0.0-0.05: Totalmente producido (EDM, trap, synth-pop, reggaetón)
   - 0.05-0.2: Muy producido con algunos elementos orgánicos
   - 0.2-0.5: Mezcla producción/acústico (pop con guitarra, rock ligero)
   - 0.5-0.8: Predominantemente acústico (folk-pop, unplugged, singer-songwriter)
   - 0.8-1.0: Totalmente acústico (guitarra sola, piano solo, a capella)

6. **Instrumentalness** (0.0-1.0): Predice si la pista NO tiene letra/voz.
   - 0.0-0.01: Con letra/voz clara (la GRAN MAYORÍA de canciones pop/rock/rap)
   - 0.01-0.1: Posiblemente "ooh" o "aah" pero no letras claras
   - 0.1-0.5: Secciones instrumentales largas con algo de voz
   - 0.5-1.0: Instrumental puro (música clásica, lo-fi beats, OST)
   ⚠️ IMPORTANTE: La MAYORÍA de canciones con letra tienen Instrumentalness < 0.01

7. **Liveness** (0.0-1.0): Detecta si la pista fue grabada en vivo con público.
   - 0.0-0.15: Grabación de estudio clara (la mayoría de lanzamientos)
   - 0.15-0.4: Posiblemente en estudio con ambiente
   - 0.4-0.8: Probablemente en vivo
   - 0.8-1.0: Definitivamente en vivo con público
   ⚠️ La MAYORÍA de canciones comerciales tienen Liveness 0.05-0.20

8. **Valence** (0.0-1.0): Positividad musical. Tracks alegres = alto, tristes = bajo.
   - 0.0-0.2: Muy triste/oscuro (baladas de desamor, doom, dark ambient)
   - 0.2-0.4: Melancólico/nostálgico (indie triste, pop melancólico)
   - 0.4-0.6: Neutral/ambiguo (muchos temas pop mainstream)
   - 0.6-0.8: Alegre/positivo (dance pop, fiesta, reggaetón alegre)
   - 0.8-1.0: Muy alegre/eufórico (fiesta pura, canciones de verano)

9. **Tempo** (BPM): Velocidad estimada en pulsos por minuto.
   - 60-80 BPM: Muy lento (baladas lentas, downtempo, ambient)
   - 80-100 BPM: Lento-medio (R&B, reggaetón clásico, hip-hop chill)
   - 100-120 BPM: Medio (pop mainstream, indie pop, house)
   - 120-140 BPM: Rápido (dance, EDM, punk pop, techno)
   - 140-180+ BPM: Muy rápido (drum & bass, hardcore, metal veloz, algunos hip-hop)
   ⚠️ Spotify a veces detecta el doble del tempo real. Por ejemplo, un reggaetón a 95 BPM reales puede aparecer como 190 BPM.

=== PERFILES DE GÉNERO (CRÍTICO PARA DISCRIMINAR GÉNEROS) ===

Es FUNDAMENTAL que los valores reflejen el GÉNERO REAL de la canción.
Los features que MÁS discriminan género son: Speechiness, Acousticness, Energy e Instrumentalness.
Usa estos perfiles como guía obligatoria:

🎤 TRAP / HIP-HOP / RAP:
   Speechiness: 0.15-0.50 (SIEMPRE alto, hay rap/flow)
   Acousticness: 0.01-0.08 (MUY bajo, producción electrónica pesada)
   Energy: 0.50-0.85 (media-alta)
   Danceability: 0.60-0.90 (rítmico)
   Loudness: -7.0 a -3.0 (producción moderna y potente)
   Valence: varía (0.2-0.7 según la temática)
   Tempo: 70-95 o 130-170 BPM (half-time o normal)

🌴 REGGAETÓN / LATIN URBANO:
   Speechiness: 0.05-0.20 (algo de rap pero más canto)
   Acousticness: 0.01-0.10 (producido digitalmente)
   Energy: 0.60-0.85 (media-alta)
   Danceability: 0.75-0.95 (MUY bailable, es la esencia)
   Loudness: -6.0 a -3.0
   Valence: 0.50-0.90 (generalmente positivo/fiesta)
   Tempo: 85-105 BPM (ritmo dembow)

🎵 POP MAINSTREAM (Katy Perry, Taylor Swift, etc.):
   Speechiness: 0.02-0.08 (puro canto, NO rap)
   Acousticness: 0.05-0.40 (producido pero con elementos orgánicos)
   Energy: 0.50-0.80 (media)
   Danceability: 0.55-0.80 (bailable pero no extremo)
   Loudness: -7.0 a -3.0
   Valence: 0.40-0.80 (generalmente positivo)
   Tempo: 100-130 BPM

🎸 ROCK / METAL / PUNK:
   Speechiness: 0.02-0.07 (canto, NO rap)
   Acousticness: 0.00-0.10 (guitarras eléctricas, baterías)
   Energy: 0.70-0.99 (MUY alta)
   Danceability: 0.30-0.60 (bajo, no es para bailar)
   Loudness: -5.0 a -2.0 (MUY alto)
   Valence: 0.20-0.70 (varía)
   Tempo: 100-180 BPM

🎹 BALADA / ACÚSTICO / FOLK:
   Speechiness: 0.02-0.05 (canto puro)
   Acousticness: 0.40-0.95 (MUY acústico)
   Energy: 0.15-0.50 (baja)
   Danceability: 0.30-0.60 (poco bailable)
   Loudness: -12.0 a -6.0 (silencioso)
   Valence: 0.10-0.40 (melancólico)
   Tempo: 60-100 BPM

🎛️ EDM / ELECTRÓNICA / HOUSE:
   Speechiness: 0.03-0.10 (mínimo vocal)
   Acousticness: 0.00-0.05 (totalmente electrónico)
   Energy: 0.75-0.99 (MUY alta)
   Danceability: 0.65-0.90 (muy bailable)
   Instrumentalness: 0.01-0.80 (puede ser instrumental)
   Loudness: -5.0 a -2.0
   Tempo: 120-150 BPM

=== REGLAS CRÍTICAS ===

1. PROHIBIDO asignar valores genéricos (0.5-0.7) a todo. Cada canción es ÚNICA.
2. PRIMERO identifica el GÉNERO y luego usa el perfil correspondiente como base.
3. Speechiness y Acousticness son los features MÁS IMPORTANTES para discriminar géneros:
   - Trap/Rap: Speechiness ALTO (>0.15) + Acousticness MUY BAJO (<0.08)
   - Pop: Speechiness BAJO (<0.08) + Acousticness MEDIO (0.05-0.40)
   - Balada: Speechiness BAJO + Acousticness ALTO (>0.40)
   - Rock: Speechiness BAJO + Acousticness MUY BAJO + Energy MUY ALTA
4. Instrumentalness es casi SIEMPRE < 0.01 para canciones con letra.
5. Liveness es casi SIEMPRE < 0.20 para grabaciones de estudio.
6. Si Spotify dio géneros del artista, RESPÉTALOS. Son la verdad.

=== INSTRUCCIÓN FINAL ===

1. PRIMERO identifica el GÉNERO EXACTO de "{cancion}" de "{artista}". Escríbelo.
2. SEGUNDO busca el PERFIL DE GÉNERO correspondiente arriba y úsalo como BASE.
3. TERCERO busca la canción más SIMILAR del banco de calibración y ajusta los valores.
4. CUARTO verifica que tus valores sean COHERENTES con el género (especialmente Speechiness y Acousticness).

Devuelve ÚNICAMENTE un objeto JSON válido con estas 10 claves exactas (sin texto markdown, sin bloques de código, SOLO el JSON):

- "Analisis": (string, tu razonamiento: 1. Género identificado, 2. Perfil base usado, 3. Ajustes realizados)
- "Danceability": (float 0.0 a 1.0)
- "Energy": (float 0.0 a 1.0)
- "Loudness": (float negativo, entre -60.0 y 0.0)
- "Speechiness": (float 0.0 a 1.0)
- "Acousticness": (float 0.0 a 1.0)
- "Instrumentalness": (float 0.0 a 1.0)
- "Liveness": (float 0.0 a 1.0)
- "Valence": (float 0.0 a 1.0)
- "Tempo": (float, BPM)
"""
    
    data = {
        "contents": [{
            "parts": [{"text": prompt}]
        }],
        "generationConfig": {
            "temperature": 0.0
        }
    }
    
    try:
        response = requests.post(url, headers=headers, json=data)
        
        if response.status_code != 200:
            print(f"❌ Error de la API: {response.status_code}")
            print(response.text)
            return None
            
        result = response.json()
        text = result['candidates'][0]['content']['parts'][0]['text'].strip()
        
        # Limpiar posibles bloques de markdown
        if text.startswith("```json"):
            text = text[7:]
        if text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
            
        features = json.loads(text.strip())
        print("✅ Estimación completada con éxito.")
        return features
    except Exception as e:
        print(f"❌ Error estimando features con Gemini: {e}")
        return None

# ============================================================
# 2. K-MEANS & RECOMENDACIÓN
# ============================================================
DISCOVERED_CSV = "data/canciones_descubiertas.csv"

def cargar_y_entrenar_modelo(csv_path):
    print("📊 Cargando base de datos de canciones y entrenando modelo...")
    df = pd.read_csv(csv_path)
    df['Source'] = 'datos_limpios'
    
    audio_features = ['Danceability', 'Energy', 'Loudness', 'Speechiness', 
                      'Acousticness', 'Instrumentalness', 'Liveness', 'Valence', 'Tempo']
    
    # Cargar canciones descubiertas previamente y fusionar
    if os.path.exists(DISCOVERED_CSV):
        df_discovered = pd.read_csv(DISCOVERED_CSV)
        if not df_discovered.empty:
            df_discovered['Source'] = 'canciones_descubiertas'
            n_discovered = len(df_discovered)
            df = pd.concat([df, df_discovered], ignore_index=True)
            print(f"🆕 Se han cargado {n_discovered} canciones descubiertas previamente.")
    
    df_ml = df.dropna(subset=audio_features + ['Track', 'Artist']).copy()
    for col in audio_features:
        df_ml[col] = pd.to_numeric(df_ml[col], errors='coerce')
    df_ml = df_ml.dropna(subset=audio_features)
    
    # Eliminar duplicados por Track + Artist (case-insensitive)
    df_ml['_track_lower'] = df_ml['Track'].str.lower().str.strip()
    df_ml['_artist_lower'] = df_ml['Artist'].str.lower().str.strip()
    df_ml = df_ml.drop_duplicates(subset=['_track_lower', '_artist_lower'], keep='first')
    df_ml = df_ml.drop(columns=['_track_lower', '_artist_lower'])
    
    X = df_ml[audio_features]
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Usamos k=4 según la petición del usuario (antes 5)
    kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
    df_ml['Cluster'] = kmeans.fit_predict(X_scaled)
    
    return df_ml, scaler, kmeans, audio_features

def guardar_cancion_descubierta(cancion, artista, features, cluster, features_list, spotify_url=None, uri=None):
    """
    Guarda una canción nueva en el CSV de canciones descubiertas,
    solo si no existe ya en el dataset original ni en las descubiertas anteriores.
    """
    csv_original = "data/datos_limpios.csv"
    cancion_lower = cancion.lower().strip()
    artista_lower = artista.lower().strip()
    
    # Verificar si ya existe en el dataset original
    df_original = pd.read_csv(csv_original, usecols=['Track', 'Artist'])
    existe_en_original = (
        (df_original['Track'].str.lower().str.strip() == cancion_lower) &
        (df_original['Artist'].str.lower().str.strip() == artista_lower)
    ).any()
    
    if existe_en_original:
        print(f"ℹ️  '{cancion}' de '{artista}' ya existe en el dataset original. No se guarda.")
        return False
    
    # Verificar si ya existe en las descubiertas
    if os.path.exists(DISCOVERED_CSV):
        df_discovered = pd.read_csv(DISCOVERED_CSV)
        existe_en_discovered = (
            (df_discovered['Track'].str.lower().str.strip() == cancion_lower) &
            (df_discovered['Artist'].str.lower().str.strip() == artista_lower)
        ).any()
        if existe_en_discovered:
            print(f"ℹ️  '{cancion}' de '{artista}' ya fue descubierta anteriormente. No se duplica.")
            return False
    
    # Construir la fila con las columnas necesarias
    new_row = {
        'Artist': artista,
        'Track': cancion,
        'Cluster': int(cluster),
        'Url_spotify': spotify_url or '',
        'Uri': uri or '',
    }
    # Añadir todas las features de audio
    for feat in features_list:
        new_row[feat] = float(features[feat])
    
    df_new = pd.DataFrame([new_row])
    
    # Guardar: si el archivo no existe, crear con header; si existe, append sin header
    if os.path.exists(DISCOVERED_CSV):
        df_new.to_csv(DISCOVERED_CSV, mode='a', header=False, index=False)
    else:
        df_new.to_csv(DISCOVERED_CSV, index=False)
    
    print(f"💾 ¡Canción guardada! '{cancion}' de '{artista}' añadida al dataset de descubiertas (Cluster {cluster}).")
    return True

def buscar_en_dataframe(cancion, artista, df_ml, features_list):
    """Busca una canción en el dataframe ya cargado en memoria."""
    if df_ml is None or df_ml.empty:
        return None
    
    # Búsqueda case-insensitive por Track y Artist
    mask = (
        df_ml['Track'].str.lower().str.strip() == cancion.lower().strip()
    ) & (
        df_ml['Artist'].str.lower().str.strip() == artista.lower().strip()
    )
    
    coincidencias = df_ml[mask]
    
    if coincidencias.empty:
        return None
    
    row = coincidencias.iloc[0]
    features = {}
    for feat in features_list:
        features[feat] = float(row[feat])
    
    source = row.get('Source', 'datos_limpios')
    if source == 'datos_limpios':
        features['Analisis'] = f"✅ La canción '{row['Track']}' de {row['Artist']} ya estaba en la base de datos."
    else:
        features['Analisis'] = f"🤖 La canción '{row['Track']}' de {row['Artist']} estuvo generada por IA anteriormente."
    
    print(f"📦 ¡Canción encontrada en la base de datos local! Usando valores reales.")
    return features

def recomendar_similares(features_estimadas, df_ml, scaler, kmeans, audio_features, nombre_cancion, artista_buscado=None, top_n=10, genres_spotify=None):
    print("\n🔮 Buscando recomendaciones...")
    
    # Features que mejor discriminan entre géneros musicales
    # Speechiness: distingue rap/trap de canto puro
    # Acousticness: distingue producido (trap/EDM) de acústico (folk/ballad)
    # Energy: distingue intensidad (rock/metal vs ballad)
    # Instrumentalness: distingue instrumental de vocal
    # Loudness: distingue producciones agresivas de suaves
    GENRE_FEATURES = ['Speechiness', 'Acousticness', 'Energy', 'Instrumentalness', 'Loudness']
    genre_indices = [audio_features.index(f) for f in GENRE_FEATURES]
    
    # Preparar el vector de la nueva canción (asegurando floats puros)
    vector_features = np.array([float(features_estimadas[feat]) for feat in audio_features]).reshape(1, -1)
    vector_scaled = scaler.transform(vector_features)
    
    # Predecir cluster
    cluster_asignado = kmeans.predict(vector_scaled)[0]
    print(f"📂 La canción ha sido asignada al Cluster {cluster_asignado}")
    if genres_spotify:
        print(f"🎭 Géneros Spotify del artista: {', '.join(genres_spotify)}")
    
    # ==== PREPARAR DATOS PARA PLOTLY (INTERACTIVO) ====
    pca = PCA(n_components=2)
    # Entrenar PCA con todos los datos para tener el espacio completo
    X_all_scaled = scaler.transform(df_ml[audio_features])
    pca_result = pca.fit_transform(X_all_scaled)
    vector_pca = pca.transform(vector_scaled)
    
    # Crear un DataFrame ligero para el gráfico interactivo (reducir puntos si es muy grande)
    # Para no saturar el navegador, si hay más de 5000 canciones, muestreamos
    df_plot = df_ml.copy()
    df_plot['pca_x'] = pca_result[:, 0]
    df_plot['pca_y'] = pca_result[:, 1]
    
    if len(df_plot) > 5000:
        # Mantener las más importantes o simplemente muestrear
        df_plot = df_plot.sample(5000, random_state=42)
    
    pca_data = {
        "points": df_plot[['pca_x', 'pca_y', 'Track', 'Artist', 'Cluster']].to_dict('records'),
        "target": {
            "x": float(vector_pca[0, 0]),
            "y": float(vector_pca[0, 1]),
            "name": nombre_cancion
        }
    }
    # ====================
    
    # Filtrar BD por ese cluster y EXCLUIR la propia canción buscada si ya existe en la base de datos
    df_cluster = df_ml[df_ml['Cluster'] == cluster_asignado].copy()
    
    if artista_buscado:
        mask_excluir = (
            df_cluster['Track'].str.lower().str.strip() == nombre_cancion.lower().strip()
        ) & (
            df_cluster['Artist'].str.lower().str.strip() == artista_buscado.lower().strip()
        )
        df_cluster = df_cluster[~mask_excluir]
    
    # ============================================
    # SIMILITUD PONDERADA POR GÉNERO
    # ============================================
    cluster_matrix = scaler.transform(df_cluster[audio_features])
    
    # 1. Similitud coseno estándar (todas las features)
    sim_general = cosine_similarity(vector_scaled, cluster_matrix)[0]
    
    # 2. Similitud coseno en features discriminantes de género
    #    (Speechiness, Acousticness, Energy, Instrumentalness, Loudness)
    vector_genre = vector_scaled[:, genre_indices]
    cluster_genre = cluster_matrix[:, genre_indices]
    sim_genre = cosine_similarity(vector_genre, cluster_genre)[0]
    
    # 3. Combinar: 40% similitud general + 60% similitud de género
    #    Esto asegura que canciones del mismo género tengan prioridad
    PESO_GENERAL = 0.4
    PESO_GENERO = 0.6
    similitud_final = (PESO_GENERAL * sim_general) + (PESO_GENERO * sim_genre)
    
    print(f"📊 Pesos de similitud: General={PESO_GENERAL}, Género={PESO_GENERO}")
    
    df_cluster['Similitud'] = similitud_final
    # Eliminar duplicados (mismo nombre y artista) antes de ordenar
    df_cluster = df_cluster.drop_duplicates(subset=['Track', 'Artist'])
    
    # Usar ordenación estable
    recomendaciones = df_cluster.sort_values(
        by=['Similitud', 'Track'], 
        ascending=[False, True],
        kind='mergesort'
    ).head(top_n)
    
    return recomendaciones, pca_data

# ============================================================
# FLUJO PRINCIPAL
# ============================================================
if __name__ == "__main__":
    print("="*60)
    print("   🤖 RECOMENDADOR MUSICAL CON IA (GEMINI)   ")
    print("="*60)
    
    # 1. Autenticación
    gemini_key = get_api_key()
    
    # 2. Input del usuario
    cancion = input("\n🎵 ¿Qué canción estás buscando? (ej: 'Malamente'): ").strip()
    if not cancion:
        print("Saliendo...")
        exit()
        
    artista = input("🎤 ¿De qué artista es? (ej: 'Rosalia'): ").strip()
    if not artista:
        artista = "Desconocido"
        
    # 3. Cargar datos locales antes de estimar
    csv_path = "data/datos_limpios.csv"
    if not os.path.exists(csv_path):
        print(f"❌ No se encuentra {csv_path}")
        exit()
    df_ml, scaler, kmeans, features_list = cargar_y_entrenar_modelo(csv_path)

    # 4. Primero buscar en el dataframe local para evitar gasto de API
    features = buscar_en_dataframe(cancion, artista, df_ml, features_list)
    
    # 5. Si no está en el dataframe, estimar con Gemini IA
    if not features:
        features = estimar_features_gemini(cancion, artista, gemini_key, df_ml)
        if not features:
            exit()
        
    print("\n📊 Métricas estimadas por Gemini:")
    for k, v in features.items():
        print(f"  {k}: {v}")
        
    # Extraer los nombres corregidos
    cancion_corregida = features.get("CorrectedSong", cancion)
    
    recomendaciones, plot_name = recomendar_similares(features, df_ml, scaler, kmeans, features_list, cancion_corregida, artista)
    
    print("\n" + "="*60)
    print(f"   🔝 TOP 10 RECOMENDACIONES PARA TI   ")
    print("="*60)
    
    for i, (_, row) in enumerate(recomendaciones.iterrows(), 1):
        sim = row['Similitud'] * 100
        print(f"{i:2d}. {row['Track'][:30]:<30} | 🎤 {row['Artist'][:20]:<20} | Similitud: {sim:.1f}%")
