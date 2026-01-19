import fitz

doc = fitz.open("Test_Rapor.pdf")
full_text = ""
for i, page in enumerate(doc):
    full_text += f"\n\n=== SAYFA {i+1} ===\n\n"
    full_text += page.get_text()

# Save to file
with open("pdf_content.txt", "w", encoding="utf-8") as f:
    f.write(full_text)

print(f"PDF {len(doc)} sayfa içeriyor")
print("İçerik pdf_content.txt dosyasına kaydedildi")
