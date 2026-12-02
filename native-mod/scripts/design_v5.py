#!/usr/bin/env python3
"""Companion-alongside-game batch; retains original weapons, swipes and actions."""
import runpy,pathlib,json,math
from PIL import Image,ImageDraw
MOD=pathlib.Path(__file__).resolve().parents[1]
v=runpy.run_path(str(MOD/'scripts/design_v4.py'))
m=v['m'];OUT=v['OUT'];DS=v['DS'];ART=v['ART'];ready=m['pages'][0]
canvas,line,poly,diamond,save,title,surface=[v[k] for k in ['canvas','line','poly','diamond','save','title','surface']]
S=v['S'];GOLD=v['GOLD'];CYAN=v['CYAN'];PALE=v['PALE']
w=ready['widgets'];orig=[x for x in w if not x.get('id','').startswith('wild_')]
def img(key,r,src,**kw):return dict(type='image',id='wild_'+key,rect=r,src=src,**kw)
def label(key,r,text=None,bind=None,scale=2,**kw):
 a=dict(type='label',id='wild_'+key,rect=r,text_scale=scale,color='#FFABC2C1',align='center',italic=False,slant_deg=0,fit_text=True,max_lines=1)
 if text is not None:a['text']=text
 if bind:a['bind_text']=bind
 a.update(kw);return a
def hud(a):a['need_bind']='wild.home.show';return a
def gate(name,expr):m['derived'].append({'name':name,'expr':expr});return name
# Explicit user removal: only the old lower-left rune well and its hit target.
# The original action remains defined; native controller rune picker and all
# eight guarded persistent shortcuts, including Master Cycle Zero, remain.
for i in range(117,123):orig[i]['need_bind']='wild.never'
w[:]=[a for a in w if a.get('id')!='wild_caption_rune']
# Move the two noninteractive progress readouts into the vacated corner.
for i in [180,181,185,186]:orig[i]['need_bind']='wild.never'
orig[182]['rect']=[32,928,36,36];orig[187]['rect']=[32,995,36,36]
for i in [183,184]:orig[i].update(rect=[136,948,0,0],text_scale=3)
for i in [188,189]:orig[i].update(rect=[132,1013,116,0],text_scale=3,text_min_scale=3,wrap_width=116,fit_text=True)
# Place backing before the original progress icons/readouts, not over them.
index=w.index(orig[180]);w.insert(index,img('progress_panel',[16,872,184,192],surface(184,192,'progress_panel')))
w.extend([hud(img('progress_heading',[34,884,148,28],title('Progress','progress_heading',148,28,22))),hud(label('orb_caption',[82,925,114,0],'SPIRIT ORBS',align='left')),hud(label('shrine_caption',[82,988,114,0],'SHRINES',align='left'))])
# Center header no longer has cutouts for large clipped counters.
im=canvas(800,146);d=ImageDraw.Draw(im)
poly(d,[(0,0),(800,0),(800,132),(786,145),(14,145),(0,132)],(10,25,31,250))
line(d,[(0,132),(14,145),(786,145),(800,132)],GOLD,1.2)
for x in [311,490]:line(d,[(x,91),(x,127)],(46,79,86,255))
for x,sx in [(22,1),(778,-1)]:line(d,[(x,16),(x+sx*90,16),(x+sx*108,34),(x+sx*138,34)],(83,116,121,255))
header=save(im,'header_companion')
for a in w:
 if a.get('id')=='wild_header_v4':a['src']=header
 if a.get('id')=='wild_subtitle':a['text']='Breath of the Wild Companion'
# Static north is truly north-up. The cone's local-game angle is converted by
# the adapter, so rotating the camera or changing native minimap options works.
for i in [177,178,179]:orig[i]['need_bind']='wild.never'
im=canvas(44,58);d=ImageDraw.Draw(im)
line(d,[(22,22),(22,53)],(68,108,119,255));poly(d,[(22,22),(14,39),(22,35),(30,39)],PALE)
north=save(im,'north_arrow');w.extend([hud(img('north_arrow',[962,166,44,58],north)),hud(img('north_letter',[969,166,30,24],title('N','north_letter',30,24,21)))])
# Soft local FOV sector; position stays exactly at the map/player center.
im=canvas(400,400);px=im.load()
for yy in range(12*S,201*S):
 for xx in range(8*S,392*S):
  dx=xx/S-200;dy=200-yy/S;r=math.hypot(dx,dy)
  if r<190 and dy>0 and abs(math.atan2(dx,dy))<math.radians(32):
   alpha=round(92*max(0,1-r/190)**.7*min(1,r/14));px[xx,yy]=(255,255,255,alpha)
