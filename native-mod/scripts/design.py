#!/usr/bin/env python3
"""Build a presentation fork from immutable baseline bytes. No game action edits."""
import copy,hashlib,json,pathlib,re,shutil,zipfile,math
from PIL import Image,ImageDraw,ImageFont
ROOT=pathlib.Path(__file__).resolve().parents[2]
HERE=ROOT/'native-mod';OUT=HERE/'build/package';DS=OUT/'dualscreen';ART=DS/'wild'
S=.78;DX=136.4;DY=176
BASE=ROOT/'baseline/01007EF00011E000-BreathOfTheWild-1.1.0.dsmod.zip'
assert hashlib.sha256(BASE.read_bytes()).hexdigest()=='d15996f09ea850fe406d94545d530c61b6bc66680b36efe96578d13367ff998b'
if OUT.exists():shutil.rmtree(OUT)
with zipfile.ZipFile(BASE) as z:z.extractall(OUT)
ART.mkdir(parents=True,exist_ok=True)
original=json.loads((DS/'manifest.json').read_text());m=copy.deepcopy(original)
fonts=ROOT/'app/src/main/assets/design/fonts'
def font(size,heading=False):return ImageFont.truetype(str(fonts/('Cinzel.ttf' if heading else 'Manrope.ttf')),size)
def text_asset(name,text,size,color='#ece9d6',heading=False):
 f=font(size,heading);box=f.getbbox(text);im=Image.new('RGBA',(box[2]-box[0]+6,box[3]-box[1]+6));d=ImageDraw.Draw(im);d.text((3-box[0],3-box[1]),text,font=f,fill=color);im.save(ART/(name+'.png'));return im.size
def image(name,rect,**kwargs):return dict(type='image',id='wild_'+name,rect=rect,src='file:wild/'+name+'.png',**kwargs)
def rect(name,r,bg,color='#00000000',frame=0):return dict(type='rect',id='wild_'+name,rect=r,bg=bg,color=color,frame=frame)
def label(name,r,text=None,bind=None,scale=5,color='#FFEAE7D4',**kw):
 w=dict(type='label',id='wild_'+name,rect=r,text_scale=scale,color=color,italic=False,align='center',**kw)
 if text is not None:w['text']=text
 if bind:w['bind_text']=bind
 return w
def asset_text(name,text,size,x,y,heading=False,color='#ece9d6'):
 w,h=text_asset(name,text,size,color,heading);return image(name,[x,y,w,h])

# All new artwork is code-drawn UI, not extracted game content. Antialiased logo.
im=Image.new('RGBA',(256,256));d=ImageDraw.Draw(im);gold='#d9c58d';blue='#69d4dd'
d.ellipse((20,20,236,236),outline=gold,width=3)
d.arc((32,32,224,224),205,335,fill=blue,width=5)
d.line([(48,130),(128,82),(208,130),(128,167),(48,130)],fill=gold,width=5)
d.ellipse((105,108,151,154),outline=blue,width=5);d.ellipse((122,119,134,143),fill=blue)
d.polygon([(128,46),(112,74),(144,74)],fill=gold)
d.line([(128,170),(128,210)],fill=gold,width=4)
d.polygon([(128,224),(117,207),(139,207)],fill=blue)
for x in [76,128,180]:d.line((x,65,x,83),fill=gold,width=4)
im.resize((88,88),Image.Resampling.LANCZOS).save(ART/'crest.png')
title=asset_text('title','Wild Companion',36,124,18,True)
subtitle=asset_text('subtitle','THE LEGEND OF ZELDA  /  BREATH OF THE WILD',11,127,65,color='#9bada9')
fps_caption=asset_text('fps_caption','GAME FPS',10,763,76,color='#9bada9')
clock_caption=asset_text('clock_caption','LOCAL TIME',10,913,76,color='#9bada9')
hours_caption=asset_text('hours_caption','HOURS TRACKED',10,1094,76,color='#9bada9')
footer_caption=asset_text('input_caption','CONTROLS',9,16,1040,color='#8fa6a4')

