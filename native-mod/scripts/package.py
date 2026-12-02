#!/usr/bin/env python3
"""Validate and reproducibly archive the native UI package (no APK/private assets)."""
import importlib.util,json,pathlib,stat,zipfile,hashlib,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2]
subprocess.run([sys.executable,str(ROOT/'native-mod/tests/contract.py')],check=True)
source=ROOT/'upstream-companions/tools/build_dualscreen_package.py'
spec=importlib.util.spec_from_file_location('original_packager',source)
packager=importlib.util.module_from_spec(spec);spec.loader.exec_module(packager)
folder=ROOT/'native-mod/build/package'
packager.validate_staged_package(folder,json.loads((folder/'package.json').read_text()),'01007EF00011E000')
dest=ROOT/('dist/WildCompanion-Mod-'+json.loads((folder/'package.json').read_text())['version']+'.dsmod.zip');dest.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for p in sorted(folder.rglob('*')):
  if p.is_symlink():raise RuntimeError('No symlinks in release package')
  name=p.relative_to(folder).as_posix()+('/' if p.is_dir() else '')
  info=zipfile.ZipInfo(name,(2026,11,26,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
  info.external_attr=((stat.S_IFDIR|0o755) if p.is_dir() else (stat.S_IFREG|0o644))<<16
  z.writestr(info,b'' if p.is_dir() else p.read_bytes())
print(dest,'SHA256',hashlib.sha256(dest.read_bytes()).hexdigest())
