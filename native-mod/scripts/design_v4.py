#!/usr/bin/env python3
"""Slate engraving presentation. All original touch/gesture geometry stays frozen."""
import json,pathlib,math,random,struct
from PIL import Image,ImageDraw,ImageFont
ROOT=pathlib.Path(__file__).resolve().parents[2];MOD=ROOT/'native-mod';OUT=MOD/'build/package';DS=OUT/'dualscreen';ART=DS/'wild'
m=json.loads((DS/'manifest.json').read_text());ready=m['pages'][0];S=3
GOLD=(193,177,131,255);PALE=(241,232,199,255);CYAN=(65,194,225,255);MUTED=(83,116,121,255)
font=MOD/'design/fonts/HyliaSerifBeta-Regular.otf'
def canvas(w,h):return Image.new('RGBA',(w*S,h*S))
def line(d,pts,fill=GOLD,width=1):d.line([(round(x*S),round(y*S)) for x,y in pts],fill=fill,width=max(1,round(width*S)),joint='curve')
def poly(d,pts,fill,outline=None):
 q=[(round(x*S),round(y*S)) for x,y in pts];d.polygon(q,fill=fill)
 if outline:line(d,pts+[pts[0]],outline)
def diamond(d,x,y,r=3,color=GOLD):poly(d,[(x,y-r),(x+r,y),(x,y+r),(x-r,y)],color)
def save(im,name):im.resize((im.width//S,im.height//S),Image.Resampling.LANCZOS).save(ART/(name+'.png'));return 'file:wild/'+name+'.png'
def title(text,name,w,h,size,color=PALE):
 im=canvas(w,h);d=ImageDraw.Draw(im);f=ImageFont.truetype(str(font),size*S)
 b=d.textbbox((0,0),text,font=f);x=(w*S-(b[2]-b[0]))/2-b[0];y=(h*S-(b[3]-b[1]))/2-b[1]
 d.text((x,y),text,font=f,fill=color);return save(im,name)
def eye(d,x,y,r=14,color=GOLD):
 # Engraved eye seal: low contrast in the surfaces, bright only at the header.
 line(d,[(x-r,y),(x-r*.5,y-r*.42),(x,y-r*.5),(x+r*.5,y-r*.42),(x+r,y),(x+r*.5,y+r*.4),(x,y+r*.5),(x-r*.5,y+r*.4),(x-r,y)],color)
 d.ellipse(((x-3)*S,(y-3)*S,(x+3)*S,(y+3)*S),outline=color,width=S)
 line(d,[(x,y+r*.5),(x,y+r)],color);diamond(d,x,y+r+3,2,color)
 for off in [-7,0,7]:line(d,[(x+off,y-r*.65),(x+off,y-r)],color)
def surface(w,h,name,kind='panel'):
 im=canvas(w,h);d=ImageDraw.Draw(im);c=14 if kind!='tab' else 10
 pts=[(c,1),(w-c,1),(w-1,c),(w-1,h-c),(w-c,h-1),(c,h-1),(1,h-c),(1,c)]
 poly(d,pts,(11,25,30,253),GOLD)
 # Subtle diagonal slate grain; deterministic and entirely code generated.
 rng=random.Random(w*10000+h)
 for _ in range(w*h//20):
  x=rng.randrange(4,w-4);y=rng.randrange(4,h-4)
  if (x<16 or x>w-16) and (y<16 or y>h-16):continue
  d.point((x*S,y*S),fill=(82,111,112,rng.randrange(12,38)))
 line(d,[(c+3,6),(w-c-3,6),(w-7,c+2),(w-7,h-c-2),(w-c-3,h-7),(c+3,h-7),(7,h-c-2),(7,c+2),(c+3,6)],(62,91,93,255))
 for x,sgn in [(12,1),(w-12,-1)]:
  for y,sy in [(12,1),(h-12,-1)]:
   line(d,[(x,y+sy*15),(x,y),(x+sgn*17,y),(x+sgn*17,y+sy*6),(x+sgn*8,y+sy*6),(x+sgn*8,y+sy*12)],(120,132,113,255))
 if kind=='equipment':
  line(d,[(28,42),(w-28,42)],(66,95,97,255));diamond(d,24,42,2,CYAN);diamond(d,w-24,42,2,CYAN)
  # Quiet circular engraving behind the game icon, rather than a blank box.
  d.arc((40*S,51*S,(w-40)*S,(h-38)*S),10,170,fill=(34,60,66,255),width=S)
  d.arc((40*S,51*S,(w-40)*S,(h-38)*S),190,350,fill=(34,60,66,255),width=S)
  line(d,[(35,h-23),(w-35,h-23)],(43,69,74,255))
 if kind=='tab':
  line(d,[(24,h-13),(w-24,h-13)],(63,111,121,255));diamond(d,w/2,h-13,3,CYAN)
 return save(im,name)
# Full-screen textured slate, used consistently behind the existing pages.
im=canvas(1240,1080);d=ImageDraw.Draw(im);d.rectangle((0,0,im.width,im.height),fill=(8,19,24,255))
for y in range(1080):
 v=int(3+5*math.sin(math.pi*y/1080));d.line((0,y*S,im.width,y*S),fill=(8+v//2,18+v,23+v,255),width=S)
for side in (0,1024):
 for y in range(-80,1100,142):
  line(d,[(side+18,y),(side+18,y+58),(side+48,y+58),(side+48,y+92),(side+22,y+92),(side+22,y+116),(side+92,y+116),(side+92,y+74),(side+176,y+74),(side+176,y+20)],(26,47,52,255),2)
  diamond(d,side+176,y+20,4,(49,66,66,255))
line(d,[(211,12),(211,1068)],(58,79,78,255));line(d,[(1028,12),(1028,1068)],(58,79,78,255))
background=save(im,'slate_background')
equipment=surface(184,192,'equipment_panel','equipment');empty=save(canvas(184,192),'transparent')
arrow=surface(168,188,'arrow_panel','equipment');secondary=surface(168,188,'secondary_panel','equipment')
# Fine square map bezel, leaving all map and touch coordinates intact.
im=canvas(808,808);d=ImageDraw.Draw(im)
for inset,col in [(1,GOLD),(5,(39,88,101,255)),(8,(32,58,63,255))]:
 line(d,[(24,inset),(784,inset),(807-inset,24),(807-inset,784),(784,807-inset),(24,807-inset),(inset,784),(inset,24),(24,inset)],col)
for x,sx in [(13,1),(795,-1)]:
 for y,sy in [(13,1),(795,-1)]:line(d,[(x,y+sy*36),(x,y),(x+sx*36,y),(x+sx*36,y+sy*8),(x+sx*10,y+sy*8),(x+sx*10,y+sy*26),(x+sx*24,y+sy*26)],GOLD,1.5)
bezel=save(im,'map_bezel')
# Header occupies the center gap; metrics descend into the unused center-top map area.
im=canvas(800,146);d=ImageDraw.Draw(im)
poly(d,[(0,0),(800,0),(800,59),(684,59),(668,75),(668,133),(655,145),(145,145),(132,133),(132,75),(116,59),(0,59)],(10,25,31,250))
line(d,[(0,59),(116,59),(132,75),(132,133),(145,145),(655,145),(668,133),(668,75),(684,59),(800,59)],GOLD,1.3)
line(d,[(37,20),(114,20),(130,36),(170,36)],MUTED);line(d,[(630,36),(670,36),(686,20),(763,20)],MUTED)
eye(d,28,24,14);eye(d,772,24,14)
for x in [311,490]:line(d,[(x,91),(x,127)],(46,79,86,255))
header=save(im,'slate_header');brand=title('Wild Companion','brand_hylia',492,54,43)
# Keep all original widgets (including transparent input targets) in original order.
orig=[w for w in ready['widgets'] if not w.get('id','').startswith('wild_')]
assert len(orig)>220
for i in [99,108,117,123]:orig[i].update(src=equipment,tint='#FFFFFFFF')
for i in [100,109,118,124]:orig[i].update(src=empty,tint='#FFFFFFFF')
for i,src in [(88,arrow),(94,secondary)]:orig[i].update(src=src,tint='#FFFFFFFF')
for i in [89,95]:orig[i].update(src=empty,tint='#FFFFFFFF')
# Original hit regions are unchanged; only decoration/readouts within each well move.
for i in [104,105,106,113,114,115]:orig[i]['rect'][1]=188;orig[i]['rect'][3]=4
for i in [104,113,129]:orig[i].update(color='#FF86C9BD',bg='#FF28464D')
for i in [103,112]:orig[i].update(text='Not equipped',text_scale=2,text_min_scale=2,rect=[orig[i]['rect'][0],157,164,0])
orig[119]['rect']=[66,928,84,84]
for i in [121,128]:orig[i].update(text='Not equipped',text_scale=2,rect=[orig[i]['rect'][0],1024,160,0])
for i in [192,193]:orig[i].update(rect=[1132,1021,0,0],text_scale=4)
orig[125]['rect']=[1090,922,84,84];orig[126]['rect']=[1090,922,84,84]
orig[132].update(rect=[1130,1030,0,0],text_scale=2)
# The original circular secondary durability ring becomes a thin continuous bar;
# its authoritative value/guards stay intact and selection/swipe controls stay exact.
orig[195].update(type='bar',rect=[1064,854,136,4],max=100,bg='#FF28464D',color='#FF86C9BD',frame=0)
orig[195].pop('src_names',None)
# Refine native area/readout text: less oversized italic emphasis, calmer hierarchy.
for i in [83,140]:orig[i].update(text_scale=3,color='#FFC4C9B8',italic=False,slant_deg=0)
for i in [159,160,162]:orig[i].update(color='#FFEAE3C8',text_scale=4,text_min_scale=3,line_gap=10)
for i,w,h in [(58,192,236),(59,184,468)]:
 orig[i].update(type='image',src=surface(w,h,'pane_'+str(i)),tint='#FFFFFFFF')
 for k in ['bg','color','frame']:orig[i].pop(k,None)
for i in [60,61]:orig[i].update(bg='#FF4B9CAF')
# Native game time loses the old blue neon outline.
for i in [75,134]:orig[i].update(color='#FFE9E5CA',outline_px=0,outline_color='#00000000',text_scale=4,italic=False,slant_deg=0)
orig[74].update(src=empty,tint='#FFFFFFFF')
# A north-locked map needs a fixed north badge; the old orbiting N otherwise
# crosses the area caption as the upper-screen minimap turns.
for i,r in [(177,[963,164,42,42]),(178,[965,166,38,38]),(179,[975,175,18,20])]:
 orig[i]['rect']=r;orig[i].pop('rotate_bind',None);orig[i].pop('pivot',None)
# The three destinations keep exact original hitboxes, but receive new engraved tabs.
for i,key,text in [(212,'inventory','Inventory'),(215,'map','Map'),(218,'quest','Quests')]:
 orig[i].update(src=surface(228,112,'tab_'+key,'tab'),tint='#FFFFFFFF')
 lab=orig[i+1];lab.update(type='image',rect=[orig[i]['rect'][0]+12,orig[i]['rect'][1]+24,204,46],src=title(text,'tab_text_'+key,204,46,35))
 for k in ['text','text_scale','text_min_scale','fit_text','align','wrap_width','italic','slant_deg','text_role']:lab.pop(k,None)
# Replace the old background at the same layer; never cover a modal with new decoration.
orig[1].update(type='image',src=background);orig[1].pop('bg',None);orig[1].pop('color',None)
orig[2].update(tint='#00000000')
remove={'wild_slate_outer_top','wild_slate_outer_bottom','wild_map_slate_top','wild_map_slate_bottom','wild_map_left_etch','wild_map_right_etch','wild_header_slate','wild_title','wild_output_caption','wild_output_value','wild_output_missing','wild_clock','wild_hours_caption','wild_hours'}
widgets=[w for w in ready['widgets'] if w.get('id') not in remove]
# Insert the new map bezel under the original overlays/pickers.
idx=next(i for i,w in enumerate(widgets) if w.get('id')=='pg_ready_lift_cover')
widgets.insert(idx,dict(type='image',id='wild_map_bezel',rect=[216,60,808,808],src=bezel))
def img(key,r,src,**kw):return dict(type='image',id='wild_'+key,rect=r,src=src,**kw)
def lbl(key,r,text=None,bind=None,scale=2,**kw):
 w=dict(type='label',id='wild_'+key,rect=r,text_scale=scale,color='#FF9BB7B9',align='center',italic=False,slant_deg=0,fit_text=True,max_lines=1)
 if text is not None:w['text']=text
 if bind:w['bind_text']=bind
 w.update(kw);return w
# Header, metrics and labels remain below original modal widgets by gating to Home.
def hud(w):w['need_bind']='wild.home.show';return w
widgets.extend([hud(img('header_v4',[220,0,800,146],header)),hud(img('brand_v4',[374,8,492,54],brand)),hud(lbl('subtitle',[620,65,490,0],'FIELD COMPANION  /  HYRULE',scale=2)),hud(lbl('fps_caption',[444,89,150,0],'OUTPUT FPS')),hud(dict(type='value',id='wild_fps_v4',rect=[444,110,0,0],bind='wild.output.fps',text_scale=3,color='#FF61D0E4',align='center',hide_bind='wild.output.fps',keep_min=0,keep_max=240)),hud(lbl('fps_missing',[444,110,0,0],'—',scale=3,hide_bind='wild.output.fps',keep_min=-1,keep_max=-1)),hud(lbl('time_caption',[620,89,150,0],'LOCAL TIME')),hud(lbl('time_value',[620,110,0,0],bind='wild.clock',scale=3,color='#FFF1E8C7')),hud(lbl('hours_caption_v4',[800,89,145,0],'PLAYED')),hud(lbl('hours_value',[800,110,0,0],bind='wild.played',scale=3,color='#FFF1E8C7'))])
# Hylia equipment captions are rendered inside each newly engraved frame.
for key,text,x,y in [('shield','Shield',16,16),('bow','Bow',1040,16),('rune','Rune',16,872),('weapon','Weapon',1040,872)]:
 widgets.append(hud(img('caption_'+key,[x+18,y+12,148,27],title(text,'caption_'+key,148,27,23))))
for key,text,x,y in [('arrows','Arrows',1048,206),('secondary','Secondary',1048,686)]:
 widgets.append(hud(img('caption_'+key,[x+14,y+12,140,27],title(text,'caption_'+key,140,27,22))))
# Native tabs get understated descriptive subtitles; all three remain destinations.
for x,text in [(366,'EQUIPMENT'),(620,'EXPLORE HYRULE'),(874,'ADVENTURE LOG')]:widgets.append(hud(lbl('tab_hint_'+str(x),[x,1032,210,0],text)))
ready['widgets']=widgets
# Carry the same slate background into native pages without adding global touch layers.
for page in m['pages'][1:]:
 for w in page['widgets']:
  if w.get('rect')==[0,0,1240,1080] and w.get('type')=='rect' and not any(k in w for k in ['on_tap','need_bind','hide_bind']):
   w.update(type='image',src=background);w.pop('bg',None);w.pop('color',None);break
# Metadata only; original actions, font definitions, guarded bridges and load plans stay frozen.
m['wild_visual_revision']='engraved-slate-1'
(DS/'manifest.json').write_text(json.dumps(m,separators=(',',':'),ensure_ascii=False)+'\n')
p=json.loads((OUT/'package.json').read_text());p['version']='0.3.1-ui.1';(OUT/'package.json').write_text(json.dumps(p,indent=2)+'\n')
(OUT/'WILD_ASSETS.json').write_text(json.dumps({'presentation':'Engraved slate: exact original thumb/touch layout; custom equipment frames, three tabs and header', 'headings':{'font':'Hylia Serif Beta 0.009','author':'Omni Jacala / Artsy Omni','source':'https://artsyomni.com/hyliaserif','notice':'HYLIA-SERIF-NOTICE.txt'},'dynamicText':'Original game-resolved BOTW UI font','graphics':'Deterministic code-generated slate panels and background; original game item/rune/weather icons'},indent=2)+'\n')
(OUT/'HYLIA-SERIF-NOTICE.txt').write_text((MOD/'design/fonts/HyliaSerif-NOTICE.txt').read_text())
print('Engraved slate UI: Hylia headings, textured ink surfaces, shaped equipment wells, refined header and three tabs. Original gestures untouched.')
