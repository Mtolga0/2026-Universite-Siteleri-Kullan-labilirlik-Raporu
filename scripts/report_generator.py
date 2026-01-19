"""
Report Generator - Referans PDF formatında erişilebilirlik raporu oluşturur
"""

import json
import os
from datetime import datetime
from typing import Dict, List
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

# Proje kök dizini
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "output")
TEMPLATES_DIR = os.path.join(PROJECT_ROOT, "templates")

# Türkçe kriter isimleri
CRITERIA_NAMES_TR = {
    "alt_text": "Görsel Açıklamaları (Alt Text)",
    "form_labels": "Form Etiketleri",
    "semantic_html": "Semantik HTML",
    "heading_structure": "Başlık Hiyerarşisi",
    "aria_attributes": "ARIA Özellikleri",
    "link_text": "Link Metinleri",
    "lang_attribute": "Dil Belirteci"
}

CRITERIA_SHORT_TR = {
    "alt_text": "Alt",
    "form_labels": "Form",
    "semantic_html": "HTML",
    "heading_structure": "Head",
    "aria_attributes": "ARIA",
    "link_text": "Link",
    "lang_attribute": "Lang"
}

def create_score_distribution_chart(data: Dict, output_path: str):
    """Skor dağılım grafiği oluştur"""
    dist = data["statistics"]["distribution"]
    
    categories = ['Mükemmel\n(80-100)', 'İyi\n(60-79)', 'Orta\n(40-59)', 'Zayıf\n(0-39)']
    values = [
        dist["excellent_80_100"],
        dist["good_60_79"],
        dist["medium_40_59"],
        dist["poor_0_39"]
    ]
    colors = ['#2ecc71', '#3498db', '#f39c12', '#e74c3c']
    
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(categories, values, color=colors, edgecolor='white', linewidth=2)
    
    # Değerleri barların üstüne yaz
    for bar, value in zip(bars, values):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{value}\n(%{value/sum(values)*100:.1f})',
                ha='center', va='bottom', fontsize=12, fontweight='bold')
    
    ax.set_ylabel('Site Sayısı', fontsize=12)
    ax.set_title('Erişilebilirlik Skor Dağılımı', fontsize=16, fontweight='bold')
    ax.set_ylim(0, max(values) * 1.2)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()

def create_criteria_chart(data: Dict, output_path: str):
    """Kriter bazlı ortalama skorlar grafiği"""
    criteria = list(data["criteria_averages"].keys())
    scores = list(data["criteria_averages"].values())
    
    labels = [CRITERIA_NAMES_TR.get(c, c) for c in criteria]
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    colors = plt.cm.RdYlGn([s/100 for s in scores])
    bars = ax.barh(labels, scores, color=colors, edgecolor='white', linewidth=2)
    
    # Değerleri barların sonuna yaz
    for bar, score in zip(bars, scores):
        width = bar.get_width()
        ax.text(width + 1, bar.get_y() + bar.get_height()/2.,
                f'{score:.1f}',
                ha='left', va='center', fontsize=11, fontweight='bold')
    
    ax.set_xlim(0, 110)
    ax.set_xlabel('Ortalama Skor', fontsize=12)
    ax.set_title('Kriter Bazlı Ortalama Skorlar', fontsize=16, fontweight='bold')
    ax.axvline(x=60, color='orange', linestyle='--', alpha=0.7, label='İyi seviye (60)')
    ax.axvline(x=80, color='green', linestyle='--', alpha=0.7, label='Mükemmel seviye (80)')
    ax.legend(loc='lower right')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()