tab_labels=['Home','Inventory','Map','Quest']
for index,name in enumerate(tab_labels):
 for active in (False,True):
  im=Image.new('RGBA',(294,58));d=ImageDraw.Draw(im)
  d.rounded_rectangle((1,1,292,56),radius=9,fill='#163138' if active else '#0b171d',outline='#7bcfd1' if active else '#34464a',width=1)
  if active:d.line((20,55,274,55),fill='#d9c58d',width=3)
  f=font(20,True);b=d.textbbox((0,0),name,font=f);d.text(((294-(b[2]-b[0]))/2,25-(b[3]+b[1])/2),name,font=f,fill='#f0e5c3' if active else '#96aaa8')
  # Small diamond is a game-themed indicator; no touch interception of its own.
  if active:d.polygon([(28,24),(33,29),(28,34),(23,29)],fill='#74d5dd')
  im.save(ART/(f'tab_{index}_{int(active)}.png'))

keys=['A','B','X','Y','L','R','ZL','ZR','Minus','Plus','L3','R3','Up','Down','Left','Right','LS','RS']
captions=['A','B','X','Y','L','R','ZL','ZR','−','+','L3','R3','↑','↓','←','→','LS','RS']
for i,(key,caption) in enumerate(zip(keys,captions)):
 for active in (False,True):
  im=Image.new('RGBA',(43,36));d=ImageDraw.Draw(im);c=['#7cbcb2','#c17f77','#7b9dbd','#c5b478'][i] if i<4 else '#9baca4'
  d.rounded_rectangle((2,2,40,33),radius=13 if i<4 else 5,fill='#245059' if active else '#101c21',outline='#83e5e9' if active else '#415457',width=2 if active else 1)
  f=font(12);b=d.textbbox((0,0),caption,font=f);d.text(((43-b[2]+b[0])/2,17-(b[3]+b[1])/2),caption,font=f,fill='#fff3cc' if active else c)
  im.save(ART/(f'key_{key}_{int(active)}.png'))

# Replace only generated command-bar decoration, keeping its exact declared sizes
# and pressed-art margins. Game artwork and all original baseline files stay pinned.
for p in (DS/'assets').glob('cmdbar-*.png'):
 match=re.fullmatch(r'cmdbar-(\d+)x(\d+)-normal(?:-pressed-(\d+)-(\d+)-(\d+)-(\d+))?\.png',p.name)
 if not match:continue
 w,h=map(int,match.groups()[:2]);pads=[int(x or 0) for x in match.groups()[2:]];l,t,r,b=pads
 im=Image.new('RGBA',(w+l+r,h+t+b));d=ImageDraw.Draw(im)
 if any(pads):d.rounded_rectangle((l-5,t-5,l+w+4,t+h+4),radius=10,outline='#65d7dc',width=4)
 d.rounded_rectangle((l+1,t+1,l+w-2,t+h-2),radius=8,fill='#10262d',outline='#6d8175',width=2)
 d.line((l+14,t+6,l+w-14,t+6),fill='#35565b',width=1)
 d.line((l+10,t+h-5,l+w-10,t+h-5),fill='#b5a575',width=2)
 im.save(p)

# Keep the original 101 stamina states/bindings, with much smaller code-generated
# textures. The logical rect is unchanged; decoding them no longer requires 101
# separate 836x836 RGBA images (~269 MiB before cache eviction).
for p in (DS/'assets').glob('stamina-*.png'):
 match=re.fullmatch(r'stamina-(\d+)\.png',p.name)
 if not match:continue
 percent=int(match[1]);im=Image.new('RGBA',(1024,1024));d=ImageDraw.Draw(im)
 if percent:d.arc((18,18,1006,1006),-90,-90+3.6*percent,fill='#a1d956',width=9)
 im.resize((256,256),Image.Resampling.LANCZOS).save(p)

