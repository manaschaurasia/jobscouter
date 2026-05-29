import requests
url = 'https://m.naukri.com/business-analyst-jobs-in-bangalore'
headers = {'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 15_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.0 Mobile/15E148 Safari/604.1'}
resp = requests.get(url, headers=headers, timeout=20)
print('status', resp.status_code)
print('headers', resp.headers.get('Content-Type'))
print(resp.text[:2000])