def generate_html_report(data: Dict) -> str:
    """HTML formatında rapor oluştur"""
    
    # Grafikleri oluştur
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    dist_chart = os.path.join(OUTPUT_DIR, "skor_dagilimi.png")
    criteria_chart = os.path.join(OUTPUT_DIR, "kriter_ortalamalari.png")
    
    create_score_distribution_chart(data, dist_chart)
    create_criteria_chart(data, criteria_chart)
    
    stats = data["statistics"]
    sites = data["sites"]
    
    # En iyi 10
    top_10 = sites[:10]
    # En kötü 10
    bottom_10 = sites[-10:][::-1]
    
    report_date = datetime.now().strftime("%d %B %Y")
    
    html = f'''<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>2026 Yılı Erişilebilir Kamu Web Erişilebilirlik Raporu</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
        
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            line-height: 1.6;
            color: #2c3e50;
            background: #f8f9fa;
        }}
        
        .page {{
            background: white;
            width: 210mm;
            min-height: 297mm;
            margin: 20px auto;
            padding: 40px 50px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.1);
            page-break-after: always;
        }}
        
        @media print {{
            .page {{
                margin: 0;
                box-shadow: none;
                page-break-after: always;
            }}
        }}
        
        /* Kapak Sayfası */
        .cover {{
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            text-align: center;
            min-height: 100%;
        }}
        
        .cover h1 {{
            font-size: 3em;
            color: #1a5276;
            margin-bottom: 10px;
            font-weight: 700;
        }}
        
        .cover h2 {{
            font-size: 1.8em;
            color: #2980b9;
            margin-bottom: 40px;
            font-weight: 500;
        }}
        
        .cover .subtitle {{
            font-size: 1.4em;
            color: #5d6d7e;
            margin-bottom: 60px;
        }}
        
        .cover .org {{
            font-size: 1.2em;
            color: #7f8c8d;
            margin-top: 60px;
        }}
        
        .cover .meta {{
            margin-top: 40px;
            padding: 20px;
            background: #f4f6f7;
            border-radius: 10px;
        }}
        
        .cover .meta p {{
            margin: 10px 0;
            font-size: 1.1em;
        }}
        
        /* Başlıklar */
        h1 {{
            color: #1a5276;
            font-size: 1.8em;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 3px solid #3498db;
        }}
        
        h2 {{
            color: #2980b9;
            font-size: 1.4em;
            margin: 25px 0 15px 0;
        }}
        
        h3 {{
            color: #5d6d7e;
            font-size: 1.1em;
            margin: 20px 0 10px 0;
        }}
        
        /* Tablolar */
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
            font-size: 0.9em;
        }}
        
        th {{
            background: #1a5276;
            color: white;
            padding: 12px 8px;
            text-align: left;
            font-weight: 600;
        }}
        
        td {{
            padding: 10px 8px;
            border-bottom: 1px solid #ecf0f1;
        }}
        
        tr:nth-child(even) {{
            background: #f8f9fa;
        }}
        
        tr:hover {{
            background: #eef5f9;
        }}
        
        /* İstatistik Kartları */
        .stat-grid {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 20px;
            margin: 20px 0;
        }}
        
        .stat-card {{
            background: linear-gradient(135deg, #1a5276 0%, #2980b9 100%);
            color: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
        }}
        
        .stat-card .value {{
            font-size: 2.5em;
            font-weight: 700;
        }}
        
        .stat-card .label {{
            font-size: 0.9em;
            opacity: 0.9;
        }}
        
        /* Özet Kutusu */
        .summary-box {{
            background: #eef5f9;
            border-left: 4px solid #3498db;
            padding: 20px;
            margin: 20px 0;
            border-radius: 0 8px 8px 0;
        }}
        
        /* Öneriler */
        .recommendation {{
            background: #fef9e7;
            border-left: 4px solid #f1c40f;
            padding: 15px 20px;
            margin: 15px 0;
            border-radius: 0 8px 8px 0;
        }}
        
        .recommendation h3 {{
            color: #9a7d0a;
            margin-bottom: 10px;
        }}
        
        /* Grafikler */
        .chart-container {{
            text-align: center;
            margin: 30px 0;
        }}
        
        .chart-container img {{
            max-width: 100%;
            height: auto;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        
        /* Skor Renkleri */
        .score-excellent {{ color: #27ae60; font-weight: 600; }}
        .score-good {{ color: #3498db; font-weight: 600; }}
        .score-medium {{ color: #f39c12; font-weight: 600; }}
        .score-poor {{ color: #e74c3c; font-weight: 600; }}
        
        /* Liste */
        ul {{
            margin: 15px 0;
            padding-left: 25px;
        }}
        
        li {{
            margin: 8px 0;
        }}
        
        p {{
            margin: 10px 0;
        }}
        
        .highlight {{
            background: #fff3cd;
            padding: 2px 6px;
            border-radius: 4px;
        }}
    </style>
</head>
<body>

<!-- KAPAK SAYFASI -->
<div class="page">
    <div class="cover">
        <h1>2026 YILI</h1>
        <h2>ERİŞİLEBİLİR KAMU</h2>
        <p class="subtitle">Türkiye Kamu Kurumları<br>Web Erişilebilirlik Raporu</p>
        
        <p class="org">Antigravity AI<br>Otomatik Web Analiz Sistemi</p>
        
        <div class="meta">
            <p><strong>Rapor Tarihi:</strong> {report_date}</p>
            <p><strong>Rapor Dönemi:</strong> 2026 Yılı</p>
            <p><strong>Taranan Site Sayısı:</strong> {data["total_analyzed"]}</p>
            <p><strong>Başarılı Tarama:</strong> {data["total_analyzed"]}</p>
        </div>
    </div>
</div>

<!-- YÖNETİCİ ÖZETİ -->
<div class="page">
    <h1>YÖNETİCİ ÖZETİ - 2026</h1>
    
    <p>Bu rapor, 2026 yılında Türkiye'deki kamu kurumlarının resmi web sitelerinin erişilebilirlik standartlarına uygunluğunu değerlendirmek amacıyla hazırlanmıştır. Web Content Accessibility Guidelines (WCAG) 2.1 AA standartları temel alınarak <strong>{data["total_analyzed"]}</strong> .gov.tr uzantılı web sitesi otomatik tarama ve analiz yöntemiyle incelenmiştir.</p>
    
    <div class="summary-box">
        <h2>Temel Bulgular:</h2>
        <ul>
            <li><strong>Toplam Taranan Site:</strong> {data["total_analyzed"]}</li>
            <li><strong>Başarılı Tarama:</strong> {data["total_analyzed"]}</li>
            <li><strong>Ortalama Erişilebilirlik Skoru:</strong> {stats["average_score"]:.2f}/100</li>
            <li><strong>Yüksek Skor (80+):</strong> %{stats["distribution"]["excellent_80_100"]/data["total_analyzed"]*100:.1f} ({stats["distribution"]["excellent_80_100"]} site)</li>
            <li><strong>İyi Skor (60-79):</strong> %{stats["distribution"]["good_60_79"]/data["total_analyzed"]*100:.1f} ({stats["distribution"]["good_60_79"]} site)</li>
        </ul>
    </div>
</div>

<!-- METODOLOJİ -->
<div class="page">
    <h1>METODOLOJİ - 2026</h1>
    
    <h2>1. Tarama Alanı ve Örneklem</h2>
    <p>2026 yılında yapılan bu çalışma kapsamında .gov.tr uzantılı kamu kurum web siteleri taranmıştır. Toplam {data["total_analyzed"]} siteye başarıyla erişilmiştir.</p>
    
    <h2>2. Tarama Yöntemi</h2>
    <p>Web sitelerinin taranması için paralel çalışan otomatik tarayıcı sistemi kullanılmıştır. 20 eşzamanlı işlemci ile siteler taranarak HTML içerikleri elde edilmiştir. Bu yaklaşım sayesinde tüm sitelerin hızlı ve verimli bir şekilde taranması sağlanmıştır.</p>
    
    <h2>3. Değerlendirme Kriterleri</h2>
    <p>Erişilebilirlik değerlendirmesi WCAG 2.1 AA standartları temel alınarak aşağıdaki 7 ana kriter üzerinden yapılmıştır:</p>
    
    <table>
        <tr>
            <th>Kriter</th>
            <th>Ağırlık</th>
            <th>Açıklama</th>
        </tr>
        <tr>
            <td>Alt Text (Görsel Açıklamaları)</td>
            <td>20%</td>
            <td>Görsellerin ekran okuyucular için metin açıklaması</td>
        </tr>
        <tr>
            <td>Form Labels (Form Etiketleri)</td>
            <td>20%</td>
            <td>Form elemanlarının anlamlı etiketlere sahip olması</td>
        </tr>
        <tr>
            <td>Semantic HTML (Anlamsal HTML)</td>
            <td>15%</td>
            <td>HTML5 semantik etiketlerinin kullanımı</td>
        </tr>
        <tr>
            <td>Heading Structure (Başlık Hiyerarşisi)</td>
            <td>15%</td>
            <td>Doğru ve sıralanmış başlık yapısı</td>
        </tr>
        <tr>
            <td>ARIA Attributes (ARIA Özellikleri)</td>
            <td>10%</td>
            <td>Erişilebilirlik için ARIA kullanımı</td>
        </tr>
        <tr>
            <td>Link Text (Link Metinleri)</td>
            <td>10%</td>
            <td>Anlamlı ve açıklayıcı link metinleri</td>
        </tr>
        <tr>
            <td>Lang Attribute (Dil Belirteci)</td>
            <td>10%</td>
            <td>HTML sayfasının dil bilgisi</td>
        </tr>
    </table>
</div>

<!-- GENEL ÖZET -->
<div class="page">
    <h1>GENEL ÖZET</h1>
    
    <div class="stat-grid">
        <div class="stat-card">
            <div class="value">{data["total_analyzed"]}</div>
            <div class="label">Toplam Taranan Site</div>
        </div>
        <div class="stat-card">
            <div class="value">{stats["average_score"]:.1f}</div>
            <div class="label">Ortalama Skor</div>
        </div>
        <div class="stat-card">
            <div class="value">{stats["max_score"]:.1f}</div>
            <div class="label">En Yüksek Skor</div>
        </div>
    </div>
    
    <h2>En Yüksek Skor:</h2>
    <p><strong>{sites[0]["url"]}</strong>: <span class="score-excellent">{sites[0]["total_score"]:.2f}</span></p>
    
    <h2>En Düşük Skor:</h2>
    <p><strong>{sites[-1]["url"]}</strong>: <span class="score-poor">{sites[-1]["total_score"]:.2f}</span></p>
    
    <h2>Skor Dağılımı:</h2>
    <ul>
        <li><strong>Mükemmel (80-100):</strong> {stats["distribution"]["excellent_80_100"]} site</li>
        <li><strong>İyi (60-79):</strong> {stats["distribution"]["good_60_79"]} site</li>
        <li><strong>Orta (40-59):</strong> {stats["distribution"]["medium_40_59"]} site</li>
        <li><strong>Zayıf (0-39):</strong> {stats["distribution"]["poor_0_39"]} site</li>
    </ul>
</div>

<!-- SKOR DAĞILIM GRAFİĞİ -->
<div class="page">
    <h1>Skor Dağılım Grafiği</h1>
    <div class="chart-container">
        <img src="{dist_chart}" alt="Skor Dağılım Grafiği">
    </div>
</div>

<!-- EN İYİ VE EN KÖTÜ SİTELER -->
<div class="page">
    <h1>En İyi ve En Kötü Siteler</h1>
    
    <h2>En İyi 10 Site</h2>
    <table>
        <tr>
            <th>#</th>
            <th>Site</th>
            <th>Skor</th>
            <th>Güçlü Yönler</th>
        </tr>
        {"".join(f'''
        <tr>
            <td>{i+1}</td>
            <td>{site["url"].replace("https://", "").replace("http://", "")}</td>
            <td class="score-excellent">{site["total_score"]:.1f}</td>
            <td>{", ".join(CRITERIA_SHORT_TR.get(s, s) for s in site["strongest"])}</td>
        </tr>''' for i, site in enumerate(top_10))}
    </table>
    
    <h2>En Düşük 10 Site</h2>
    <table>
        <tr>
            <th>#</th>
            <th>Site</th>
            <th>Skor</th>
            <th>Zayıf Yönler</th>
        </tr>
        {"".join(f'''
        <tr>
            <td>{i+1}</td>
            <td>{site["url"].replace("https://", "").replace("http://", "")}</td>
            <td class="score-poor">{site["total_score"]:.1f}</td>
            <td>{", ".join(CRITERIA_SHORT_TR.get(s, s) for s in site["weakest"])}</td>
        </tr>''' for i, site in enumerate(bottom_10))}
    </table>
</div>

<!-- KRİTER BAZLI ORTALAMA SKORLAR -->
<div class="page">
    <h1>Kriter Bazlı Ortalama Skorlar</h1>
    <div class="chart-container">
        <img src="{criteria_chart}" alt="Kriter Bazlı Ortalama Skorlar">
    </div>
    
    <table>
        <tr>
            <th>Kriter</th>
            <th>Ortalama Skor</th>
            <th>Durum</th>
        </tr>
        {"".join(f'''
        <tr>
            <td>{CRITERIA_NAMES_TR.get(k, k)}</td>
            <td>{v:.1f}</td>
            <td class="{"score-excellent" if v >= 80 else "score-good" if v >= 60 else "score-medium" if v >= 40 else "score-poor"}">
                {"Mükemmel" if v >= 80 else "İyi" if v >= 60 else "Orta" if v >= 40 else "Zayıf"}
            </td>
        </tr>''' for k, v in data["criteria_averages"].items())}
    </table>
</div>

<!-- BULGULAR VE DEĞERLENDİRME -->
<div class="page">
    <h1>BULGULAR VE DEĞERLENDİRME</h1>
    
    <h2>1. Genel Durum</h2>
    <p>Kamu kurumlarının web sitelerinin ortalama erişilebilirlik skoru <strong>{stats["average_score"]:.2f}/100</strong> olarak ölçülmüştür. Bu skor, genel durumun {"mükemmel" if stats["average_score"] >= 80 else "iyi" if stats["average_score"] >= 60 else "orta" if stats["average_score"] >= 40 else "zayıf"} seviyede olduğunu göstermektedir. Toplam {stats["distribution"]["excellent_80_100"]} site mükemmel, {stats["distribution"]["good_60_79"]} site iyi kategorisinde yer almaktadır.</p>
    
    <h2>2. En Başarılı Örnekler</h2>
    <p>En yüksek erişilebilirlik skoruna sahip siteler aşağıdaki gibidir:</p>
    <ol>
        {"".join(f'<li><strong>{site["url"].replace("https://", "").replace("http://", "")}</strong> - {site["total_score"]:.2f}/100</li>' for site in top_10[:5])}
    </ol>
    
    <h2>3. Kritik Bulgular</h2>
    <p>Analiz sonuçlarına göre <strong>{stats["distribution"]["poor_0_39"]}</strong> sitenin erişilebilirlik skoru 40'ın altında kalarak kritik seviyede yetersiz bulunmuştur. Bu sitelerin acilen iyileştirilmesi gerekmektedir.</p>
</div>

<!-- ÖNERİLER -->
<div class="page">
    <h1>ÖNERİLER</h1>
    
    <div class="recommendation">
        <h3>1. Görsel Açıklamaları (Alt Text)</h3>
        <p>Tüm görsellere anlamlı alt text özellikleri eklenmelidir. Bu, görme engelli kullanıcılar için kritik öneme sahiptir. Dekoratif görseller için boş alt="" kullanılabilir.</p>
    </div>
    
    <div class="recommendation">
        <h3>2. Form Erişilebilirliği</h3>
        <p>Tüm form elemanları (input, select, textarea) için açık ve anlamlı label etiketleri tanımlanmalıdır. Label-input ilişkisi for/id özellikleri ile kurulmalıdır.</p>
    </div>
    
    <div class="recommendation">
        <h3>3. Semantik HTML Kullanımı</h3>
        <p>Sayfa yapısının doğru şekilde ifade edilmesi için &lt;header&gt;, &lt;nav&gt;, &lt;main&gt;, &lt;footer&gt;, &lt;article&gt; gibi HTML5 semantik etiketleri kullanılmalıdır.</p>
    </div>
    
    <div class="recommendation">
        <h3>4. Başlık Hiyerarşisi</h3>
        <p>Sayfada tek bir &lt;h1&gt; etiketi bulunmalı ve başlık hiyerarşisi (h1-h6) doğru sırada kullanılmalıdır. Başlık seviyeleri atlanmamalıdır.</p>
    </div>
    
    <div class="recommendation">
        <h3>5. ARIA Özellikleri</h3>
        <p>Karmaşık UI bileşenleri için uygun ARIA özellikleri (role, aria-label, aria-describedby vb.) kullanılmalıdır.</p>
    </div>
    
    <div class="recommendation">
        <h3>6. Link Metinleri</h3>
        <p>"Tıklayın", "Buraya tıklayın" gibi belirsiz ifadeler yerine bağlamsal ve açıklayıcı link metinleri kullanılmalıdır.</p>
    </div>
    
    <div class="recommendation">
        <h3>7. Dil Belirteci</h3>
        <p>&lt;html&gt; etiketine lang="tr" özelliği eklenerek sayfa dilinin ekran okuyuculara doğru şekilde iletilmesi sağlanmalıdır.</p>
    </div>
</div>

<!-- SONUÇ -->
<div class="page">
    <h1>SONUÇ - 2026 YILI DEĞERLENDİRMESİ</h1>
    
    <p>2026 yılında gerçekleştirilen bu çalışma, Türkiye'deki kamu kurumlarının web sitelerinin erişilebilirlik durumunu kapsamlı bir şekilde ortaya koymaktadır. Elde edilen bulgular, genel olarak {"mükemmel" if stats["average_score"] >= 80 else "iyi" if stats["average_score"] >= 60 else "orta" if stats["average_score"] >= 40 else "zayıf"} seviyede bir erişilebilirlik performansı olduğunu göstermektedir.</p>
    
    <p>Toplam {data["total_analyzed"]} sitenin analizi sonucunda, sitelerin <strong>%{stats["distribution"]["excellent_80_100"]/data["total_analyzed"]*100:.1f}</strong>'inin mükemmel, <strong>%{stats["distribution"]["good_60_79"]/data["total_analyzed"]*100:.1f}</strong>'inin iyi seviyede erişilebilirlik skoruna sahip olduğu görülmüştür. Ancak, düşük skorlu sitelerin varlığı, bu alanda daha fazla çalışma yapılması gerektiğini göstermektedir.</p>
    
    <p>Web erişilebilirliği, dijital kapsayıcılık ve eşit erişim hakkı açısından kritik öneme sahiptir. Kamu kurumları, tüm vatandaşların hizmetlere eşit şekilde erişmesini sağlamak amacıyla web sitelerinin erişilebilirliğini sürekli iyileştirmelidir.</p>
    
    <div class="summary-box">
        <p>Bu rapor, Antigravity AI Otomatik Web Analiz Sistemi tarafından 2026 yılında hazırlanmıştır. Her yıl düzenli olarak güncellenen bu rapor, Türkiye kamu kurumlarının web erişilebilirliği alanındaki gelişimini izlemeyi amaçlamaktadır.</p>
    </div>
</div>

<!-- KRİTER BAZINDA DETAYLI ANALİZ -->
<div class="page">
    <h1>KRİTER BAZINDA DETAYLI ANALİZ</h1>
    
    {"".join(f'''
    <h2>{CRITERIA_NAMES_TR.get(k, k)}</h2>
    <p>{get_criteria_description(k)}</p>
    <p><strong>Ortalama Skor:</strong> {v:.2f}</p>
    <p><strong>Durum:</strong> <span class="{"score-excellent" if v >= 80 else "score-good" if v >= 60 else "score-medium" if v >= 40 else "score-poor"}">{"Mükemmel" if v >= 80 else "İyi" if v >= 60 else "Orta" if v >= 40 else "Zayıf"}</span></p>
    <hr style="margin: 20px 0; border: none; border-top: 1px solid #eee;">
    ''' for k, v in data["criteria_averages"].items())}
</div>

<!-- İYİ UYGULAMA ÖRNEKLERİ -->
<div class="page">
    <h1>İYİ UYGULAMA ÖRNEKLERİ</h1>
    <p>Aşağıdaki siteler en yüksek erişilebilirlik skorlarına sahiptir ve diğer kamu kurumları için örnek teşkil edebilir:</p>
    
    <table>
        <tr>
            <th>#</th>
            <th>Site</th>
            <th>Skor</th>
            <th>Güçlü Yönler</th>
        </tr>
        {"".join(f'''
        <tr>
            <td>{i+1}</td>
            <td>{site["url"].replace("https://", "").replace("http://", "")}</td>
            <td class="score-excellent">{site["total_score"]:.1f}</td>
            <td>{", ".join(CRITERIA_SHORT_TR.get(s, s) for s in site["strongest"])}</td>
        </tr>''' for i, site in enumerate(top_10))}
    </table>
</div>

<!-- İYİLEŞTİRME GEREKTİREN ALANLAR -->
<div class="page">
    <h1>İYİLEŞTİRME GEREKTİREN ALANLAR</h1>
    <p>Düşük skorlu sitelerin ortak sorunları ve iyileştirme önerileri:</p>
    
    <h2>En Yaygın Sorunlar:</h2>
    
    {generate_common_issues(data)}
</div>

<!-- TÜM SİTELERİN SKOR TABLOSU -->
<div class="page">
    <h1>KAPSAMLI SKOR LİSTESİ</h1>
    <p>(Tüm {data["total_analyzed"]} Site - Skor Sırasına Göre)</p>
    
    <table>
        <tr>
            <th>#</th>
            <th>Site</th>
            <th>Skor</th>
            <th>Alt</th>
            <th>Form</th>
            <th>HTML</th>
            <th>Head</th>
            <th>ARIA</th>
            <th>Link</th>
            <th>Lang</th>
        </tr>
        {"".join(f'''
        <tr>
            <td>{i+1}</td>
            <td style="font-size: 0.85em;">{site["url"].replace("https://", "").replace("http://", "")[:35]}</td>
            <td class="{"score-excellent" if site["total_score"] >= 80 else "score-good" if site["total_score"] >= 60 else "score-medium" if site["total_score"] >= 40 else "score-poor"}">{site["total_score"]:.1f}</td>
            <td>{site["criteria_scores"]["alt_text"]:.0f}</td>
            <td>{site["criteria_scores"]["form_labels"]:.0f}</td>
            <td>{site["criteria_scores"]["semantic_html"]:.0f}</td>
            <td>{site["criteria_scores"]["heading_structure"]:.0f}</td>
            <td>{site["criteria_scores"]["aria_attributes"]:.0f}</td>
            <td>{site["criteria_scores"]["link_text"]:.0f}</td>
            <td>{site["criteria_scores"]["lang_attribute"]:.0f}</td>
        </tr>''' for i, site in enumerate(sites))}
    </table>
</div>

</body>
</html>'''
    
    return html

