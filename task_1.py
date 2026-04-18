import requests
import time
from urllib3.exceptions import InsecureRequestWarning

requests.packages.urllib3.disable_warnings(category=InsecureRequestWarning)#Отключение о предупреждениях о SLL сертефикатах

def get_status_description(status_code):
    if 200 <= status_code < 300:
        return "доступен"
    elif status_code == 301 or status_code == 302:
        return "перенаправление"
    elif status_code == 401 or status_code == 403:
        return "вход запрещен"
    elif status_code == 404:
        return "не найден"
    elif 500 <= status_code < 600:
        return "ошибка сервера"
    else:
        return f"статус {status_code}"

def check_website(url, timeout=10):
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=timeout, verify=False, allow_redirects=True)
        
        status_code = response.status_code
        status_desc = get_status_description(status_code)
        
        return status_code, status_desc
    
    except requests.exceptions.ConnectionError:
        return None, "не доступен (ошибка соединения)"
    except requests.exceptions.Timeout:
        return None, "не доступен (таймаут)"
    except requests.exceptions.SSLError:
        return None, "не доступен (ошибка SSL)"
    except requests.exceptions.TooManyRedirects:
        return None, "не доступен (слишком много перенаправлений)"
    except Exception as e:
        return None, f"не доступен ({str(e)[:50]})"

def check_specific_urls():
    print("\n" + "="*80)
    print("ПРОВЕРКА ДОСТУПНОСТИ ВЕБ-САЙТОВ")
    print("="*80)
    
    urls = [
        "https://github.com/",
        "https://www.binance.com/en",
        "https://tomtit.tomsk.ru/",
        "https://jsonplaceholder.typicode.com/",
        "https://moodle.tomtit-tomsk.ru/"
    ]
    
    print(f"{'URL':<45} {'Доступность':<35} {'Код ответа'}")
    print("-"*80)
    
    for url in urls:
        status_code, status_desc = check_website(url)
        code_display = str(status_code) if status_code else "---"
        
        display_url = url if len(url) <= 42 else url[:39] + "..."
        
        print(f"{display_url:<45} {status_desc:<35} {code_display}")
        
        time.sleep(0.5)
    
    print("="*80)

if __name__ == "__main__":
    check_specific_urls()