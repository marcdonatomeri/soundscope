import pandas as pd
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
from spotify_api_util import validar_cancion_spotify

DISCOVERED_CSV = "data/canciones_descubiertas.csv"

def main():
    if not os.path.exists(DISCOVERED_CSV):
        print("No CSV found.")
        return
        
    df = pd.read_csv(DISCOVERED_CSV)
    
    modificado = False
    for i, row in df.iterrows():
        # Check if URL is NaN or empty
        if pd.isna(row['Url_spotify']) or str(row['Url_spotify']).strip() == "":
            print(f"Buscando URL para: {row['Track']} - {row['Artist']}")
            info = validar_cancion_spotify(row['Track'], row['Artist'])
            if info:
                df.at[i, 'Url_spotify'] = info.get('spotify_url', '')
                # Reconstruir URI basado en el URL si no viene el URI directo
                url = info.get('spotify_url', '')
                if url:
                    track_id = url.split('/')[-1]
                    df.at[i, 'Uri'] = f"spotify:track:{track_id}"
                modificado = True
                
    if modificado:
        df.to_csv(DISCOVERED_CSV, index=False)
        print("CSV actualizado con URLs.")
    else:
        print("No se encontraron URLs vacías o no se pudieron actualizar.")

if __name__ == "__main__":
    main()
