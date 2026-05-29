import requests
url = 'https://remoteok.com/remote-jobs.json'
headers = {'User-Agent': 'Mozilla/5.0'}
payload = requests.get(url, headers=headers, timeout=20).json()
count = 0
for item in payload:
    desc = item.get('description', '') or ''
    if 'docs.google.com/forms' in desc or 'forms.gle' in desc or 'forms.google.com' in desc:
        count += 1
        print('found', item.get('position'), item.get('url'))
print('forms count', count)
