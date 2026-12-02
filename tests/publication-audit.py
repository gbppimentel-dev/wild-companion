#!/usr/bin/env python3
"""Check public source boundaries, pinned inputs, syntax and documentation links."""
from pathlib import Path
import hashlib,json,re,subprocess,ast
ROOT=Path(__file__).resolve().parents[1]
lock=json.loads((ROOT/'native-mod/original-source-lock.json').read_text())['files']
for name,want in lock.items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==want,name
base=ROOT/'baseline/01007EF00011E000-BreathOfTheWild-1.1.0.dsmod.zip'
assert hashlib.sha256(base.read_bytes()).hexdigest()=='d15996f09ea850fe406d94545d530c61b6bc66680b36efe96578d13367ff998b'
try:names=subprocess.check_output(['git','-C',str(ROOT),'ls-files','-z'],stderr=subprocess.DEVNULL).decode().split('\0');paths=[ROOT/n for n in names if n]
except subprocess.CalledProcessError:paths=[p for p in ROOT.rglob('*') if p.is_file() and not {'.git','build','dist','.venv','__pycache__'}.intersection(p.relative_to(ROOT).parts)]
if not paths:paths=[p for p in ROOT.rglob('*') if p.is_file() and not {'.git','build','dist','.venv','__pycache__'}.intersection(p.relative_to(ROOT).parts)]
assert paths,'No publication files'
for p in paths:
 n=p.relative_to(ROOT);assert not p.is_symlink(),n
 assert not {'device-private','signing','.toolchains','.venv','__pycache__'}.intersection(n.parts),n
 assert p.suffix.lower() not in ['.apk','.dll','.nsp','.nca','.xci','.nup','.jks','.keystore','.otf','.pyc'],n
 assert p.stat().st_size<50_000_000,n
 if p.suffix=='.py':ast.parse(p.read_text(),filename=str(n))
 if p.suffix in ['.md','.py','.sh','.json','.yml','.txt','.cpp','.h']:
  s=p.read_text(errors='replace')
  assert not re.search(r'gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',s),n
for p in [ROOT/'README.md',ROOT/'CONTRIBUTING.md',ROOT/'SECURITY.md',ROOT/'THIRD_PARTY_NOTICES.md',*(ROOT/'docs').glob('*.md')]:
 for link in re.findall(r'(?:\]\(|(?:href|src)=[\"])([^\s\")]+)',p.read_text()):
  if link.startswith(('https:','http:','#','data:','mailto:')):continue
  target=link.split('#',1)[0]
  if target:assert (p.parent/target).exists(),(p.relative_to(ROOT),link)
c=json.loads((ROOT/'compatibility.json').read_text());assert c['delivery']['kind']=='dsmod' and not c['delivery']['standaloneApk']
assert len(json.loads((ROOT/'docs/upstream-test-results.json').read_text()))==85
print('PASS:',len(paths),'public files;',len(lock),'pinned inputs; baseline, syntax, links, publication boundaries')
