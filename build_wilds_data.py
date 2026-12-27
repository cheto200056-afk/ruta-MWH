import json,pathlib,collections
D=pathlib.Path(__file__).parent
def load(n):return json.loads((D/(n+'.json')).read_text())
def label(obj,key='names'):
 d=obj.get(key) or {};return d.get('es-419') or d.get('es') or d.get('en') or ''
def en(obj,key='names'):return (obj.get(key) or {}).get('en') or ''
def named(x,key='names'):return [label(x,key),en(x,key), (x.get(key) or {}).get('es','')]
def mat(d):return [[int(k),v] for k,v in (d or {}).items() if v>0]
def idmap(x):return [[int(k),v] for k,v in (x or {}).items() if v>0]
items={str(x['game_id']):[*named(x),x.get('kind'),x.get('rarity'),x.get('recipes',[])] for x in load('Item') if label(x)}
skills={str(x['game_id']):[*named(x),x.get('kind'),max((r.get('level',0) for r in x.get('ranks',[])),default=0)] for x in load('Skill') if label(x)}
series={str(x['game_id']):named(x) for x in load('WeaponSeries')}
weapons=[]
for wfile in ['GreatSword','LongSword','SwordShield','DualBlades','Hammer','HuntingHorn','Lance','Gunlance','SwitchAxe','ChargeBlade','InsectGlaive','LightBowgun','HeavyBowgun','Bow']:
 for x in load(wfile):
  if not label(x):continue
  c=x['crafting'];t=x['kind'];v=lambda i:f'{t}:{i}' if i is not None else None
  weapons.append({'id':v(x['game_id']),'n':named(x),'t':t,'r':x['rarity'],'a':x['attack_raw'],'aff':x.get('affinity'),'def':x.get('defense'),'slots':x.get('slots',[]),'sk':idmap(x.get('skills')),'sh':x.get('sharpness'),'sp':x.get('specials',[]),'series':x.get('series_id'),'m':mat(c.get('inputs')),'z':c.get('zenny_cost'),'prev':v(c['previous_id']),'branch':[v(i) for i in c['branches']],'shortcut':c.get('is_shortcut'), 'row':c.get('row'),'col':c.get('column')})
armor=[]
for x in load('Armor'):
 for p in x['pieces']:
  if not label(p):continue
  c=p.get('crafting') or {}
  armor.append({'id':f"a:{x['game_id']}:{p['kind']}",'n':named(p),'t':p['kind'],'r':x['rarity'],'rank':'high' if x['rarity']>=5 else 'low','set':x['game_id'],'setn':named(x),'setbonus':x.get('set_bonus_id'),'groupbonus':x.get('group_bonus_id'),'def':p['defense'],'res':p['resistances'],'slots':p.get('slots',[]),'sk':idmap(p.get('skills')),'m':mat(c.get('inputs')),'z':c.get('price')})
charms=[]
for x in load('Amulet'):
 for i,p in enumerate(x['ranks']):
  if not label(p):continue
  charms.append({'id':f"c:{x['game_id']}:{i}",'n':named(p),'r':p.get('rarity'),'level':p.get('level'),'sk':idmap(p.get('skills')),'m':mat((p.get('recipe') or {}).get('inputs')),'z':p.get('price'),'prev':f"c:{x['game_id']}:{i-1}" if i else None,'random':x.get('is_random')})
jewels=[{'id':str(x['game_id']),'n':named(x),'r':x.get('rarity'),'level':x.get('level'),'t':x.get('allowed_on'),'sk':idmap(x.get('skills'))} for x in load('Accessory') if label(x)]
monsters=[]
for x in load('Monsters'):
 if not label(x):continue
 monsters.append({'id':str(x['game_id']),'n':named(x),'t':x['kind'],'species':x.get('species'),'loc':x.get('locations',[]),'weak':x.get('weaknesses',[]),'res':x.get('resistances',[]),'parts':[[p.get('part'),p.get('multipliers'),p.get('kinsect_essence')] for p in x.get('parts',[])],'rw':[[y.get('item_id'),y.get('rank'),y.get('kind'),y.get('amount'),y.get('chance'),y.get('part')] for y in x.get('rewards',[]) if y.get('item_id') is not None],'variants':x.get('variants',[])})
missions=[]
for x in load('Missions'):
 if not label(x,'titles'):continue
 o=x.get('objective') or {};req=o.get('requirements') or {};target=o.get('target') or {};r=x.get('rewards') or {}
 missions.append({'id':str(x['game_id']),'n':named(x,'titles'),'t':x['kind'],'star':x.get('level'),'chapter':x.get('chapter'),'sort':x.get('sort'),'hr':req.get('hunter_rank'),'obj':o.get('kind'),'loc':o.get('location'),'mon':[v.get('monster_id') for v in target.get('values',[]) if isinstance(v,dict) and v.get('monster_id') is not None],'rw':[[y.get('item_id'),y.get('amount'),y.get('chance')] for y in r.get('items',[]) if y.get('item_id') is not None],'z':r.get('zenny'),'time':x.get('time_limit_minutes')})
stage=[{'id':str(x['game_id']),'n':named(x),'areas':x.get('areas'),'camps':[[*named(c),c.get('area'),c.get('floor'),c.get('risk')] for c in x.get('camps',[])]} for x in load('Stage') if label(x)]
parts={x['part']:label(x) for x in load('PartNames') if x.get('part') and label(x)}
commit=json.loads((D/'commit.json').read_text())
out={'meta':{'date':commit['commit']['committer']['date'][:10],'sha':commit['sha']},'items':items,'skills':skills,'series':series,'weapons':weapons,'armor':armor,'charms':charms,'jewels':jewels,'monsters':monsters,'missions':missions,'stage':stage,'parts':parts}
(D/'wilds-data.js').write_text('const WD='+json.dumps(out,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+';\n')
print({k:len(v) for k,v in out.items() if isinstance(v,(dict,list))})
# Report unresolved IDs rather than silently invent details.
allrecipe=[p for x in weapons+armor+charms for p in x.get('m',[])]
print('missing recipe item IDs',sorted({i for i,q in allrecipe if str(i) not in items}))
print('duplicate weapon IDs',len(weapons)-len(set(x['id'] for x in weapons)))
