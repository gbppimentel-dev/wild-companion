#!/usr/bin/env python3
"""Original-layout refinement: original thumb rails, game typography and slate art.
Run after design.py. No original input geometry or action definitions are moved.
"""
import copy,hashlib,json,pathlib,zipfile,math,struct
from PIL import Image,ImageDraw,ImageFont
ROOT=pathlib.Path(__file__).resolve().parents[2];MOD=ROOT/'native-mod';OUT=MOD/'build/package';DS=OUT/'dualscreen';ART=DS/'wild'
with zipfile.ZipFile(ROOT/'baseline/01007EF00011E000-BreathOfTheWild-1.1.0.dsmod.zip') as z:
 m=json.loads(z.read('dualscreen/manifest.json'))
 # Undo the previous presentation's generic command-bar reskin.
 for name in z.namelist():
  if name.startswith('dualscreen/assets/') and not name.endswith('/'): (OUT/name).write_bytes(z.read(name))
INK='#FFFFFCC6';BLUE='#FF32C5FF';DIM='#FF728B91';NEVER='wild.never'
def image(key,r,src,**kw):return dict(type='image',id='wild_'+key,rect=r,src=src,**kw)
def label(key,r,text=None,bind=None,scale=3,**kw):
 w=dict(type='label',id='wild_'+key,rect=r,text_scale=scale,color=INK,align='center',italic=True,slant_deg=9,text_role='menu_text',max_lines=1,fit_text=True,text_min_scale=2)
 if text is not None:w['text']=text
 if bind:w['bind_text']=bind
 w.update(kw);return w
def rect(key,r,bg='#00000000',**kw):return dict(type='rect',id='wild_'+key,rect=r,bg=bg,color='#00000000',frame=0,**kw)
def hud(w):w['need_bind']='wild.home.show';return w
for old_asset in ART.glob('*.png'):
 if not old_asset.name.startswith(('heart_','wheel_')):old_asset.unlink()
# Compatibility atlas for adapter image API clients; visible v3 text uses the
# unchanged original game font, never this legacy bitmap face.
f=ImageFont.truetype(str(MOD/'design/fonts/Rajdhani-SemiBold.ttf'),40);atlas=Image.new('RGBA',(1024,384));d=ImageDraw.Draw(atlas);records=[]
for n,cp in enumerate(range(32,127)):
 x=n%16*64;y=n//16*64;advance=max(1,round(f.getlength(chr(cp))));d.text((x,y-7),chr(cp),font=f,fill='white');records.append((cp,x,y,min(advance+2,64),48,advance))
with (ART/'typeface.raw').open('wb') as out:
 out.write(struct.pack('<5I',0x32544657,1024,384,len(records),48))
 for row in records:out.write(struct.pack('<6I',*row))
 out.write(atlas.tobytes())
# Keep small stamina textures; no large 269 MiB frame collection is decoded.
for p in (DS/'assets').glob('stamina-*.png'):
 im=Image.open(p);im.resize((256,256),Image.Resampling.LANCZOS).save(p)
for ring in range(3):
 for step in range(201):
  im=Image.new('RGBA',(256,256));d=ImageDraw.Draw(im);radius=114-ring*29
  if step:d.arc((128-radius,128-radius,128+radius,128+radius),-90,-90+360*step/200,fill='white',width=16)
  im.resize((72,72),Image.Resampling.LANCZOS).save(ART/f'wheel_{ring}_{step}.png')