cone=save(im,'north_camera_cone')
orig[194].update(src=cone,rect=[420,264,400,400],pivot=[200,200],rotate_bind='wild.map.cone',tint='#D0E7F5C8',need_bind=gate('wild.cone.show','wild.map.cone.valid == 1 && botw.card.active != 1'))
# Align equipped and empty shield art in the same well (the old empty glyph
# overlapped the heading). Reuse the original exact equipment validity gates.
orig[101]['rect']=[72,66,72,72];orig[102]['rect']=[72,66,72,72]
orig[110]['rect']=[1096,66,72,72];orig[111]['rect']=[1096,66,72,72]
for i in [190,191]:orig[i].update(rect=[120 if i==190 else 1144,146,0,0],text_scale=4,color='#FFF4EFDA',outline_px=0)
orig[92].update(rect=[1146,351,0,0],text_scale=4,color='#FFF4EFDA',outline_px=0)
w.append(hud(label('arrow_quantity',[1107,354,0,0],'×',scale=3,color='#FFF4EFDA')))
# Main weapon: brighter blue inlay and an EQUIPPED caption. Secondary: muted
# bronze, a quieter stat size and a visible swipe cue; neither hitbox moves.
primary=surface(184,192,'primary_equipped','equipment')
# Render the active edge as geometry inside the original frame.
im=Image.open(ART/'primary_equipped.png').convert('RGBA').resize((184*S,192*S),Image.Resampling.LANCZOS);d=ImageDraw.Draw(im)
line(d,[(3,28),(3,164)],CYAN,2);line(d,[(24,42),(160,42)],CYAN);primary=save(im,'primary_equipped')
orig[123]['src']=primary
for a in w:
 if a.get('id')=='wild_caption_weapon':a['src']=title('Equipped','caption_equipped',148,27,23,color=CYAN)
 if a.get('id')=='wild_caption_secondary':a['src']=title('Secondary','caption_secondary',140,27,19,color=(180,173,146,255))
for i in [192,193]:orig[i].update(rect=[1144,1007,0,0],text_scale=4,color='#FFF5F0DC',outline_px=0)
orig[196].update(rect=[1144,801,0,0],text_scale=3,color='#FFC4C4AE')
orig[197]['rect']=[1188,748,20,26]
orig[132].update(rect=[1105,1033,100,0],text_scale=2,color='#FFFA846B',fit_text=True)
# Inventory-style stat badges: attack/shield glyph + value, separate from quantity.
stat_icon='romfs:/Pack/Bootup.pack#Layout/Common.sblarc#timg/__Combined.bntx#Nt_PauseIconAttack_00^t'
shield_icon='romfs:/Pack/Bootup.pack#Layout/Common.sblarc#timg/__Combined.bntx#Nt_PauseIconL_02^s'
for key,x,y,valid,kind in [('shield',70,143,'botw.ready.shield.valid',shield_icon),('bow',1094,143,'botw.ready.bow.valid',stat_icon),('main',1094,1004,'botw.ready.weapon.valid',stat_icon),('secondary',1094,795,'botw.ready.recent.weapon.valid',stat_icon)]:
 g=gate('wild.stat.'+key,'wild.home.show == 1 && '+valid+' == 1')
 value_index={'shield':190,'bow':191,'main':192,'secondary':196}[key]
 # Put backing immediately before the original readout. Original widgets stay
 # in source order, so native help/quick/modal layers still cover them.
 at=w.index(orig[value_index])
 w[at:at]=[dict(type='rect',id='wild_stat_'+key,rect=[x-5,y-3,88,34],bg='#F0101B20',color='#FF8A8970',frame=1,need_bind=g),img('stat_icon_'+key,[x,y+4,24,24],kind,tint='#FFE8E2C7',need_bind=g)]
