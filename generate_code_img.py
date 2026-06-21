# -*- coding: utf-8 -*-
"""Rend la fonction _safe_sql (code REEL) en image, style editeur."""
from pygments import highlight
from pygments.formatters import ImageFormatter
from pygments.lexers import PythonLexer

src = open("dashboard/ai_assistant.py", encoding="utf-8").read().splitlines()
# Fonction _safe_sql : lignes 187 a 219
code = "\n".join(src[186:219])

kwargs = dict(
    style="monokai",
    line_numbers=True,
    line_number_start=187,
    line_number_bg="#1f1f2e",
    line_number_fg="#6c6c84",
    line_number_pad=8,
    image_pad=20,
    font_size=26,
)
try:
    fmt = ImageFormatter(font_name="Consolas", **kwargs)
    data = highlight(code, PythonLexer(), fmt)
except Exception as e:
    print("Consolas indisponible, police par defaut:", e)
    fmt = ImageFormatter(**kwargs)
    data = highlight(code, PythonLexer(), fmt)

with open("images/securite_code.png", "wb") as f:
    f.write(data)
print("OK -> images/securite_code.png")
