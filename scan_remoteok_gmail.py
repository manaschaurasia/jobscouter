import re
import requests
url = 'https://remoteok.com/remote-jobs.json'
headers = {'User-Agent': 'Mozilla/5.0'}
payload = requests.get(url, headers=headers, timeout=20).json()
pattern = re.compile(r'[a-zA-Z0-9._%+-]+@gmail\.com', re.IGNORECASE)
count = 0
for item in payload:
    desc = item.get('description', '') or ''
    if pattern.search(desc):
        count += 1
        print('found', item.get('position'), item.get('url'))
print('gmail count', count)
