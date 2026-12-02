#!/usr/bin/env python3
"""Compact Home with the original full map, large runes and two destinations."""
import copy,json,pathlib,re,runpy
from PIL import ImageDraw

MOD=pathlib.Path(__file__).resolve().parents[1]
v=runpy.run_path(str(MOD/'scripts/design_v6.py'))
m,OUT,DS,ART,w,orig,ready=[v[k] for k in ['m','OUT','DS','ART','w','orig','ready']]
canvas,line,poly,save,title,glyph=[v[k] for k in ['canvas','line','poly','save','title','glyph']]
S=v['S'];HOME='wild.home.show';NEVER='wild.never'
def img(key,r,src,**kw):return dict(type='image',id='wild_'+key,rect=r,src=src,**kw)
def hit(key,r,action,**kw):return dict(type='rect',id='wild_'+key,rect=r,color='#00000000',bg='#00000000',frame=0,on_tap=action,**kw)
def gate(name,expr):
 for row in m['derived']:
  if row['name']==name:row['expr']=expr;return name
 m['derived'].append(dict(name=name,expr=expr));return name
def skin(width,height,name,warm=False,selected=False):
 im=canvas(width,height);d=ImageDraw.Draw(im)
 # Straight, quiet slate surfaces. No aperture brackets, cut corners or spirals.
 d.rectangle((0,0,width*S-1,height*S-1),fill=(31,28,24,250) if warm else (5,20,31,253))
 if selected:
  d.rectangle((S,S,width*S-2*S,height*S-2*S),fill=(4,61,94,255),outline=(47,192,245,255),width=2*S)
 else:d.rectangle((0,0,width*S-1,height*S-1),outline=(91,83,64,220) if warm else (38,69,81,230),width=S)
 return save(im,name)

# Header shrinks from 156 to 92px; measured FG output is a first-class value.
header=skin(800,92,'header7')
for a in w:
 key=a.get('id','')
 if key=='wild_header_v4':a.update(rect=[220,0,800,92],src=header)
 elif key=='wild_brand_v4':a.update(rect=[240,7,340,39],src=title('Wild Companion','brand7',340,39,32))
 elif key=='wild_subtitle':a.update(rect=[244,54,340,0],align='left',text_scale=2,color='#FFA4B6B8')
 elif key=='wild_fps_caption':a.pop('text',None);a.update(rect=[654,20,90,0],bind_text='wild.fps.caption')
 elif key=='wild_fps_v4':a.update(rect=[654,47,90,0],bind='wild.present.fps',hide_bind='wild.present.fps')
 elif key=='wild_fps_missing':a.update(rect=[654,47,90,0],hide_bind='wild.present.fps')
 elif key=='wild_time_caption':a.update(rect=[796,20,160,0],text='LOCAL TIME')
 elif key=='wild_time_value':a.update(rect=[796,47,160,0],text_scale=3)
 elif key=='wild_hours_caption_v4':a.update(rect=[950,20,105,0],text='PLAYED')
 elif key=='wild_hours_value':a.update(rect=[950,47,105,0],text_scale=3)
 elif key=='wild_home_hit':a['rect']=[236,0,350,92]
 # Superseded standalone map framing and three-tab decoration.
 if key in ['wild_map_bezel','wild_nav_icon_map','wild_tab_hint_620','wild_tab_hint_366','wild_tab_hint_874'] or key.startswith('wild_quest_pager_mark_'):a['need_bind']=NEVER
im=canvas(80,24);d=ImageDraw.Draw(im)
for i in range(3):glyph(d,2+i*27,1,21,i+3,(49,151,192,255))
w.append(img('header_glyphs7',[514,56,80,24],save(im,'header_glyphs7'),need_bind=HOME))

