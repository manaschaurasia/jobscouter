import requests
url = 'https://remoteok.com/remote-jobs.json'
headers = {'User-Agent': 'Mozilla/5.0'}
resp = requests.get(url, headers=headers, timeout=20)
print('status', resp.status_code)
payload = resp.json()
print(type(payload), len(payload))
print(payload[0].keys())
for i, job in enumerate(payload[:3]):
    print('---', i)
    print('position', job.get('position'))
    print('company', job.get('company'))
    print('url', job.get('url'))
    print('tags', job.get('tags'))
