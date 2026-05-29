import requests
url = 'https://www.indeed.co.in/jobs?q=business+analyst&l=Bengaluru'
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.9',
    'Accept-Encoding': 'gzip, deflate, br',
    'Referer': 'https://www.google.com/',
    'Connection': 'keep-alive',
}
resp = requests.get(url, headers=headers, timeout=20)
print('status', resp.status_code)
print('url', resp.url)
print('ctype', resp.headers.get('Content-Type'))
print(resp.text[:2000])