def get_criteria_description(criteria: str) -> str:
    """Kriter açıklamalarını döndür"""
    descriptions = {
        "alt_text": "Görsellerin ekran okuyucular için metin açıklaması erişilebilirlik için kritik öneme sahiptir.",
        "form_labels": "Form elemanlarının doğru etiketlenmesi kullanıcıların formu anlaması ve doldurması için gereklidir.",
        "semantic_html": "HTML5 semantik etiketleri sayfa yapısının doğru anlaşılmasını sağlar.",
        "heading_structure": "Doğru başlık yapısı ekran okuyucu kullanıcılarının sayfada gezinmesini kolaylaştırır.",
        "aria_attributes": "ARIA özellikleri karmaşık UI bileşenlerinin erişilebilir olmasını sağlar.",
        "link_text": "Anlamlı link metinleri kullanıcıların bağlantının nereye gittiğini anlamasını sağlar.",
        "lang_attribute": "Sayfa dilinin belirtilmesi ekran okuyucuların doğru telaffuz yapmasını sağlar."
    }
    return descriptions.get(criteria, "")

def generate_common_issues(data: Dict) -> str:
    """En yaygın sorunları analiz et ve HTML olarak döndür"""
    # En düşük ortalama skorlu kriterleri bul
    criteria_avgs = [(k, v) for k, v in data["criteria_averages"].items()]
    sorted_criteria = sorted(criteria_avgs, key=lambda x: x[1])
    
    html = ""
    for criterion, avg in sorted_criteria[:3]:
        status = "Acil iyileştirme gerekiyor" if avg < 50 else "İyileştirme önerilir"
        html += f'''
        <div class="recommendation">
            <h3>• {CRITERIA_NAMES_TR.get(criterion, criterion)} Eksikliği</h3>
            <p>Ortalama Skor: {avg:.1f}/100 - {status}.</p>
        </div>
        '''
    
    return html

def main():
    """Ana fonksiyon - Rapor oluştur"""
    analysis_file = os.path.join(DATA_DIR, "analysis_results.json")
    
    if not os.path.exists(analysis_file):
        print("Önce accessibility_analyzer.py çalıştırın!")
        return
    
    with open(analysis_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    print("HTML rapor oluşturuluyor...")
    html = generate_html_report(data)
    
    # HTML kaydet
    html_file = os.path.join(OUTPUT_DIR, "Erislebilirlik_Raporu_2026.html")
    with open(html_file, "w", encoding="utf-8") as f:
        f.write(html)
    
    print(f"HTML rapor oluşturuldu: {html_file}")
    
    # PDF oluşturmayı dene
    try:
        from weasyprint import HTML
        pdf_file = os.path.join(OUTPUT_DIR, "Erislebilirlik_Raporu_2026.pdf")
        print("PDF oluşturuluyor...")
        HTML(html_file).write_pdf(pdf_file)
        print(f"PDF rapor oluşturuldu: {pdf_file}")
    except Exception as e:
        print(f"PDF oluşturulamadı (HTML dosyasını tarayıcıda açıp yazdırabilirsiniz): {e}")

if __name__ == "__main__":
    main()
