"""
University Report Generator - Üniversite erişilebilirlik raporu oluşturur
"""

import json
import os
from datetime import datetime
from typing import Dict, List
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from bs4 import BeautifulSoup
import re

# Proje kök dizini
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "output")

# Accessibility analyzer fonksiyonlarını import et
from accessibility_analyzer import (
    analyze_alt_text, analyze_form_labels, analyze_semantic_html,
    analyze_heading_structure, analyze_aria_attributes, analyze_link_text,
    analyze_lang_attribute, CRITERIA_WEIGHTS
)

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

def analyze_university(html: str, url: str) -> Dict:
    """Tek bir üniversite sitesinin tam erişilebilirlik analizi"""
    try:
        soup = BeautifulSoup(html, 'lxml')
    except:
        soup = BeautifulSoup(html, 'html.parser')
    
    results = {}
    
    alt_score, alt_details = analyze_alt_text(soup)
    results["alt_text"] = {"score": alt_score, "details": alt_details}
    
    form_score, form_details = analyze_form_labels(soup)
    results["form_labels"] = {"score": form_score, "details": form_details}
    
    semantic_score, semantic_details = analyze_semantic_html(soup)
    results["semantic_html"] = {"score": semantic_score, "details": semantic_details}
    
    heading_score, heading_details = analyze_heading_structure(soup)
    results["heading_structure"] = {"score": heading_score, "details": heading_details}
    
    aria_score, aria_details = analyze_aria_attributes(soup)
    results["aria_attributes"] = {"score": aria_score, "details": aria_details}
    
    link_score, link_details = analyze_link_text(soup)
    results["link_text"] = {"score": link_score, "details": link_details}
    
    lang_score, lang_details = analyze_lang_attribute(soup)
    results["lang_attribute"] = {"score": lang_score, "details": lang_details}
    
    # Ağırlıklı toplam skor
    total_score = 0
    for criterion, weight in CRITERIA_WEIGHTS.items():
        total_score += results[criterion]["score"] * weight
    
    # En güçlü ve en zayıf 2 yön
    scores = [(k, v["score"]) for k, v in results.items()]
    scores_sorted = sorted(scores, key=lambda x: x[1], reverse=True)
    
    strongest = [s[0] for s in scores_sorted[:2]]
    weakest = [s[0] for s in scores_sorted[-2:]]
    
    return {
        "url": url,
        "total_score": round(total_score, 2),
        "criteria_scores": {k: round(v["score"], 2) for k, v in results.items()},
        "criteria_details": {k: v["details"] for k, v in results.items()},
        "strongest": strongest,
        "weakest": weakest,
        "analyzed_at": datetime.now().isoformat()
    }

