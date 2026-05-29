import requests
from bs4 import BeautifulSoup

url = 'https://www.naukri.com/business-analyst-jobs-in-bangalore'
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0 Safari/537.36'
}
resp = requests.get(url, headers=headers, timeout=20)
print('status', resp.status_code)
print(resp.headers.get('Content-Type'))
text = resp.text
print('len', len(text))
print(text[:3000])
