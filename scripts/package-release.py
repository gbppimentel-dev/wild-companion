#!/usr/bin/env python3
"""Add public docs/notices to a playtested mod without changing runtime entries."""
from pathlib import Path
import argparse,hashlib,zipfile,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('archive',type=Path);args=p.parse_args()
out=ROOT/'dist'/args.archive.name;out.parent.mkdir(exist_ok=True)
assert out.resolve()!=args.archive.resolve(),'Use a separate input artifact'
readme="Wild Companion Home Atlas0.4.0\n\nProject/source: https://github.com/gbppimentel-dev/wild-companion\nInstall: Peanuts Native > Dual-screen companions > Install from file.\nTarget: AYN Thor / Android13 / BOTW1.6.0 / Peanuts Native0.1.8.\nClose the game before updating. Keep the ZIP intact.\nKnown issue: apples/baked apples may be consumed through suggestions without healing; use the native game food menu.\nCode: GPL-3.0-or-later. Original backend: igawa6/eden-duo-companions.\nSee THIRD_PARTY_NOTICES.md and the project setup/compatibility/validation guides.\n"
replace={'README.txt':readme.encode(),'README-HOME-ATLAS.md':(ROOT/'README.md').read_bytes(),'THIRD_PARTY_NOTICES.md':(ROOT/'THIRD_PARTY_NOTICES.md').read_bytes(),'Rajdhani-OFL.txt':(ROOT/'native-mod/design/fonts/Rajdhani-OFL.txt').read_bytes()}
with zipfile.ZipFile(args.archive) as src,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as dst:
 for n in sorted(set(src.namelist())|set(replace)):
  data=replace[n] if n in replace else src.read(n)
  info=zipfile.ZipInfo(n,(2026,12,2,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16;dst.writestr(info,data)
with zipfile.ZipFile(args.archive) as a,zipfile.ZipFile(out) as b:
 for n in a.namelist():
  if n not in replace:assert a.read(n)==b.read(n),n
out.with_suffix(out.suffix+'.sha256').write_text(hashlib.sha256(out.read_bytes()).hexdigest()+'  '+out.name+'\n')
subprocess.run([sys.executable,str(ROOT/'tests/release-audit.py'),str(out)],check=True)
print(out)
