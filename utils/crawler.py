"""
規格書搜尋爬蟲模組
==================
從多個來源搜尋產品規格資料，供採購規格書撰寫參考

資料來源：
1. Google 搜尋 edu.tw - 各大學校採購公告
2. 政府電子採購網 (pcc.g0v.ronny.tw)
3. 購物網站：PChome、momo、蝦皮、Yahoo、博客來
"""

import requests
import re
import json
import time
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass
from urllib.parse import quote, urljoin, urlencode, parse_qs, urlparse
import random

# 嘗試載入 BeautifulSoup
try:
    from bs4 import BeautifulSoup
    BS4_AVAILABLE = True
except ImportError:
    BS4_AVAILABLE = False


@dataclass
class SpecSearchResult:
    """規格書搜尋結果"""
    title: str
    org: str  # 來源/機關名稱
    budget: str  # 價格/預算金額
    date: str  # 日期
    url: str  # 詳細連結
    source: str  # 資料來源
    category: str = ""  # 類別
    spec_content: str = ""  # 規格內容


class MultiSourceCrawler:
    """多來源規格搜尋爬蟲"""
    
    HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'zh-TW,zh;q=0.9,en-US;q=0.8,en;q=0.7',
        'Accept-Encoding': 'gzip, deflate',
    }
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)
        self.timeout = 15
    
    def search_multi(self, keyword: str, search_edu: bool = True, search_gov: bool = True, 
                     search_shop: bool = True, max_results: int = 15) -> List[SpecSearchResult]:
        """多選來源搜尋"""
        results = []
        errors = []
        
        # 1. 搜尋學校採購 (edu.tw)
        if search_edu:
            try:
                edu_results = self.search_google_edu(keyword, max_results=8)
                results.extend(edu_results)
                print(f"學校搜尋: 找到 {len(edu_results)} 筆")
            except Exception as e:
                errors.append(f"學校(Google): {e}")
                print(f"學校搜尋錯誤: {e}")
        
        # 2. 政府採購網 (g0v API)
        if search_edu or search_gov:
            try:
                gov_results = self.search_gov_procurement(keyword, edu_only=(search_edu and not search_gov), max_results=8)
                # 過濾重複和依勾選過濾
                for r in gov_results:
                    is_school = "學校" in r.source
                    if (is_school and search_edu) or (not is_school and search_gov):
                        # 檢查是否重複
                        if not any(r.title[:30] == existing.title[:30] for existing in results):
                            results.append(r)
                print(f"政府採購網: 找到 {len(gov_results)} 筆")
            except Exception as e:
                errors.append(f"政府採購網: {e}")
                print(f"政府採購網錯誤: {e}")
        
        # 3. 購物網站
        if search_shop:
            # PChome
            try:
                pchome = self.search_pchome(keyword, max_results=3)
                results.extend(pchome)
            except Exception as e:
                errors.append(f"PChome: {e}")
            
            # momo
            try:
                momo = self.search_momo(keyword, max_results=2)
                results.extend(momo)
            except Exception as e:
                errors.append(f"momo: {e}")
            
            # 博客來
            try:
                books = self.search_books(keyword, max_results=2)
                results.extend(books)
            except Exception as e:
                errors.append(f"博客來: {e}")
        
        # 去重複
        seen = set()
        unique = []
        for r in results:
            key = r.title[:25]
            if key not in seen:
                seen.add(key)
                unique.append(r)
        
        return unique[:max_results]
    
    def search_google_edu(self, keyword: str, max_results: int = 10) -> List[SpecSearchResult]:
        """使用 Google 搜尋 edu.tw 學校網站"""
        results = []
        
        try:
            # Google 搜尋
            search_query = f"{keyword} 採購 規格書 site:edu.tw"
            search_url = "https://www.google.com/search"
            params = {
                'q': search_query,
                'num': max_results,
                'hl': 'zh-TW'
            }
            
            headers = self.HEADERS.copy()
            headers['Referer'] = 'https://www.google.com/'
            
            response = self.session.get(search_url, params=params, headers=headers, timeout=self.timeout)
            
            if response.status_code == 200 and BS4_AVAILABLE:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Google 搜尋結果的選擇器
                for div in soup.select('div.g, div.Gx5Zad'):
                    try:
                        # 標題和連結
                        link = div.select_one('a[href^="http"]')
                        if not link:
                            continue
                        
                        url = link.get('href', '')
                        
                        # 確認是 edu.tw
                        if 'edu.tw' not in url:
                            continue
                        
                        # 排除 Google 翻譯等連結
                        if 'google.com' in url or 'translate' in url:
                            continue
                        
                        title_tag = div.select_one('h3')
                        title = title_tag.get_text(strip=True) if title_tag else link.get_text(strip=True)
                        
                        if not title or len(title) < 5:
                            continue
                        
                        # 摘要
                        snippet_tag = div.select_one('div.VwiC3b, span.aCOpRe')
                        snippet = snippet_tag.get_text(strip=True) if snippet_tag else ''
                        
                        # 學校名稱
                        org = self._extract_school_name(url)
                        
                        results.append(SpecSearchResult(
                            title=title[:80],
                            org=org,
                            budget="詳見公告",
                            date=datetime.now().strftime("%Y/%m/%d"),
                            url=url,
                            source="🎓 學校採購",
                            category="",
                            spec_content=snippet[:200]
                        ))
                        
                        if len(results) >= max_results:
                            break
                            
                    except Exception as e:
                        continue
            
            # 如果 Google 沒結果，嘗試 Bing
            if len(results) < 3:
                bing_results = self.search_bing_edu(keyword, max_results - len(results))
                results.extend(bing_results)
                        
        except Exception as e:
            print(f"Google edu.tw 搜尋錯誤: {e}")
            # 備用：使用 Bing
            try:
                results = self.search_bing_edu(keyword, max_results)
            except:
                pass
        
        return results
    
    def search_bing_edu(self, keyword: str, max_results: int = 5) -> List[SpecSearchResult]:
        """使用 Bing 搜尋 edu.tw（備用）"""
        results = []
        
        try:
            search_query = f"{keyword} 採購 規格書 site:edu.tw"
            search_url = "https://www.bing.com/search"
            params = {'q': search_query}
            
            headers = self.HEADERS.copy()
            headers['Referer'] = 'https://www.bing.com/'
            
            response = self.session.get(search_url, params=params, headers=headers, timeout=self.timeout)
            
            if response.status_code == 200 and BS4_AVAILABLE:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                for li in soup.select('li.b_algo')[:max_results]:
                    try:
                        link = li.select_one('h2 a')
                        if not link:
                            continue
                        
                        url = link.get('href', '')
                        if 'edu.tw' not in url:
                            continue
                        
                        title = link.get_text(strip=True)
                        
                        snippet_tag = li.select_one('.b_caption p')
                        snippet = snippet_tag.get_text(strip=True) if snippet_tag else ''
                        
                        org = self._extract_school_name(url)
                        
                        results.append(SpecSearchResult(
                            title=title[:80],
                            org=org,
                            budget="詳見公告",
                            date=datetime.now().strftime("%Y/%m/%d"),
                            url=url,
                            source="🎓 學校採購",
                            category="",
                            spec_content=snippet[:200]
                        ))
                    except:
                        continue
                        
        except Exception as e:
            print(f"Bing edu.tw 搜尋錯誤: {e}")
        
        return results
    
    def search_gov_procurement(self, keyword: str, edu_only: bool = False, max_results: int = 10) -> List[SpecSearchResult]:
        """搜尋政府電子採購網 (g0v API)"""
        results = []
        
        try:
            api_url = "https://pcc.g0v.ronny.tw/api/searchbytitle"
            params = {'query': keyword, 'page': 1}
            
            response = self.session.get(api_url, params=params, timeout=self.timeout)
            
            if response.status_code == 200:
                data = response.json()
                records = data.get('records', [])
                
                # 分類
                school_records = []
                other_records = []
                
                for item in records:
                    brief = item.get('brief', {})
                    org = brief.get('機關名稱', item.get('unit', ''))
                    is_school = any(kw in org for kw in ['大學', '學院', '高中', '高職', '國中', '國小', '學校', '教育', '附小', '附中'])
                    
                    if is_school:
                        school_records.append(item)
                    elif not edu_only:
                        other_records.append(item)
                
                sorted_records = school_records + other_records
                
                for item in sorted_records[:max_results]:
                    brief = item.get('brief', {})
                    title = brief.get('title', item.get('name', ''))
                    if not title:
                        continue
                    
                    org = brief.get('機關名稱', item.get('unit', ''))
                    
                    budget = brief.get('決標金額', brief.get('預算金額', item.get('price', '')))
                    if isinstance(budget, (int, float)):
                        budget = f"{int(budget):,} 元"
                    elif not budget:
                        budget = "未公開"
                    
                    date_str = item.get('date', '')
                    if date_str and len(date_str) >= 8:
                        date_str = f"{date_str[:4]}/{date_str[4:6]}/{date_str[6:8]}"
                    
                    filename = item.get('filename', '')
                    url = f"https://pcc.g0v.ronny.tw/tender/{filename}" if filename else ""
                    
                    is_school = any(kw in org for kw in ['大學', '學院', '高中', '高職', '國中', '國小', '學校', '教育'])
                    source_label = "🎓 學校採購" if is_school else "🏛️ 政府採購"
                    
                    results.append(SpecSearchResult(
                        title=title,
                        org=org,
                        budget=str(budget),
                        date=date_str,
                        url=url,
                        source=source_label,
                        category=brief.get('採購類別', ''),
                        spec_content=""
                    ))
                    
        except Exception as e:
            raise Exception(f"g0v API: {e}")
        
        return results
    
    def _extract_school_name(self, url: str) -> str:
        """從 URL 提取學校名稱"""
        school_map = {
            'ntu.edu.tw': '國立臺灣大學',
            'nthu.edu.tw': '國立清華大學',
            'nycu.edu.tw': '國立陽明交通大學',
            'nctu.edu.tw': '國立交通大學',
            'ncku.edu.tw': '國立成功大學',
            'nchu.edu.tw': '國立中興大學',
            'nccu.edu.tw': '國立政治大學',
            'ntnu.edu.tw': '國立臺灣師範大學',
            'ncu.edu.tw': '國立中央大學',
            'nsysu.edu.tw': '國立中山大學',
            'ccu.edu.tw': '國立中正大學',
            'nkust.edu.tw': '國立高雄科技大學',
            'ntust.edu.tw': '國立臺灣科技大學',
            'yuntech.edu.tw': '國立雲林科技大學',
            'nknu.edu.tw': '國立高雄師範大學',
            'fcu.edu.tw': '逢甲大學',
            'cgu.edu.tw': '長庚大學',
            'tku.edu.tw': '淡江大學',
            'scu.edu.tw': '東吳大學',
            'mcu.edu.tw': '銘傳大學',
            'fgu.edu.tw': '佛光大學',
            'meiho.edu.tw': '美和科技大學',
            'sinica.edu.tw': '中央研究院',
        }
        
        for domain, name in school_map.items():
            if domain in url:
                return name
        
        # 嘗試從 URL 解析
        match = re.search(r'(?:www\.)?([a-z]+)\.edu\.tw', url)
        if match:
            code = match.group(1).upper()
            return f"{code} 學校"
        
        return "學校單位"
    
    def search_pchome(self, keyword: str, max_results: int = 5) -> List[SpecSearchResult]:
        """搜尋 PChome"""
        results = []
        try:
            url = "https://ecshweb.pchome.com.tw/search/v3.3/all/results"
            params = {'q': keyword, 'page': 1, 'sort': 'rnk/dc'}
            response = self.session.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                for prod in data.get('prods', [])[:max_results]:
                    name = prod.get('name', '')
                    price = prod.get('price', 0)
                    prod_id = prod.get('Id', '')
                    if name:
                        results.append(SpecSearchResult(
                            title=name,
                            org="PChome 24h",
                            budget=f"{price:,} 元" if price else "洽詢",
                            date=datetime.now().strftime("%Y/%m/%d"),
                            url=f"https://24h.pchome.com.tw/prod/{prod_id}" if prod_id else "",
                            source="🛒 PChome",
                            category="",
                            spec_content=prod.get('describe', '')
                        ))
        except Exception as e:
            raise e
        return results
    
    def search_momo(self, keyword: str, max_results: int = 5) -> List[SpecSearchResult]:
        """搜尋 momo"""
        results = []
        try:
            url = "https://www.momoshop.com.tw/search/searchShop.jsp"
            params = {'keyword': keyword, 'searchType': '1'}
            headers = self.HEADERS.copy()
            headers['Referer'] = 'https://www.momoshop.com.tw/'
            
            response = self.session.get(url, params=params, headers=headers, timeout=10)
            
            if response.status_code == 200 and BS4_AVAILABLE:
                soup = BeautifulSoup(response.text, 'html.parser')
                for item in soup.select('li.goodsItemLi, div.goodsUrl')[:max_results]:
                    try:
                        name_tag = item.select_one('.prdName, .goodsTitle')
                        name = name_tag.get_text(strip=True) if name_tag else ''
                        price_tag = item.select_one('.price b')
                        price = price_tag.get_text(strip=True) if price_tag else ''
                        link = item.select_one('a')
                        href = link.get('href', '') if link else ''
                        if name:
                            results.append(SpecSearchResult(
                                title=name,
                                org="momo購物網",
                                budget=f"{price} 元" if price else "洽詢",
                                date=datetime.now().strftime("%Y/%m/%d"),
                                url=f"https://www.momoshop.com.tw{href}" if href and not href.startswith('http') else href,
                                source="🛒 momo",
                                category="",
                                spec_content=""
                            ))
                    except:
                        continue
        except Exception as e:
            raise e
        return results
    
    def search_books(self, keyword: str, max_results: int = 5) -> List[SpecSearchResult]:
        """搜尋博客來"""
        results = []
        try:
            url = f"https://search.books.com.tw/search/query/key/{quote(keyword)}"
            headers = self.HEADERS.copy()
            headers['Referer'] = 'https://www.books.com.tw/'
            
            response = self.session.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200 and BS4_AVAILABLE:
                soup = BeautifulSoup(response.text, 'html.parser')
                for item in soup.select('li.item, div.table-td')[:max_results]:
                    try:
                        name_tag = item.select_one('h4 a, .prod_name a')
                        if not name_tag:
                            continue
                        name = name_tag.get_text(strip=True)
                        href = name_tag.get('href', '')
                        if href and not href.startswith('http'):
                            href = 'https:' + href if href.startswith('//') else href
                        
                        price_tag = item.select_one('.price b, .price_a')
                        price = price_tag.get_text(strip=True) if price_tag else ''
                        price = re.sub(r'[^\d]', '', price)
                        
                        if name:
                            results.append(SpecSearchResult(
                                title=name,
                                org="博客來",
                                budget=f"{price} 元" if price else "洽詢",
                                date=datetime.now().strftime("%Y/%m/%d"),
                                url=href,
                                source="🛒 博客來",
                                category="",
                                spec_content=""
                            ))
                    except:
                        continue
        except Exception as e:
            raise e
        return results


# ===== 便利函式 =====

def search_specs(keyword: str, max_results: int = 10) -> List[SpecSearchResult]:
    """搜尋規格書（全部來源）"""
    crawler = MultiSourceCrawler()
    return crawler.search_multi(keyword, search_edu=True, search_gov=True, search_shop=True, max_results=max_results)


def search_specs_multi(keyword: str, search_edu: bool = True, search_gov: bool = True, 
                       search_shop: bool = True, max_results: int = 15) -> List[SpecSearchResult]:
    """多選來源搜尋"""
    crawler = MultiSourceCrawler()
    return crawler.search_multi(keyword, search_edu=search_edu, search_gov=search_gov, 
                                search_shop=search_shop, max_results=max_results)


def search_edu_only(keyword: str, max_results: int = 10) -> List[SpecSearchResult]:
    """僅搜尋學校"""
    crawler = MultiSourceCrawler()
    return crawler.search_multi(keyword, search_edu=True, search_gov=False, search_shop=False, max_results=max_results)