def translate_widget(w,page,index):
 w=copy.deepcopy(w);x,y,width,height=w['rect']
 projected=lambda a:str(w.get(a+'_bind','')).startswith('botw.map.overlay.')
 shift=0
 # The original Home rails re-anchor to the physical edges. Every image, label,
 # tap target and swipe target in each rail receives the same transform.
 if page=='ready' and index<=210:
  if x>=1030:shift=128
  elif x>=0 and (x+width<=216 or (w['type'] in ['label','value'] and w.get('align')=='center' and x<=216)):shift=-128
 w['rect']=[round(x*S+(0 if projected('x') else DX)+shift),round(y*S+(0 if projected('y') else DY)),round(width*S),round(height*S)]
 for axis in ['x','y']:
  if axis+'_bind' in w and not projected(axis):w[axis+'_scale']=w.get(axis+'_scale',1)*S
 for k in ['repeat_dx','repeat_dy','repeat_row_dy','wrap_width','line_gap','swipe_px','marker_hit_px','text_inset','outline_px']:
  if isinstance(w.get(k),(int,float)):w[k]=round(w[k]*S)
 if 'pad' in w and w['type']!='value':w['pad']=round(w['pad']*S)
 if isinstance(w.get('label_offset'),list):w['label_offset']=[round(v*S) for v in w['label_offset']]
 for k in ['text_scale','text_min_scale']:
  if k in w:w[k]=max(1,round(w[k]*S))
 if 'marker_size' in w:w['marker_size']=[round(v*S) for v in w['marker_size']]
 if 'pivot' in w:w['pivot']=[round(v*S) for v in w['pivot']]
 if isinstance(w.get('anim'),dict) and isinstance(w['anim'].get('box'),list):
  a=w['anim']['box'];w['anim']['box']=[round(a[0]*S+DX),round(a[1]*S+DY),round(a[2]*S),round(a[3]*S)]
 # The original description reflow and game font remain intact. Upright captions
 # and a cooler ivory improve legibility without replacing the metrics contract.
 if w.get('italic'):w['italic']=False;w['slant_deg']=0
 if w.get('color')=='#FFFFFCC6':w['color']='#FFE8E5D3'
 if w.get('bg') in ['#FF000000','#FF0C0F11','#FF140F0A']:w['bg']='#FF0B171D'
 if page=='ready' and index==1:w['bg']='#00000000'
 return w

for page,base in zip(m['pages'],original['pages']):
 pid=page['id'];content=[]
 for i,w in enumerate(base['widgets']):
  # Old Home navigation is replaced by the same page actions in the new tabs.
  if pid=='ready' and 211<=i<=220:continue
  content.append(translate_widget(w,pid,i))
 scrolls=[]
 for scroll in base.get('scrolls',[]):
  s=copy.deepcopy(scroll);x,y,w,h=s['rect'];s['rect']=[round(x*S+DX),round(y*S+DY),round(w*S),round(h*S)]
  for k in ['row_h','bar_w','content_w','content_h','gap','pad']:
   if isinstance(s.get(k),(int,float)):s[k]=round(s[k]*S)
  scrolls.append(s)
 page['scrolls']=scrolls
 active=0 if pid in ['ready','mainmenu','loading'] else 1 if pid in ['inventory','recipes'] else 2 if pid=='map' else 3
 shell=[rect('background',[0,0,1240,1080],'#FF08141A'),rect('header',[0,0,1240,105],'#FF0C1B22'),image('crest',[20,8,88,88]),title,subtitle,
  rect('header_rule',[16,104,1208,1],'#FF53625A'),rect('fps_rule',[740,20,1,65],'#FF35484A'),rect('clock_rule',[864,20,1,65],'#FF35484A'),rect('hours_rule',[1054,20,1,65],'#FF35484A'),fps_caption,clock_caption,hours_caption,
  dict(type='value',id='wild_fps',rect=[795,26,0,0],bind='wild.fps',need_bind='wild.fps.valid',text_scale=6,color='#FFECE7D2',align='center'),
  label('fps_wait',[795,26,0,0],text='--',scale=6,need_bind='!wild.fps.valid'),label('clock',[958,29,0,0],bind='wild.clock',scale=5),label('played',[1150,26,0,0],bind='wild.played',scale=6),
  rect('content_rule_left',[8,176,1,842],'#FF294248'),rect('content_rule_right',[1231,176,1,842],'#FF294248')]
 for i,action in enumerate(['ready','inventory','map','quest']):
  shell.append(image(f'tab_{i}_{int(i==active)}',[16+i*305,112,294,58]))
  hit=dict(type='rect',id=f'wild_tab_{i}_hit',rect=[16+i*305,112,294,58],color='#00000000',frame=0,on_tap=action)
  # Avoid switching away while a native held selector, drag or contextual modal is active.
  if pid=='ready':hit['need_bind']='pp_ready_base'
  elif pid not in ['mainmenu','loading']:hit['need_bind']='!botw.warp.confirm'
  else:hit['need_bind']='botw.actions_ready'
  shell.append(hit)
 footer=[rect('input_bg',[0,1022,1240,58],'#FF09171C'),rect('input_rule',[16,1022,1208,1],'#FF48564E'),footer_caption]
 for i,k in enumerate(keys):
  x=110+i*58
  footer.append(image(f'key_{k}_0',[x,1032,43,36]))
  footer.append(image(f'key_{k}_1',[x,1032,43,36],need_bind='wild.input.'+k))
 footer.append(rect('input_status',[1182,1045,6,6],'#FF71D3D9'))
 footer[-1]['need_bind']='wild.input.available'
 page['widgets']=shell+content+footer

