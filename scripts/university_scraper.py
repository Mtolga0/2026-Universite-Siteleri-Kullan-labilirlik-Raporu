"""
University Web Scraper - Üniversite sitelerini paralel olarak tarar
"""

import asyncio
import aiohttp
import json
import os
import sys
from datetime import datetime
from typing import Dict, List, Optional
import ssl
import certifi

# Proje kök dizini
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")

# Ayarlar
MAX_CONCURRENT = 25  # Eş zamanlı istek sayısı
TIMEOUT = 20  # Saniye
REQUEST_DELAY = 0.05  # İstekler arası bekleme

async def fetch_site(session: aiohttp.ClientSession, url: str, semaphore: asyncio.Semaphore) -> Dict:
    """Tek bir siteyi tara ve HTML içeriğini al"""
    async with semaphore:
        result = {
            "url": url,
            "success": False,
            "html": None,
            "error": None,
            "status_code": None,
            "timestamp": datetime.now().isoformat()
        }
        
        try:
            # HTTPS ve HTTP dene
            for protocol in ["https://", "http://", "https://www.", "http://www."]:
                try:
                    full_url = f"{protocol}{url}"
                    async with session.get(full_url, timeout=aiohttp.ClientTimeout(total=TIMEOUT), allow_redirects=True) as response:
                        result["status_code"] = response.status
                        if response.status == 200:
                            html = await response.text()
                            result["html"] = html
                            result["success"] = True
                            result["url"] = str(response.url)  # Final URL after redirects
                            break
                except Exception as e:
                    continue
            
            if not result["success"]:
                result["error"] = "Site erişilemedi"
                
        except asyncio.TimeoutError:
            result["error"] = "Zaman aşımı"
        except Exception as e:
            result["error"] = str(e)
        
        await asyncio.sleep(REQUEST_DELAY)
        return result

async def scrape_all_sites(domains: List[str], max_sites: Optional[int] = None) -> List[Dict]:
    """Tüm siteleri paralel olarak tara"""
    
    if max_sites:
        domains = domains[:max_sites]
    
    print(f"Toplam {len(domains)} üniversite sitesi taranacak...")
    
    # SSL context
    ssl_context = ssl.create_default_context(cafile=certifi.where())
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE
    
    connector = aiohttp.TCPConnector(ssl=ssl_context, limit=MAX_CONCURRENT)
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7"
    }
    
    semaphore = asyncio.Semaphore(MAX_CONCURRENT)
    results = []
    
    async with aiohttp.ClientSession(connector=connector, headers=headers) as session:
        tasks = [fetch_site(session, domain, semaphore) for domain in domains]
        
        completed = 0
        for coro in asyncio.as_completed(tasks):
            result = await coro
            results.append(result)
            completed += 1
            
            status = "✓" if result["success"] else "✗"
            print(f"[{completed}/{len(domains)}] {status} {result['url']}")
    
    return results

def main():
    """Ana fonksiyon"""
    # Üniversite listesini yükle
    domains_file = os.path.join(DATA_DIR, "universities.json")
    
    if not os.path.exists(domains_file):
        print("Önce university_finder.py çalıştırın!")
        sys.exit(1)
    
    with open(domains_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    domains = data["domains"]
    
    # Tarama yap
    results = asyncio.run(scrape_all_sites(domains))
    
    # Sonuçları kaydet
    success_count = sum(1 for r in results if r["success"])
    fail_count = len(results) - success_count
    
    output = {
        "timestamp": datetime.now().isoformat(),
        "total_sites": len(results),
        "successful": success_count,
        "failed": fail_count,
        "type": "Turkish Universities",
        "results": results
    }
    
    output_file = os.path.join(DATA_DIR, "scraped_universities.json")
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    
    print(f"\n{'='*50}")
    print(f"Üniversite taraması tamamlandı!")
    print(f"Başarılı: {success_count}/{len(results)}")
    print(f"Başarısız: {fail_count}/{len(results)}")
    print(f"Sonuçlar: {output_file}")

if __name__ == "__main__":
    main()
