# Turns units_raw.json (parsed from Cyprus Constructions price-list PDFs, see parse.py) into units.json for build_data.py.
import json,sys,os,re
here=os.path.dirname(os.path.abspath(__file__))
R=json.load(open(sys.argv[1] if len(sys.argv)>1 else os.path.join(here,'units_raw.json')))
PID={'aloha':'al','hawaii':'hw','bahamas':'bh','phuket':'ph','edremit':'ed','mykonos':'my','idyll':'id','pearl':'pi'}
PHN={'aloha1':1,'aloha2':2,'bah1':1,'bah2':2,'bah3':3,'phu1':1,'phu2':2,'phu3':3}
PHL={1:'Фаза 1',2:'Фаза 2',3:'Фаза 3'}
FL={'Garden':'Сад (1 этаж)','Penthouse':'Пентхаус (2 этаж + крыша)','Garden Loft':'Сад + лофт','Private':'Отдельная вилла','':''}
def typ(u):
    s,r,f,b=u['src'],u['rooms'].upper().replace(' ',''),u['floor'],u['blk']
    if s.startswith('aloha'):
        if b=='V': return ('vil' if s=='aloha1' else 'bung')
        if r=='1+1': return 'a11'
        return 'a21'
    if s=='hawaii': return 'st' if r=='STUDIO' else 'vil'
    if s.startswith('bah'):
        if r=='STUDIO': return 'st'
        if r=='1+1': return 'a11'
        if 'SEA' in b.upper(): return 'sv'
        if b=='C': return 'eco'
        if s=='bah1': return 'at'
        return 'a21'
    if s.startswith('phu'):
        if s=='phu3': return 'v6' if r.startswith('6') else 'v3'
        if r=='STUDIO': return 'st'
        if r=='1+1': return 'a11'
        if r=='VILLA': return 'vil' if s=='phu1' else 'v2'
        if 'LOFT' in r: return 'loft'
        if s=='phu1': return 'eco' if b.startswith('B') else 'ap'
        return 'a21'
    if s=='edremit': return 'vil'
    if s=='mykonos': return 'gl'
    if s=='idyll': return 'loft'
    if s=='pearl': return 'st'
def rooms(u):
    r=u['rooms'].upper().replace(' ','')
    m=re.match(r'(\d)\+1',r) or re.match(r'(\d)BEDROOM',r)
    if 'STUDIO' in r: return 'Студия'
    if m: return m.group(1)+'+1'
    return {'aloha1':'3+1','hawaii':'3+1','phu1':'3+1'}.get(u['src'],u['rooms'])
OUT={}
for u in R:
    pid=PID[u['pid']]; ph=PHN.get(u['src'])
    uid=u['id'].strip()
    if u['src']=='idyll':
        m=re.match(r'([A-Z]\d)-(\d+)',uid); blk=m.group(1) if m else ''
    else: blk=u['blk']
    uid=re.sub(r'\s+',' ',uid)
    key=(f'{ph}-' if ph else '')+uid.replace(' ','-').replace('(','').replace(')','').replace('&','-')
    t=typ(u)
    o={'id':key,'label':((PHL[ph]+' · ') if ph else '')+(('№ '+uid) if str(uid).isdigit() else uid),'ph':ph,'blk':blk,'t':t,'rooms':rooms(u),
       'floor':FL.get(u['floor'],u['floor']) if t not in ('vil','sv','v2','v3','v6','bung','eco') else ('Отдельная вилла' if t!='eco' else 'Эко-дом с садом'),
       'gross':u['gross'],'ter':u['ter'],'roof':u['roof'],'garden':u['garden'],'pool':u['pool'],'total':u['total'],
       'price':int(u['price']) if u['price'] else None,'unf':int(u['unf']) if u['unf'] else None,'st':u['st'],'upd':u['upd']}
    if t=='vil' and pid=='ph' and u['pool'] and u['pool']>100: o['pool']=None; o['cpool']=u['pool']
    n=u.get('note','').strip()
    if n: o['note']={'FULL FURNISHED':'С полной меблировкой','FULL FURNITURE':'С полной меблировкой','FURNISHED + WHITE GOODS + AC':'С мебелью, техникой и кондиционерами','POOL, GARDENS, PRIVATE PARKING':'Бассейн, сад, своя парковка'}.get(n,n.title())
    OUT.setdefault(pid,[])
    if any(x['id']==key for x in OUT[pid]): continue   # duplicate rows in a price list
    OUT[pid].append({k:v for k,v in o.items() if v not in (None,'')})
# User decisions (19.12.2026): Pearl Island price list is outdated -> no prices; Phuket villas (blocks C) use the website areas.
for x in OUT.get('pi',[]): x['price']=None; x['unf']=None
for x in OUT.get('ph',[]):
    if x['t']=='vil': x.update({'gross':285,'net':210,'ter':None,'roof':None,'total':None})
json.dump(OUT,open(os.path.join(here,'units.json'),'w'),ensure_ascii=False,indent=0)
for k,v in OUT.items(): print(k,len(v),sum(x['st']=='a' for x in v),sorted(set(x['t'] for x in v)))
