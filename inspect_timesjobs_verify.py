import requests
url = 'https://www.timesjobs.com/candidate/job-search.html?searchType=personalizedSearch&from=submit&txtKeywords=business+analyst&txtLocation=Bengaluru'
headers = {'User-Agent': 'Mozilla/5.0'}
resp = requests.get(url, headers=headers, timeout=20, verify=False)
print(resp.status_code)
print(resp.headers.get('Content-Type'))
print(resp.text[:1000])
