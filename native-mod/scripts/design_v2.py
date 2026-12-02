#!/usr/bin/env python3
"""Wild Companion field dashboard. Original dialogs/actions remain underneath.

Run after design.py. All newly visible rune buttons use the original guarded
world-rune service; no unlock flags or gameplay values are changed.
"""
import copy,json,pathlib,struct,math,shutil
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ROOT=pathlib.Path(__file__).resolve().parents[2];MOD=ROOT/'native-mod';OUT=MOD/'build/package';DS=OUT/'dualscreen';ART=DS/'wild'
m=json.loads((DS/'manifest.json').read_text());base=json.loads((ROOT/'app/src/main/assets/original/dualscreen/manifest.json').read_text());fonts=MOD/'design/fonts'
INK='#FFEDE7D7';MUTED='#FF93A6A5';CYAN='#FF8BDCD0';GOLD='#FFD6B87B';BG='#FF101A1D';PANEL='#FF18262A'
def face(n,bold=False):return ImageFont.truetype(str(fonts/('BarlowCondensed-Bold.ttf' if bold else 'Rajdhani-SemiBold.ttf')),n)
def png_text(key,text,size=18,color='#9cadaa',bold=False):
 f=face(size,bold);b=f.getbbox(text);im=Image.new('RGBA',(max(1,b[2]-b[0]+4),max(1,b[3]-b[1]+4)));ImageDraw.Draw(im).text((2-b[0],2-b[1]),text,font=f,fill=color);im.save(ART/(key+'.png'));return im.size
def img(key,r,**kw):return dict(type='image',id='wild_'+key,rect=list(r),src='file:wild/'+key+'.png',**kw)
def box(key,r,bg=PANEL,color='#00000000',frame=0,**kw):return dict(type='rect',id='wild_'+key,rect=list(r),bg=bg,color=color,frame=frame,**kw)
def text(key,value,x,y,size=18,color='#9cadaa',bold=False):
 w,h=png_text(key,value,size,color,bold);return img(key,[x,y,w,h])
def tap(key,r,action,**kw):return box(key,r,'#00000000',on_tap=action,**kw)
def native_text(key,r,bind,template=None,scale=4,**kw):
 w=copy.deepcopy(template) if template else dict(type='label')
 for k in ['need_bind','hide_bind','hide_eq','keep_min','keep_max','text_center_h','anim','scroll','repeat','repeat_bind','on_tap','on_hold','on_swipe_up','on_swipe_down']:w.pop(k,None)
 w.update(type='label',id='wild_'+key,rect=list(r),text_scale=scale,color=INK,italic=False,slant_deg=0,align='left',max_lines=2,wrap_width=r[2],fit_text=True,text_min_scale=3)
 if bind:w['text_bind']=bind
 w.update(kw);return w
def dynamic(key,r,source,**kw):return dict(type='image',id='wild_'+key,rect=list(r),src_bind=source,**kw)

