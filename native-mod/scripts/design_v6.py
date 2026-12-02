#!/usr/bin/env python3
"""Spacious slate presentation; frozen original semantics, explicit input reflow."""
import runpy,pathlib,json,math,random,re
from PIL import Image,ImageDraw
MOD=pathlib.Path(__file__).resolve().parents[1];v=runpy.run_path(str(MOD/'scripts/design_v5.py'))
m=v['m'];OUT=v['OUT'];DS=v['DS'];ART=v['ART'];ready=m['pages'][0];w=ready['widgets'];orig=[a for a in w if not a.get('id','').startswith('wild_')]
baseline=json.loads((MOD.parent/'app/src/main/assets/original/dualscreen/manifest.json').read_text());base=baseline['pages'][0]['widgets']
quest_text_map=next(a['text_map'] for p in baseline['pages'] for a in p['widgets'] if a.get('text_bind')=='botw.quest.item.{i}.name')
canvas,line,poly,diamond,save,title=[v[k] for k in ['canvas','line','poly','diamond','save','title']];S=v['S']
BLUE=(0,150,255,255);PALE=(231,229,207,255);COPPER=(147,124,89,255)
def img(key,r,src,**kw):return dict(type='image',id='wild_'+key,rect=r,src=src,**kw)
def lab(key,r,text=None,bind=None,scale=2,**kw):
 a=dict(type='label',id='wild_'+key,rect=r,text_scale=scale,color='#FFBBD0D2',align='center',italic=False,slant_deg=0,fit_text=True,max_lines=1)
 if text is not None:a['text']=text
 if bind:a['bind_text']=bind
 a.update(kw);return a
def hud(a):a['need_bind']='wild.home.show';return a
def gate(name,expr):m['derived'].append({'name':name,'expr':expr});return name
# Deterministic decoration: spiral contours and actual angular letter forms
# drawn from the user's Sheikah alphabet references, not per-frame random noise.
def glyph(d,x,y,size,which,color):
 paths=[[(6,0),(0,6),(0,23),(6,29),(25,29),(25,7),(10,7),(10,20),(18,20),(18,14)],[(0,0),(0,8),(7,8),(12,3),(12,0)],[(0,14),(7,14),(12,19),(7,24),(0,24)],[(0,0),(22,0),(28,6),(28,28),(7,28),(7,9),(18,9),(18,20),(13,20)],[(0,0),(0,9),(7,16),(0,23),(0,30)],[(0,3),(10,3),(16,10),(10,17),(0,17),(0,28),(23,28)]]
 p=paths[which%len(paths)];line(d,[(x+u*size/30,y+vv*size/30) for u,vv in p],color,max(1,size*.13))
 if which%len(paths)==1:line(d,[(x+size*.63,y),(x+size*.63,y+size*.28),(x+size,y+size*.28)],color,max(1,size*.13));line(d,[(x,y+size*.65),(x+size*.7,y+size*.65),(x+size,y+size)],color,max(1,size*.13))
