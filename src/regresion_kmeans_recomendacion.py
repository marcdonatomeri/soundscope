import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from sklearn.metrics.pairwise import cosine_similarity
import statsmodels.api as sm
from statsmodels.stats.outliers_influence import variance_inflation_factor
import os
import warnings
import plotly.express as px

warnings.filterwarnings('ignore')

# Configuración visual
plt.rcParams.update({
    'figure.figsize': (12, 8),
    'font.size': 12,
    'figure.dpi': 150,
    'savefig.bbox': 'tight'
})
sns.set_style("whitegrid")
palette = sns.color_palette("viridis", 10)

OUT = "static/Graficos_ML"
os.makedirs(OUT, exist_ok=True)

print("=" * 70)
print("  ESTUDIO ML: Regresión, Clustering y Recomendación")
print("=" * 70)

# ============================================================
# 0. PREPARACIÓN DE DATOS
# ============================================================
print("\nCargando y preparando datos...")
df = pd.read_csv("data/datos_limpios.csv")

audio_features = ['Danceability', 'Energy', 'Loudness', 'Speechiness', 
                  'Acousticness', 'Instrumentalness', 'Liveness', 'Valence', 'Tempo']
target_col = 'Stream'

# Limpieza básica
df_ml = df.dropna(subset=audio_features + [target_col, 'Track', 'Artist']).copy()

# Variables predictoras numéricas
for col in audio_features + [target_col]:
    df_ml[col] = pd.to_numeric(df_ml[col], errors='coerce')
df_ml = df_ml.dropna(subset=audio_features + [target_col])

# ============================================================
# 1. MODELOS DE REGRESIÓN
# ============================================================
print("\n--- 1. ANÁLISIS DE REGRESIÓN ---")
X = df_ml[audio_features]
y = df_ml[target_col]

# R01: Matriz de Correlación
plt.figure(figsize=(10, 8))
corr = df_ml[audio_features + [target_col]].corr()
sns.heatmap(corr, annot=True, fmt='.2f', cmap='coolwarm', center=0, square=True)
plt.title('Correlación de Features vs Stream')
plt.savefig(f"{OUT}/R01_correlacion_features_stream.png")
plt.close()

# R02: Dispersión de features clave (tomamos muestra para rapidez)
sample_df = df_ml.sample(n=min(2000, len(df_ml)), random_state=42)
sns.pairplot(sample_df, vars=['Danceability', 'Energy', 'Loudness', 'Stream'], 
             diag_kind='kde', plot_kws={'alpha':0.5, 's':10})
plt.savefig(f"{OUT}/R02_dispersion_features_stream.png")
plt.close()

# VIF para multicolinealidad
print("\nCalculando VIF (Multicolinealidad)...")
X_vif = sm.add_constant(X)
vif_data = pd.DataFrame()
vif_data["Feature"] = X_vif.columns
vif_data["VIF"] = [variance_inflation_factor(X_vif.values, i) for i in range(X_vif.shape[1])]
print(vif_data)

# OLS con statsmodels para reporte completo
print("\nAjustando modelo OLS...")
X_sm = sm.add_constant(X)
model_ols = sm.OLS(y, X_sm).fit()
print(model_ols.summary().tables[1])

# Modelos scikit-learn
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

models = {
    'Linear Regression': LinearRegression(),
    'Ridge (alpha=1.0)': Ridge(alpha=1.0),
    'Lasso (alpha=0.1)': Lasso(alpha=0.1),
    'Random Forest': RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
}

results = {}
for name, model in models.items():
    if name == 'Random Forest':
        model.fit(X_train, y_train) # RF no necesita escalado
        y_pred = model.predict(X_test)
    else:
        model.fit(X_train_scaled, y_train)
        y_pred = model.predict(X_test_scaled)
    
    r2 = r2_score(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    results[name] = {'R2': r2, 'RMSE': rmse, 'y_pred': y_pred}
    print(f"{name}: R2 = {r2:.4f}, RMSE = {rmse:.2f}")

# R03: Residuos OLS
y_pred_ols = model_ols.predict(sm.add_constant(X_test))
residuos = y_test - y_pred_ols
fig, ax = plt.subplots(1, 2, figsize=(14, 6))
sns.scatterplot(x=y_pred_ols, y=residuos, alpha=0.5, ax=ax[0])
ax[0].axhline(0, color='r', linestyle='--')
ax[0].set_title('Residuos vs Valores Predichos (OLS)')
ax[0].set_xlabel('Predichos')
ax[0].set_ylabel('Residuos')
sm.qqplot(residuos, line='s', ax=ax[1])
ax[1].set_title('Q-Q Plot de Residuos')
plt.savefig(f"{OUT}/R03_residuos_regresion.png")
plt.close()

# R04: Predichos vs Reales
plt.figure(figsize=(10, 8))
plt.scatter(y_test, results['Random Forest']['y_pred'], alpha=0.3, label='Random Forest', color='g')
plt.scatter(y_test, results['Linear Regression']['y_pred'], alpha=0.3, label='OLS', color='b')
plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2)
plt.title('Valores Reales vs Predichos (Stream)')
plt.xlabel('Valores Reales')
plt.ylabel('Predichos')
plt.legend()
plt.savefig(f"{OUT}/R04_predichos_vs_reales.png")
plt.close()

