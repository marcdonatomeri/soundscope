import os
import pandas as pd
from dotenv import load_dotenv
import time
import sys
import numpy as np

# Intentamos importar del recomendador existente para usar el mismo modelo
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
from recomendador_ia import cargar_y_entrenar_modelo, estimar_features_gemini, guardar_cancion_descubierta, get_api_key
from spotify_api_util import validar_cancion_spotify

load_dotenv()
DISCOVERED_CSV = "data/canciones_descubiertas.csv"

# Nuevas 35+ canciones de reggaeton, trap, y urbano
CANCIONES_POPULARES = [
    # J Balvin & Bad Bunny & Anuel AA (Clásicos Trap / Reggaeton)
    ("Safaera", "Bad Bunny"),
    ("Dakiti", "Bad Bunny"),
    ("Yonaguni", "Bad Bunny"),
    ("Callaíta", "Bad Bunny"),
    ("Mia", "Bad Bunny"),
    ("La Canción", "J Balvin"),
    ("Mi Gente", "J Balvin"),
    ("Ginza", "J Balvin"),
    ("China", "Anuel AA"),
    ("Secreto", "Anuel AA"),
    ("Ella Quiere Beber", "Anuel AA"),
    ("Hasta Que Dios Diga", "Anuel AA"),
    
    # Karol G, Rosalía, Becky G (Pop Urbano / Reggaeton Femenino)
    ("PROVENZA", "KAROL G"),
    ("Tusa", "KAROL G"),
    ("BICHOTA", "KAROL G"),
    ("TQG", "KAROL G"),
    ("MAMIII", "Becky G"),
    ("Sin Pijama", "Becky G"),
    ("DESPECHÁ", "ROSALÍA"),
    ("BIZCOCHITO", "ROSALÍA"),
    ("Con Altura", "ROSALÍA"),
    
    # Rauw Alejandro, Feid, Mora, Myke Towers (Moderno)
    ("Todo De Ti", "Rauw Alejandro"),
    ("Beso", "ROSALÍA"),
    ("Te Felicito", "Shakira"),
    ("Volando - Remix", "Mora"),
    ("Una Vez", "Bad Bunny"),
    ("La Inocente", "Mora"),
    ("Chulo pt.2", "Bad Gyal"),
    ("El Merengue", "Marshmello"),
    ("LUNA", "Feid"),
    ("Castigo", "Feid"),
    ("Chorrito Pa Las Animas", "Feid"),
    ("La Bachata", "Manuel Turizo"),
    
    # Quevedo, Bizarrap, Duki, Nicki Nicole (Argentina / España)
    ("Quevedo: Bzrp Music Sessions, Vol. 52", "Bizarrap"),
    ("Vista Al Mar", "Quevedo"),
    ("Punto G", "Quevedo"),
    ("Givenchy", "Duki"),
    ("Marisola - Remix", "Cris Mj"),
    ("Una Noche en Medellín", "Cris Mj"),
    ("Goteo", "Duki"),
    ("Colocao", "Nicki Nicole"),
    
    # Clásicos Old School (Para más variedad de base)
    ("Danza Kuduro", "Don Omar"),
    ("Taboo", "Don Omar"),
    ("Pegao", "Wisin & Yandel"),
    ("Noche de Sexo", "Wisin & Yandel"),
    ("Lo Que Pasó, Pasó", "Daddy Yankee"),
    ("Rompe", "Daddy Yankee"),
    ("Conteo", "Don Omar"),
    ("Pa' Que Retozen", "Tego Calderón"),

    # Pop Internacional / Mainstream (Inglés)
    ("Blinding Lights", "The Weeknd"),
    ("Shape of You", "Ed Sheeran"),
    ("As It Was", "Harry Styles"),
    ("Cruel Summer", "Taylor Swift"),
    ("Anti-Hero", "Taylor Swift"),
    ("Flowers", "Miley Cyrus"),
    ("Levitating", "Dua Lipa"),
    ("Watermelon Sugar", "Harry Styles"),
    ("Stay", "The Kid LAROI"),
    ("good 4 u", "Olivia Rodrigo"),
    ("vampire", "Olivia Rodrigo"),
    ("Paint The Town Red", "Doja Cat"),
    ("Dance The Night", "Dua Lipa"),
    
    # Hip-Hop / Rap (Inglés)
    ("God's Plan", "Drake"),
    ("SICKO MODE", "Travis Scott"),
    ("HUMBLE.", "Kendrick Lamar"),
    ("Rich Flex", "Drake"),
    ("First Class", "Jack Harlow"),
    ("fukumean", "Gunna"),
    ("FE!N", "Travis Scott"),
    ("Lovin On Me", "Jack Harlow"),
    ("Not Like Us", "Kendrick Lamar"),
    ("Without Me", "Eminem"),
    ("Lose Yourself", "Eminem"),

    # Rock / Alternativo / Indie
    ("Smells Like Teen Spirit", "Nirvana"),
    ("Bohemian Rhapsody", "Queen"),
    ("Mr. Brightside", "The Killers"),
    ("Do I Wanna Know?", "Arctic Monkeys"),
    ("Yellow", "Coldplay"),
    ("Creep", "Radiohead"),
    ("Sweater Weather", "The Neighbourhood"),
    ("Another Love", "Tom Odell"),
    ("Take Me to Church", "Hozier"),
    ("Seven Nation Army", "The White Stripes"),
    
    # EDM / Electrónica
    ("Wake Me Up", "Avicii"),
    ("Titanium", "David Guetta"),
    ("Closer", "The Chainsmokers"),
    ("One Kiss", "Calvin Harris"),
    ("Where Are Ü Now", "Jack Ü"),
    ("Don't You Worry Child", "Swedish House Mafia"),
]