def pattern(d,ww,hh,brown=False):
 c=(68,53,43,255) if brown else (11,43,66,255)
 for row in range(-1,hh//100+2):
  for col in range(-1,ww//110+2):
   cx=col*110+55+(row%2)*50+math.sin(col*4+row)*9;cy=row*100+45+math.cos(col+row*3)*12
   for ring in range(5):
    pts=[]
    for n in range(94):
     t=n/93*math.pi*3.3;r=4+t*2.5+ring*5.8;pts.append((cx+math.cos(t)*r*(1+.08*math.sin(t*3+col)),cy+math.sin(t)*r*(.7+.12*math.sin(row+col))))
    line(d,pts,c,.65)
def panel(ww,hh,name,brown=False):
 im=canvas(ww,hh);d=ImageDraw.Draw(im);poly(d,[(13,1),(ww-13,1),(ww-1,13),(ww-1,hh-13),(ww-13,hh-1),(13,hh-1),(1,hh-13),(1,13)],(29,25,23,255) if brown else (5,21,39,255))
 pattern(d,ww,hh,brown)
 line(d,[(14,2),(ww-14,2),(ww-2,14),(ww-2,hh-14),(ww-14,hh-2),(14,hh-2),(2,hh-14),(2,14),(14,2)],COPPER if brown else (101,139,155,255))
 for x,sx in [(9,1),(ww-9,-1)]:
  for y,sy in [(9,1),(hh-9,-1)]:line(d,[(x,y+sy*17),(x,y),(x+sx*17,y)],(128,160,164,255),1.3)
 return save(im,name)
im=canvas(1240,1080);d=ImageDraw.Draw(im);d.rectangle((0,0,1240*S,1080*S),fill=(3,14,30,255));pattern(d,1240,1080)
for x in [7,1211]:
 for j in range(13):glyph(d,x,34+j*82,16,j,(54,71,76,255))
bg=save(im,'slate_contour_background');orig[1]['src']=bg
for page in m['pages'][1:]:
 for a in page['widgets']:
  if a.get('src')=='file:wild/slate_background.png':a['src']=bg
# Content-shaped header: title shoulders descend diagonally into three metrics.
im=canvas(800,156);d=ImageDraw.Draw(im)
poly(d,[(66,0),(734,0),(764,30),(764,68),(800,104),(800,130),(774,156),(26,156),(0,130),(0,104),(36,68),(36,30)],(5,20,37,253))
pattern(d,800,156)
line(d,[(66,1),(36,31),(36,68),(1,104),(1,130),(26,155),(774,155),(799,130),(799,104),(764,68),(764,31),(734,1)],(123,149,152,255),1.2)
line(d,[(66,5),(120,5)],COPPER,2);line(d,[(680,5),(734,5)],COPPER,2)
for x in [300,500]:line(d,[(x,97),(x,137)],(30,67,90,255))
for x in [75,706]:
 for j in range(3):glyph(d,x+j*10,87,7,j,(42,83,108,255))
header=save(im,'wrapped_header')
for a in w:
 if a.get('id')=='wild_header_v4':a.update(src=header,rect=[220,0,800,156])
 if a.get('id')=='wild_swap_bridge':a['rect']=[1121,859,22,28]
 if a.get('id') in ['wild_north_arrow','wild_north_letter','wild_rune_current_name','wild_secondary_swipe','wild_arrow_quantity']:a['need_bind']='wild.never'
 if a.get('id') in ['wild_fps_v4','wild_time_value','wild_hours_value']:a['rect'][1]=115
 if a.get('id') in ['wild_fps_caption','wild_time_caption','wild_hours_caption_v4']:a['rect'][1]=94
 if a.get('id')=='wild_subtitle':a['rect'][1]=67
# Original left quest pager now follows its horizontal presentation; all swipe
# commands/thresholds/context guards stay byte-for-byte original.
for i in [163,169]:orig[i]['rect']=[236,174,768,118]
qshow=gate('wild.quest.band','wild.home.show == 1 && botw.ready.left.page != 2')
gate('wild.quest.right.name','botw.ready.left.page == 1 ? botw.ready.quest.name : wild.quest.active.name')
gate('wild.quest.right.valid','botw.ready.left.page == 1 ? botw.ready.quest.valid : wild.quest.active.valid')
gate('wild.quest.distance.x','botw.ready.left.page == 0 ? 588 : 984')
orig[161].update(rect=[0,296,170,0],x_bind='wild.quest.distance.x',text_scale=2,align='right',color='#FF8CBAD3')
for i in [60,67,159,160,162]:orig[i]['need_bind']='wild.never'
for i in range(200,208):orig[i]['need_bind']='wild.never'
# Player status replaces the former vertical quest canvas. Original quest data
# and interactions remain reachable in the two wide cards and original pages.
orig[59].update(src=panel(184,468,'vitality_panel',True),tint='#FFFFFFFF')
for i in [64,65,66]:orig[i]['y_bind']='wild.hud.currency_y'
orig[64]['rect']=[40,0,28,28]
for i in [65,66]:orig[i].update(rect=[124,3,120,0],text_scale=3,text_min_scale=2,wrap_width=120,italic=False,slant_deg=0,align='center')
# Move the full original Champions page into the horizontal band, preserving its
# native ownership/charge/timer logic and every original visibility gate.
orig[166].update(type='image',rect=[502,178,236,30],src=title('Champions','champion_band_heading',236,30,24))
for a in orig:
 match=re.match(r'champion26_\d+_(\d+)_(.+)',a.get('id',''))
 if not match:continue
 slot=int(match[1]);part=match[2];x=256+slot*184
 if part.startswith('glow'):a['rect']=[x-3,207,64,64]
 elif part=='icon':a['rect']=[x+4,214,50,50]
 elif part in ['count','state']:a.update(rect=[x+136,230,82,0],text_scale=3,align='right')
 elif part=='separator':a['rect']=[x+166,211,1,61]
# Add quest-band art immediately below original cards/modals in the same layer.
insert_at=w.index(orig[60]);band=[]
for k,(x,width,caption) in enumerate([(236,368,'Main Quest'),(616,388,'Active Quest')]):
 key='main' if k==0 else 'active';p=panel(width,112,'quest_'+key,True)
 band.extend([img('quest_panel_'+key,[x,178,width,112],p,need_bind=qshow),img('quest_heading_'+key,[x+46,188,width-64,27],title(caption,'quest_head_'+key,width-64,27,23),need_bind=qshow),img('quest_icon_'+key,[x+18,190,24,24],base[67]['src'],tint='#FF8ACFFF',need_bind=qshow)])
 need=gate('wild.quest.'+key+'.show','wild.quest.band == 1 && '+('wild.quest.right.valid' if k else 'wild.quest.main.valid')+' == 1')
 band.append(dict(type='label',id='wild_quest_name_'+key,rect=[x+width//2,229,width-36,48],text_bind='wild.quest.right.name' if k else 'wild.quest.main.name',text_map=quest_text_map,text='',text_scale=3,text_min_scale=2,align='center',wrap_width=width-36,fit_text=True,text_center_h=48,max_lines=2,line_gap=3,color='#FFF1E8CA',italic=True,slant_deg=7,need_bind=need))
 band.append(lab('quest_empty_'+key,[x+width//2,242,width-36,0],'No active main quest' if k==0 else 'No quest tracked',need_bind=qshow,hide_bind='wild.quest.right.valid' if k else 'wild.quest.main.valid',keep_min=0,keep_max=0))
for a in band:
 if a.get('id')=='wild_quest_heading_active':
  a.pop('src',None);a.update(bind='botw.ready.left.page',src_names=[title('Active Quest','quest_head_active',324,27,23),title('Side Quest','quest_head_side',324,27,23),title('Active Quest','quest_head_unused',324,27,23)])
 if a.get('id')=='wild_quest_empty_active':
  a.pop('text',None);a.update(text_bind='botw.ready.left.page',text_map={'0':'No quest tracked','1':'No active side quest','2':''})
w[insert_at:insert_at]=band
w.append(hud(img('vitality_heading',[32,245,152,28],title('Vitality','vitality_heading',152,28,24))))
# Heart rows and stamina/rupees adapt to the observed heart capacity. No overlap
# even with 30 base + 30 temporary hearts; no arbitrary gameplay values change.
for a in w:
 ident=a.get('id','')
 if re.fullmatch(r'wild_heart_\d+',ident):
  n=int(ident.split('_')[-1]);a['rect']=[34+(n%6)*25,286+(n//6)*24,20,20]
 if ident.startswith('wild_wheel_'):a.update(rect=[52,0,112,112],y_bind='wild.hud.stamina_y')
for derived in m['derived']:
 if re.fullmatch(r'wild.wheel.\d',derived['name']):
  ring=derived['name'][-1];derived['expr']=f'wild.home.show == 1 && wild.health.valid == 1 && wild.stamina.{ring}.shown == 1'
for ring in range(3):
 for step in range(201):
  im=canvas(112,112);d=ImageDraw.Draw(im);r=50-ring*13
  if step:d.arc(((56-r)*S,(56-r)*S,(56+r)*S,(56+r)*S),-90,-90+360*step/200,fill='white',width=8*S)
  save(im,f'wheel_{ring}_{step}')
w.append(hud(lab('stamina_caption',[108,0,150,0],'STAMINA',y_bind='wild.hud.stamina_label_y',color='#FFB6CDA1')))
# Decorative alphabet in the lower status plate; deliberately subdued.
im=canvas(136,40);d=ImageDraw.Draw(im)
for j in range(6):glyph(d,4+j*22,10,14,j,(86,78,63,255))
w.append(hud(img('vitality_engraving',[40,634,136,40],save(im,'vitality_engraving'))))
# Always-visible Champion shortcuts/status remain below the vitality plate.
for a in w:
 match=re.fullmatch(r'wild_champion_(\d)',a.get('id',''))
 if match:a['rect']=[26+int(match[1])*44,710,32,32]
 match=re.fullmatch(r'wild_champion_state_(\d)',a.get('id',''))
 if match:a.update(rect=[42+int(match[1])*44,746,40,0],text_scale=2)
# Restore native sensor artwork and its original pulse palette without the
# oversized generic circular plates. Temperature keeps the game's dial/cursor.
for i in [77,78,149,150]:orig[i]['need_bind']='wild.never'
for i in [79,80,81,82,84,85,86]:orig[i]['rect']=[16 if i==80 else 26,776,68,68]
orig[83].update(rect=[60,843,84,0],text_scale=2,text_min_scale=1,wrap_width=84,fit_text=True)
for i in [137,138,139]+list(range(151,158)):
 r=orig[i]['rect'];orig[i]['rect']=[round(r[0]-784),round(r[1]-20),r[2],r[3]]
orig[158]['rect']=[112,760,88,104]
for i in [76,140]:orig[i].update(rect=[156,843,84,0],text_scale=2,text_min_scale=2,wrap_width=84,fit_text=True)
# Backing belongs under all original sensor/temperature glyphs.
at=w.index(orig[64]);w[at:at]=[hud(img('sensor_well',[16,760,88,104],panel(88,104,'sensor_well'))),hud(img('temperature_well',[112,760,88,104],panel(88,104,'temperature_well')))]
# Rune targets are 88 x 96, nearly twice the previous touch area. No name row.
for a in w:
 ident=a.get('id','')
 if ident=='wild_rune_back':a.update(type='image',rect=[232,810,776,104],src=panel(776,104,'rune_deck'));a.pop('bg',None);a.pop('color',None)
 for prefix_key,offset in [('wild_rune_slot_',0),('wild_rune_slot_selected_',0),('wild_rune_lock_',0),('wild_rune_hit_',0)]:
  suffix=ident.removeprefix(prefix_key)
  if ident.startswith(prefix_key) and suffix.isdigit():
   i=int(suffix);x=240+i*96
   if prefix_key=='wild_rune_lock_':a['rect']=[x+66,824,14,16]
   elif prefix_key=='wild_rune_hit_':a['rect']=[x,814,88,96]
   else:a['rect']=[x,818,88,88]
 if re.fullmatch(r'wild_rune_\d',ident):i=int(ident[-1]);a['rect']=[252+i*96,830,64,64]
# Put place names above the rune deck, away from the sensor, temperature and tabs.
for i in [87,164,165]:orig[i].update(rect=[620,781,700,0],text_scale=3,text_min_scale=2,wrap_width=700)
# Clean footer stats: native inventory icon plus a single aligned value, no box
# over another box, no text fighting the condition gauge or an item icon.
for a in w:
 ident=a.get('id','')
 if ident.startswith('wild_stat_') and a.get('type')=='rect':a['need_bind']='wild.never'
 if ident.startswith('wild_dur_percent_') or ident=='wild_secondary_swipe':a['need_bind']='wild.never'
 if ident.startswith('wild_stat_icon_'):
  key=ident.removeprefix('wild_stat_icon_');a['rect']={'shield':[48,148,24,24],'bow':[1072,148,24,24],'main':[1072,1010,24,24],'secondary':[1072,812,24,24]}[key]
for i in [190,191,192,193,196]:
 x=130 if i==190 else 1154;y=149 if i in [190,191] else 1009 if i in [192,193] else 811
 orig[i].update(rect=[x,y,80,0],text_scale=3,fit_text=True,text_min_scale=2,color='#FFF4F0DC',align='center')
orig[90]['rect']=[1088,252,88,88];orig[91]['rect']=[1088,252,88,88]
orig[92].update(type='label',rect=[1132,350,140,0],bind_text='wild.arrow.quantity',text_scale=4,align='center',text_min_scale=3,fit_text=True);orig[92].pop('bind',None)
# A single two-way glyph bridges the main/secondary wells, rather than a word.
orig[197]['need_bind']='wild.never'
im=canvas(32,42);d=ImageDraw.Draw(im)
line(d,[(10,34),(10,7)],PALE,2);poly(d,[(4,13),(10,5),(16,13)],PALE)
line(d,[(23,7),(23,34)],PALE,2);poly(d,[(17,28),(23,36),(29,28)],PALE)
w.append(hud(img('swap_bridge',[1116,853,32,42],save(im,'swap_bridge'))))
# Exactly three destinations, now Map / Inventory / Quest, with small symbols.
nav=[(215,216,217,244,'Map','EXPLORE','map'),(212,213,214,500,'Inventory','EQUIPMENT','bag'),(218,219,220,756,'Quest','JOURNAL','quest')]
for fill,caption,hit,x,text,hint,kind in nav:
 orig[fill].update(rect=[x,930,240,88],src=panel(240,88,'tab6_'+kind,True));orig[caption].update(rect=[x+52,945,174,34],src=title(text,'tab6_title_'+kind,174,34,28));orig[hit]['rect']=[x,930,240,88]
 im=canvas(32,32);d=ImageDraw.Draw(im)
 if kind=='map':
  line(d,[(2,7),(10,3),(22,7),(30,3),(30,25),(22,29),(10,25),(2,29),(2,7)],PALE,1.4);line(d,[(10,3),(10,25)],PALE);line(d,[(22,7),(22,29)],PALE)
 elif kind=='bag':
  line(d,[(5,10),(9,5),(23,5),(27,10),(27,28),(5,28),(5,10)],PALE,1.4);line(d,[(11,5),(11,2),(21,2),(21,5)],PALE);line(d,[(5,17),(27,17)],PALE)
 else:
  line(d,[(8,3),(28,3),(28,26),(23,30),(4,30),(4,25),(23,25),(23,3)],PALE,1.4);line(d,[(9,10),(18,10)],PALE);line(d,[(9,16),(18,16)],PALE)
 w.append(hud(img('nav_icon_'+kind,[x+16,948,32,32],save(im,'nav_icon_'+kind))))
 for a in w:
  if a.get('id')=='wild_tab_hint_'+str({'map':620,'bag':366,'quest':874}[kind]):a.update(rect=[x+138,990,190,0],text=hint)
# Genuine game button glyphs where available, native-style silhouettes for the
# remaining directions/right shoulders. Flat feedback strip beneath the tabs.
for a in w:
 if a.get('id','').startswith(('wild_flat_input','wild_key_')):a['need_bind']='wild.never'
w.append(hud(img('controller_strip',[220,1028,800,50],panel(800,50,'controller_strip'))))
keys=['L3','LS','Up','Down','Left','Right','L','ZL','Minus','Plus','ZR','R','X','Y','A','B','RS','R3']
common='romfs:/Pack/Bootup.pack#Layout/Common.sblarc#timg/__Combined.bntx#'
for i,key in enumerate(keys):
 x=234+i*43;native=key if key in ['A','B','X','Y','L','ZL'] else 'LSt' if key=='LS' else None
 # A brighter blue disc and cream glyph make pressed state obvious without a
 # controller diagram or scattered key clusters.
 im=canvas(40,40);d=ImageDraw.Draw(im);d.ellipse((1*S,1*S,39*S,39*S),fill=(0,92,162,255),outline=(86,197,255,255),width=2*S);press=save(im,'pressed_'+key)
 w.append(hud(img('press_glow_'+key,[x,1033,40,40],press,hide_bind='wild.input.'+key,keep_min=1,keep_max=1)))
 if native:w.append(hud(img('native_button_'+key,[x+3,1036,34,34],common+'Nt_KeyTex'+native+'_00^d',tint_bind='wild.input.'+key,tint_colors=['#FFBBC8C5','#FFFFFFFF'])))
 else:
  im=canvas(36,36);d=ImageDraw.Draw(im)
  if key in ['Up','Down','Left','Right']:
   poly(d,[(13,3),(23,3),(23,13),(33,13),(33,23),(23,23),(23,33),(13,33),(13,23),(3,23),(3,13),(13,13)],(32,53,70,255))
   arm={'Up':[(13,3),(23,3),(23,13),(13,13)],'Down':[(13,23),(23,23),(23,33),(13,33)],'Left':[(3,13),(13,13),(13,23),(3,23)],'Right':[(23,13),(33,13),(33,23),(23,23)]}[key];poly(d,arm,PALE)
  elif key in ['Minus','Plus']:
   d.ellipse((3*S,3*S,33*S,33*S),outline=PALE,width=S);line(d,[(10,18),(26,18)],PALE,2)
   if key=='Plus':line(d,[(18,10),(18,26)],PALE,2)
  elif key in ['L3','RS','R3']:
   d.ellipse((4*S,4*S,32*S,32*S),outline=PALE,width=2*S);line(d,[(12,29),(12,33),(24,33),(24,29)],PALE)
  else:poly(d,[(4,8),(25,5),(33,12),(30,27),(4,27)],None,PALE)
  if key in ['L3','R3']:poly(d,[(12,0),(18,5),(24,0)],PALE)
  art=save(im,'button6_'+key);w.append(hud(img('button_silhouette_'+key,[x+2,1035,36,36],art)))
  if key not in ['Up','Down','Left','Right','Minus','Plus']:w.append(hud(lab('button_letter_'+key,[x+20,1045,32,0],'L' if key=='L3' else 'R' if key in ['RS','R3'] else key,scale=2,color='#FFF3EDDA')))
# Blue in the native UI is 0x0096FF; reserve warm copper for inactive frames.
im=canvas(60,60);d=ImageDraw.Draw(im);poly(d,[(1,1),(59,1),(59,59),(1,59)],(0,115,215,255),BLUE)
for inset in [2,5]:
 line(d,[(inset,16),(inset,inset),(16,inset)],(190,233,255,255),1.2)
 line(d,[(44,60-inset),(60-inset,60-inset),(60-inset,44)],(190,233,255,255),1.2)
save(im,'rune_slot_selected')
for a in w:
 if a.get('color') in ['#FF61D0E4','#FF55D9F0','#FF32C5FF']:a['color']='#FF64C6FF'
 if a.get('id')=='wild_caption_weapon':a['src']=title('Equipped','caption_equipped_blue',148,27,23,color=(100,198,255,255))
# Compact page-position accents retain discoverability of the original quest /
# Champion up-down pager after its horizontal reflow.
for i,(x,width) in enumerate([(252,336),(632,356),(552,136)]):
 w.append(hud(dict(type='rect',id='wild_quest_pager_mark_'+str(i),rect=[x,286,width,2],bg='#FF0096FF',color='#00000000',hide_bind='botw.ready.left.page',keep_min=i,keep_max=i)))
# New display outputs only; backend, HUD-restore policy and game-thread actions
# remain unchanged. No game image/font data is copied into this package.
m['module_outputs']+=['wild.hud.currency_y','wild.hud.stamina_y','wild.hud.stamina_label_y','wild.arrow.quantity','wild.quest.main.name','wild.quest.main.valid','wild.quest.active.name','wild.quest.active.valid']
m['wild_visual_revision']='spacious-slate-1';ready['widgets']=w
(DS/'manifest.json').write_text(json.dumps(m,separators=(',',':'),ensure_ascii=False)+'\n')
p=json.loads((OUT/'package.json').read_text());p['version']='0.3.3-ui.1';(OUT/'package.json').write_text(json.dumps(p,indent=2)+'\n')
(OUT/'WILD_ASSETS.json').write_text(json.dumps({'presentation':'Spacious Sheikah slate / 0.3.3-ui.1','generatedArt':'Code-native blue/brown spiral contours, decorative angular glyph paths inspired by user reference images, diagonal header, 88px rune cells, nav symbols and pressed-state glows','headingFont':{'name':'Hylia Serif Beta 0.009','creator':'Omni Jacala / Artsy Omni','notice':'HYLIA-SERIF-NOTICE.txt'},'runtimeGameArt':'Original game-resolved UI font, A/B/X/Y/L/ZL/L-stick button textures, rune/gear/sensor/temperature icons and all original MSBT lookup tables','gameHUD':'Always native; original helper suppression remains opted out'},indent=2)+'\n')
print('Spacious slate: horizontal quests, 88px runes, adaptive vitality, native button strip, sensor/temp artwork and Map/Inventory/Quest order.')