# R05: Feature Importance Random Forest
rf_model = models['Random Forest']
importances = rf_model.feature_importances_
indices = np.argsort(importances)
plt.figure(figsize=(10, 6))
plt.title('Importancia de Features (Random Forest)')
plt.barh(range(len(indices)), importances[indices], color='b', align='center')
plt.yticks(range(len(indices)), [audio_features[i] for i in indices])
plt.xlabel('Importancia Relativa')
plt.savefig(f"{OUT}/R05_importancia_features.png")
plt.close()

# R06: Coeficientes OLS
lr_model = models['Linear Regression']
coefs = lr_model.coef_
indices_coef = np.argsort(np.abs(coefs))
plt.figure(figsize=(10, 6))
plt.title('Coeficientes Normalizados (OLS)')
plt.barh(range(len(indices_coef)), coefs[indices_coef], color=['r' if c < 0 else 'g' for c in coefs[indices_coef]], align='center')
plt.yticks(range(len(indices_coef)), [audio_features[i] for i in indices_coef])
plt.xlabel('Magnitud del Coeficiente')
plt.savefig(f"{OUT}/R06_coeficientes_ols.png")
plt.close()

# ============================================================
# 2. CLUSTERING K-MEANS
# ============================================================
print("\n--- 2. CLUSTERING K-MEANS ---")
# Escalar datos completos para clustering
X_cluster = df_ml[audio_features]
scaler_cluster = StandardScaler()
X_cluster_scaled = scaler_cluster.fit_transform(X_cluster)

# Muestra para optimización
sample_idx = np.random.choice(len(X_cluster_scaled), min(5000, len(X_cluster_scaled)), replace=False)
X_sample = X_cluster_scaled[sample_idx]

# Método del Codo y Silhouette
sse = []
sil = []
k_range = range(2, 11)
print("Buscando k óptimo...")
for k in k_range:
    kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
    kmeans.fit(X_sample)
    sse.append(kmeans.inertia_)
    sil.append(silhouette_score(X_sample, kmeans.labels_))

# K01: Codo y Silhouette
fig, ax1 = plt.subplots()
ax1.plot(k_range, sse, 'bo-', label='SSE (Inertia)')
ax1.set_xlabel('Número de Clusters (k)')
ax1.set_ylabel('SSE', color='b')
ax1.tick_params('y', colors='b')
ax2 = ax1.twinx()
ax2.plot(k_range, sil, 'ro-', label='Silhouette Score')
ax2.set_ylabel('Silhouette Score', color='r')
ax2.tick_params('y', colors='r')
plt.title('Método del Codo y Silhouette Score')
plt.savefig(f"{OUT}/K01_elbow_silhouette.png")
plt.close()

# Usaremos k=5 basado en expectativas generales musicales, o el máximo silhouette
k_optimo = k_range[np.argmax(sil)]
print(f"K óptimo seleccionado: {k_optimo}")

# Entrenar modelo final con k óptimo
kmeans_final = KMeans(n_clusters=k_optimo, random_state=42, n_init=10)
df_ml['Cluster'] = kmeans_final.fit_predict(X_cluster_scaled)

# Asignar nombres genéricos a clusters basados en características medias
cluster_means = df_ml.groupby('Cluster')[audio_features].mean()
cluster_names = {}
for i in range(k_optimo):
    profile = cluster_means.loc[i]
    if profile['Energy'] > profile['Acousticness'] and profile['Danceability'] > 0.6:
        cluster_names[i] = "Energéticas/Bailables"
    elif profile['Acousticness'] > profile['Energy']:
        cluster_names[i] = "Acústicas/Relajadas"
    elif profile['Loudness'] < profile['Loudness'].mean(): # Simplificación para nombres
        cluster_names[i] = "Suaves/Ambiente"
    else:
        cluster_names[i] = f"Cluster_{i}_Mixto"
df_ml['Cluster_Name'] = df_ml['Cluster'].map(cluster_names)

# Reducción de dimensionalidad para visualización (usando muestra para rapidez)
pca = PCA(n_components=3)
pca_res = pca.fit_transform(X_sample)
tsne = TSNE(n_components=2, random_state=42)
tsne_res = tsne.fit_transform(X_sample)

