"""
VS Code renklendirmesi için iki etiket.

Bölüm dosyalarında HTML ve CSS kodları üç tırnaklı yazı (\"\"\"...\"\"\") olarak duruyor.
VS Code normalde bunları düz yazı gibi tek renk gösterir.

Yazının başına ": html" veya ": css" eklersek
"Python Inline Source" eklentisi o yazıyı HTML / CSS gibi renklendirir:

    HTML_ANA_SAYFA: html = \"\"\" ... \"\"\"
    CSS: css = \"\"\" ... \"\"\"

Bu iki etiket sadece normal yazı (str) demek; sitenin çalışmasına hiçbir etkisi yok.
"""

html = str
css = str
