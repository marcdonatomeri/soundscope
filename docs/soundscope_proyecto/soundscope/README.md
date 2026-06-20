# 🎵 SoundScope — Guía de instalación

## ¿Qué es esto?
Una app web que busca canciones usando Spotify y Last.fm.  
Tus claves API están **guardadas solo en tu ordenador** en el archivo `.env`.  
Nadie más puede verlas.

---

## 📁 Estructura del proyecto

```
soundscope/
├── app.py              ← Servidor Flask (el "cerebro")
├── .env                ← 🔒 TUS CLAVES SECRETAS (nunca compartir)
├── .gitignore          ← Evita subir .env a internet
├── requirements.txt    ← Librerías necesarias
└── templates/
    └── index.html      ← La interfaz web
```

---

## 🚀 Instalación paso a paso

### 1. Asegúrate de tener Python instalado
Abre una terminal y escribe:
```bash
python --version
```
Necesitas Python 3.8 o superior. Si no lo tienes, descárgalo en python.org

---

### 2. Entra en la carpeta del proyecto
```bash
cd soundscope
```

---

### 3. (Recomendado) Crea un entorno virtual
```bash
# Crear entorno
python -m venv venv

# Activarlo en Mac/Linux:
source venv/bin/activate

# Activarlo en Windows:
venv\Scripts\activate
```

---

### 4. Instala las librerías
```bash
pip install -r requirements.txt
```

---

### 5. ⚠️ Configura tus claves en el archivo .env
Abre el archivo `.env` con cualquier editor de texto y rellena tus claves:

```
SPOTIFY_CLIENT_ID=aquí_tu_client_id_de_spotify
SPOTIFY_CLIENT_SECRET=aquí_tu_client_secret_de_spotify
LASTFM_API_KEY=aquí_tu_api_key_de_lastfm
```

> 💡 **¿Dónde conseguir las claves?**
> - **Spotify**: https://developer.spotify.com/dashboard → "Create app"
> - **Last.fm**: https://www.last.fm/api/account/create

---

### 6. Arranca el servidor
```bash
python app.py
```

Verás este mensaje:
```
🎵 SoundScope corriendo en: http://localhost:5000
```

---

### 7. Abre el navegador
Ve a: **http://localhost:5000**

¡Listo! 🎉

---

## 🔒 ¿Por qué es seguro ahora?

| Antes (HTML solo)          | Ahora (con Flask)                    |
|---------------------------|--------------------------------------|
| Claves visibles en el HTML | Claves en `.env`, solo en tu PC      |
| Cualquiera las podía ver   | El navegador nunca las recibe        |
| Riesgo si compartes el HTML| Puedes compartir el código sin riesgo|

---

## ❓ Preguntas frecuentes

**¿Puedo cerrar la terminal?**  
No, la terminal debe estar abierta mientras uses la app. Para cerrarla pulsa `Ctrl+C`.

**¿Funciona sin internet?**  
No, necesita internet para consultar Spotify y Last.fm.

**¿Cómo actualizo mis claves?**  
Solo edita el archivo `.env` y reinicia el servidor.
