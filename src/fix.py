import re

with open('Visualizacion.Rmd', 'r', encoding='utf-8') as f:
    text = f.read()

pattern = re.compile(
    r'(margin\(b\s*=\s*20\))\n+'
    r'(grafico.*?bg = "white"\n\))\n*'
    r'\),\n+'
    r'(.*?axis\.text\.y = element_text\(size = 14\)\n\s*\))', 
    re.DOTALL
)

def replacer(match):
    return f"{match.group(1)}),\n{match.group(3)}\n\n{match.group(2)}"

new_text, count = pattern.subn(replacer, text)
print(f"Fixed {count} instances.")

# Fallback: there are some places where `axis.text.y` might be slightly different or `margin` isn't exactly the same.
# Let's see how many were fixed.

with open('Visualizacion.Rmd', 'w', encoding='utf-8') as f:
    f.write(new_text)