def analyze_all_universities():
    """Tüm üniversiteleri analiz et"""
    scraped_file = os.path.join(DATA_DIR, "scraped_universities.json")
    
    if not os.path.exists(scraped_file):
        print("Önce university_scraper.py çalıştırın!")
        return None
    
    with open(scraped_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    results = []
    successful = [r for r in data["results"] if r["success"] and r["html"]]
    
    print(f"Toplam {len(successful)} üniversite sitesi analiz edilecek...")
    
    for i, site in enumerate(successful):
        print(f"[{i+1}/{len(successful)}] Analiz ediliyor: {site['url']}")
        
        try:
            analysis = analyze_university(site["html"], site["url"])
            results.append(analysis)
        except Exception as e:
            print(f"  Hata: {e}")
            continue
    
    if not results:
        return None
    
    # İstatistikler
    scores = [r["total_score"] for r in results]
    avg_score = sum(scores) / len(scores)
    max_score = max(scores)
    min_score = min(scores)
    
    # Kategori dağılımları
    excellent = sum(1 for s in scores if s >= 80)
    good = sum(1 for s in scores if 60 <= s < 80)
    medium = sum(1 for s in scores if 40 <= s < 60)
    poor = sum(1 for s in scores if s < 40)
    
    # Kriter bazlı ortalamalar
    criteria_averages = {}
    for criterion in CRITERIA_WEIGHTS.keys():
        criterion_scores = [r["criteria_scores"][criterion] for r in results]
        criteria_averages[criterion] = round(sum(criterion_scores) / len(criterion_scores), 2)
    
    output = {
        "timestamp": datetime.now().isoformat(),
        "total_analyzed": len(results),
        "report_type": "Turkish Universities (.edu.tr)",
        "statistics": {
            "average_score": round(avg_score, 2),
            "max_score": max_score,
            "min_score": min_score,
            "distribution": {
                "excellent_80_100": excellent,
                "good_60_79": good,
                "medium_40_59": medium,
                "poor_0_39": poor
            }
        },
        "criteria_averages": criteria_averages,
        "sites": sorted(results, key=lambda x: x["total_score"], reverse=True)
    }
    
    output_file = os.path.join(DATA_DIR, "university_analysis_results.json")
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    
    print(f"\n{'='*50}")
    print(f"Üniversite analizi tamamlandı!")
    print(f"Toplam site: {len(results)}")
    print(f"Ortalama skor: {avg_score:.2f}")
    print(f"En yüksek: {max_score:.2f}")
    print(f"En düşük: {min_score:.2f}")
    print(f"Sonuçlar: {output_file}")
    
    return output

def create_university_charts(data: Dict):
    """Üniversite grafiklerini oluştur"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Skor dağılım grafiği
    dist = data["statistics"]["distribution"]
    categories = ['Mükemmel\n(80-100)', 'İyi\n(60-79)', 'Orta\n(40-59)', 'Zayıf\n(0-39)']
    values = [dist["excellent_80_100"], dist["good_60_79"], dist["medium_40_59"], dist["poor_0_39"]]
    colors = ['#27ae60', '#3498db', '#f39c12', '#e74c3c']
    
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(categories, values, color=colors, edgecolor='white', linewidth=2)
    
    for bar, value in zip(bars, values):
        height = bar.get_height()
        if height > 0:
            ax.text(bar.get_x() + bar.get_width()/2., height,
                    f'{value}\n(%{value/sum(values)*100:.1f})',
                    ha='center', va='bottom', fontsize=12, fontweight='bold')
    
    ax.set_ylabel('Üniversite Sayısı', fontsize=12)
    ax.set_title('Üniversite Erişilebilirlik Skor Dağılımı', fontsize=16, fontweight='bold')
    ax.set_ylim(0, max(values) * 1.3 if max(values) > 0 else 10)
    
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "uni_skor_dagilimi.png"), dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    
    # Kriter bazlı ortalama skorlar
    criteria = list(data["criteria_averages"].keys())
    scores = list(data["criteria_averages"].values())
    labels = [CRITERIA_NAMES_TR.get(c, c) for c in criteria]
    
    fig, ax = plt.subplots(figsize=(12, 6))
    colors = plt.cm.RdYlGn([s/100 for s in scores])
    bars = ax.barh(labels, scores, color=colors, edgecolor='white', linewidth=2)
    
    for bar, score in zip(bars, scores):
        width = bar.get_width()
        ax.text(width + 1, bar.get_y() + bar.get_height()/2.,
                f'{score:.1f}', ha='left', va='center', fontsize=11, fontweight='bold')
    
    ax.set_xlim(0, 110)
    ax.set_xlabel('Ortalama Skor', fontsize=12)
    ax.set_title('Üniversiteler - Kriter Bazlı Ortalama Skorlar', fontsize=16, fontweight='bold')
    ax.axvline(x=60, color='orange', linestyle='--', alpha=0.7, label='İyi seviye (60)')
    ax.axvline(x=80, color='green', linestyle='--', alpha=0.7, label='Mükemmel seviye (80)')
    ax.legend(loc='lower right')
    
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "uni_kriter_ortalamalari.png"), dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    
    print("Grafikler oluşturuldu!")

def generate_university_report(data: Dict) -> str:
    """Üniversite HTML raporu oluştur"""
    
    stats = data["statistics"]
    sites = data["sites"]
    top_10 = sites[:10]
    bottom_10 = sites[-10:][::-1] if len(sites) >= 10 else sites[::-1]
    
    report_date = datetime.now().strftime("%d %B %Y")
    
    html = f'''<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>2026 Yılı Türkiye Üniversiteleri Web Erişilebilirlik Raporu</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
        
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        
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
            .page {{ margin: 0; box-shadow: none; page-break-after: always; }}
        }}
        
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
            color: #8e44ad;
            margin-bottom: 10px;
            font-weight: 700;
        }}
        
        .cover h2 {{
            font-size: 1.8em;
            color: #9b59b6;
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
        
        .cover .meta p {{ margin: 10px 0; font-size: 1.1em; }}
        
        h1 {{
            color: #8e44ad;
            font-size: 1.8em;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 3px solid #9b59b6;
        }}
        
        h2 {{ color: #9b59b6; font-size: 1.4em; margin: 25px 0 15px 0; }}
        h3 {{ color: #5d6d7e; font-size: 1.1em; margin: 20px 0 10px 0; }}
        
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
            font-size: 0.9em;
        }}
        
        th {{
            background: #8e44ad;
            color: white;
            padding: 12px 8px;
            text-align: left;
            font-weight: 600;
        }}
        
        td {{
            padding: 10px 8px;
            border-bottom: 1px solid #ecf0f1;
        }}
        
        tr:nth-child(even) {{ background: #f8f9fa; }}
        tr:hover {{ background: #f3e5f5; }}
        
        .stat-grid {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 20px;
            margin: 20px 0;
        }}
        
        .stat-card {{
            background: linear-gradient(135deg, #8e44ad 0%, #9b59b6 100%);
            color: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
        }}
        
        .stat-card .value {{ font-size: 2.5em; font-weight: 700; }}
        .stat-card .label {{ font-size: 0.9em; opacity: 0.9; }}
        
        .summary-box {{
            background: #f3e5f5;
            border-left: 4px solid #9b59b6;
            padding: 20px;
            margin: 20px 0;
            border-radius: 0 8px 8px 0;
        }}
        
        .recommendation {{
            background: #fff8e1;
            border-left: 4px solid #ffc107;
            padding: 15px 20px;
            margin: 15px 0;
            border-radius: 0 8px 8px 0;
        }}
        
        .recommendation h3 {{ color: #ff8f00; margin-bottom: 10px; }}
        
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
        
        .score-excellent {{ color: #27ae60; font-weight: 600; }}
        .score-good {{ color: #3498db; font-weight: 600; }}
        .score-medium {{ color: #f39c12; font-weight: 600; }}
        .score-poor {{ color: #e74c3c; font-weight: 600; }}
        
        ul {{ margin: 15px 0; padding-left: 25px; }}
        li {{ margin: 8px 0; }}
        p {{ margin: 10px 0; }}
    </style>
</head>
<body>

<!-- KAPAK SAYFASI -->
<div class="page">
    <div class="cover">
        <h1>2026 YILI</h1>
        <h2>ÜNİVERSİTE ERİŞİLEBİLİRLİK RAPORU</h2>
        <p class="subtitle">Türkiye Üniversiteleri<br>Web Erişilebilirlik Analizi</p>
        
        <p class="org">Antigravity AI<br>Otomatik Web Analiz Sistemi</p>
        
        <div class="meta">
            <p><strong>Rapor Tarihi:</strong> {report_date}</p>
            <p><strong>Rapor Dönemi:</strong> 2026 Yılı</p>
            <p><strong>Analiz Edilen Üniversite:</strong> {data["total_analyzed"]}</p>
            <p><strong>Kapsam:</strong> .edu.tr uzantılı tüm üniversiteler</p>
        </div>
    </div>
</div>

<!-- YÖNETİCİ ÖZETİ -->
<div class="page">
    <h1>YÖNETİCİ ÖZETİ - 2026</h1>
    
    <p>Bu rapor, 2026 yılında Türkiye'deki üniversitelerin resmi web sitelerinin erişilebilirlik standartlarına uygunluğunu değerlendirmek amacıyla hazırlanmıştır. Web Content Accessibility Guidelines (WCAG) 2.1 AA standartları temel alınarak <strong>{data["total_analyzed"]}</strong> .edu.tr uzantılı üniversite web sitesi otomatik tarama ve analiz yöntemiyle incelenmiştir.</p>
    
    <div class="summary-box">
        <h2>Temel Bulgular:</h2>
        <ul>
            <li><strong>Toplam Analiz Edilen Üniversite:</strong> {data["total_analyzed"]}</li>
            <li><strong>Ortalama Erişilebilirlik Skoru:</strong> {stats["average_score"]:.2f}/100</li>
            <li><strong>Mükemmel (80+):</strong> %{stats["distribution"]["excellent_80_100"]/data["total_analyzed"]*100:.1f} ({stats["distribution"]["excellent_80_100"]} üniversite)</li>
            <li><strong>İyi (60-79):</strong> %{stats["distribution"]["good_60_79"]/data["total_analyzed"]*100:.1f} ({stats["distribution"]["good_60_79"]} üniversite)</li>
            <li><strong>Orta (40-59):</strong> %{stats["distribution"]["medium_40_59"]/data["total_analyzed"]*100:.1f} ({stats["distribution"]["medium_40_59"]} üniversite)</li>
            <li><strong>Zayıf (0-39):</strong> %{stats["distribution"]["poor_0_39"]/data["total_analyzed"]*100:.1f} ({stats["distribution"]["poor_0_39"]} üniversite)</li>
        </ul>
    </div>
</div>

<!-- GENEL ÖZET -->
<div class="page">
    <h1>GENEL ÖZET</h1>
    
    <div class="stat-grid">
        <div class="stat-card">
            <div class="value">{data["total_analyzed"]}</div>
            <div class="label">Analiz Edilen Üniversite</div>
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
    
    <div class="chart-container">
        <img src="{os.path.join(OUTPUT_DIR, "uni_skor_dagilimi.png")}" alt="Skor Dağılım Grafiği">
    </div>
</div>

<!-- EN İYİ VE EN KÖTÜ ÜNİVERSİTELER -->
<div class="page">
    <h1>En İyi ve En Düşük Üniversiteler</h1>
    
    <h2>En İyi 10 Üniversite</h2>
    <table>
        <tr>
            <th>#</th>
            <th>Üniversite</th>
            <th>Skor</th>
            <th>Güçlü Yönler</th>
        </tr>
        {"".join(f'''
        <tr>
            <td>{i+1}</td>
            <td>{site["url"].replace("https://", "").replace("http://", "").replace("www.", "")[:40]}</td>
            <td class="score-excellent">{site["total_score"]:.1f}</td>
            <td>{", ".join(CRITERIA_SHORT_TR.get(s, s) for s in site["strongest"])}</td>
        </tr>''' for i, site in enumerate(top_10))}
    </table>
    
    <h2>En Düşük 10 Üniversite</h2>
    <table>
        <tr>
            <th>#</th>
            <th>Üniversite</th>
            <th>Skor</th>
            <th>Zayıf Yönler</th>
        </tr>
        {"".join(f'''
        <tr>
            <td>{i+1}</td>
            <td>{site["url"].replace("https://", "").replace("http://", "").replace("www.", "")[:40]}</td>
            <td class="{"score-poor" if site["total_score"] < 40 else "score-medium" if site["total_score"] < 60 else "score-good"}">{site["total_score"]:.1f}</td>
            <td>{", ".join(CRITERIA_SHORT_TR.get(s, s) for s in site["weakest"])}</td>
        </tr>''' for i, site in enumerate(bottom_10))}
    </table>
</div>

<!-- KRİTER BAZLI ORTALAMA SKORLAR -->
<div class="page">
    <h1>Kriter Bazlı Ortalama Skorlar</h1>
    <div class="chart-container">
        <img src="{os.path.join(OUTPUT_DIR, "uni_kriter_ortalamalari.png")}" alt="Kriter Bazlı Ortalama Skorlar">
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

<!-- TÜM ÜNİVERSİTELERİN SKOR TABLOSU -->
<div class="page">
    <h1>KAPSAMLI SKOR LİSTESİ</h1>
    <p>(Tüm {data["total_analyzed"]} Üniversite - Skor Sırasına Göre)</p>
    
    <table>
        <tr>
            <th>#</th>
            <th>Üniversite</th>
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
            <td style="font-size: 0.8em;">{site["url"].replace("https://", "").replace("http://", "").replace("www.", "")[:30]}</td>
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

<!-- SONUÇ -->
<div class="page">
    <h1>SONUÇ</h1>
    
    <p>2026 yılında gerçekleştirilen bu çalışma, Türkiye'deki üniversitelerin web sitelerinin erişilebilirlik durumunu kapsamlı bir şekilde ortaya koymaktadır.</p>
    
    <p>Toplam {data["total_analyzed"]} üniversitenin analizi sonucunda, ortalama erişilebilirlik skoru <strong>{stats["average_score"]:.2f}/100</strong> olarak hesaplanmıştır. Bu skor, üniversitelerin genel erişilebilirlik seviyesinin {"mükemmel" if stats["average_score"] >= 80 else "iyi" if stats["average_score"] >= 60 else "orta" if stats["average_score"] >= 40 else "zayıf"} düzeyde olduğunu göstermektedir.</p>
    
    <p>Üniversitelerin <strong>%{stats["distribution"]["excellent_80_100"]/data["total_analyzed"]*100:.1f}</strong>'i mükemmel, <strong>%{stats["distribution"]["good_60_79"]/data["total_analyzed"]*100:.1f}</strong>'i iyi seviyede erişilebilirlik performansı sergilemektedir.</p>
    
    <div class="summary-box">
        <p>Bu rapor, Antigravity AI Otomatik Web Analiz Sistemi tarafından 2026 yılında hazırlanmıştır. Türkiye üniversitelerinin web erişilebilirliği alanındaki gelişimini izlemeyi amaçlamaktadır.</p>
    </div>
</div>

</body>
</html>'''
    
    return html

def main():
    """Ana fonksiyon"""
    print("Üniversite erişilebilirlik analizi başlıyor...")
    
    # Analiz yap
    data = analyze_all_universities()
    
    if data is None:
        print("Analiz başarısız!")
        return
    
    # Grafikleri oluştur
    print("\nGrafikler oluşturuluyor...")
    create_university_charts(data)
    
    # HTML rapor oluştur
    print("HTML rapor oluşturuluyor...")
    html = generate_university_report(data)
    
    html_file = os.path.join(OUTPUT_DIR, "Universite_Erislebilirlik_Raporu_2026.html")
    with open(html_file, "w", encoding="utf-8") as f:
        f.write(html)
    
    print(f"\nÜniversite raporu oluşturuldu: {html_file}")

if __name__ == "__main__":
    main()
