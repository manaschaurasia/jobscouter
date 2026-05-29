import requests
url = 'https://remoteok.com/remote-jobs.json'
headers = {'User-Agent': 'Mozilla/5.0'}
data = requests.get(url, headers=headers, timeout=20).json()
print('len', len(data))
print('keys0', list(data[0].keys())[:20])
print('keys1', list(data[1].keys())[:20])
print('description1:', data[1].get('description')[:200])
