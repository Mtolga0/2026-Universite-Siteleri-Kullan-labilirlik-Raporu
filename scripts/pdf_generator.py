"""
PDF Generator - HTML'den PDF oluşturur (pdfkit kullanarak)
"""

import os
import subprocess
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "output")

def main():
    html_file = os.path.join(OUTPUT_DIR, "Erislebilirlik_Raporu_2026.html")
    pdf_file = os.path.join(OUTPUT_DIR, "Erislebilirlik_Raporu_2026.pdf")
    
    if not os.path.exists(html_file):
        print("HTML dosyası bulunamadı!")
        return
    
    # HTML dosyasından relative path'leri absolute path'lere çevir
    with open(html_file, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    # Görsellerin yollarını düzelt - file:/// protokolü kullan
    html_content = html_content.replace(
        f'src="{os.path.join(OUTPUT_DIR, "skor_dagilimi.png")}"',
        f'src="file:///{os.path.join(OUTPUT_DIR, "skor_dagilimi.png").replace(chr(92), "/")}"'
    )
    html_content = html_content.replace(
        f'src="{os.path.join(OUTPUT_DIR, "kriter_ortalamalari.png")}"',
        f'src="file:///{os.path.join(OUTPUT_DIR, "kriter_ortalamalari.png").replace(chr(92), "/")}"'
    )
    
    # Güncellenmiş HTML'i kaydet
    updated_html = os.path.join(OUTPUT_DIR, "Erislebilirlik_Raporu_2026_fixed.html")
    with open(updated_html, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"Güncellenmiş HTML: {updated_html}")
    print(f"\nPDF oluşturmak için tarayıcıda açıp Yazdır > PDF olarak kaydet seçeneğini kullanın.")
    print(f"\nAlternatif: Chrome ile komut satırından:")
    print(f'chrome --headless --print-to-pdf="{pdf_file}" "{updated_html}"')
    
if __name__ == "__main__":
    main()