def main():
    print("="*60)
    print(" Iniciando descarga masiva de canciones usando IA y Spotify ")
    print("="*60)

    gemini_key = os.getenv("GEMINI_API_KEY")
    if not gemini_key:
        print("❌ Error: No se encontró GEMINI_API_KEY en el archivo .env")
        return

    csv_path = "data/datos_limpios.csv"
    if not os.path.exists(csv_path):
        print(f"Error: No se encontró {csv_path}")
        return
    
    df_ml, scaler, kmeans, features_list = cargar_y_entrenar_modelo(csv_path)

    agregadas = 0
    for cancion, artista in CANCIONES_POPULARES:
        print(f"\nProcesando: {cancion} - {artista}")
        
        # Comprobar si ya existe
        mask = (df_ml['Track'].str.lower().str.strip() == cancion.lower().strip()) & \
               (df_ml['Artist'].str.lower().str.strip() == artista.lower().strip())
        if mask.any():
            print("ℹ️ Ya existe en la base de datos local.")
            continue
            
        # Validar en base a descubiertas previas
        if os.path.exists(DISCOVERED_CSV):
            df_desc = pd.read_csv(DISCOVERED_CSV)
            mask_desc = (df_desc['Track'].str.lower().str.strip() == cancion.lower().strip()) & \
                        (df_desc['Artist'].str.lower().str.strip() == artista.lower().strip())
            if mask_desc.any():
                print("ℹ️ Ya existe en las descubiertas.")
                continue

        # 1. Buscar en Spotify para tener el enlace (y evitar problemas de reproducción luego)
        spotify_info = validar_cancion_spotify(cancion, artista)
        url_spotify = spotify_info.get("spotify_url", "") if spotify_info else ""
        uri = ""
        if url_spotify:
            track_id = url_spotify.split('/')[-1]
            uri = f"spotify:track:{track_id}"
            
        # 2. Estimar con Gemini
        features = estimar_features_gemini(cancion, artista, gemini_key, df_ml)
        if not features:
            print(f"⚠️ No se pudo estimar features para {cancion}.")
            time.sleep(2)
            continue
            
        # 3. Calcular clúster y guardar
        try:
            vector = np.array([[
                float(features['Danceability']), float(features['Energy']), float(features['Loudness']), 
                float(features['Speechiness']), float(features['Acousticness']), float(features['Instrumentalness']), 
                float(features['Liveness']), float(features['Valence']), float(features['Tempo'])
            ]])
            vector_scaled = scaler.transform(vector)
            cluster = kmeans.predict(vector_scaled)[0]
            
            # Guardar (Añadimos parámetros de url y uri)
            guardar_cancion_descubierta(cancion, artista, features, cluster, features_list, spotify_url=url_spotify, uri=uri)
            agregadas += 1
            print(f"✅ Añadida exitosamente (Cluster {cluster}).")
        except Exception as e:
            print(f"❌ Error al guardar {cancion}: {e}")
            
        # Evitar límite de ratio de la API de Gemini
        print("Esperando 5 segundos para no saturar la API...")
        time.sleep(5)

    print(f"\n🎉 Proceso finalizado. Se han añadido {agregadas} canciones nuevas a tu base de datos.")

if __name__ == "__main__":
    main()
