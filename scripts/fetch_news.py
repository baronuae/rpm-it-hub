"""Fetch the latest world IT news from public RSS/Atom feeds and write news.json.
Runs in GitHub Actions every 30 minutes. Standard library only."""
import json, re, html, datetime, urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

FEEDS = [  # (source name, feed URL) - IT approves this list in the live version
    ("BleepingComputer", "https://www.bleepingcomputer.com/feed/"),
    ("The Hacker News", "https://feeds.feedburner.com/TheHackersNews"),
    ("Microsoft Security", "https://www.microsoft.com/en-us/security/blog/feed/"),
    ("The Verge", "https://www.theverge.com/rss/index.xml"),
    ("Ars Technica", "https://feeds.arstechnica.com/arstechnica/technology-lab"),
    ("Gulf Business", "https://gulfbusiness.com/feed/"),
]
PER_FEED, TOTAL = 4, 14

def text(el, *names):
    for n in names:
        for c in el:
            if c.tag.split('}')[-1] == n and (c.text or c.get('href')):
                return (c.text or c.get('href')).strip()
    return ''

def when(s):
    if not s: return None
    try: d = parsedate_to_datetime(s)
    except Exception:
        try: d = datetime.datetime.fromisoformat(s.replace('Z', '+00:00'))
        except Exception: return None
    if d.tzinfo is None: d = d.replace(tzinfo=datetime.timezone.utc)
    return d.astimezone(datetime.timezone.utc)

def clean(t):
    t = html.unescape(re.sub(r'<[^>]+>', '', t or '')).strip()
    return re.sub(r'\s+', ' ', t)[:160]

items = []
for source, url in FEEDS:
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'RPM-IT-Hub-news/1.0'})
        root = ET.fromstring(urllib.request.urlopen(req, timeout=20).read())
        entries = [e for e in root.iter() if e.tag.split('}')[-1] in ('item', 'entry')]
        got = 0
        for e in entries:
            title, link = clean(text(e, 'title')), text(e, 'link')
            if not link:
                for c in e:
                    if c.tag.split('}')[-1] == 'link' and c.get('href'): link = c.get('href'); break
            d = when(text(e, 'pubDate', 'published', 'updated', 'date'))
            if title and link.startswith('https://'):
                items.append({'title': title, 'source': source, 'link': link, 'date': d.isoformat() if d else ''})
                got += 1
            if got >= PER_FEED: break
        print(f'{source}: {got}')
    except Exception as ex:
        print(f'{source}: skipped ({type(ex).__name__})')

if items:
    items.sort(key=lambda x: x['date'], reverse=True)
    seen, out = set(), []
    for i in items:
        k = i['title'].lower()
        if k not in seen: seen.add(k); out.append(i)
    data = {'updated': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'), 'items': out[:TOTAL]}
    with open('news.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print('wrote', len(data['items']))
else:
    print('no items; keeping old news.json')
