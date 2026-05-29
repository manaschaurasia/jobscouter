import requests
url = 'https://www.naukri.com/business-analyst-jobs-in-bangalore'
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0 Safari/537.36'}
text = requests.get(url, headers=headers, timeout=20).text
for pattern in ['window.__NEXT_DATA__', 'NEXT_DATA', 'application/json', 'window.__PRELOADED_STATE__', 'window.__INITIAL_STATE__', 'jobTitle', 'JobTitle', 'jobDescription', 'jobs', 'results']:
    print(pattern, pattern in text)
idx = text.find('window.__NEXT_DATA__')
print('idx', idx)
if idx != -1:
    print(text[idx:idx+500])
