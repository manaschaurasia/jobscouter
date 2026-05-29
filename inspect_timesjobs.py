import requests
headers = {'User-Agent': 'Mozilla/5.0'}
url = 'https://www.timesjobs.com/candidate/job-search.html?searchType=personalizedSearch&from=submit&txtKeywords=business+analyst&txtLocation=Bengaluru'
resp = requests.get(url, headers=headers, timeout=20)
print('status', resp.status_code)
print('ctype', resp.headers.get('Content-Type'))
print(resp.text[:2000])