# Small typed glyph atlas: the module renders changing telemetry with the same
# typeface as the shell, rather than stretching the game's HUD numerals.
f=face(40);cell=64;aw=1024;ah=384;atlas=Image.new('RGBA',(aw,ah));d=ImageDraw.Draw(atlas);records=[]
for n,cp in enumerate(range(32,127)):
 x=(n%16)*cell;y=(n//16)*cell;s=chr(cp);advance=max(1,round(f.getlength(s)));d.text((x,y-7),s,font=f,fill='white');records.append((cp,x,y,min(advance+2,64),48,advance))
with (ART/'typeface.raw').open('wb') as out:
 out.write(struct.pack('<5I',0x32544657,aw,ah,len(records),48))
 for row in records:out.write(struct.pack('<6I',*row))
 out.write(atlas.tobytes())

# Shared game-inspired symbols are authored by code and have no logo lockup.
for name in ['house','heart','stamina','neutral','chest_empty','chest_done','north','pause','loading','controller','sensor','stick_ring','stick_knob']:
 im=Image.new('RGBA',(128,128));d=ImageDraw.Draw(im);c='#d6c7a1';a='#8bdcd0'
 if name=='stick_ring':d.ellipse((16,16,112,112),outline='#78908c',width=4);d.ellipse((34,34,94,94),outline='#334c49',width=2)
 elif name=='stick_knob':d.ellipse((24,24,104,104),fill='#d6c7a1')
 elif name=='house':d.line([(24,61),(64,26),(104,61)],fill=c,width=6);d.line([(34,55),(34,104),(94,104),(94,55)],fill=c,width=6);d.rectangle((57,76,72,104),fill=c)
 elif name=='heart':d.polygon([(64,111),(15,62),(13,40),(26,23),(45,22),(64,39),(83,22),(102,23),(115,40),(113,62)],fill=c)
 elif name=='stamina':d.arc((18,18,110,110),-90,240,fill=a,width=12)
 elif name=='neutral':d.polygon([(64,17),(107,41),(107,83),(64,111),(21,83),(21,41)],outline=c,width=5);d.line((43,64,85,64),fill=c,width=6)
 elif name.startswith('chest'):
  d.rectangle((22,55,106,103),outline=c,width=5);d.rounded_rectangle((22,27,106,69),radius=19,outline=c,width=5);d.rectangle((58,60,70,78),fill=c)
  if name=='chest_done':d.line([(40,52),(55,67),(89,33)],fill=a,width=10)
 elif name=='north':d.polygon([(64,12),(88,105),(64,86),(40,105)],fill=a)
 elif name=='pause':d.rectangle((36,25,50,103),fill=c);d.rectangle((78,25,92,103),fill=c)
 elif name=='loading':
  for i in range(12):
   q=i*math.pi/6;x=64+43*math.cos(q);y=64+43*math.sin(q);d.ellipse((x-4,y-4,x+4,y+4),fill=(139,220,208,50+i*17))
 elif name=='controller':d.rounded_rectangle((13,35,115,94),radius=21,outline=c,width=5);d.line((32,63,58,63),fill=c,width=5);d.line((45,50,45,76),fill=c,width=5);d.ellipse((82,49,92,59),fill=a);d.ellipse((96,63,106,73),fill=c)
 elif name=='sensor':d.arc((17,17,111,111),210,330,fill=a,width=5);d.arc((35,35,93,93),210,330,fill=a,width=5);d.ellipse((57,58,71,72),fill=c)
 if name=='chest_done':im=Image.alpha_composite(im.filter(ImageFilter.GaussianBlur(9)),im)
 im.resize((64,64),Image.Resampling.LANCZOS).save(ART/(name+'.png'))

# Hearts in quarter units, drawn consistently at the actual HUD size.
for q in range(5):
 im=Image.new('RGBA',(96,96));mask=Image.new('L',(96,96));d=ImageDraw.Draw(mask);d.polygon([(48,86),(11,49),(10,31),(20,17),(35,17),(48,30),(61,17),(76,17),(86,31),(85,49)],fill=255)
 im.paste((61,73,73,255),(0,0,96,96),mask)
 fill=mask.copy();fd=ImageDraw.Draw(fill);fd.rectangle((q*96//4,0,96,96),fill=0);im.paste((255,255,255,255),(0,0,96,96),fill)
 im.resize((24,24),Image.Resampling.LANCZOS).save(ART/f'heart_{q}.png')
# Stamina is a dedicated three-ring wheel, not a low-resolution map border.
for ring in range(3):
 for step in range(201):
  im=Image.new('RGBA',(256,256));d=ImageDraw.Draw(im);radius=114-ring*29
  if step:d.arc((128-radius,128-radius,128+radius,128+radius),-90,-90+360*step/200,fill='white',width=16)
  im.resize((64,64),Image.Resampling.LANCZOS).save(ART/f'wheel_{ring}_{step}.png')

for i,name in enumerate(['INVENTORY','MAP','QUESTS']):
 for active in [0,1]:
  im=Image.new('RGBA',(390,52));d=ImageDraw.Draw(im);c='#ede7d7' if active else '#96aaa6'
  if active:d.rectangle((0,0,389,51),fill='#1d3436');d.rectangle((0,49,389,51),fill='#8bdcd0')
  ff=face(23);d.text((48,8),name,font=ff,fill=c);d.text((13,14),f'0{i+1}',font=face(13),fill='#8bdcd0' if active else '#637c7c');im.save(ART/f'nav2_{i}_{active}.png')

wordmark=text('wordmark','WILD COMPANION',25,12,35,'#eee9d9',True)
submark=text('submark','H Y R U L E   F I E L D   J O U R N A L',27,52,11,'#8baba5')

def shell(page):
 selected=-1 if page in ['ready','mainmenu','loading'] else 0 if page in ['inventory','recipes'] else 1 if page=='map' else 2
 out=[box('shell_bg',[0,0,1240,1080],BG),box('shell_head',[0,0,1240,88],'#FF10191B'),wordmark,submark,img('house',[336,25,28,28]),
  tap('home_destination',[16,10,365,67],'wild_home' if page=='ready' else 'ready'),box('header_rule',[24,85,1192,1],'#FF34494A'),
  dynamic('output',[805,13,116,40],'wild.ui.fps'),text('out_caption','OUTPUT FPS',807,55,11),
  dynamic('time',[945,13,126,40],'wild.ui.clock'),text('time_caption','LOCAL TIME',947,55,11),
  dynamic('hours',[1095,13,126,40],'wild.ui.hours'),text('hours_caption_v2','TRACKED PLAY',1097,55,11)]
 if page=='ready':out.append(box('home_active',[25,76,335,2],CYAN))
 for i,action in enumerate(['inventory','map','quest']):
  out.append(img(f'nav2_{i}_{int(i==selected)}',[24+i*401,94,390,52]));hit=tap(f'nav2_{i}',[24+i*401,94,390,52],action)
  if page=='ready':hit['need_bind']='pp_ready_base'
  elif page not in ['mainmenu','loading']:hit['need_bind']='!botw.warp.confirm'
  else:hit['need_bind']='botw.actions_ready'
  out.append(hit)
 return out

# The new controller treatment uses physical clusters instead of a row of pills.
def controller():
 out=[box('pad_band',[0,1000,1240,80],'#FF0C1518'),box('pad_rule',[24,1000,1192,1],'#FF34494A'),img('controller',[24,1022,30,30]),text('pad_caption','THOR  /  LIVE INPUT',65,1028,13)]
 positions={'Minus':(300,1034),'Plus':(350,1034),'L':(435,1018),'ZL':(435,1050),'R':(500,1018),'ZR':(500,1050),'L3':(588,1034),'R3':(650,1034),'Up':(768,1016),'Down':(768,1052),'Left':(733,1034),'Right':(803,1034),'X':(968,1016),'A':(1003,1034),'B':(968,1052),'Y':(933,1034),'LS':(1100,1034),'RS':(1165,1034)}
 for k,(x,y) in positions.items():
  if k in ['LS','RS']:continue
  for active in [0,1]:
   key='pad2_'+k+'_'+str(active);im=Image.new('RGBA',(40,28));d=ImageDraw.Draw(im)
   if active:d.rounded_rectangle((1,1,38,26),radius=4,fill='#477a72')
   if k in ['A','B','X','Y']:d.ellipse((7,1,33,27),outline='#d6c7a1' if active else '#46615d',width=1)
   caption={'Minus':'-','Plus':'+','Up':'↑','Down':'↓','Left':'←','Right':'→'}.get(k,k);ff=face(18);b=ff.getbbox(caption);d.text(((40-(b[2]-b[0]))/2,12-(b[1]+b[3])/2),caption,font=ff,fill='#f4e0a5' if active else '#78908c')
   if k in ['Up','Down','Left','Right']:
    im=Image.new('RGBA',(40,28));d=ImageDraw.Draw(im);center=(20,14);dx,dy={'Up':(0,-7),'Down':(0,7),'Left':(-7,0),'Right':(7,0)}[k];tip=(20+dx,14+dy);back=(20-dx,14-dy);d.line([back,tip],fill='#f4e0a5' if active else '#78908c',width=2);d.line([(tip[0]-dx/2-dy/2,tip[1]-dy/2+dx/2),tip,(tip[0]-dx/2+dy/2,tip[1]-dy/2-dx/2)],fill='#f4e0a5' if active else '#78908c',width=2)
   im.save(ART/(key+'.png'))
   w=img(key,[x-20,y-14,40,28]);
   if active:w['need_bind']='wild.input.'+k
   out.append(w)
 for side,x in [('l',1100),('r',1165)]:
  ring=img('stick_ring',[x-22,1012,44,44]);ring['id']='wild_stick_ring_'+side
  out += [ring,dict(type='image',id='wild_stick_'+side,rect=[-7,-7,14,14],src='file:wild/stick_knob.png',x_bind='wild.input.'+side+'x',y_bind='wild.input.'+side+'y'),text('stick_caption_'+side,side.upper()+' STICK',x-16,1060,10)]
 return out

home=[]
def add(w):w['need_bind']='wild.home.show' if not w.get('need_bind') else w['need_bind'];home.append(w);return w
add(box('dashboard',[0,148,1240,852],BG));add(text('vital_label','VITALS',24,157,12))
for i in range(60):
 col=i%20;row=i//20;x=24+col*21;y=177+row*24
 w=dynamic(f'heart_{i}',[x,y,20,20],None,bind=f'wild.heart.{i}.fill',src_names=[f'file:wild/heart_{q}.png' for q in range(5)],hide_bind=f'wild.heart.{i}.shown',keep_min=1,keep_max=1,tint_bind=f'wild.heart.{i}.gold',tint_colors=['#FFF25B55',GOLD]);w.pop('src_bind');add(w)
add(tap('recovery',[450,173,120,42],'card_toggle_3'));add(text('recovery_caption','RECOVERY  +',459,184,15,'#d6c7a1'))
for ring in range(3):
 for color,bind in [('#FFDF6553','red'),('#FF9CD36B','green')]:
  w=dynamic(f'endurance_{ring}_{bind}',[590,157,72,72],None,bind=f'wild.stamina.{ring}.{bind}',src_names=[f'file:wild/wheel_{ring}_{v}.png' for v in range(201)],tint=color,hide_bind=f'wild.stamina.{ring}.shown',keep_min=1,keep_max=1);w.pop('src_bind');add(w)
add(text('rune_label','RUNE DECK',24,225,12));names=['SPHERE','CUBE','MAGNESIS','STASIS','CRYONIS','CAMERA','CYCLE','AMIIBO']
for i,name in enumerate(names):
 x=24+i*82;add(box(f'rune_box_{i}',[x,246,74,64],PANEL,color='#FF34494A',frame=1));add(box(f'rune_active_{i}',[x,307,74,2],CYAN,hide_bind=f'wild.rune.{i}.current',keep_min=1,keep_max=1));
 add(dynamic(f'rune_art_{i}',[x+13,250,48,48],f'wild.rune.{i}.icon',tint_bind=f'wild.rune.{i}.owned',tint_colors=['#FF445356','#FFFFFFFF']));add(text(f'rune_name_{i}',name,x+4,311,10));add(tap(f'rune_tap_{i}',[x,246,74,78],f'wild_rune_{i}'))
 m['actions'][f'wild_rune_{i}']={'kind':'module','action':'wild_rune','argument':i}

add(box('map_frame',[22,340,654,654],'#FF5C7973'))
map_widget=copy.deepcopy(next(w for w in base['pages'][0]['widgets'] if w['type']=='map'))
map_widget.update(id='wild_square_map',rect=[24,342,650,632],marker_size=[80,80],marker_rotate_bind='botw.map.heading',need_bind='wild.home.show')
map_widget['marker_tint']='#FFF5DC69';map_widget.pop('view_rotate_bind',None);map_widget['follow_window']=900;map_widget['rect'][3]=632
# Fit world extent to a true square; the following panel ends at 992.
map_widget['rect']=[24,342,650,650];home.append(map_widget);home[-1]['hide_bind']='botw.state.shrine.active';home[-1]['hide_eq']=1
# Preserve native pin/quest art, loops and off-map bearings on the new square.
for source in base['pages'][0]['widgets']:
 if not source.get('id','').startswith('ready_mark_'):continue
 w=copy.deepcopy(source);w['id']='wild_overlay_'+w['id'];w['rect']=[round(n*.65) for n in w['rect']]
 for key in ['need_bind','x_bind','y_bind','scale_bind']:
  if key in w:w[key]=w[key].replace('botw.ready.pin.','wild.map.pin.').replace('botw.ready.quest.mark.','wild.map.quest.')
 gate='wild.overlay.'+w['id'];m['derived'].append({'name':gate,'expr':'wild.home.show == 1 && botw.state.shrine.active == 0 && '+w['need_bind']+' == 1'});w['need_bind']=gate;home.append(w)
add(box('map_top_tag',[36,354,54,36],'#D4101A1D'));add(text('north_letter','N',54,360,22,'#efe5c9',True));add(img('north',[92,357,24,24]))
area_template=next(w for w in base['pages'][0]['widgets'] if w.get('text_bind')=='botw.ready.area')
add(native_text('location',[115,355,530,36],'botw.ready.area',area_template,scale=4,hide_bind='botw.state.shrine.active',hide_eq=1,max_lines=1))
add(tap('open_full_map',[24,342,650,650],'map'))
# The square itself is a full-map shortcut; it does not place pins or replace the full-map gestures.

add(box('status_board',[698,157,518,74],PANEL));add(text('shrine_count_caption','SHRINES',716,166,12));add(native_text('shrines',[716,186,170,30],None,scale=4,bind_text='wild.shrines.text'));
add(text('rupee_caption','RUPEES',899,166,12));add(native_text('rupees',[899,186,132,30],None,scale=4,bind_text='botw.ready.rupees.text'))
add(text('orbs_caption','SPIRIT ORBS',1060,166,12));add(dict(type='value',id='wild_orbs',rect=[1060,186,132,30],bind='botw.ready.spirit_orbs',text_scale=4,color=INK))
add(box('conditions',[698,246,518,78],PANEL));add(text('conditions_caption','FIELD CONDITIONS',713,254,12));
add(native_text('game_clock',[715,276,145,30],None,scale=4,bind_text='botw.ready.clock.text'))
temp=next((w for w in base['pages'][0]['widgets'] if w.get('bind_text')=='botw.ready.temperature.text'),None)
if temp:
 w=copy.deepcopy(temp);w.update(id='wild_temperature',rect=[870,260,130,25],text_scale=3,align='left');w.pop('need_bind',None);add(w)

for i in range(3):
 w=copy.deepcopy(next(w for w in base['pages'][0]['widgets'] if w.get('id')==f'i13tw_icon{i}'));w.update(id=f'wild_weather_{i}',rect=[870+i*36,283,30,30]);w.pop('need_bind',None);add(w)
add(tap('temperature_details',[868,246,144,78],'card_toggle_2'))

for danger,color in [('hot','#FFE57D51'),('cold','#FF8CD5EB')]:
 gate='wild.temperature.'+danger;m['derived'].append({'name':gate,'expr':'wild.home.show == 1 && botw.temperature.glow.'+danger+' == 1'});add(box('danger_'+danger,[868,320,144,3],color,need_bind=gate))
add(img('sensor',[1030,275,28,28]));add(tap('sensor_card',[1016,246,198,78],'card_toggle_1'));add(text('sensor_label','SENSOR',1065,280,15))

equipment=[('weapon','WEAPON','ready_help_weapon'),('secondary','SECONDARY','ready_secondary_weapon'),('shield','SHIELD','ready_help_shield'),('bow','BOW','ready_help_bow')]
for i,(slot,title,action) in enumerate(equipment):
 x=698+i*130;add(box('gear_'+slot,[x,342,120,146],PANEL,color='#FF34494A',frame=1));add(text('gear_label_'+slot,title,x+10,351,12))
 # Secondary uses the same original live actor binding as the native Ready panel.
 prefix='botw.ready.recent.weapon' if slot=='secondary' else 'botw.ready.'+slot
 icon_bind=prefix
 add(dynamic('gear_art_'+slot,[x+22,373,76,76],icon_bind))
 # Source-native stat fields remain separate from durability.
 stat=prefix+'.stat'
 add(dict(type='value',id='wild_stat_'+slot,rect=[x+12,454,40,26],bind=stat,text_scale=4,color=INK,hide_bind=stat,keep_min=0,keep_max=9999))
 add(dict(type='bar',id='wild_condition_'+slot,rect=[x+58,464,48,4],bind=prefix+'.durability_pct',max=100,bg='#FF34494A',color='#FFC9C5A9',frame=0))
 w=tap('gear_tap_'+slot,[x,342,120,146],action)
 if slot in ['weapon','secondary']:w.update(on_swipe_up='recent_weapon',swipe_px=36)
 if slot=='secondary':w['on_swipe_down']='recent_weapon'
 add(w)
add(box('arrow_strip',[698,497,518,40],PANEL));add(text('arrow_caption','ARROWS',712,506,13));add(dynamic('arrow_art',[806,497,40,40],'botw.ready.arrow'));add(dict(type='value',id='wild_arrow_count',rect=[855,503,74,28],bind='botw.ready.arrow.count',text_scale=4,color=INK));add(tap('arrow_tap',[698,497,518,40],'ready_help_arrow',on_swipe_up='arrow_next',on_swipe_down='arrow_previous',swipe_px=32))

add(box('effects_panel',[698,548,518,158],PANEL));add(text('effects_caption','ACTIVE EFFECTS',713,558,12));add(img('neutral',[716,596,28,28],hide_bind='wild.effects.none',keep_min=1,keep_max=1));add(text('no_effects','NO ACTIVE EFFECTS',760,599,17));home[-1].update(hide_bind='wild.effects.none',keep_min=1,keep_max=1)
for i in range(7):
 x=714+(i%2)*246;y=584+(i//2)*28;icon=copy.deepcopy(next(w for w in base['pages'][0]['widgets'] if w.get('bind')=='botw.ready.effect.0.kind' and w.get('src_names')));icon.update(id=f'wild_effect_icon_{i}',rect=[x,y,26,26],bind=f'wild.effect.{i}.kind',need_bind='wild.home.show',hide_bind=f'wild.effect.{i}.shown',keep_min=1,keep_max=1);home.append(icon);w=dynamic(f'active_effect_{i}',[x+30,y,210,28],f'wild.effect.{i}.text',hide_bind=f'wild.effect.{i}.shown',keep_min=1,keep_max=1);add(w)
add(box('champion_panel',[698,718,518,116],PANEL));add(text('champion_caption','CHAMPION ABILITIES',713,728,12))
for i,name in enumerate(['MIPHA','REVALI','DARUK','URBOSA']):
 x=712+i*127;add(dynamic('champion_icon_'+str(i),[x,752,44,44],f'botw.ready.champion_slot.{i}.icon',tint_bind=f'botw.ready.champion.{i}.owned',tint_colors=['#FF46585A','#FFE5DEC5']));add(text('champion_name_'+str(i),name,x+47,755,11));add(native_text('champion_state_'+str(i),[x+2,800,116,24],None,scale=3,max_lines=1,bind_text=f'wild.champion.{i}.state'))
add(box('quest_panel',[698,846,518,146],PANEL));add(text('quest_caption','CURRENT OBJECTIVES',713,856,12));
qt=base['pages'][0]['widgets'][160]
for i,label in enumerate(['MAIN','SIDE']):
 add(text('quest_kind_'+str(i),label,713,888+i*48,12));w=native_text('quest_text_'+str(i),[776,880+i*48,422,44],f'wild.quest.{i}.name',qt,scale=4,max_lines=2);add(w)
add(tap('quest_open',[698,846,518,146],'quest'))

# Shrine replaces the field map with an authentic game-font title/challenge card.
shrine=[]
shrine.append(box('shrine_card',[24,342,650,650],PANEL));shrine.append(text('shrine_eyebrow','SHRINE TRIAL',52,375,15,'#8bdcd0'))
for key,bind,y,size in [('shrine_name_v2','botw.state.shrine.name_key',439,7),('shrine_challenge_v2','botw.state.shrine.sub_key',560,5)]:
 original=next(w for w in base['pages'][0]['widgets'] if w.get('text_bind')==bind);shrine.append(native_text(key,[52,y,594,100],bind,original,scale=size,max_lines=2))
shrine.extend([box('shrine_rule',[52,708,594,1],'#FF405657'),img('chest_empty',[52,745,54,54],hide_bind='botw.state.shrine.chests_complete',keep_min=0,keep_max=0),img('chest_done',[52,745,54,54],hide_bind='botw.state.shrine.chests_complete',keep_min=1,keep_max=1),text('chest_pending_label','TREASURE REMAINS',125,751,24,'#dfc28a',True),text('chest_all_label','TREASURE COMPLETE',125,751,24,'#8bdcd0',True),text('chest_limit','Explore the trial to uncover its remaining treasure.',53,852,20),text('chest_goal','The chest lights when every treasure is collected.',53,887,18)])
shrine[-4].update(hide_bind='botw.state.shrine.chests_complete',keep_min=0,keep_max=0);shrine[-3].update(hide_bind='botw.state.shrine.chests_complete',keep_min=1,keep_max=1)
for w in shrine:w['need_bind']='wild.shrine.show'

for page in m['pages']:
 pid=page['id'];old=[w for w in page['widgets'] if not w.get('id','').startswith('wild_')]
 if pid=='ready':
  for i,w in enumerate(old):
   if 'anim' not in w:w['anim']={'bind':'wild.legacy','group':'wild_legacy','from':'fade','ms':1}
   else:
    gate=w.get('need_bind');name='wild.legacy_gate_'+str(i);expr='wild.legacy == 1'
    if gate:expr+=' && '+(gate[1:]+' == 0' if gate.startswith('!') else gate+' != 0')
    m['derived'].append({'name':name,'expr':expr});w['need_bind']=name
  page['widgets']=shell(pid)+old+home+shrine+controller()
  pause=[box('pause_mask',[0,148,1240,852],'#E8101A1D',input_block=True),img('pause',[568,330,104,104]),text('pause_heading','TAKE A BREATH',388,480,52,'#e7dfc5',True),text('pause_explain','Your adventure is paused on the upper screen.',363,570,25),text('pause_detail','The journal keeps your last verified field view.',391,615,19)]
  for w in pause:
   w['need_bind']='wild.pause'
   if w.get('id') in ['wild_pause_heading','wild_pause_explain','wild_pause_detail']:w['rect'][0]=round((1240-w['rect'][2])/2)
  page['widgets']+=pause
 elif pid in ['mainmenu','loading']:
  busy=pid=='loading';body=[box('waiting_body',[0,148,1240,852],BG),box('waiting_line',[24,250,1192,1],'#FF34494A'),text('waiting_kicker_'+pid,'WILD COMPANION / '+('CONNECTING TO HYRULE' if busy else 'FIELD JOURNAL'),60,295,17,'#8bdcd0'),text('waiting_title_'+pid,'THE ADVENTURE CONTINUES' if busy else 'HYRULE AWAITS',60,385,60,'#e9dfc8',True),text('waiting_desc_'+pid,'Preparing the live journal. Your game remains on the upper screen.' if busy else 'Choose your save on the upper screen to begin.',64,485,25),img('loading' if busy else 'north',[955,350,140,140]),box('waiting_bottom',[64,695,1110,1],'#FF34494A'),text('waiting_note_'+pid,'LIVE MAP  /  LOADOUT  /  RUNES  /  FIELD PROGRESS',64,730,20),text('waiting_safety_'+pid,'Game information appears when the current session is verified.',64,775,19)]
  if busy:body[5]['rotate_bind']='wild.spinner'
  page['widgets']=shell(pid)+body+controller()
 else:page['widgets']=shell(pid)+old+controller()

m['actions']['wild_home']={'kind':'module','action':'wild_home','argument':0}
m['derived'] += [{'name':'wild.legacy','expr':'wild.home.show == 0'},{'name':'wild.shrine.show','expr':'wild.home.show == 1 && botw.state.shrine.active == 1'}]
module=MOD/'build/01007EF00011E000.so';import hashlib
m['module']['libraries']['android-arm64-v8a']['sha256']=hashlib.sha256(module.read_bytes()).hexdigest()
m['module_outputs']+=['wild.home.show','wild.pause','wild.ui.fps','wild.ui.clock','wild.ui.hours','wild.effects.none','wild.health.valid','wild.spinner','wild.quest.0.name','wild.quest.1.name','wild.shrines.text','wild.input.lx','wild.input.ly','wild.input.rx','wild.input.ry']
for i in range(5):
 for kind in ['pin','quest']:m['module_outputs'] += [f'wild.map.{kind}.{i}.{k}' for k in ['visible','x','y','ring_scale']]
for i in range(8):m['module_outputs'] += [f'wild.rune.{i}.{k}' for k in ['owned','current','icon']]
for i in range(60):m['module_outputs'] += [f'wild.heart.{i}.{k}' for k in ['shown','fill','gold']]
for i in range(3):m['module_outputs'] += [f'wild.stamina.{i}.{k}' for k in ['shown','green','red']]
for i in range(7):m['module_outputs'] += [f'wild.effect.{i}.{k}' for k in ['shown','text','kind']]
for i in range(4):m['module_outputs'].append(f'wild.champion.{i}.state')
(DS/'manifest.json').write_text(json.dumps(m,separators=(',',':'),ensure_ascii=False)+'\n')
package=json.loads((OUT/'package.json').read_text());package.update(name='Wild Companion',version='0.2.0-ui.1',module=copy.deepcopy(m['module']));(OUT/'package.json').write_text(json.dumps(package,indent=2)+'\n')
for p in fonts.glob('*OFL.txt'):shutil.copy2(p,OUT/p.name)
meta=json.loads((OUT/'WILD_ASSETS.json').read_text());meta['typefaces']=['Rajdhani SemiBold — SIL OFL','Barlow Condensed Bold — SIL OFL','Original game font retained for localized game text'];meta['presentation']='v2: typographic Home identity, three flat tabs, square north-up field map, persistent rune/effect/champion/vital panels';(OUT/'WILD_ASSETS.json').write_text(json.dumps(meta,indent=2)+'\n')
print('Generated Wild Companion v2 field dashboard')
