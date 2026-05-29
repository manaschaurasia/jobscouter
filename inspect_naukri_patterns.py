import requests
url = 'https://www.naukri.com/business-analyst-jobs-in-bangalore'
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0 Safari/537.36'}
text = requests.get(url, headers=headers, timeout=20).text
for pattern in ['jobTuple', 'jobCard', 'jobTitle', 'show-more-js', 'data-job', 'href', 'role="link"']:
    print(pattern, pattern in text)
print('snippet jobTuple', text.find('jobTuple'))
print('snippet jobCard', text.find('jobCard'))
print('snippet jobTitle', text.find('jobTitle'))
print('---')
print(text[text.find('jobTitle')-200:text.find('jobTitle')+400])
