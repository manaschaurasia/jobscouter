import requests
url = 'https://www.naukri.com/business-analyst-jobs-in-bangalore'
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0 Safari/537.36'}
text = requests.get(url, headers=headers, timeout=20).text
patterns = ['api', 'naukri-api', 'search', 'jobSearch', 'dataLayer', 'window', 'JSON.parse', 'application/json']
for p in patterns:
    idx = text.find(p)
    print(p, idx)
    if idx != -1:
        snippet = text[idx-80:idx+120]
        print(snippet)
        print('---')
