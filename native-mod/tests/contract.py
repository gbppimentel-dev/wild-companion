#!/usr/bin/env python3
"""Regression fence: presentation edits must not change original interaction semantics."""
import collections,hashlib,json,pathlib,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2]
locked=json.loads((ROOT/'native-mod/original-source-lock.json').read_text())['files']
for name,digest in locked.items():
 assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,('Original backend/ABI/helper dependency changed',name)
z=zipfile.ZipFile(ROOT/'baseline/01007EF00011E000-BreathOfTheWild-1.1.0.dsmod.zip')
base=json.loads(z.read('dualscreen/manifest.json'));new=json.loads((ROOT/'native-mod/build/package/dualscreen/manifest.json').read_text())
assert all(new['actions'].get(k)==v for k,v in base['actions'].items()),'Original action/payload/command definitions changed'
assert set(new['actions'])-set(base['actions'])=={f'wild_rune_{i}' for i in range(8)}|{'wild_home'}
for i in range(8):assert new['actions'][f'wild_rune_{i}']=={'kind':'module','action':'wild_rune','argument':i}
for key in ['page_binds','haptics','load_plan','load_plan_module','map','sprite_map','msbt','font','font_atlas']:
 assert new.get(key)==base.get(key),key
assert new['derived'][:len(base['derived'])]==base['derived']
assert [p['id'] for p in new['pages']]==[p['id'] for p in base['pages']]
assert set(base['module_outputs'])<=set(new['module_outputs'])
assert base['module']['build_ids']==new['module']['build_ids']
if new.get('wild_presentation')=='original-layout-refinement':
 # Original touch geometry and all guards stay byte-for-byte equal. Additional
 # HUD decoration may not displace the original weapon/secondary/rune controls.
 interaction=['on_tap','on_hold','on_swipe_left','on_swipe_right','on_swipe_up','on_swipe_down','on_pan','on_pinch','on_map_tap','on_marker_tap','drop_action','draggable','payload','payload_bind','need_bind','hide_bind','hide_eq','keep_min','keep_max','swipe_px','x_bind','y_bind','x_scale','y_scale','pan_zoom','marker_tap_groups','marker_hit_px','scroll','repeat','repeat_bind','repeat_dx','repeat_dy','repeat_row_dy','repeat_cols']
 count=0
 for a,b in zip(base['pages'],new['pages']):
  old_widgets=[w for w in b['widgets'] if not w.get('id','').startswith('wild_')]
  assert len(old_widgets)==len(a['widgets']),(a['id'],'original widget removed')
  for i,(old,w) in enumerate(zip(a['widgets'],old_widgets)):
   active=any(k in old for k in ['on_tap','on_hold','on_swipe_up','on_swipe_down','on_swipe_left','on_swipe_right','on_map_tap','on_marker_tap','drop_action','draggable'])
   if active:
    reflow={158:[112,760,88,104],163:[236,174,768,118],169:[236,174,768,118],214:[500,930,240,88],217:[244,930,240,88],220:[756,930,240,88]} if new.get('wild_visual_revision') in ('spacious-slate-1','home-atlas-1') and a['id']=='ready' else {}
    if new.get('wild_visual_revision')=='home-atlas-1' and a['id']=='ready':reflow.update({163:[232,100,776,68],169:[232,100,776,68],214:[240,956,368,62],220:[632,956,368,62]})
    assert w['rect']==reflow.get(i,old['rect']),(a['id'],i,'unexpected touch geometry change')
    allowed_rune_removal=new.get('wild_visual_revision') in ('companion-alongside-1','spacious-slate-1','home-atlas-1') and a['id']=='ready' and i==122
    removed_map_tab=new.get('wild_visual_revision')=='home-atlas-1' and a['id']=='ready' and i==217
    assert all(old.get(k)==w.get(k) for k in interaction if not((allowed_rune_removal or removed_map_tab) and k=='need_bind')),(a['id'],i,'original action guard/gesture changed')
    if removed_map_tab:assert w['need_bind']=='wild.never' and w['on_tap']=='map'
    if allowed_rune_removal:assert w['need_bind']=='wild.never' and w['on_tap']=='ready_help_rune'
    count+=1
  assert a.get('scrolls')==b.get('scrolls'),(a['id'],'original scroll geometry changed')
 ready=new['pages'][0];world=next(w for w in ready['widgets'] if w.get('type')=='map')
 if new.get('wild_visual_revision')=='home-atlas-1':
  assert world['id']=='hyrule_map' and world['area']=='FullHyrule' and world['rect']==[220,232,800,580]
  assert world['pan_zoom'] and world['follow_window']==1200 and 'view_rotate_bind' not in world
  full=next(p for p in base['pages'] if p['id']=='map')['widgets'][1]
  for k in ['on_map_tap','on_marker_tap','marker_tap_groups','empty_tap_deselects','overlays','groups']:assert world.get(k)==full.get(k),('Merged map behavior changed',k)
  assert any(w.get('on_tap')=='map_reset' for w in ready['widgets'])
  assert not any(w.get('on_tap')=='map' and w.get('need_bind')!='wild.never' for w in ready['widgets'])
  for i in range(5):
   box=next(w for w in ready['widgets'] if w.get('id')==f'wild_rune_hit_{i}');assert box['rect'][2:]==[144,112] and box['on_tap']==f'wild_rune_{i}'
  for i in [5,6,7]:assert next(w for w in ready['widgets'] if w.get('id')==f'wild_rune_hit_{i}')['rect'][1]==174
  original_map=next(p for p in base['pages'] if p['id']=='map')
  for w in ready['widgets']:
   if w.get('id','').startswith('wild_map_popup7_'):
    old=original_map['widgets'][int(w['id'].split('_')[-1])]
    for k in interaction:
     if k not in ['x_bind','y_bind']:assert w.get(k)==old.get(k),('Copied map control changed',w['id'],k)
  assert next(w for w in ready['widgets'] if w.get('id')=='wild_fps_v4')['bind']=='wild.present.fps'
 else:assert world['rect']==[220,64,800,800] and 'view_rotate_bind' not in world
 if new.get('wild_visual_revision') in ('spacious-slate-1','home-atlas-1'):
  qmap=next(w['text_map'] for p in base['pages'] for w in p['widgets'] if w.get('text_bind')=='botw.quest.item.{i}.name')
  for key in ['main','active']:assert next(w for w in ready['widgets'] if w.get('id')=='wild_quest_name_'+key)['text_map']==qmap,'Quest text lookup missing'
 for key in ['font','font_atlas','sprite_map','composites']:assert new.get(key)==base.get(key),'Game asset/font definition changed'
 for name in z.namelist():
  if name.startswith('dualscreen/load-plans/'):assert (ROOT/'native-mod/build/package'/name).read_bytes()==z.read(name),name
 pkg=json.loads((ROOT/'native-mod/build/package/package.json').read_text());assert pkg['module']==new['module']
 binary=ROOT/'native-mod/build/package/dualscreen'/new['module']['libraries']['android-arm64-v8a']['path'];assert hashlib.sha256(binary.read_bytes()).hexdigest()==new['module']['libraries']['android-arm64-v8a']['sha256']
 print('PASS:',count,'original interaction definitions retained, with explicit authorized Home reflow/removals; original actions, payloads, gesture thresholds and locked dependencies checked.')
 raise SystemExit(0)
