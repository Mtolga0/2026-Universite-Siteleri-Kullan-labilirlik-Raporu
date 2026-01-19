# 🎓 2026 Türkiye Üniversiteleri Web Erişilebilirlik Raporu

Türkiye'deki üniversite web sitelerinin WCAG 2.1 AA standartlarına göre erişilebilirlik analizi.

## 📊 Özet Sonuçlar

| Metrik | Değer |
|--------|-------|
| **Analiz Edilen Üniversite** | 157 |
| **Ortalama Erişilebilirlik Skoru** | 78.11/100 |
| **En Yüksek Puan** | Selçuk Üniversitesi |
| **En Düşük Puan** | Beykent Üniversitesi |

## 🎯 Değerlendirme Kriterleri

Analiz şu WCAG 2.1 kriterlerine göre yapılmıştır:

- ♿ **Algılanabilirlik** - Görsel ve işitsel içerik alternatifleri
- ⌨️ **Çalıştırılabilirlik** - Klavye erişimi ve navigasyon
- 📖 **Anlaşılabilirlik** - Okunabilir ve öngörülebilir içerik
- 🔧 **Sağlamlık** - Yardımcı teknolojilerle uyumluluk

## 🚀 Bu Proje Neden Önemli?

Türkiye'de yaklaşık **9 milyon engelli birey** yaşıyor. Bu bireylerin eğitime eşit erişimi için üniversite web sitelerinin erişilebilir olması kritik öneme sahip:

- 👁️ Görme engelli öğrenciler ekran okuyucu kullanır
- 🦻 İşitme engelli bireyler altyazılı içeriğe ihtiyaç duyar
- 🧠 Bilişsel engelli kullanıcılar basit navigasyon bekler

**Dijital erişilebilirlik bir lüks değil, temel bir haktır.**

## 📁 Proje Yapısı

```
├── scripts/
│   ├── university_report.py      # Ana rapor oluşturucu
│   ├── university_scraper.py     # Web scraping modülü
│   ├── university_finder.py      # Üniversite listesi
│   └── accessibility_analyzer.py # Erişilebilirlik analizi
├── output/
│   └── Universite_Erislebilirlik_Raporu_2026.html
├── data/
│   └── universities.json
└── templates/
    └── report_template.html
```

## 🛠️ Kullanılan Teknolojiler

- **Python** - Ana programlama dili
- **Google Antigravity** - AI destekli geliştirme
- **WCAG 2.1 AA** - Erişilebilirlik standartları

## 📜 Lisans

Bu proje açık kaynak olarak paylaşılmaktadır.

## 🙏 Teşekkürler

Bu proje, **CSDEV** tarafından düzenlenen **Prompt Mühendisliği ile Yazılım Geliştirme** eğitimi kapsamında, **Buğra Ayan**'ın Manus ve Cursor ile geliştirdiği kamu erişilebilirlik raporu referans alınarak oluşturulmuştur.

---

**🌐 Dijital dünyayı herkes için erişilebilir yapalım!**
