#!/usr/bin/env python3
"""Run all pinned BOTW fixtures, with explicit Darwin test-host adaptations."""
import concurrent.futures,json,pathlib,shutil,subprocess,tempfile
root=pathlib.Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='wild-upstream-') as temporary:
 out=pathlib.Path(temporary);inc=out/'core/mods';inc.mkdir(parents=True);shutil.copyfile(root/'research/eden140/mod_input_hold.h',inc/'mod_input_hold.h')
 def run(source):
  name=source.name;adapted=False
  if name=='botw_hud_test.cpp':
   fixed=out/name;text=source.read_text()
   for value in ['0xA000060','0xA0000A4','0xA0000A8','0xA01186C']:text=text.replace(value+'UL','uint64_t{'+value+'}')
   fixed.write_text(text);source=fixed;adapted=True
  exe=out/name.replace('.cpp','');result=subprocess.run(['c++','-std=c++20','-O0','-w','-I'+str(out),'-I'+str(root/'vendor/eden'),'-I'+str(root/'upstream-companions/native/modules'),str(source),'-o',str(exe)],capture_output=True,text=True)
  if result.returncode==0:result=subprocess.run([str(exe)],capture_output=True,text=True)
  row={'test':name,'ok':result.returncode==0,'output':(result.stdout+result.stderr)[-2500:]}
  if adapted:row['hostAdaptation']='Explicit uint64_t in test initializer lists for Darwin ABI; no production changes'
  exe.unlink(missing_ok=True);print(name,row['ok'],flush=True);return row
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as workers:rows=list(workers.map(run,sorted((root/'upstream-companions/native/modules').glob('botw_*_test.cpp'))))
 (root/'docs/upstream-test-results.json').write_text(json.dumps(rows,indent=2)+'\n')
 print(sum(r['ok'] for r in rows),'/',len(rows),'passed')
 if not all(r['ok'] for r in rows):raise SystemExit(1)
