#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ESTUDIO COMPLETO ANOVA - datos_limpios.csv
Análisis de Varianza sobre datos de Spotify/YouTube
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from scipy.stats import f_oneway, kruskal, levene, shapiro, mannwhitneyu
import warnings
warnings.filterwarnings('ignore')

# Configuración visual
plt.rcParams.update({
    'figure.figsize': (14, 8),
    'font.size': 12,
    'axes.titlesize': 14,
    'axes.labelsize': 12,
    'figure.dpi': 150,
    'savefig.bbox': 'tight'
})
sns.set_style("whitegrid")
palette = sns.color_palette("viridis", 10)

OUT = "static/Graficos_ANOVA"
import os
os.makedirs(OUT, exist_ok=True)

# ============================================================
# 1. CARGA Y PREPARACIÓN DE DATOS
# ============================================================
print("=" * 70)
print("  ESTUDIO COMPLETO ANOVA - Spotify / YouTube Dataset")
print("=" * 70)

df = pd.read_csv("data/datos_limpios.csv")

# Convertir a numérico las columnas que lo necesiten
numeric_cols = ['Danceability', 'Energy', 'Key', 'Loudness', 'Speechiness',
                'Acousticness', 'Instrumentalness', 'Liveness', 'Valence',
                'Tempo', 'Duration_ms', 'Views', 'Likes', 'Comments', 'Stream']

for col in numeric_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')

# Variables categóricas para ANOVA
cat_cols = ['Album_type', 'Licensed', 'official_video']
for col in cat_cols:
    if col in df.columns:
        df[col] = df[col].astype(str).str.strip()

# Eliminar filas con NA en las columnas clave
dep_vars = ['Danceability', 'Energy', 'Loudness', 'Speechiness',
            'Acousticness', 'Instrumentalness', 'Liveness', 'Valence',
            'Tempo', 'Duration_ms', 'Stream', 'Views', 'Likes']

df_clean = df.dropna(subset=dep_vars + ['Album_type']).copy()
# Filtrar Album_type con suficientes observaciones
counts = df_clean['Album_type'].value_counts()
valid_types = counts[counts >= 30].index.tolist()
df_clean = df_clean[df_clean['Album_type'].isin(valid_types)]

print(f"\nRegistros totales tras limpieza: {len(df_clean)}")
print(f"Tipos de álbum válidos: {valid_types}")
print(f"Variables dependientes: {dep_vars}")

# ============================================================
# 2. ESTADÍSTICAS DESCRIPTIVAS
# ============================================================
print("\n" + "=" * 70)
print("  2. ESTADÍSTICAS DESCRIPTIVAS POR GRUPO (Album_type)")
print("=" * 70)

desc = df_clean.groupby('Album_type')[dep_vars].agg(['mean', 'std', 'median', 'count'])
for var in dep_vars:
    print(f"\n--- {var} ---")
    print(desc[var].round(4).to_string())

# Gráfico de medias por grupo
fig, axes = plt.subplots(3, 5, figsize=(24, 14))
axes = axes.flatten()
for i, var in enumerate(dep_vars):
    if i < len(axes):
        means = df_clean.groupby('Album_type')[var].mean()
        stds = df_clean.groupby('Album_type')[var].std()
        means.plot(kind='bar', ax=axes[i], color=palette[:len(means)],
                   yerr=stds, capsize=4, edgecolor='black', linewidth=0.5)
        axes[i].set_title(var, fontweight='bold')
        axes[i].set_xlabel('')
        axes[i].tick_params(axis='x', rotation=45)

for j in range(len(dep_vars), len(axes)):
    axes[j].set_visible(False)

