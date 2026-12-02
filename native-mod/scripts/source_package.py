#!/usr/bin/env python3
"""Archive tracked corresponding source, excluding toolchains and private inputs."""
from pathlib import Path
import hashlib,json,subprocess,zipfile
ROOT=Path(__file__).resolve().parents[2]
version=json.loads((ROOT/'compatibility.json').read_text())['version']
paths=subprocess.check_output(['git','-C',str(ROOT),'ls-files','-z']).decode().split('\0')
out=ROOT/'dist'/('WildCompanion-Source-'+version+'.zip');out.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for name in sorted(n for n in paths if n):
  p=ROOT/name
  if p.is_symlink() or any(t in p.parts for t in ['device-private','signing','.venv','.toolchains','__pycache__']) or p.suffix.lower() in ['.otf','.jks','.keystore','.apk','.dll','.nsp','.nca','.xci','.nup']:
   raise SystemExit('Refused non-source/private input: '+name)
  info=zipfile.ZipInfo(name,(2026,12,2,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=(0o100755 if p.stat().st_mode&0o111 else 0o100644)<<16;z.writestr(info,p.read_bytes())
out.with_suffix('.zip.sha256').write_text(hashlib.sha256(out.read_bytes()).hexdigest()+'  '+out.name+'\n')
print(out)