# Thin capped condition gauges and percentage values (original observations only).
for key,bar_indices,x,y,width,valid,bind in [('shield',[104,105],32,188,152,'botw.ready.shield.valid','botw.ready.shield.durability_pct'),('bow',[113,114],1056,188,152,'botw.ready.bow.valid','botw.ready.bow.durability_pct'),('main',[129,130],1062,1050,140,'botw.ready.weapon.valid','botw.ready.weapon.durability_pct'),('secondary',[195],1064,854,136,'botw.ready.recent.weapon.valid','botw.ready.recent.weapon.durability_pct')]:
 g=gate('wild.dur.'+key,'wild.home.show == 1 && '+valid+' == 1')
 for bi in bar_indices:orig[bi].update(rect=[x,y,width,5],bg='#FF253C40')
 w.append(dict(type='value',id='wild_dur_percent_'+key,rect=[x+width,y-17,0,0],bind=bind,suffix='%',text_scale=2,align='right',color='#FFAEC0B8',need_bind=g))
 for j in range(1,5):w.append(dict(type='rect',id=f'wild_dur_tick_{key}_{j}',rect=[round(x+width*j/5),y,1,5],bg='#FF0B1B21',color='#00000000',need_bind=g))
w.append(hud(label('secondary_swipe',[1108,837,88,0],'SWIPE ↕',color='#FF879C99')))
# Persistent rune deck: individual framed slots + blue selected state, inspired
# by the user's native reference. MCZ remains id6; ownership gates stay original.
im=canvas(60,60);d=ImageDraw.Draw(im);poly(d,[(3,1),(57,1),(59,3),(59,57),(57,59),(3,59),(1,57),(1,3)],(8,23,31,245),(74,112,121,255));line(d,[(5,14),(5,5),(14,5)],(120,151,150,255));line(d,[(46,55),(55,55),(55,46)],(120,151,150,255));cell=save(im,'rune_slot')
im=canvas(60,60);d=ImageDraw.Draw(im);poly(d,[(1,1),(59,1),(59,59),(1,59)],(12,111,152,255),CYAN)
for inset in [2,5]:line(d,[(inset,16),(inset,inset),(16,inset)],(177,244,255,255),1.2);line(d,[(44,60-inset),(60-inset,60-inset),(60-inset,44)],(177,244,255,255),1.2)
selected=save(im,'rune_slot_selected')
im=canvas(12,14);d=ImageDraw.Draw(im);d.arc((3*S,0,9*S,9*S),180,360,fill=(163,176,173,255),width=2*S);poly(d,[(2,6),(10,6),(10,13),(2,13)],(136,151,149,255));lock=save(im,'rune_lock')
new=[]
for a in w:
 ident=a.get('id','')
 if ident=='wild_rune_back':a.update(rect=[358,772,524,87],bg='#DC081A26')
 if ident.startswith('wild_rune_selected_'):continue
 if ident.startswith('wild_rune_') and ident[len('wild_rune_'):].isdigit():
  i=int(ident[len('wild_rune_'):]);x=364+i*64
  new.extend([hud(img('rune_slot_'+str(i),[x,778,60,60],cell)),hud(img('rune_slot_selected_'+str(i),[x,778,60,60],selected,hide_bind=f'wild.rune.{i}.current',keep_min=1,keep_max=1))]);a['rect']=[x+10,788,40,40]
  new.append(a);new.append(hud(img('rune_lock_'+str(i),[x+44,782,12,14],lock,hide_bind=f'wild.rune.{i}.owned',keep_min=0,keep_max=0)));continue
 new.append(a)
new.append(hud(label('rune_current_name',[620,842,500,0],bind='wild.rune.name',color='#FF55D9F0')))
ready['widgets']=new
m['module_outputs']+=['wild.map.cone','wild.map.cone.valid','wild.rune.name']
m['wild_visual_revision']='companion-alongside-1'
(DS/'manifest.json').write_text(json.dumps(m,separators=(',',':'),ensure_ascii=False)+'\n')
p=json.loads((OUT/'package.json').read_text());p['version']='0.3.2-ui.1';(OUT/'package.json').write_text(json.dumps(p,indent=2)+'\n')
print('Full native HUD policy + persistent eight-rune deck, north-up FOV, relocated progress and inventory-style gear readouts.')
