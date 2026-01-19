"""
Accessibility Analyzer - WCAG 2.1 AA kriterlerine göre erişilebilirlik analizi
"""

import json
import os
import re
from typing import Dict, List, Tuple, Optional
from bs4 import BeautifulSoup
from datetime import datetime

# Proje kök dizini
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")

# Kriter ağırlıkları
CRITERIA_WEIGHTS = {
    "alt_text": 0.20,        # Görsel açıklamaları
    "form_labels": 0.20,     # Form etiketleri
    "semantic_html": 0.15,   # Anlamsal HTML
    "heading_structure": 0.15,  # Başlık hiyerarşisi
    "aria_attributes": 0.10, # ARIA özellikleri
    "link_text": 0.10,       # Link metinleri
    "lang_attribute": 0.10   # Dil belirteci
}

def analyze_alt_text(soup: BeautifulSoup) -> Tuple[float, Dict]:
    """Görsellerin alt text kontrolü"""
    images = soup.find_all('img')
    
    if not images:
        return 100.0, {"total": 0, "with_alt": 0, "empty_alt": 0, "missing_alt": 0}
    
    with_alt = 0
    empty_alt = 0
    missing_alt = 0
    
    for img in images:
        alt = img.get('alt')
        if alt is None:
            missing_alt += 1
        elif alt.strip() == '':
            empty_alt += 1  # Dekoratif görsel olabilir
        else:
            with_alt += 1
    
    # Dekoratif görseller (boş alt) kabul edilebilir
    total = len(images)
    valid = with_alt + empty_alt
    score = (valid / total) * 100 if total > 0 else 100
    
    return min(100, score), {
        "total": total,
        "with_alt": with_alt,
        "empty_alt": empty_alt,
        "missing_alt": missing_alt
    }

def analyze_form_labels(soup: BeautifulSoup) -> Tuple[float, Dict]:
    """Form elemanlarının etiket kontrolü"""
    form_elements = soup.find_all(['input', 'select', 'textarea'])
    
    # Hidden ve submit/button türlerini hariç tut
    relevant_inputs = []
    for el in form_elements:
        if el.name == 'input':
            input_type = el.get('type', 'text').lower()
            if input_type in ['hidden', 'submit', 'button', 'image', 'reset']:
                continue
        relevant_inputs.append(el)
    
    if not relevant_inputs:
        return 100.0, {"total": 0, "with_label": 0, "without_label": 0}
    
    with_label = 0
    without_label = 0
    
    for el in relevant_inputs:
        has_label = False
        
        # id ile label kontrolü
        el_id = el.get('id')
        if el_id:
            label = soup.find('label', {'for': el_id})
            if label:
                has_label = True
        
        # aria-label kontrolü
        if not has_label and el.get('aria-label'):
            has_label = True
        
        # aria-labelledby kontrolü
        if not has_label and el.get('aria-labelledby'):
            has_label = True
        
        # title kontrolü
        if not has_label and el.get('title'):
            has_label = True
        
        # placeholder (zayıf ama var)
        if not has_label and el.get('placeholder'):
            has_label = True
        
        if has_label:
            with_label += 1
        else:
            without_label += 1
    
    total = len(relevant_inputs)
    score = (with_label / total) * 100 if total > 0 else 100
    
    return min(100, score), {
        "total": total,
        "with_label": with_label,
        "without_label": without_label
    }

def analyze_semantic_html(soup: BeautifulSoup) -> Tuple[float, Dict]:
    """HTML5 semantik etiket kullanımı kontrolü"""
    semantic_tags = {
        'header': soup.find_all('header'),
        'nav': soup.find_all('nav'),
        'main': soup.find_all('main'),
        'footer': soup.find_all('footer'),
        'article': soup.find_all('article'),
        'section': soup.find_all('section'),
        'aside': soup.find_all('aside')
    }
    
    found_tags = {tag: len(elements) for tag, elements in semantic_tags.items() if elements}
    
    # En az header, nav, main, footer olmalı
    essential = ['header', 'nav', 'main', 'footer']
    essential_count = sum(1 for tag in essential if tag in found_tags)
    
    # Skor hesaplama
    if essential_count == 4:
        score = 100
    elif essential_count == 3:
        score = 75
    elif essential_count == 2:
        score = 50
    elif essential_count == 1:
        score = 25
    else:
        score = 0
    
    # Ekstra semantik etiketler bonus
    extra_tags = ['article', 'section', 'aside']
    extra_count = sum(1 for tag in extra_tags if tag in found_tags)
    bonus = min(extra_count * 5, 15)  # Max 15 bonus
    
    final_score = min(100, score + bonus)
    
    return final_score, {"found_tags": found_tags, "essential_count": essential_count}