# K02: PCA 2D
plt.figure(figsize=(10, 8))
sns.scatterplot(x=pca_res[:, 0], y=pca_res[:, 1], hue=kmeans_final.labels_[sample_idx], palette='viridis', legend='full', alpha=0.6)
plt.title('Clusters en PCA 2D')
plt.savefig(f"{OUT}/K02_clusters_pca2d.png")
plt.close()

# K03: t-SNE
plt.figure(figsize=(10, 8))
sns.scatterplot(x=tsne_res[:, 0], y=tsne_res[:, 1], hue=kmeans_final.labels_[sample_idx], palette='viridis', legend='full', alpha=0.6)
plt.title('Clusters en t-SNE 2D')
plt.savefig(f"{OUT}/K03_clusters_tsne.png")
plt.close()

# K04: Radar Chart (requiere código complejo, hacemos Heatmap de medias en su lugar para K06, y un Radar simplificado)
# K06: Heatmap de features por cluster
plt.figure(figsize=(12, 6))
sns.heatmap(scaler_cluster.inverse_transform(kmeans_final.cluster_centers_), 
            annot=True, fmt='.2f', cmap='YlGnBu', xticklabels=audio_features, yticklabels=[f"C{i}" for i in range(k_optimo)])
plt.title('Centroides de Clusters (Valores Originales)')
plt.savefig(f"{OUT}/K06_heatmap_cluster_features.png")
plt.close()

# K05: Distribución
plt.figure(figsize=(8, 6))
sns.countplot(data=df_ml, x='Cluster_Name', palette='viridis')
plt.title('Distribución de Canciones por Cluster')
plt.xticks(rotation=45)
plt.savefig(f"{OUT}/K05_distribucion_clusters.png")
plt.close()

# K07: PCA 3D HTML
fig_3d = px.scatter_3d(x=pca_res[:,0], y=pca_res[:,1], z=pca_res[:,2], 
                       color=kmeans_final.labels_[sample_idx].astype(str),
                       title="PCA 3D Clusters")
fig_3d.write_html(f"{OUT}/K07_pca3d.html")

df_ml.to_csv(f"{OUT}/clusters_canciones.csv", index=False)
print("Clusters guardados en clusters_canciones.csv")

# ============================================================
# 3. SISTEMA DE RECOMENDACIÓN
# ============================================================
print("\n--- 3. SISTEMA DE RECOMENDACIÓN ---")

def recomendar_cancion(track_name, df, num_recom=10):
    # Buscar canción
    cancion_idx = df[df['Track'].str.contains(track_name, case=False, na=False)].index
    if len(cancion_idx) == 0:
        return "Canción no encontrada."
    
    idx = cancion_idx[0]
    cancion_cluster = df.loc[idx, 'Cluster']
    cancion_features = df.loc[idx, audio_features].values.reshape(1, -1)
    
    # Filtrar por mismo cluster
    df_cluster = df[df['Cluster'] == cancion_cluster].copy()
    
    # Calcular similitud coseno
    cluster_features = df_cluster[audio_features].values
    similitudes = cosine_similarity(cancion_features, cluster_features)[0]
    
    df_cluster['Similitud'] = similitudes
    recomendaciones = df_cluster.sort_values(by='Similitud', ascending=False).iloc[1:num_recom+1]
    
    return df.loc[idx], recomendaciones

# Prueba con una canción conocida (tomamos la primera del dataset para asegurar que existe)
cancion_prueba = df_ml.iloc[0]['Track']
print(f"Buscando recomendaciones para: {cancion_prueba}...")

original, recs = recomendar_cancion(cancion_prueba, df_ml)

if isinstance(original, pd.Series):
    print(f"\nOriginal: {original['Artist']} - {original['Track']} (Cluster: {original['Cluster_Name']})")
    print("\nTop Recomendaciones:")
    print(recs[['Artist', 'Track', 'Similitud']])
    recs[['Artist', 'Track', 'Album', 'Similitud']].to_csv(f"{OUT}/recomendaciones_ejemplo.csv", index=False)
    
    # S01: Comparación simple (Bar chart de features original vs top 1)
    top1 = recs.iloc[0]
    comp_df = pd.DataFrame({
        'Original': original[audio_features],
        'Recomendada': top1[audio_features]
    }).T
    
    comp_df.plot(kind='bar', figsize=(12, 6))
    plt.title(f"Comparación: Original vs Top 1 Recomendación")
    plt.xticks(rotation=0)
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.savefig(f"{OUT}/S01_comparacion_features.png")
    plt.close()

print("\nESTUDIO ML COMPLETADO EXITOSAMENTE ✅")
