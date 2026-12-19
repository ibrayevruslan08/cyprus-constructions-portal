import json,re,sys
T=json.load(open('/tmp/cc/tables.json'))
FILES={
 'aloha1':('aloha','Фаза I','8._Aloha_Beach_Resort_PRICE_LISTS_PHASE_1_Aloha_1_Pricelist_DECEMBER_14TH_2026.pdf','2026-12-14'),
 'aloha2':('aloha','Фаза II','8._Aloha_Beach_Resort_PRICE_LISTS_PHASE_2_Aloha_2_Pricelist_SEP_30TH_2026.pdf','2026-09-30'),
 'hawaii':('hawaii','','7._Hawaii_Homes_Price_List_and_Availability_map_HAWAII_PRICELIST_DEC_5TH_2026.pdf','2026-12-05'),
 'bah1':('bahamas','Фаза 1','6._Bahamas_Homes_Pricelist_PHASE_1_Bahamas_Homes_1_Pricelist_SEP_18TH_2026.pdf','2026-09-18'),
 'bah2':('bahamas','Фаза 2','6._Bahamas_Homes_Pricelist_PHASE_2_Bahamas_Homes_2_Pricelist_DEC_9TH_2026.pdf','2026-12-09'),
 'bah3':('bahamas','Фаза 3','6._Bahamas_Homes_Pricelist_PHASE_3_BAHAMAS_3_PRICELIST_DEC_18TH_2026.pdf','2026-12-18'),
 'phu1':('phuket','Фаза I','9._Phuket_Health_and_Wellness_resort_PRICE_LISTS_Phase_I_Phuket_1_-_Pricelist_OCT_9TH_2026.pdf','2026-10-09'),
 'phu2':('phuket','Фаза II','9._Phuket_Health_and_Wellness_resort_PRICE_LISTS_PHASE_II_PHUKET_2_PRICELIST_dec_11th_2026.pdf','2026-12-11'),
 'phu3':('phuket','Фаза III','9._Phuket_Health_and_Wellness_resort_PRICE_LISTS_PHASE_III_PHUKET_PHASE_3_PRICELIST_AUG_4TH_2026.pdf','2026-08-04'),
 'edremit':('edremit','','10._Edremit_Villas_PRICE_LIST_EDREMIT_PRICELIST.pdf','2026-09-01'),
 'mykonos':('mykonos','','3._Mykonos_Homes_Pricelist_Mykonos_Pricelist_NOV_22ND_2026.pdf','2026-11-22'),
 'idyll':('idyll','','2._IDYLL_Homes_Pricelist_IDYLL_PRICE_LIST_nov_16th_2026.pdf','2026-11-16'),
 'pearl':('pearl','','4._Pearl_Island_Homes_Pricelist_Pearl_Island_PEARL_ISLAND_PRICELIST_DEC_26TH_2024.pdf','2024-12-26'),
}
def num(s):
    s=s.replace('£','').replace(',','').replace(' ','').strip()
    try: return float(s)
    except: return None
def colmap(h):
    m={}
    for i,c in enumerate(h):
        u=c.upper()
        if not u: continue
        if 'UNFURNISHED' in u: m['unf']=i
        elif 'PRICE' in u or 'PROMOTION' in u: m.setdefault('price',i)
        elif 'STATUS' in u: m['st']=i
        elif 'GROSS' in u: m['gross']=i
        elif 'TOTAL USAGE' in u or u.startswith('TOTAL USAGE') or 'TOTAL USAGE' in u.replace('\n',' '): m['total']=i
        elif 'ROOF' in u: m['roof']=i
        elif 'GARDEN' in u and 'TERRACE' not in u: m['garden']=i
        elif 'GARDEN TERRACE' in u: m['gterr']=i
        elif 'TERRACE' in u: m.setdefault('ter',i)
        elif 'POOL' in u and 'DECORATIVE' not in u: m['pool']=i
        elif u in ('FLOOR',) : m['floor']=i
        elif 'PROPERTY TYPE' in u or 'APARTMENT TYPE' in u or u=='TYPE' or u=='ECO HOME': m['type']=i
        elif 'NOTES' in u or 'DETAILS' in u or 'INCLUDING' in u: m['note']=i
        elif u=='VILLA' and i>0: m['floor']=i
        elif 'TOTAL' in u: m['total']=i
    if 'total' not in m:
        for i,c in enumerate(h):
            if 'Usage' in c or 'USAGE' in c: m['total']=i
    return m
out=[];issues=[]
for key,(pid,ph,fn,upd) in FILES.items():
    rows=T[fn]; m=None; blk=''; idc=0
    for r in rows:
        if any('GROSS' in c.upper() for c in r):
            idc=next(i for i,c in enumerate(r) if c.strip()); m=colmap(r); m.pop('type',None) if m.get('type')==idc else None; b=r[idc].strip()
            blk=re.sub(r'(?i)^type\s*','',b).strip()
            if blk.upper() in ('VILLA','C') and key!='bah1': blk={'VILLA':'V','C':'C'}[blk.upper()] if key!='edremit' else ''
            if key=='edremit': blk=''
            continue
        if not m: continue
        if idc>=len(r): continue
        rid=r[idc].strip()
        if not rid or len(rid)>14 or rid.startswith('*'): continue
        g=lambda k:(r[m[k]] if k in m and m[k]<len(r) else '')
        allt=' '.join(r).upper()
        st='s' if 'SOLD' in allt else ('r' if 'RESERV' in allt else None)
        price=num(g('price')) if 'price' in m else None
        unf=num(g('unf')) if 'unf' in m else None
        if price is None and unf: price=unf
        if st is None: st='a' if price else ('s' if not price else 'a')
        gross=num(g('gross'))
        if gross is None and st!='s' and not price: continue
        rid2=rid.replace('No ','').strip()
        if blk.upper()=='SEA VILLAS': uid='Sea Villa '+rid2
        elif key=='bah1' and blk=='C': uid='Eco Home '+rid2
        elif blk and not re.match(r'^[A-Z]+\d+-',rid2) : uid=f'{blk}-{rid2}'
        else: uid=rid2
        u=dict(pid=pid,ph=ph,src=key,upd=upd,id=uid,blk=blk,rooms=g('type').strip(),floor=g('floor').strip().title(),
               gross=gross,ter=num(g('ter')),roof=num(g('roof')),pool=num(g('pool')),garden=num(g('garden')) or num(g('gterr')),
               total=num(g('total')),price=price if st!='s' else None,unf=unf if st!='s' and unf and unf!=price else None,st=st,note=g('note').strip())
        out.append(u)
json.dump(out,open('/home/user/ccbuild/units_raw.json','w'),ensure_ascii=False,indent=0)
from collections import Counter
c=Counter((u['src'],u['st']) for u in out)
for k in FILES: print(k, {s:c[(k,s)] for s in 'asr'})