# Shared understated quest band; same original swipe surface, much less height.
for key in ['main','active']:
 x,width=(232,376) if key=='main' else (616,392)
 for a in w:
  ident=a.get('id','')
  if ident=='wild_quest_panel_'+key:a.update(rect=[x,100,width,68],src=skin(width,68,'quest7_'+key,True))
  elif ident=='wild_quest_heading_'+key:
   a['rect']=[x+12,103,width-24,22]
   if key=='main':a['src']=title('Main Quest','quest7_head_main',width-24,22,18)
   else:a['src_names']=[title(t,'quest7_head_'+str(i),width-24,22,18) for i,t in enumerate(['Active Quest','Side Quest','Active Quest'])]
  elif ident=='wild_quest_icon_'+key:a['need_bind']=NEVER
  elif ident=='wild_quest_name_'+key:a.update(rect=[x+width//2,126,width-24,36],text_scale=3,text_min_scale=2,wrap_width=width-24,text_center_h=36,max_lines=2,line_gap=0)
  elif ident=='wild_quest_empty_'+key:a.update(rect=[x+width//2,134,width-24,0],text_scale=2)
for i in [163,169]:orig[i]['rect']=[232,100,776,68]
orig[161]['need_bind']=NEVER # distance is available in the journal, not over the map.
orig[166].update(rect=[502,101,236,24],src=title('Champions','champions7',236,24,20))
for a in orig:
 match=re.match(r'champion26_\d+_(\d+)_(.+)',a.get('id',''))
 if not match:continue
 part=match[2];a['rect'][1]-=83
 if part.startswith('glow') or part=='icon':a['rect'][2:]=[38,38]

# The actual current place, independent of a nearby marker's temporary caption.
loc=gate('wild.location.show','wild.home.show == 1 && botw.ready.area.valid == 1 && botw.state.shrine.active == 0')
orig[164].update(rect=[244,183,476,38],align='left',text_scale=4,text_min_scale=3,wrap_width=476,max_lines=1,need_bind=loc)
orig[87].update(rect=[244,187,470,0],align='left',text_scale=3,wrap_width=470)
orig[165]['need_bind']=NEVER

# FullHyrule's exact tile/layer/marker/hit definitions, now in Home. Follow is a
# runtime view mode: any pan/pinch detaches it; the existing view_reset recentres.
map_page=next(p for p in m['pages'] if p['id']=='map')
full=copy.deepcopy(next(a for a in map_page['widgets'] if a['type']=='map'))
full.update(id='hyrule_map',rect=[220,232,800,580],follow_window=1200,min_zoom=.08,max_zoom=16,marker_size=[58,58])
for key in list(full):
 if key.startswith('view_rect_'):full.pop(key)
orig[5].clear();orig[5].update(full)
for i in range(11,46):orig[i]['need_bind']=NEVER # full map owns these, no duplicated screen-space pins.
orig[194].update(rect=[-90,-90,180,180],pivot=[90,90],x_bind='botw.map.overlay.player.x',y_bind='botw.map.overlay.player.y',need_bind=gate('wild.cone.show','wild.home.show == 1 && wild.map.cone.valid == 1 && botw.map.overlay.player.on_view == 1 && botw.map.overlay.player.x >= 310 && botw.map.overlay.player.x <= 930 && botw.map.overlay.player.y >= 322 && botw.map.overlay.player.y <= 722'))
edge=copy.deepcopy(map_page['widgets'][2]);edge.update(id='wild_map_quest_edge7',rect=[-26,-26,52,52],x_bind=gate('wild.map.edge.x','botw.map.overlay.quest.x < 248 ? 248 : (botw.map.overlay.quest.x > 992 ? 992 : botw.map.overlay.quest.x)'),y_bind=gate('wild.map.edge.y','botw.map.overlay.quest.y < 260 ? 260 : (botw.map.overlay.quest.y > 686 ? 686 : botw.map.overlay.quest.y)'),need_bind=gate('wild.map.edge.show','wild.home.show == 1 && botw.map.overlay.quest.edge == 1'))
w.insert(w.index(orig[46]),edge)

# Five primary runes get 144x116 controls. Camera/MCZ/amiibo are separate tools
# beside the location, rather than consuming the primary combat-rune strip.
for a in w:
 ident=a.get('id','')
 if ident=='wild_rune_back':a.update(rect=[232,824,776,120],src=skin(776,120,'rune_deck7'))
 match=re.fullmatch(r'wild_rune_(slot_selected_|slot_|lock_|hit_)?(\d)',ident)
 if not match:continue
 part=match[1] or '';i=int(match[2]);primary=i<5
 x,y,cw,ch=(240+i*152,828,144,112) if primary else (764+(i-5)*80,174,76,54)
 if part=='hit_':a['rect']=[x,y,cw,ch]
 elif part=='lock_':a['rect']=[x+cw-21,y+7,12,14]
 elif part=='':size=80 if primary else 38;a['rect']=[x+(cw-size)//2,y+(ch-size)//2,size,size]
 else:a.update(rect=[x,y,cw,ch],src=skin(cw,ch,('rune7_sel_' if part=='slot_selected_' else 'rune7_')+str(i),selected=part=='slot_selected_'))

# Only Inventory and Quest remain destinations. Map has become Home itself.
for i in [211,215,216,217]:orig[i]['need_bind']=NEVER
for fill,caption,tap,x,text,key in [(212,213,214,240,'Inventory','bag'),(218,219,220,632,'Quest','quest')]:
 orig[fill].update(rect=[x,956,368,62],src=skin(368,62,'nav7_'+key,True))
 orig[caption].update(rect=[x+86,969,230,34],src=title(text,'nav7_title_'+key,230,34,27))
 orig[tap]['rect']=[x,956,368,62]
 for a in w:
  if a.get('id')=='wild_nav_icon_'+key:a['rect']=[x+48,971,28,28]

# Local map tools are overlay controls, not a destination or a third tab.
toolbar=[]
def button(key,r,caption,action):
 x,y,ww,hh=r
 toolbar.extend([img(key+'_back',r,skin(ww,hh,key+'_surface')),img(key+'_title',[x+4,y+9,ww-8,hh-18],title(caption,key+'_type',ww-8,hh-18,19)),hit(key+'_hit',r,action)])
button('map_pins7',[244,738,104,60],'Pins','map_ui_pins')
button('map_stamps7',[360,738,120,60],'Stamps','map_ui_stamps')
button('map_layers7',[492,738,120,60],'Layers','map_ui_layers')
button('map_recentre7',[844,738,148,60],'Recenter','map_reset')
for a in toolbar:a['need_bind']=gate('wild.map.tools','wild.home.show == 1 && botw.map.valid == 1 && botw.map.ui.open == 0 && botw.state.dim == 0 && botw.state.menu_open == 0')
w.extend(toolbar)

# Reuse each original popup control with its original action, gates and payload.
# Move the whole popup body and its close command together. This is an overlay;
# its blocker prevents touching weapon/rune controls through an open popup.
popup=gate('wild.map.popup','wild.home.show == 1 && botw.map.ui.open == 1')
w.append(dict(type='rect',id='wild_map_popup_block7',rect=[0,0,1240,1080],bg='#80050B10',color='#00000000',input_block=True,need_bind=popup))
for index,old in enumerate(map_page['widgets'][25:199],25):
 a=copy.deepcopy(old);need=a.get('need_bind','');hide=a.get('hide_bind','')
 group=next((n for n in [1,2,3] if f'botw.map.ui.popup.{n}' in [need,hide]),None)
 if group is None:continue
 a['id']='wild_map_popup7_'+str(index)
 x,y,ww,hh=a['rect'];is_close=a.get('on_tap')=='map_ui_close' or (x<300 and y>=900)
 if is_close:
  # Label/normal/pressed art retain their relative geometry at the new close slot.
  a['rect']=[round(x+264),round(y-22),ww,hh]
 elif group in [1,2]:a['rect']=[x-276,y-140,ww,hh]
 else:a['rect']=[x-388,y,ww,hh]
 if a.get('input_block'):
  a.update(type='image',src=skin(max(1,ww),max(1,hh),'popup7_'+str(index),True));a.pop('bg',None);a.pop('frame',None);a.pop('color',None)
 w.append(a)

# Marker inspection and the original guarded direct Travel route. Reflow within
# the map, keeping the original name lookup, live refusal and button conditions.
inspect=copy.deepcopy(map_page['widgets'][202]);inspect.update(id='wild_map_inspect_name7',rect=[264,568,712,64],text_scale=4,text_min_scale=3,wrap_width=712,max_lines=2)
w.extend([img('map_inspect_back7',[244,548,752,254],skin(752,254,'inspect7',True),need_bind='pp_map_inspect'),inspect])
for index in [203,270,271,272,273,274,275,276,277,278]:
 a=copy.deepcopy(map_page['widgets'][index]);a['id']='wild_map_inspect7_'+str(index)
 if index==203:a.update(rect=[264,641,712,0],need_bind='pp_map_inspect',wrap_width=712)
 elif index in [270,271,273]:a['rect']=[520-(36 if index==271 else 0),704-(36 if index==271 else 0),208+(72 if index==271 else 0),80+(72 if index==271 else 0)]
 elif index in [272,278]:a['rect']=[624,728,0,0];a['text_scale']=4
 elif index in [274,275,277]:a['rect']=[752-(36 if index==275 else 0),704-(36 if index==275 else 0),224+(72 if index==275 else 0),80+(72 if index==275 else 0)]
 elif index==276:a['rect']=[864,728,0,0];a['text_scale']=4
 w.append(a)
# Delete selected pin/stamp remains the same action and original safety gate.
for index in range(208,212):
 a=copy.deepcopy(map_page['widgets'][index]);a['id']='wild_map_delete7_'+str(index)
 if index in [208,211]:a['rect']=[628,738,200,60]
 elif index==209:a['rect']=[592,702,272,132]
 else:a.update(rect=[728,757,184,0],text_scale=3,text_min_scale=2,wrap_width=184)
 w.append(a)
# Pin/stamp placement hint is kept near the map toolbar (includes native refusal).
hint=copy.deepcopy(map_page['widgets'][23]);hint.update(id='wild_map_hint7',rect=[620,710,740,0],text_scale=2,text_min_scale=2,wrap_width=740,max_lines=1)
w.insert(w.index(toolbar[0]),hint)

m['module_outputs']+=['wild.present.fps','wild.fps.caption']
m['wild_visual_revision']='home-atlas-1'
ready['widgets']=w
(DS/'manifest.json').write_text(json.dumps(m,separators=(',',':'),ensure_ascii=False)+'\n')
p=json.loads((OUT/'package.json').read_text());p['version']='0.4.0-ui.1';(OUT/'package.json').write_text(json.dumps(p,indent=2)+'\n')
(OUT/'WILD_ASSETS.json').write_text(json.dumps({'presentation':'Compact Home Atlas / 0.4.0-ui.1','headingFont':'Hylia Serif; original game atlas for all live text','layout':'92px header, 68px quest band, prominent location, five 144x112 primary runes and three separate tools','map':'Original FullHyrule tiles/layers/markers, native pan/pinch, reset-to-player and original guarded map actions','fps':'Peanuts measured presented-image counter, including LSFG; SurfaceFlinger diagnostic remains separate','gameAssets':'Owner-only resources resolved at runtime; no game data bundled'},indent=2)+'\n')
print('Home Atlas: compact header/quests, larger runes, full interactive Home map and two tabs.')