plt.suptitle('Medias por Tipo de Álbum (con desviación estándar)', fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig(f"{OUT}/01_medias_por_grupo.png")
plt.close()
print(f"\n[GUARDADO] {OUT}/01_medias_por_grupo.png")

# ============================================================
# 3. ANÁLISIS DE NORMALIDAD
# ============================================================
print("\n" + "=" * 70)
print("  3. TEST DE NORMALIDAD (Shapiro-Wilk por grupo)")
print("=" * 70)
print("  H0: La distribución es normal | alpha = 0.05")
print("  (Muestra aleatoria de max 5000 por grupo para Shapiro)")

alpha = 0.05
normalidad_results = []

for var in dep_vars:
    for grupo in valid_types:
        data = df_clean[df_clean['Album_type'] == grupo][var].dropna()
        sample = data.sample(min(5000, len(data)), random_state=42)
        if len(sample) >= 20:
            stat_sw, p_sw = shapiro(sample)
            es_normal = "Sí" if p_sw > alpha else "No"
            normalidad_results.append({
                'Variable': var, 'Grupo': grupo,
                'Shapiro_W': round(stat_sw, 6), 'p_value': round(p_sw, 6),
                'Normal': es_normal
            })

df_norm = pd.DataFrame(normalidad_results)
print(df_norm.to_string(index=False))

# Gráficos Q-Q y histogramas para variables principales
main_vars = ['Danceability', 'Energy', 'Loudness', 'Valence', 'Tempo', 'Stream']

fig, axes = plt.subplots(2, 3, figsize=(20, 12))
axes = axes.flatten()
for i, var in enumerate(main_vars):
    sample = df_clean[var].dropna().sample(min(5000, len(df_clean)), random_state=42)
    axes[i].hist(sample, bins=50, density=True, alpha=0.7, color=palette[i], edgecolor='black', linewidth=0.3)
    mu, sigma = sample.mean(), sample.std()
    x = np.linspace(sample.min(), sample.max(), 200)
    axes[i].plot(x, stats.norm.pdf(x, mu, sigma), 'r-', lw=2, label='Curva Normal')
    axes[i].set_title(f'{var}\n(μ={mu:.3f}, σ={sigma:.3f})', fontweight='bold')
    axes[i].legend()

plt.suptitle('Distribución de Variables con Curva Normal Teórica', fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig(f"{OUT}/02_histogramas_normalidad.png")
plt.close()
print(f"\n[GUARDADO] {OUT}/02_histogramas_normalidad.png")

# Q-Q plots
fig, axes = plt.subplots(2, 3, figsize=(20, 12))
axes = axes.flatten()
for i, var in enumerate(main_vars):
    sample = df_clean[var].dropna().sample(min(5000, len(df_clean)), random_state=42)
    stats.probplot(sample, dist="norm", plot=axes[i])
    axes[i].set_title(f'Q-Q Plot: {var}', fontweight='bold')
    axes[i].get_lines()[0].set_color(palette[i])
    axes[i].get_lines()[0].set_markersize(2)

plt.suptitle('Gráficos Q-Q de Normalidad', fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig(f"{OUT}/03_qqplots.png")
plt.close()
print(f"[GUARDADO] {OUT}/03_qqplots.png")

# ============================================================
# 4. TEST DE HOMOGENEIDAD DE VARIANZAS (LEVENE)
# ============================================================
print("\n" + "=" * 70)
print("  4. TEST DE LEVENE - Homogeneidad de Varianzas")
print("=" * 70)
print("  H0: Las varianzas son iguales entre grupos | alpha = 0.05")

levene_results = []
for var in dep_vars:
    groups = [df_clean[df_clean['Album_type'] == g][var].dropna().values for g in valid_types]
    groups = [g for g in groups if len(g) >= 2]
    if len(groups) >= 2:
        stat_l, p_l = levene(*groups)
        homocedastico = "Sí" if p_l > alpha else "No"
        levene_results.append({
            'Variable': var, 'Levene_Stat': round(stat_l, 4),
            'p_value': round(p_l, 6), 'Homocedasticidad': homocedastico
        })

df_levene = pd.DataFrame(levene_results)
print(df_levene.to_string(index=False))

# Gráfico boxplots de varianzas
fig, axes = plt.subplots(3, 5, figsize=(26, 16))
axes = axes.flatten()
for i, var in enumerate(dep_vars):
    if i < len(axes):
        data_plot = [df_clean[df_clean['Album_type'] == g][var].dropna() for g in valid_types]
        bp = axes[i].boxplot(data_plot, labels=valid_types, patch_artist=True, showfliers=False)
        for j, box in enumerate(bp['boxes']):
            box.set_facecolor(palette[j % len(palette)])
            box.set_alpha(0.7)
        axes[i].set_title(var, fontweight='bold')
        axes[i].tick_params(axis='x', rotation=45)

for j in range(len(dep_vars), len(axes)):
    axes[j].set_visible(False)

plt.suptitle('Boxplots por Tipo de Álbum (sin outliers extremos)', fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig(f"{OUT}/04_boxplots_varianzas.png")
plt.close()
print(f"\n[GUARDADO] {OUT}/04_boxplots_varianzas.png")

# ============================================================
# 5. ANOVA DE UN FACTOR (Album_type)
# ============================================================
print("\n" + "=" * 70)
print("  5. ANOVA DE UN FACTOR (Factor: Album_type)")
print("=" * 70)
print("  H0: Todas las medias de grupo son iguales | alpha = 0.05")

anova_results = []
for var in dep_vars:
    groups = [df_clean[df_clean['Album_type'] == g][var].dropna().values for g in valid_types]
    groups = [g for g in groups if len(g) >= 2]
    if len(groups) >= 2:
        f_stat, p_val = f_oneway(*groups)
        # Tamaño del efecto (Eta cuadrado)
        grand_mean = df_clean[var].dropna().mean()
        ss_between = sum(len(g) * (g.mean() - grand_mean) ** 2 for g in groups)
        ss_total = sum(np.sum((g - grand_mean) ** 2) for g in groups)
        eta_sq = ss_between / ss_total if ss_total > 0 else 0
        sig = "***" if p_val < 0.001 else ("**" if p_val < 0.01 else ("*" if p_val < 0.05 else "ns"))
        anova_results.append({
            'Variable': var, 'F_statistic': round(f_stat, 4),
            'p_value': f"{p_val:.2e}", 'Eta_cuadrado': round(eta_sq, 6),
            'Significativo': sig
        })

df_anova = pd.DataFrame(anova_results)
print(df_anova.to_string(index=False))

# Gráfico de F-statistics
fig, ax = plt.subplots(figsize=(14, 7))
df_anova_plot = pd.DataFrame(anova_results)
df_anova_plot['F_statistic'] = df_anova_plot['F_statistic'].astype(float)
colors = ['#e74c3c' if s != 'ns' else '#95a5a6' for s in df_anova_plot['Significativo']]
bars = ax.barh(df_anova_plot['Variable'], df_anova_plot['F_statistic'], color=colors, edgecolor='black', linewidth=0.5)
ax.set_xlabel('Estadístico F', fontweight='bold')
ax.set_title('ANOVA de un Factor: Estadístico F por Variable\n(Rojo = significativo, Gris = no significativo)',
             fontsize=14, fontweight='bold')
ax.axvline(x=0, color='black', linewidth=0.5)
for bar, val in zip(bars, df_anova_plot['F_statistic']):
    ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
            f'{val:.2f}', va='center', fontsize=10)
plt.tight_layout()
plt.savefig(f"{OUT}/05_anova_f_statistics.png")
plt.close()
print(f"\n[GUARDADO] {OUT}/05_anova_f_statistics.png")

# Gráfico Eta cuadrado
fig, ax = plt.subplots(figsize=(14, 7))
df_anova_plot['Eta_cuadrado'] = df_anova_plot['Eta_cuadrado'].astype(float)
bars = ax.barh(df_anova_plot['Variable'], df_anova_plot['Eta_cuadrado'],
               color=sns.color_palette("coolwarm", len(df_anova_plot)), edgecolor='black', linewidth=0.5)
ax.set_xlabel('η² (Eta Cuadrado)', fontweight='bold')
ax.set_title('Tamaño del Efecto (η²) por Variable\n(Pequeño <0.01, Mediano 0.01-0.06, Grande >0.14)',
             fontsize=14, fontweight='bold')
ax.axvline(x=0.01, color='orange', linestyle='--', linewidth=1, label='Pequeño (0.01)')
ax.axvline(x=0.06, color='red', linestyle='--', linewidth=1, label='Mediano (0.06)')
ax.axvline(x=0.14, color='darkred', linestyle='--', linewidth=1, label='Grande (0.14)')
ax.legend()
plt.tight_layout()
plt.savefig(f"{OUT}/06_eta_cuadrado.png")
plt.close()
print(f"[GUARDADO] {OUT}/06_eta_cuadrado.png")

# ============================================================
# 6. TEST NO PARAMÉTRICO: KRUSKAL-WALLIS
# ============================================================
print("\n" + "=" * 70)
print("  6. TEST KRUSKAL-WALLIS (Alternativa no paramétrica)")
print("=" * 70)
print("  H0: Las distribuciones son iguales entre grupos | alpha = 0.05")

kruskal_results = []
for var in dep_vars:
    groups = [df_clean[df_clean['Album_type'] == g][var].dropna().values for g in valid_types]
    groups = [g for g in groups if len(g) >= 2]
    if len(groups) >= 2:
        h_stat, p_val = kruskal(*groups)
        sig = "***" if p_val < 0.001 else ("**" if p_val < 0.01 else ("*" if p_val < 0.05 else "ns"))
        kruskal_results.append({
            'Variable': var, 'H_statistic': round(h_stat, 4),
            'p_value': f"{p_val:.2e}", 'Significativo': sig
        })

df_kruskal = pd.DataFrame(kruskal_results)
print(df_kruskal.to_string(index=False))

# ============================================================
# 7. COMPARACIONES POST-HOC (Tukey HSD) para ANOVA significativos
# ============================================================
print("\n" + "=" * 70)
print("  7. COMPARACIONES POST-HOC (Tukey HSD)")
print("=" * 70)

try:
    from statsmodels.stats.multicomp import pairwise_tukeyhsd
    sig_vars = [r['Variable'] for r in anova_results if r['Significativo'] != 'ns']
    print(f"  Variables con ANOVA significativo: {sig_vars}")

    tukey_all = []
    for var in sig_vars[:6]:  # Limitar a 6 para no saturar
        data = df_clean[[var, 'Album_type']].dropna()
        tukey = pairwise_tukeyhsd(data[var], data['Album_type'], alpha=0.05)
        print(f"\n--- Tukey HSD: {var} ---")
        print(tukey.summary())
        for i in range(len(tukey.groupsunique)):
            for j in range(i+1, len(tukey.groupsunique)):
                idx = i * (len(tukey.groupsunique) - 1) + j - 1
                if idx < len(tukey.reject):
                    tukey_all.append({
                        'Variable': var,
                        'Grupo1': tukey.groupsunique[i],
                        'Grupo2': tukey.groupsunique[j],
                        'Rechaza_H0': tukey.reject[idx]
                    })

    # Gráfico Tukey para variables principales
    n_plots = min(6, len(sig_vars))
    if n_plots > 0:
        fig, axes = plt.subplots(2, 3, figsize=(22, 14))
        axes = axes.flatten()
        for i, var in enumerate(sig_vars[:n_plots]):
            data = df_clean[[var, 'Album_type']].dropna()
            tukey = pairwise_tukeyhsd(data[var], data['Album_type'], alpha=0.05)
            tukey.plot_simultaneous(ax=axes[i])
            axes[i].set_title(f'Tukey HSD: {var}', fontweight='bold')
            axes[i].set_xlabel('Diferencia de medias')

        for j in range(n_plots, len(axes)):
            axes[j].set_visible(False)

        plt.suptitle('Intervalos de Confianza Tukey HSD (95%)', fontsize=16, fontweight='bold', y=1.02)
        plt.tight_layout()
        plt.savefig(f"{OUT}/07_tukey_hsd.png")
        plt.close()
        print(f"\n[GUARDADO] {OUT}/07_tukey_hsd.png")

except ImportError:
    print("  [AVISO] statsmodels no disponible. Instalando...")

# ============================================================
# 8. ANOVA BIDIRECCIONAL (Album_type × Licensed)
# ============================================================
print("\n" + "=" * 70)
print("  8. ANOVA BIDIRECCIONAL (Album_type × Licensed)")
print("=" * 70)

try:
    import statsmodels.api as sm
    from statsmodels.formula.api import ols

    two_way_vars = ['Danceability', 'Energy', 'Valence', 'Loudness', 'Stream']
    df_two = df_clean[df_clean['Licensed'].isin(['True', 'False'])].copy()

    two_way_results = []
    for var in two_way_vars:
        data = df_two[[var, 'Album_type', 'Licensed']].dropna()
        if len(data) > 100:
            formula = f'{var} ~ C(Album_type) * C(Licensed)'
            model = ols(formula, data=data).fit()
            anova_table = sm.stats.anova_lm(model, typ=2)
            print(f"\n--- ANOVA Bidireccional: {var} ---")
            print(anova_table.round(4))
            two_way_results.append({'Variable': var, 'Table': anova_table})

    # Gráfico de interacción
    fig, axes = plt.subplots(1, len(two_way_vars), figsize=(5*len(two_way_vars), 6))
    if len(two_way_vars) == 1:
        axes = [axes]
    for i, var in enumerate(two_way_vars):
        data = df_two[[var, 'Album_type', 'Licensed']].dropna()
        means = data.groupby(['Album_type', 'Licensed'])[var].mean().unstack()
        means.plot(kind='bar', ax=axes[i], colormap='viridis', edgecolor='black', linewidth=0.5)
        axes[i].set_title(f'{var}', fontweight='bold')
        axes[i].set_xlabel('Tipo de Álbum')
        axes[i].tick_params(axis='x', rotation=45)
        axes[i].legend(title='Licensed')

    plt.suptitle('Interacción Album_type × Licensed', fontsize=16, fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig(f"{OUT}/08_anova_bidireccional.png")
    plt.close()
    print(f"\n[GUARDADO] {OUT}/08_anova_bidireccional.png")

except ImportError:
    print("  [AVISO] statsmodels no disponible para ANOVA bidireccional.")

# ============================================================
# 9. VIOLIN PLOTS Y DISTRIBUCIONES POR GRUPO
# ============================================================
print("\n" + "=" * 70)
print("  9. VISUALIZACIONES ADICIONALES")
print("=" * 70)

fig, axes = plt.subplots(2, 3, figsize=(22, 14))
axes = axes.flatten()
for i, var in enumerate(main_vars):
    sns.violinplot(data=df_clean, x='Album_type', y=var, ax=axes[i],
                   palette='viridis', inner='quartile', cut=0)
    axes[i].set_title(f'{var} por Tipo de Álbum', fontweight='bold')
    axes[i].set_xlabel('')
    axes[i].tick_params(axis='x', rotation=45)

plt.suptitle('Violin Plots - Distribución por Tipo de Álbum', fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig(f"{OUT}/09_violin_plots.png")
plt.close()
print(f"[GUARDADO] {OUT}/09_violin_plots.png")

# ============================================================
# 10. MATRIZ DE CORRELACIÓN
# ============================================================
fig, ax = plt.subplots(figsize=(14, 12))
corr = df_clean[dep_vars].corr()
mask = np.triu(np.ones_like(corr, dtype=bool))
sns.heatmap(corr, mask=mask, annot=True, fmt='.2f', cmap='RdBu_r',
            center=0, square=True, ax=ax, linewidths=0.5,
            cbar_kws={'label': 'Correlación de Pearson'})
ax.set_title('Matriz de Correlación entre Variables Numéricas', fontsize=16, fontweight='bold')
plt.tight_layout()
plt.savefig(f"{OUT}/10_matriz_correlacion.png")
plt.close()
print(f"[GUARDADO] {OUT}/10_matriz_correlacion.png")

# ============================================================
# 11. RESUMEN DE RESULTADOS
# ============================================================
print("\n" + "=" * 70)
print("  11. RESUMEN DE HIPÓTESIS Y CONCLUSIONES")
print("=" * 70)

print("\n📊 ANOVA de un factor (Album_type):")
for r in anova_results:
    emoji = "✅" if r['Significativo'] != 'ns' else "❌"
    print(f"  {emoji} {r['Variable']}: F={r['F_statistic']}, p={r['p_value']}, η²={r['Eta_cuadrado']} [{r['Significativo']}]")

print("\n📊 Kruskal-Wallis (no paramétrico):")
for r in kruskal_results:
    emoji = "✅" if r['Significativo'] != 'ns' else "❌"
    print(f"  {emoji} {r['Variable']}: H={r['H_statistic']}, p={r['p_value']} [{r['Significativo']}]")

print("\n📊 Test de Levene (Homocedasticidad):")
for r in levene_results:
    emoji = "✅" if r['Homocedasticidad'] == 'Sí' else "⚠️"
    print(f"  {emoji} {r['Variable']}: Stat={r['Levene_Stat']}, p={r['p_value']} -> Homocedástico: {r['Homocedasticidad']}")

print("\n📊 Normalidad (Shapiro-Wilk resumen):")
norm_summary = df_norm.groupby('Variable')['Normal'].apply(lambda x: 'Sí' if all(x == 'Sí') else 'No')
for var, es_normal in norm_summary.items():
    emoji = "✅" if es_normal == 'Sí' else "⚠️"
    print(f"  {emoji} {var}: Distribución normal en todos los grupos: {es_normal}")

print(f"\n{'=' * 70}")
print(f"  Todos los gráficos guardados en: {OUT}/")
print(f"  Total de gráficos generados: 10")
print(f"{'=' * 70}")
print("  ESTUDIO ANOVA COMPLETADO EXITOSAMENTE ✅")