def analyze_heading_structure(soup: BeautifulSoup) -> Tuple[float, Dict]:
    """Başlık hiyerarşisi kontrolü"""
    headings = []
    for i in range(1, 7):
        for h in soup.find_all(f'h{i}'):
            headings.append((i, h.get_text(strip=True)[:50]))
    
    if not headings:
        return 50.0, {"headings": [], "has_h1": False, "hierarchy_ok": False}
    
    issues = []
    score = 100
    
    # H1 kontrolü
    h1_count = sum(1 for h in headings if h[0] == 1)
    if h1_count == 0:
        issues.append("H1 yok")
        score -= 30
    elif h1_count > 1:
        issues.append(f"Birden fazla H1 ({h1_count})")
        score -= 15
    
    # Hiyerarşi atlama kontrolü
    levels = [h[0] for h in headings]
    for i in range(len(levels) - 1):
        if levels[i+1] > levels[i] + 1:
            issues.append(f"H{levels[i]} sonrası H{levels[i+1]} atlanmış")
            score -= 10
    
    return max(0, min(100, score)), {
        "headings": headings[:10],  # İlk 10
        "has_h1": h1_count >= 1,
        "h1_count": h1_count,
        "issues": issues
    }

def analyze_aria_attributes(soup: BeautifulSoup) -> Tuple[float, Dict]:
    """ARIA attribute kullanımı kontrolü"""
    # ARIA role kullanan elemanlar
    elements_with_role = soup.find_all(attrs={"role": True})
    
    # aria-* attribute kullanan elemanlar
    aria_pattern = re.compile(r'^aria-')
    elements_with_aria = []
    for el in soup.find_all(True):
        for attr in el.attrs:
            if aria_pattern.match(str(attr)):
                elements_with_aria.append(el)
                break
    
    role_count = len(elements_with_role)
    aria_count = len(elements_with_aria)
    
    # Landmark roller
    landmarks = soup.find_all(attrs={"role": ["banner", "navigation", "main", "contentinfo", "search", "complementary"]})
    
    # Skor hesaplama
    if role_count >= 5 and aria_count >= 3:
        score = 100
    elif role_count >= 3 or aria_count >= 2:
        score = 75
    elif role_count >= 1 or aria_count >= 1:
        score = 50
    else:
        score = 0
    
    return score, {
        "role_count": role_count,
        "aria_count": aria_count,
        "landmark_count": len(landmarks)
    }

def analyze_link_text(soup: BeautifulSoup) -> Tuple[float, Dict]:
    """Link metinlerinin anlamlılık kontrolü"""
    links = soup.find_all('a')
    
    if not links:
        return 100.0, {"total": 0, "good": 0, "bad": 0}
    
    bad_patterns = [
        r'^tıkla(yın(ız)?)?$',
        r'^buraya?\s*tıkla(yın(ız)?)?$',
        r'^click\s*here$',
        r'^here$',
        r'^more$',
        r'^read\s*more$',
        r'^devamı?$',
        r'^detay(lar)?$',
        r'^\s*$',  # Boş link
        r'^https?://',  # Sadece URL
        r'^\d+$'  # Sadece sayı
    ]
    
    good_links = 0
    bad_links = 0
    empty_links = 0
    
    for link in links:
        text = link.get_text(strip=True)
        aria_label = link.get('aria-label', '')
        title = link.get('title', '')
        
        # En az birinde anlamlı metin olmalı
        meaningful_text = text or aria_label or title
        
        if not meaningful_text:
            empty_links += 1
            bad_links += 1
            continue
        
        is_bad = False
        for pattern in bad_patterns:
            if re.match(pattern, text.lower()):
                is_bad = True
                break
        
        if is_bad and not aria_label:
            bad_links += 1
        else:
            good_links += 1
    
    total = len(links)
    score = (good_links / total) * 100 if total > 0 else 100
    
    return min(100, score), {
        "total": total,
        "good": good_links,
        "bad": bad_links,
        "empty": empty_links
    }

