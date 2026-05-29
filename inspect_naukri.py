from sources import NaukriSource

src = NaukriSource({
    'name': 'naukri_jobs',
    'url': 'https://www.naukri.com/business-analyst-jobs-in-bangalore'
})
posts = src.fetch()
print('count', len(posts))
for i, p in enumerate(posts[:5]):
    print('---', i)
    print('title:', p['title'])
    print('url:', p['url'])
    print('description:', p['description'][:200])
