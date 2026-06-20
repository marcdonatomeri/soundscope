import re

def process_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # We will find all sections for continuous variables.
    # The continuous variables are the ones that have a qq plot (`stat_qq`).
    # Let's split by "Pasamos a la variable" or similar headers if possible, or just find all continuous variable chunks based on the presence of the 3 graphs.

    # A better approach: Just iterate over the file and keep track of state.
    # Find all ggplot assignments
    import collections
    
    # We can match blocks that contain the 3 plots. Let's find all occurrences of q-q plots and work backwards.
    # Actually, we can use a more robust regex that finds the prints and ggsaves and removes them, 
    # but we need to know WHICH ones to combine.
    
    variables = [
        ("Danceability", "grafico4", "grafico_danceability_box", "grafico5"),
        ("Energy", "grafico6", "grafico_energy_box", "grafico7"),
        ("Loudness", "grafico_loudness", "grafico_loudness_box", "grafico10"),
        ("Speechiness", "grafico_speechiness", "grafico_speechiness_box", "grafico_qq_speechiness"),
        ("Acousticness", "grafico_acousticness", "grafico_acousticness_box", "grafico_qq_acousticness"),
        ("Instrumentalness", "grafico_instrumentalness", "grafico_instrumentalness_box", "grafico_qq_instrumentalness"),
        ("Liveness", "grafico_liveness", "grafico_liveness_box", "grafico_qq_liveness"),
        ("Valence", "grafico_valence", "grafico_valence_box", "grafico_qq_valence"),
        ("Tempo", "grafico_tempo", "grafico_tempo_box", "grafico_qq_tempo"),
        ("Duration", "grafico_duration", "grafico_duration_box", "grafico_qq_duration"),
        ("Views", "grafico_views", "grafico_views_box", "grafico_qq_views"),
        ("Likes", "grafico_likes", "grafico_likes_box", "grafico_qq_likes"),
        ("Comments", "grafico_comments", "grafico_comments_box", "grafico_qq_comments"),
        ("Stream", "grafico_stream", "grafico_stream_box", "grafico_qq_stream"),
    ]

    new_content = content
    
    # Add library patchwork to the top setup chunk if not there
    if 'library(patchwork)' not in new_content:
        new_content = new_content.replace('library(dplyr)', 'library(dplyr)\nlibrary(patchwork)')

    for var_name, hist_var, box_var, qq_var in variables:
        # 1. Remove individual variable prints and ggsave blocks
        for p_var in [hist_var, box_var, qq_var]:
            # Regex to remove the print statement like `grafico4\n`
            new_content = re.sub(rf'^{p_var}\s*$', '', new_content, flags=re.MULTILINE)
            # Regex to remove ggsave block
            # ggsave(\n  filename = "grafico_...",\n  plot = grafico_...,\n ...\n)
            # or ggsave("...", plot=...)
            ggsave_pattern1 = rf'ggsave\(\s*filename\s*=\s*"[^"]+",\s*plot\s*=\s*{p_var}.*?\)'
            ggsave_pattern2 = rf'ggsave\("[^"]+",\s*plot\s*=\s*{p_var}.*?\)'
            new_content = re.sub(ggsave_pattern1, '', new_content, flags=re.DOTALL)
            new_content = re.sub(ggsave_pattern2, '', new_content, flags=re.DOTALL)

        # 2. Merge the three chunks. Currently they are separated by:
        # ```
        # ```{r}
        # We need to find the location between hist_var block and box_var block, and remove the chunk boundary.
        # But wait, it's easier to just leave them in the same chunk by stripping the chunk boundaries between them.
        # It's safer to just let them be, and insert the combined plot code at the very end of the qq chunk.
        
        # Where does the qq_var block end?
        # Typically right after the ggsave which we just deleted, there is the closing ```
        # We can find `qq_var <- ggplot(...) ... theme(...)` block closing, and insert the combination code there.
        
        # Let's insert the combination code right before the ``` that closes the qq_var chunk.
        # Since we removed ggsave, there might be empty space before ```.
        # Or we can regex the chunk that defines qq_var, find its ending ``` and inject.
        
        # Locate qq_var definition
        qq_def_pattern = rf"({qq_var}\s*<-\s*ggplot.*?theme\([^)]*\)\s*(?:\+\s*scale_[^)]+\))?(?:\+\s*coord_[^)]+\))?)"
        match = re.search(qq_def_pattern, new_content, flags=re.DOTALL)
        if match:
            combiner_code = f"""
{hist_var} <- {hist_var} + labs(title = "Histograma") + theme(plot.title = element_text(size=16))
{box_var} <- {box_var} + labs(title = "Boxplot") + theme(plot.title = element_text(size=16))
{qq_var} <- {qq_var} + labs(title = "Q-Q Plot") + theme(plot.title = element_text(size=16))

grafico_combinado_{var_name.lower()} <- {hist_var} / ({box_var} | {qq_var}) + 
  plot_layout(heights = c(2, 1)) +
  plot_annotation(
    title = 'Análisis de Distribución: {var_name}',
    theme = theme(plot.title = element_text(size = 24, face = "bold", hjust = 0.5))
  )

grafico_combinado_{var_name.lower()}

ggsave(
  filename = "grafico_combinado_{var_name.lower()}.png",
  plot = grafico_combinado_{var_name.lower()},
  width = 18,
  height = 12,
  dpi = 300,
  bg = "white"
)
"""
            # Insert the combiner_code after the match
            new_content = new_content[:match.end()] + "\n" + combiner_code + new_content[match.end():]

    # Clean up multiple blank lines left by removing ggsaves
    new_content = re.sub(r'\n{3,}', '\n\n', new_content)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_content)

process_file('Visualizacion.Rmd')
print("Refactoring done.")
