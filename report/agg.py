import csv, json, glob, datetime as dt, collections, statistics as st
posts=[json.load(open(f)) for f in glob.glob('../posts/*.json')]
byslot=collections.defaultdict(list)
for p in posts:
    s=p.get('slot','')[:16]
    if s: byslot[s].append(p)
def title(p): return (p.get('caption') or '').split('\n')[0]
rows=list(csv.DictReader(open('ig_1120_1204.csv')))
MONEY=['돈','재물','연봉','몸값','부업','부수입','재테크','통장','월급','투자','충동구매','횡재','사업','청약','빌려','로또','가계부','목돈','지갑','승진']
out=[]
for r in rows:
    t=dt.datetime.fromisoformat(r['ts_utc'])+dt.timedelta(hours=9)
    m=t.minute; slotmin=0 if m<15 else 30
    key=t.replace(minute=slotmin).strftime('%Y-%m-%dT%H:%M')
    if t.hour==14 and m<15: key=t.replace(minute=0).strftime('%Y-%m-%dT%H:%M')
    cands=byslot.get(key,[])
    kind='carousel' if r['type']=='CAROUSEL_ALBUM' else 'reel'
    c=[p for p in cands if (p.get('kind')=='carousel')==(kind=='carousel')] or cands
    c.sort(key=lambda p:(not p['id'].startswith('list_'), p['id']))
    p=c[0] if c else None
    pid=p['id'] if p else 'early'; ti=title(p) if p else '(초기·11/21 이전 게시)'
    if r['type']!='REELS': cat='캐러셀'
    elif pid=='early' or pid.startswith(('anim','1122_')): cat='애니·초기'
    elif pid.startswith('day_'): cat='내일의 띠별 운세'
    elif pid.startswith('ilgan'): cat='일간 단독'
    elif pid.startswith('tmi'): cat='TMI'
    elif pid.startswith(('vol','toon')): cat='사주툰 릴스'
    elif '순위' in ti or 'rank' in pid: cat='순위형 리스트'
    else: cat='일반 리스트'
    money=any(k in ti for k in MONEY)
    if r['media_id']=='18095480789222865': pid+='(중복)'
    out.append(dict(r,kst=t.strftime('%m/%d %H:%M'),id=pid,title=ti,cat=cat,money=money,views=int(r['views']),saved=int(r['saved']),shares=int(r['shares']),watch=int(r['watch_ms'])/1000))
csv.DictWriter(open('classified.csv','w'),fieldnames=list(out[0].keys())).writeheader()
w=csv.DictWriter(open('classified.csv','a'),fieldnames=list(out[0].keys())); [w.writerow(o) for o in out]
def summ(g):
    v=[o['views'] for o in g]; ws=[o['watch'] for o in g if o['watch']>0]
    return len(g), round(st.mean(v)), round(st.median(v)), round(st.mean(ws),1) if ws else 0, sum(o['saved'] for o in g), sum(o['shares'] for o in g), sum(1 for o in g if o['views']>=1000)
print('형식 | 편수 | 평균조회 | 중앙값 | 평균시청(초) | 저장 | 공유 | 1000+')
for cat,g in sorted(collections.defaultdict(list,{}).items()): pass
groups=collections.defaultdict(list)
for o in out: groups[o['cat']].append(o)
for cat in ['순위형 리스트','일반 리스트','내일의 띠별 운세','TMI','사주툰 릴스','일간 단독','애니·초기','캐러셀']:
    print(cat,'|',' | '.join(map(str,summ(groups[cat]))))
print('\n돈 vs 비돈 (릴스, 애니·초기 제외)')
rl=[o for o in out if o['cat'] not in ('캐러셀','애니·초기','내일의 띠별 운세')]
for k,g in [('돈',[o for o in rl if o['money']]),('비돈',[o for o in rl if not o['money']])]: print(k,'|',' | '.join(map(str,summ(g))))
print('\nTOP 8')
for o in sorted(out,key=lambda o:-o['views'])[:8]: print(o['kst'],o['cat'],o['id'],o['title'][:30],o['views'],o['watch'],o['saved'],o['shares'])
print('\n주차별 릴스 평균 조회')
for wk,(a,b) in {'1주(11/21~27)':('11/2','11/27 99'),}.items(): pass
for lab,lo,hi in [('11/20~11/27',dt.date(2026,11,20),dt.date(2026,11,27)),('11/28~12/04',dt.date(2026,11,28),dt.date(2026,12,4))]:
    g=[o for o in out if o['type']=='REELS' and lo<=dt.datetime.fromisoformat(o['ts_utc']).date()+dt.timedelta(0)<=hi]
    print(lab,summ(g))
print('total posts',len(out),'reels',sum(o['type']=='REELS' for o in out),'views sum',sum(o['views'] for o in out))