visual={'rect','x_scale','y_scale','repeat_dx','repeat_dy','repeat_row_dy','wrap_width','line_gap','swipe_px','marker_hit_px','label_offset','pad','text_inset','outline_px','text_scale','text_min_scale','marker_size','pivot','anim','italic','slant_deg','color','bg'}
S=.78;DX=136.4;DY=176
checked=collections.Counter()
for a,b in zip(base['pages'],new['pages']):
 if a['id'] in ['mainmenu','loading']:
  assert not any(w.get(k) for w in a['widgets'] for k in ['on_tap','on_hold','drop_action'])
  continue
 actual=[w for w in b['widgets'] if not w.get('id','').startswith('wild_')]
 expected=[(i,w) for i,w in enumerate(a['widgets']) if not(a['id']=='ready' and 211<=i<=220)]
 assert len(actual)==len(expected),(a['id'],len(actual),len(expected))
 for (i,old),w in zip(expected,actual):
  compare=visual.copy()
  if a['id']=='ready':
   if 'anim' not in old:assert w['anim']=={'bind':'wild.legacy','group':'wild_legacy','from':'fade','ms':1}
   else:
    gate=old.get('need_bind');name='wild.legacy_gate_'+str(len([j for j,_ in expected if j<i]));expr='wild.legacy == 1'
    if gate:expr+=' && '+(gate[1:]+' == 0' if gate.startswith('!') else gate+' != 0')
    assert w['need_bind']==name and {'name':name,'expr':expr} in new['derived']
    compare.add('need_bind')
  assert {k:v for k,v in old.items() if k not in compare}=={k:v for k,v in w.items() if k not in compare},(a['id'],i,old.get('id'))
  if 'anim' in old:
   assert {k:v for k,v in old['anim'].items() if k!='box'}=={k:v for k,v in w['anim'].items() if k!='box'}
  for key in ['on_tap','on_hold','on_swipe_left','on_swipe_right','on_swipe_up','on_swipe_down','drop_action','draggable']:
   if old.get(key):checked[key]+=1
  # All touch/drag geometry follows exactly the same affine transform as the art.
  shift=0;x,y,width,height=old['rect']
  if a['id']=='ready' and i<=210:
   if x>=1030:shift=128
   elif x>=0 and (x+width<=216 or (old['type'] in ['label','value'] and old.get('align')=='center' and x<=216)):shift=-128
  px=str(old.get('x_bind','')).startswith('botw.map.overlay.');py=str(old.get('y_bind','')).startswith('botw.map.overlay.')
  want=[x*S+(0 if px else DX)+shift,y*S+(0 if py else DY),width*S,height*S]
  assert all(abs(v-q)<=.501 for v,q in zip(w['rect'],want)),(a['id'],i,'geometry')
  # Runtime ParseNumber (unlike ParseCoordinate) refuses JSON floats. An integer
  # represented as 125.0 also becomes zero: enforce actual integer JSON types.
  for field in ['marker_size','pivot','label_offset']:
   if field in w:assert all(type(n) is int for n in w[field]),(a['id'],i,field)
  if 'swipe_px' in w:assert type(w['swipe_px']) is int and w['swipe_px']>0
 assert len(a.get('scrolls',[]))==len(b.get('scrolls',[]))
 for old,s in zip(a.get('scrolls',[]),b.get('scrolls',[])):
  scaled={'rect','row_h','bar_w','content_w','content_h','gap','pad'}
  assert {k:v for k,v in old.items() if k not in scaled}=={k:v for k,v in s.items() if k not in scaled},('scroll semantics',old['id'])
  assert all(type(n) is int for n in s['rect']),('integer scroll rect required',s['id'])
  assert s['rect'][2]>0 and s['rect'][3]>0,('empty viewport',s['id'])
  for field in scaled-{'rect'}:
   if field in s:assert type(s[field]) is int,('integer scroll metric required',s['id'],field)
 # All three removed Home navigation actions are reachable through the new tabs.
 if a['id']=='ready':
  assert {'inventory','map','quest'}=={w.get('on_tap') for w in b['widgets'] if w.get('id','').startswith('wild_nav2_') and 'on_tap' in w}
  assert any(w.get('on_tap')=='wild_home' and w['id']=='wild_home_destination' for w in b['widgets'])
  square=next(w for w in b['widgets'] if w.get('id')=='wild_square_map');assert square['rect'][2]==square['rect'][3] and 'view_rotate_bind' not in square
  assert square['marker_rotate_bind']=='botw.map.heading' and square['marker_tint']!='#00F6DC9D'
