import requests
headers = {'User-Agent': 'Mozilla/5.0'}
url = 'https://www.monsterindia.com/srp/results?query=business%20analyst&location=Bengaluru'
resp = requests.get(url, headers=headers, timeout=20)
print('status', resp.status_code)
print('ctype', resp.headers.get('Content-Type'))
print(resp.text[:2000])
