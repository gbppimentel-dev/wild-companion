#!/usr/bin/env python3
"""Validate a public native-mod asset and original-action/manifest integrity."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,zipfile
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('archive',type=Path);args=p.parse_args()
with zipfile.ZipFile(args.archive) as z,zipfile.ZipFile(ROOT/'baseline/01007EF00011E000-BreathOfTheWild-1.1.0.dsmod.zip') as b:
 assert z.testzip() is None
 for n in z.namelist():
  q=PurePosixPath(n);assert not q.is_absolute() and '..' not in q.parts,n
  assert not any(t in q.parts for t in ['device-private','signing','.git']),n
  assert q.suffix.lower() not in ['.apk','.dll','.nsp','.nca','.xci','.nup','.jks','.keystore','.otf','.ttf'],n
 m=json.loads(z.read('dualscreen/manifest.json'));base=json.loads(b.read('dualscreen/manifest.json'));pkg=json.loads(z.read('package.json'))
 assert pkg['version']=='0.4.0-peanuts.1'
 for k,v in base['actions'].items():assert m['actions'][k]==v,k
 for k in ['page_binds','load_plan','load_plan_module','map','sprite_map','msbt','font','font_atlas']:assert m.get(k)==base.get(k),k
 lib=m['module']['libraries']['android-arm64-v8a'];assert hashlib.sha256(z.read('dualscreen/'+lib['path'])).hexdigest()==lib['sha256']
 assert pkg['module']==m['module']
 for n in b.namelist():
  if n.startswith('dualscreen/load-plans/'):assert z.read(n)==b.read(n),n
 world=next(w for w in m['pages'][0]['widgets'] if w['type']=='map');assert world['area']=='FullHyrule' and world['pan_zoom'] and world['follow_window']==1200 and 'view_rotate_bind' not in world
 assert {'map_ui_pins','map_ui_stamps','map_ui_layers','map_reset'}<=set(w.get('on_tap') for w in m['pages'][0]['widgets'])
 assert not any(w.get('on_tap')=='map' and w.get('need_bind')!='wild.never' for w in m['pages'][0]['widgets'])
 for n in ['LICENSE','ORIGINAL_SOURCE.txt','HYLIA-SERIF-NOTICE.txt','THIRD_PARTY_NOTICES.md','Rajdhani-OFL.txt']:assert n in z.namelist(),n
print('PASS: native release CRC, paths, original actions/load plans, module checksum, merged map and notices')