m['name']='Wild Companion';m['background']='#FF08141A'
m['module_outputs']+=['wild.clock','wild.played','wild.fps','wild.fps.valid','wild.input.available']+['wild.input.'+k for k in keys]
module=HERE/'build/01007EF00011E000.so'
if module.exists():
 dest=DS/'modules/android-arm64-v8a/01007EF00011E000.so';shutil.copy2(module,dest);m['module']['libraries']['android-arm64-v8a']['sha256']=hashlib.sha256(dest.read_bytes()).hexdigest()
 # This presentation fork is built and verified for Android on Thor only.
 m['module']['libraries']={'android-arm64-v8a':m['module']['libraries']['android-arm64-v8a']}
 shutil.rmtree(DS/'modules/linux-x86_64',ignore_errors=True)
for name in ['input-reader','input.jar']:
 shutil.copy2(HERE/'build'/name,ART/name)
(DS/'manifest.json').write_text(json.dumps(m,separators=(',',':'),ensure_ascii=False)+'\n')
package=json.loads((OUT/'package.json').read_text());package['name']='Wild Companion';package['version']='0.1.0-ui.1';package['module']=copy.deepcopy(m['module']);(OUT/'package.json').write_text(json.dumps(package,indent=2)+'\n')
for p in fonts.glob('*OFL.txt'):shutil.copy2(p,OUT/p.name)
(OUT/'WILD_ASSETS.json').write_text(json.dumps({'newArtwork':'Code-drawn Sheikah-inspired UI. Not extracted game art.','typefaces':['Cinzel / SIL OFL 1.1','Manrope / SIL OFL 1.1'],'references':['https://github.com/gbppimentel-dev/snap-companion','https://github.com/gbppimentel-dev/underworld-companion','https://github.com/gbppimentel-dev/new-eridu-companion'],'original':'Original game art and font remain read from owner ROMFS.','baselineSha256':hashlib.sha256(BASE.read_bytes()).hexdigest()},indent=2)+'\n')
provenance=json.loads((DS/'ASSETS.provenance.json').read_text())
for pattern in ['assets/stamina-[0-9][0-9][0-9].png','assets/cmdbar-*.png','wild/*.png']:
 provenance['files'][pattern]={'origin':'generated','source':'native-mod/scripts/design.py — original geometry contract; new code-drawn presentation. Branding uses Cinzel/Manrope, SIL OFL 1.1; notices in package root.'}
(DS/'ASSETS.provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
shutil.copy2(ROOT/'LICENSE',OUT/'LICENSE')
shutil.copy2(HERE/'README.txt',OUT/'README.txt')
(OUT/'ORIGINAL_SOURCE.txt').write_text('Original: igawa6/eden-duo-companions, GPL-3.0-or-later.\nhttps://github.com/igawa6/eden-duo-companions/tree/78454189efc13a5f9d59a615fcd4fe46f6cb9b01\nWild presentation adapter includes original gameplay translation unit verbatim.\nMatching source is supplied separately with this native UI build.\n')
print('Generated',OUT,'— original actions, page binds, gates and gameplay source retained')
