import requests
url = 'https://remoteok.com/remote-business-analyst-jobs'
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0 Safari/537.36'}
resp = requests.get(url, headers=headers, timeout=20)
print('status', resp.status_code)
print('ctype', resp.headers.get('Content-Type'))
print(resp.text[:2000])
