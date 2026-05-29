import requests
from bs4 import BeautifulSoup
url = 'https://x.com/search/jobs?q=business+analyst'
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0 Safari/537.36'}
resp = requests.get(url, headers=headers, timeout=20)
print('status', resp.status_code)
print('content type', resp.headers.get('Content-Type'))
text = resp.text
print('len', len(text))
print('contains job:', 'job' in text.lower())
print('contains href:', 'href=' in text)
print(text[:2000])