for q in range(5):
 im=Image.new('RGBA',(96,96));mask=Image.new('L',(96,96));d=ImageDraw.Draw(mask);d.polygon([(48,86),(11,49),(10,31),(20,17),(35,17),(48,30),(61,17),(76,17),(86,31),(85,49)],fill=255)
 im.paste((70,75,71,255),(0,0,96,96),mask);fill=mask.copy();ImageDraw.Draw(fill).rectangle((q*96//4,0,96,96),fill=0);im.paste('white',(0,0,96,96),fill);im.resize((22,22),Image.Resampling.LANCZOS).save(ART/f'heart_{q}.png')
ready=m['pages'][0];original=copy.deepcopy(ready['widgets']);widgets=[]
hidden={3,4,6,7,8,9,10}
for i,w in enumerate(ready['widgets']):
 if i in hidden or (w.get('rotate_bind')=='botw.map.view.heading' and 'Nt_MapPlayerIconNew' in w.get('src','')):w['need_bind']=NEVER
 if w.get('id')=='ready_map':
  w.pop('view_rotate_bind',None);w.update(marker_tint='#FFF5F506',marker_rotate_bind='botw.map.heading')
 if w.get('text_bind')=='botw.ready.area':w.update(rect=[620,866,690,0],text_scale=3,text_min_scale=3)
 if w.get('type')=='value' and w.get('bind')=='botw.ready.shrine_count':
  w.pop('bind');w.update(type='label',bind_text='wild.shrines.text',text='',wrap_width=190,fit_text=True,text_min_scale=3)
 widgets.append(w)
 if i==2:
  widgets.extend([image('slate_outer_top',[0,0,1240,124],'composite:pg-map-frame-top',tint='#70FFFFFF'),image('slate_outer_bottom',[0,990,1240,90],'composite:pg-map-frame-bottom',tint='#70FFFFFF')])
 if i==10:
  widgets.extend([image('map_slate_top',[220,64,800,80],'composite:pg-map-frame-top'),image('map_slate_bottom',[220,806,800,58],'composite:pg-map-frame-bottom'),rect('map_left_etch',[220,140,2,666],'#FF536A6B'),rect('map_right_etch',[1018,140,2,666],'#FF536A6B')])
# Use the original free top-center space; do not shrink/reposition the rails.
widgets.extend([image('header_slate',[220,0,800,64],'composite:pg-map-frame-top'),label('title',[620,5,750,0],'Wild Companion',scale=4,wrap_width=750),rect('home_hit',[260,0,720,35],on_tap='wild_home'),label('output_caption',[298,43,0,0],'OUTPUT',scale=2,color=DIM),dict(type='value',id='wild_output_value',rect=[402,39,0,0],bind='wild.output.fps',suffix=' FPS',text_scale=3,color=BLUE,align='center',italic=False,hide_bind='wild.output.fps',keep_min=0,keep_max=240),label('output_missing',[402,39,0,0],'-- FPS',scale=3,hide_bind='wild.output.fps',keep_min=-1,keep_max=-1),label('clock',[620,39,0,0],bind='wild.clock',scale=3),label('hours_caption',[825,43,0,0],'PLAYED',scale=2,color=DIM),label('hours',[967,39,0,0],bind='wild.played',scale=3,align='right')])
# Supplemental game HUD floats on the map, not a separate dashboard column.
for i in range(60):
 widgets.append(hud(dict(type='image',id=f'wild_heart_{i}',rect=[450+(i%15)*23,156+(i//15)*24,22,22],bind=f'wild.heart.{i}.fill',src_names=[f'file:wild/heart_{q}.png' for q in range(5)],hide_bind=f'wild.heart.{i}.shown',keep_min=1,keep_max=1,tint_bind=f'wild.heart.{i}.gold',tint_colors=['#FFF25B55',INK])))
# A game-like local wheel around the player, visible during depletion only.
for ring in range(3):
 for color,field in [('#FFDF6553','red'),('#FFA1D956','green')]:
  gate=f'wild.wheel.{ring}';m['derived'].append({'name':gate,'expr':f'wild.home.show == 1 && wild.stamina.active == 1 && botw.map.minimap.valid == 1 && wild.stamina.{ring}.shown == 1'}) if field=='red' else None
  widgets.append(dict(type='image',id=f'wild_wheel_{ring}_{field}',rect=[584,428,72,72],bind=f'wild.stamina.{ring}.{field}',src_names=[f'file:wild/wheel_{ring}_{v}.png' for v in range(201)],tint=color,need_bind=gate))
# Original rune artwork and original guarded selection, with the original left
# thumb rune picker untouched. This is an additional always-visible shortcut row.
widgets.append(hud(rect('rune_back',[360,780,520,70],'#C8001524')))
for i in range(8):
 x=364+i*64
 widgets.append(hud(dict(type='image',id=f'wild_rune_{i}',rect=[x+10,786,40,40],src_bind=f'wild.rune.{i}.icon',tint_bind=f'wild.rune.{i}.owned',tint_colors=['#FF555C58','#FFFFFFFF'])))
 widgets.append(hud(rect(f'rune_selected_{i}',[x+4,840,52,2],BLUE,hide_bind=f'wild.rune.{i}.current',keep_min=1,keep_max=1)))
 widgets.append(hud(rect(f'rune_hit_{i}',[x,780,60,68],on_tap=f'wild_rune_{i}')))
 m['actions'][f'wild_rune_{i}']={'kind':'module','action':'wild_rune','argument':i}
# All four authentic Champion icons remain visible, regardless of ownership.
for i in range(4):
 x=392+i*120
 widgets.append(hud(dict(type='image',id=f'wild_champion_{i}',rect=[x,724,40,40],src_bind=f'botw.ready.champion_slot.{i}.icon',tint_bind=f'botw.ready.champion.{i}.owned',tint_colors=['#FF64706A',INK])))
 widgets.append(hud(label(f'champion_state_{i}',[x+65,735,62,0],bind=f'botw.ready.champion_slot.{i}.display',scale=3)))
# Original effect icons; expose all seven rows without cycling panes.
effect_template=next(w for w in original if w.get('bind')=='botw.ready.effect.0.kind' and w.get('src_names'))
for i in range(7):
 w=copy.deepcopy(effect_template);w.update(id=f'wild_effect_{i}',rect=[944,218+i*58,30,30],bind=f'wild.effect.{i}.kind',need_bind='wild.home.show',hide_bind=f'wild.effect.{i}.shown',keep_min=1,keep_max=1);widgets.append(w)
 widgets.append(hud(label(f'effect_time_{i}',[959,248+i*58,100,0],bind=f'wild.effect.{i}.time',scale=2,hide_bind=f'wild.effect.{i}.shown',keep_min=1,keep_max=1)))
widgets.append(hud(label('buffless',[959,260,90,0],'—',scale=4,hide_bind='wild.effects.none',keep_min=1,keep_max=1,color=DIM)))
# Compact flat keycaps, following the owner's existing companion input strip.
keys=['L3','LS','Up','Down','Left','Right','L','ZL','Minus','Plus','ZR','R','X','Y','A','B','RS','R3'];names={'Up':'UP','Down':'DN','Left':'LT','Right':'RT','Minus':'-','Plus':'+'}
widgets.append(hud(rect('flat_input_back',[224,899,792,38],'#FF101B24')))
for i,key in enumerate(keys):
 x=228+i*43
 widgets.append(hud(dict(type='rect',id='wild_key_'+key,rect=[x,904,37,28],bg='#FF101B24',color='#FF53666A',frame=1)))
 widgets.append(hud(dict(type='rect',id='wild_key_down_'+key,rect=[x,904,37,28],bg='#FF235A72',color=INK,frame=1,hide_bind='wild.input.'+key,keep_min=1,keep_max=1)))
 widgets.append(hud(label('key_text_'+key,[x+18,908,0,0],names.get(key,key),scale=2,italic=False,slant_deg=0)))
ready['widgets']=widgets
# Improve wording while retaining actual game type, native layouts and slate art.
for page in m['pages']:
 if page['id']=='mainmenu':
  for w in page['widgets']:
   if w.get('type')=='label' and not w.get('text_map'):w['text']='Continue your journey on the upper screen.' if w.get('text','').startswith('Choose') else 'Wild Companion'
 if page['id']=='loading':
  for w in page['widgets']:
   if w.get('text')=='Loading':w['text']='Entering Hyrule'
m['actions']['wild_home']={'kind':'module','action':'wild_home','argument':0}
m['derived'].append({'name':NEVER,'expr':'0'})
m['module_outputs']+=['wild.output.fps','wild.clock','wild.played','wild.home.show','wild.health.valid','wild.stamina.active','wild.shrines.text','wild.effects.none']
for i in range(60):m['module_outputs'] += [f'wild.heart.{i}.{k}' for k in ['shown','fill','gold']]
for i in range(3):m['module_outputs'] += [f'wild.stamina.{i}.{k}' for k in ['shown','green','red']]
for i in range(8):m['module_outputs'] += [f'wild.rune.{i}.{k}' for k in ['owned','current','icon']]
for i in range(7):m['module_outputs'] += [f'wild.effect.{i}.{k}' for k in ['shown','kind','time']]
m['module_outputs'] += ['wild.input.'+k for k in keys]
m['module']['libraries']={'android-arm64-v8a':m['module']['libraries']['android-arm64-v8a']}
m['module']['libraries']['android-arm64-v8a']['sha256']=hashlib.sha256((MOD/'build/01007EF00011E000.so').read_bytes()).hexdigest()
m['name']='Wild Companion';m['wild_presentation']='original-layout-refinement'
(DS/'manifest.json').write_text(json.dumps(m,separators=(',',':'),ensure_ascii=False)+'\n')
pkg=json.loads((OUT/'package.json').read_text());pkg.update(name='Wild Companion',version='0.3.0-ui.1',module=copy.deepcopy(m['module']));(OUT/'package.json').write_text(json.dumps(pkg,indent=2)+'\n')
(OUT/'WILD_ASSETS.json').write_text(json.dumps({'presentation':'Original DS layout: exact thumb targets and native game typography; game-sourced Sheikah frames; flat input strip','gameAssets':'All game fonts/icons/frame composites are resolved from the owner game through original manifest sources.','originalGeometry':'Original weapon, secondary, arrow, rune picker and every original action/gesture rectangle remain unchanged.'},indent=2)+'\n')
print('Restored original native DS layout, original game font, original button artwork and thumb geometry.')
