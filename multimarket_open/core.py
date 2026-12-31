"""Read-only parsing and arithmetic extracted from MultiMarket Desktop.
   
No networking, authentication, purchasing or account access is performed here.
"""
import datetime as dt
import html
import re
import time
from decimal import Decimal, InvalidOperation
from html.parser import HTMLParser
from urllib.parse import urlparse

D = Decimal
UTC = dt.timezone.utc

def num(x):
    try:
        v=D(str(x).strip().replace(',','').replace(' ',''))
        return v if v.is_finite() and v>=0 else None
    except (InvalidOperation,ValueError,TypeError): return None

def positive(x):
    v=num(x)
    return v if v is not None and v>0 else None

def ts(): return int(time.time())

def utc(n): return dt.datetime.fromtimestamp(n,UTC).isoformat()

def norm(x): return ' '.join(str(x or '').casefold().split())

def safe_url(u):
    p=urlparse(str(u))
    return str(u) if p.scheme=='https' and not p.username and not p.password and p.hostname in {'t.me','getgems.io','fragment.com','mrkt.land','bubble.gifts','giftsniper.com','portals.tg','giftswatchdata.com','ygift.app'} else ''

class TableParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.sections={}; self.section=''; self.tables=[]; self.table=None; self.row=None; self.cell=None; self.links=[]; self.words=[]; self.skip=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag in ('script','style'): self.skip+=1
        if tag=='h2': self.section=a.get('id','')
        if tag=='table': self.table=[]
        if tag=='tr' and self.table is not None: self.row=[]
        if tag in ('td','th') and self.row is not None: self.cell={'t':'','links':[]}
        if tag=='a' and self.cell is not None: self.cell['links'].append(a.get('href',''))
    def handle_data(self,s):
        if not self.skip: self.words.append(s)
        if self.cell is not None: self.cell['t']+=s
    def handle_endtag(self,tag):
        if tag in ('script','style'): self.skip=max(0,self.skip-1)
        if tag in ('td','th') and self.cell is not None and self.row is not None:
            self.cell['t']=' '.join(self.cell['t'].split()); self.row.append(self.cell); self.cell=None
        if tag=='tr' and self.row is not None and self.table is not None:
            if self.row: self.table.append(self.row)
            self.row=None
        if tag=='table' and self.table is not None:
            self.sections[self.section]=self.table; self.tables.append(self.table); self.table=None

def parse(s):
    p=TableParser(); p.feed(s); return p

def tables(p,head):
    for t in p.tables:
        if t and [norm(c['t']) for c in t[0]][:len(head)]==head: return t[1:]
    return []

def cells(r): return [c['t'] for c in r]

def page_time(p,now):
    s=' '.join(p.words)
    # Publication time belongs to the publisher. Neither wall time, the HTTP
    # Date nor a successful retry can establish the age of an individual lot.
    full=re.search(r'Last update:\s*(\d{4}-\d\d-\d\d \d\d:\d\d)\s+UTC',s,re.I)
    if full:
        try:exact=int(dt.datetime.strptime(full[1],'%Y-%m-%d %H:%M').replace(tzinfo=UTC).timestamp())
        except (ValueError,OverflowError,OSError):return 0
        if not 0<exact<=now:return 0
    m=re.search(r'updated\s+([A-Za-z]{3})\s+(\d{1,2}),\s*(\d{2}:\d{2})\s+UTC',s,re.I)
    if not m:return exact if full else 0
    short=date_short(' '.join([m[1],m[2]])+', '+m[3],now)
    return short if short<=now and (not full or exact==short) else 0

def date_short(s,now):
    year=dt.datetime.fromtimestamp(now,UTC).year
    for y in (year,year-1):
        try:
            a=dt.datetime.strptime(f'{s} {y}','%b %d, %H:%M %Y').replace(tzinfo=UTC).timestamp()
            if a<=now+120: return int(a)
        except ValueError: pass
    return 0

def clean_slug(x):
    return re.sub('[^a-z0-9]','',norm(x))

def readstamp(s):
    try:
        t=dt.datetime.fromisoformat(s.replace('Z','+00:00'))
        return int(t.timestamp()) if t.tzinfo else 0
    except (ValueError,TypeError,AttributeError,OverflowError):return 0

def frag_rows(raw,coll,sold,now):
    # Strictly parse the public list view; grid prices, bids and pending auctions do not qualify.
    if not re.fullmatch('[a-z0-9]{1,80}',coll): return []
    found={}
    for row in re.findall(r'<tr\b[^>]*>(.*?)</tr>',raw,re.S|re.I):
        link=re.search(r'href="/gift/([a-z0-9]+)-(\d+)(?:\?[^"]*)?"',row)
        if not link or link[1]!=coll or len(link[2])>12: continue
        no=int(link[2])
        if no<1: continue
        attrs=re.search(r'class="table-cell-desc tm-nowrap"[^>]*>([^<]*)</div>',row)
        price=re.search(r'class="[^"]*\bicon-ton\b[^"]*"[^>]*>\s*([^<>]+?)\s*</div>',row)
        stamp=re.search(r'<time\b[^>]*datetime="([^"]+)"',row)
        if not attrs or not price or (not stamp and (sold or "tm-timer" in row or "datetime=" in row)):continue
        values=[x.strip() for x in html.unescape(attrs[1]).split(', ')]
        if len(values)!=3 or not all(values): continue
        s=html.unescape(price[1]).strip().replace('\xa0','')
        if not re.fullmatch(r'(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d+)?',s):continue
        p=positive(s); when=readstamp(stamp[1]) if stamp else None
        if not p or (stamp and not when): continue
        entry={'market':'fragment','source':'Fragment','n':no,'model':values[0],'backdrop':values[1],
               'symbol':values[2],'price':p,'url':f'https://fragment.com/gift/{coll}-{no}'}
        if sold:
            if not re.search(r'tm-status-unavail"[^>]*>\s*Sold\s*</div>',row) or when>now or now-when>31*86400:continue
            entry.update(at=when,kind=None)
            if no in found and found[no]['at']>=when:continue
        else:
            if not re.search(r'tm-status-avail"[^>]*>\s*For sale\s*</div>',row) or (when is not None and when<=now+120):continue
            entry.update(expires=when,locked_until=None,observed=now)
            if no in found and found[no]['price']<=p:continue
        found[no]=entry
    return list(found.values())

def yg_traits(obj,coll):
    traits={'model':{},'backdrop':{}}
    if clean_slug(obj.get('collection'))!=coll: return traits
    for v in obj.get('traits') or []:
        kind=v.get('type'); name=norm(v.get('name')); freq=positive(v.get('rarity_permille'))
        if kind in traits and name and freq and freq<=1000: traits[kind][name]=float(freq/10)
    return traits

def bubble_traits(page):
    out={}
    for section,kind in [('models','model'),('backdrops','backdrop'),('symbols','symbol')]:
        table=page.sections.get(section,[])
        if not table or [norm(x) for x in cells(table[0])][:2]!=['name','rarity']: continue
        out[kind]={}
        for row in table[1:]:
            v=cells(row)
            if len(v)<2 or not v[1].endswith('%'):continue
            value=positive(v[1][:-1])
            if value and value<=100:out[kind][norm(v[0])]=float(value)
    return out

def fresh(at,now,seconds): return isinstance(at,(int,float)) and 0<at<=now+120 and now-at<=seconds

def calc(buy,sell,route):
    b,s,t=route; cost=buy*(1+b)+t; net=sell*(1-s); profit=net-cost
    return cost,profit,profit/cost*100