def analyze_lang_attribute(soup: BeautifulSoup) -> Tuple[float, Dict]:
    """HTML dil belirteci kontrolü"""
    html_tag = soup.find('html')
    
    if not html_tag:
        return 0, {"has_lang": False, "lang_value": None}
    
    lang = html_tag.get('lang')
    xml_lang = html_tag.get('xml:lang')
    
    lang_value = lang or xml_lang
    
    if lang_value:
        # Dil kodu geçerli mi?
        valid_langs = ['tr', 'en', 'de', 'fr', 'ar', 'ru', 'tr-TR', 'en-US', 'en-GB']
        lang_lower = lang_value.lower().split('-')[0]
        
        if lang_lower in ['tr', 'en', 'de', 'fr', 'ar', 'ru', 'es', 'it', 'nl', 'pt', 'ja', 'zh', 'ko']:
            return 100, {"has_lang": True, "lang_value": lang_value}
        else:
            return 50, {"has_lang": True, "lang_value": lang_value, "note": "Bilinmeyen dil kodu"}
    
    return 0, {"has_lang": False, "lang_value": None}

def analyze_site(html: str, url: str) -> Dict:
    """Tek bir sitenin tam erişilebilirlik analizi"""
    try:
        soup = BeautifulSoup(html, 'lxml')
    except:
        soup = BeautifulSoup(html, 'html.parser')
    
    # Her kriter için analiz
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

def main():
    """Ana fonksiyon - Tüm taranmış siteleri analiz et"""
    scraped_file = os.path.join(DATA_DIR, "scraped_sites.json")
    
    if not os.path.exists(scraped_file):
        print("Önce web_scraper.py çalıştırın!")
        return
    
    with open(scraped_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    results = []
    successful = [r for r in data["results"] if r["success"] and r["html"]]
    
    print(f"Toplam {len(successful)} site analiz edilecek...")
    
    for i, site in enumerate(successful):
        print(f"[{i+1}/{len(successful)}] Analiz ediliyor: {site['url']}")
        
        try:
            analysis = analyze_site(site["html"], site["url"])
            results.append(analysis)
        except Exception as e:
            print(f"  Hata: {e}")
            continue
    
    # İstatistikler
    if results:
        scores = [r["total_score"] for r in results]
        avg_score = sum(scores) / len(scores)
        max_score = max(scores)
        min_score = min(scores)
        
        # Kategori dağılımları
        excellent = sum(1 for s in scores if s >= 80)  # Mükemmel
        good = sum(1 for s in scores if 60 <= s < 80)  # İyi
        medium = sum(1 for s in scores if 40 <= s < 60)  # Orta
        poor = sum(1 for s in scores if s < 40)  # Zayıf
        
        # Kriter bazlı ortalamalar
        criteria_averages = {}
        for criterion in CRITERIA_WEIGHTS.keys():
            criterion_scores = [r["criteria_scores"][criterion] for r in results]
            criteria_averages[criterion] = round(sum(criterion_scores) / len(criterion_scores), 2)
        
        output = {
            "timestamp": datetime.now().isoformat(),
            "total_analyzed": len(results),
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
        
        output_file = os.path.join(DATA_DIR, "analysis_results.json")
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(output, f, ensure_ascii=False, indent=2)
        
        print(f"\n{'='*50}")
        print(f"Analiz tamamlandı!")
        print(f"Toplam site: {len(results)}")
        print(f"Ortalama skor: {avg_score:.2f}")
        print(f"En yüksek: {max_score:.2f}")
        print(f"En düşük: {min_score:.2f}")
        print(f"Sonuçlar: {output_file}")

if __name__ == "__main__":
    main()
