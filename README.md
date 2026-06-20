# 🎵 SoundScope: AI Music Galaxy

SoundScope es un recomendador musical avanzado que utiliza **Machine Learning (K-Means Clustering)** y la **IA de Google Gemini** para descubrir nuevas canciones basadas en tus gustos. Analiza métricas reales de Spotify y estima características musicales para ofrecerte una experiencia de descubrimiento única.

![SoundScope Preview](https://img.shields.io/badge/Status-Project-blueviolet)
![Python](https://img.shields.io/badge/Python-3.14-blue)
![Flask](https://img.shields.io/badge/Flask-Web%20App-green)

## ✨ Características

- **Validación Spotify**: Busca y valida canciones directamente desde la API oficial de Spotify.
- **Estimación con Gemini AI**: Si una canción no está en la base de datos, Gemini estima sus métricas musicales (Danceability, Energy, etc.) con razonamiento experto.
- **Clustering K-Means**: Organiza miles de canciones en grupos (clusters) para encontrar similitudes profundas.
- **Visualización PCA**: Gráfico interactivo en 2D que muestra la posición de tu canción en el "universo musical".
- **Reproductor Integrado**: Escucha las recomendaciones directamente con el reproductor flotante de Spotify.

## 🚀 Instalación y Uso

### 1. Clonar el repositorio
```bash
git clone https://github.com/tu-usuario/soundscope.git
cd soundscope
```

### 2. Configurar el entorno virtual
```bash
python -m venv .venv
source .venv/bin/activate  # En Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Variables de Entorno
Crea un archivo `.env` en la raíz del proyecto con tus credenciales:
```env
GEMINI_API_KEY="tu_api_key_aqui"
SPOTIFY_CLIENT_ID="tu_client_id_aqui"
SPOTIFY_CLIENT_SECRET="tu_client_secret_aqui"
```

### 4. Ejecutar la aplicación
```bash
python app.py
```
Abre tu navegador en `http://127.0.0.1:5000`.

## 📂 Estructura del Proyecto

- `app.py`: Servidor web Flask.
- `src/`: Lógica del recomendador, modelos ML y utilidades de API.
- `data/`: Datasets y archivos de caché.
- `static/`: Recursos estáticos y gráficos generados.
- `templates/`: Interfaz de usuario (HTML/JS).
- `docs/`: Documentación e informes adicionales.

## 🛠️ Tecnologías

- **Backend**: Flask, Python.
- **IA**: Google Gemini API.
- **ML**: Scikit-learn (K-Means, PCA, StandardScaler), Pandas, NumPy.
- **Frontend**: HTML5, CSS3 (Glassmorphism), JavaScript, Plotly.js.

---
Desarrollado con ❤️ para amantes de la música.
