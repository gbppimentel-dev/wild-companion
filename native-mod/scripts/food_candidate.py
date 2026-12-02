#!/usr/bin/env python3
"""Build a separate exact-1.6 food candidate; never silently modifies a release."""
import json,pathlib,subprocess,re,copy
ROOT=pathlib.Path(__file__).resolve().parents[2];MOD=ROOT/'native-mod';BUILD=MOD/'build';BIN=pathlib.Path('/private/tmp/snap-ndk-toolchain/android-ndk-r28c/toolchains/llvm/prebuilt/darwin-x86_64/bin')
source=MOD/'support/food-refresh-160.S';obj=BUILD/'food-refresh.o';raw=BUILD/'food-refresh.bin'
subprocess.run([str(BIN/'clang'),'--target=aarch64-none-elf','-c',str(source),'-o',str(obj)],check=True)
subprocess.run([str(BIN/'llvm-objcopy'),'-O','binary','--only-section=.text',str(obj),str(raw)],check=True)
p=next((BUILD/'package/dualscreen/load-plans').glob('8E*.json'));base=json.loads(p.read_text());out=copy.deepcopy(base);code=bytes.fromhex(base['guest_code']['bytes']);extra=raw.read_bytes();offset=len(code)
assert offset%4==0
out['guest_code']['bytes']=(code+extra).hex()
changed=0
for r in out['guest_code']['relocations']:
 if r['target']=='main' and r['kind']=='aarch64_branch26' and r['addend']==0x11BDB70:r.update(target='code',addend=offset);changed+=1
assert changed==1
symbols=dict(heart_root=0x2CA5968,heart_vtable=0x2B85DD0,heart_snapshot=0x10981F0,original_native_eat=0x11BDB70)
kinds=dict(R_AARCH64_ADR_PREL_PG_HI21='aarch64_adrp',R_AARCH64_LDST64_ABS_LO12_NC='aarch64_ldr64_lo12',R_AARCH64_ADD_ABS_LO12_NC='aarch64_add_lo12',R_AARCH64_CALL26='aarch64_branch26')
rows=subprocess.check_output([str(BIN/'llvm-readelf'),'-r',str(obj)],text=True)
for line in rows.splitlines():
 match=re.fullmatch(r'([0-9a-fA-F]+)\s+[0-9a-fA-F]+\s+(R_AARCH64_\S+)\s+[0-9a-fA-F]+\s+(\S+)\s+([+-])\s+([0-9a-fA-F]+)',line.strip())
 if not match:
  assert not line.strip().startswith('0000'),line
  continue
 at,kind,name,sign,add=match.groups();assert sign=='+' and int(add,16)==0
 out['guest_code']['relocations'].append(dict(offset=offset+int(at,16),kind=kinds[kind],target='main',addend=symbols[name]))
assert out['patches']==base['patches'] and bytes.fromhex(out['guest_code']['bytes'])[:offset]==code
(BUILD/'food-candidate-160.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
print('Candidate only:',len(extra),'appended bytes; one original native Eat relocation redirected; no original helper bytes changed.')