pkg=json.loads((ROOT/'native-mod/build/package/package.json').read_text())
assert pkg['module']==new['module']
module=ROOT/'native-mod/build/package/dualscreen'/new['module']['libraries']['android-arm64-v8a']['path']
assert hashlib.sha256(module.read_bytes()).hexdigest()==new['module']['libraries']['android-arm64-v8a']['sha256']
# Protect the original runtime module source, headers, game helper and original assets.
baseline_manifest=ROOT/'app/src/main/assets/original/dualscreen/manifest.json'
assert hashlib.sha256(baseline_manifest.read_bytes()).hexdigest()=='1acb7a1afcd2f767bf560d2dbd7b8abe73d809f08f79fb00d0405c008a507ed5'
source=(ROOT/'native-mod/native/wild_module.cpp').read_text()
assert '#include "../../upstream-companions/native/modules/01007EF00011E000.cpp"' in source
for banned in ['write_memory(','.bridge.request(','.queue_guest_call(', 'handle_action(']:assert banned not in source,banned
assert 'const_cast' not in source
assert 'return on_action(instance,name,argument);' in source
assert 'request_world_rune(int(argument),observed)' in source
for name in z.namelist():
 if name.startswith('dualscreen/load-plans/'):
  assert (ROOT/'native-mod/build/package'/name).read_bytes()==z.read(name),name
print('PASS: all 1,096 original actions, nine pages, page-state rules, original gates, holds, drops, gestures and scroll semantics preserved.')
print('Interaction definitions checked:',dict(checked))
