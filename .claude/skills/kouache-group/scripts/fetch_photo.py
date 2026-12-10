#!/usr/bin/env python3
"""Search Wikimedia Commons for freely licensed photos and download them for a video.

Usage: python3 fetch_photo.py "<english search terms>" <out_dir> [count=6] [width=1080]

Saves <out_dir>/<slug>_<n>.jpg plus <out_dir>/credits.json (title, license, author, page URL).
Only keeps files under CC0 / Public domain / CC BY / CC BY-SA. Requires the environment to allow
commons.wikimedia.org and upload.wikimedia.org (gdp-dashboard environment does).
After downloading, LOOK at the images (Read a contact sheet) and pick the ones that clearly show
the subject; reject diagrams, logos, people's faces and anything with visible brand watermarks.
Credit line for the video description: "Photo: <author>, <license>, Wikimedia Commons".
"""
import json, os, re, subprocess, sys, urllib.parse, urllib.request

q, out = sys.argv[1], sys.argv[2]
count = int(sys.argv[3]) if len(sys.argv) > 3 else 6
width = int(sys.argv[4]) if len(sys.argv) > 4 else 1080
os.makedirs(out, exist_ok=True)
UA = {'User-Agent': 'KouacheVideoTool/1.0 (video production; contact via project)'}
OK = re.compile(r'^(cc0|public domain|pd|cc by(-sa)? [0-9.]+|cc by(-sa)?)$', re.I)

def get(url, tries=5):
    import time, urllib.error
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                return r.read()
        except urllib.error.HTTPError as e:  # Wikimedia rate-limits shared cloud IPs: honour Retry-After
            if e.code != 429 or i == tries - 1:
                raise
            wait = min(90, int(e.headers.get('retry-after') or 30)) + 2
            print(f'rate-limited, waiting {wait}s', flush=True)
            time.sleep(wait)

params = {'action': 'query', 'format': 'json', 'generator': 'search', 'gsrnamespace': '6',
          'gsrsearch': f'{q} filetype:bitmap', 'gsrlimit': '40', 'prop': 'imageinfo',
          'iiprop': 'url|extmetadata|mime|size'}
data = json.loads(get('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(params)))
pages = sorted(data.get('query', {}).get('pages', {}).values(), key=lambda p: p.get('index', 99))
slug = re.sub(r'[^a-z0-9]+', '-', q.lower()).strip('-')[:30]
credits, n = [], 0
for p in pages:
    ii = (p.get('imageinfo') or [{}])[0]
    if ii.get('mime') not in ('image/jpeg', 'image/png') or ii.get('width', 0) < 800:
        continue
    md = ii.get('extmetadata', {})
    lic = re.sub('<[^>]+>', '', md.get('LicenseShortName', {}).get('value', '')).strip()
    if not OK.match(lic):
        continue
    author = re.sub('<[^>]+>', '', md.get('Artist', {}).get('value', '')).strip()[:80]
    # originals live on upload.wikimedia.org (allowed); thumb.wikimedia.org is not, so resize locally
    if ii.get('size', 0) > 25_000_000:
        continue
    url = ii['url']
    n += 1
    fn = f'{slug}_{n}.jpg'
    tmp = os.path.join(out, '_orig_' + fn)
    try:
        open(tmp, 'wb').write(get(url))
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', tmp, '-vf',
                        f"scale='min({width},iw)':-2", '-q:v', '3', os.path.join(out, fn)], check=True)
        os.remove(tmp)
    except Exception as e:
        print('skip', p['title'], e); n -= 1; continue
    credits.append({'file': fn, 'title': p['title'], 'license': lic, 'author': author,
                    'page': ii.get('descriptionurl', '')})
    print(f'{fn}  {lic}  {author[:40]}  {p["title"][:60]}')
    if n >= count:
        break
old = []
cp = os.path.join(out, 'credits.json')
if os.path.exists(cp):
    old = [c for c in json.load(open(cp)) if c['file'] not in {x['file'] for x in credits}]
json.dump(old + credits, open(cp, 'w'), ensure_ascii=False, indent=1)
print(f'{n} photo(s) saved to {out}; credits in {cp}')
