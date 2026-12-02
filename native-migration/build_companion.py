"""Rehost the accepted UI package without regenerating its presentation or actions."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import platform
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'native-migration/build/companion'
OUT.mkdir(parents=True, exist_ok=True)
HOST = 'darwin-x86_64' if platform.system() == 'Darwin' else 'linux-x86_64'
NDK = Path(os.environ['ANDROID_NDK_HOME'])/'toolchains/llvm/prebuilt'/HOST/'bin'
JDK = Path(os.environ['JAVA_HOME'])
SDK = Path(os.environ['ANDROID_HOME'])
OLD, NEW = 'dev.igawa6.edenduo', 'dev.nxnative.android.peanuts'
VERSION = '0.4.0-peanuts.1'

def run(*args, **kw):
    subprocess.run([str(x) for x in args], check=True, **kw)

for name in ('wild_module.cpp', 'input_reader.cpp'):
    src = ROOT / 'native-mod/native' / name
    text = src.read_text().replace(OLD, NEW)
    if name == 'wild_module.cpp':
        # Android's posix_spawn uses a shared-address-space child. ART's signal-chain
        # bookkeeping can be reset in that shared memory while the child prepares
        # exec, removing Peanuts' GPU dirty-page fault handler in the parent. A real
        # fork isolates that bookkeeping. The child only execs or _exits: no C++, JNI,
        # allocation, logging or mutex use after fork in this multithreaded process.
        old = 'if(posix_spawn(&child,shell,nullptr,nullptr,args,environ)==0)return child;'
        assert text.count(old) == 1
        text = text.replace(old, 'child=fork(); if(child==0){execve(shell,args,environ);_exit(127);} if(child>0)return child;')
    text = text.replace('"../../upstream-companions/native/modules/01007EF00011E000.cpp"',
                        '"' + str(ROOT / 'upstream-companions/native/modules/01007EF00011E000.cpp') + '"')
    (OUT / name).write_text(text)
common = ['-std=c++20', '-O2', '-static-libstdc++', '-Wall', '-Wextra', '-Werror',
          '-Wl,-z,max-page-size=16384', '-ffile-prefix-map=' + str(ROOT) + '=wild-companion']
run(NDK/'aarch64-linux-android30-clang++', *common, '-shared', '-fPIC', '-fvisibility=hidden',
    '-Wl,--version-script=' + str(ROOT/'native-mod/native/exports.map'),
    '-I'+str(ROOT/'vendor/eden'), '-I'+str(ROOT/'native-mod/native'),
    OUT/'wild_module.cpp', '-ldl', '-o', OUT/'01007EF00011E000.so')
run(NDK/'aarch64-linux-android30-clang++', *common, OUT/'input_reader.cpp', '-o', OUT/'input-reader')
for name in ('01007EF00011E000.so', 'input-reader'):
    run(NDK/'llvm-strip', '--strip-all', OUT/name)
(OUT/'WildInputBootstrap.java').write_text((ROOT/'native-mod/java/WildInputBootstrap.java').read_text().replace(OLD, NEW))
for name in ('java', 'dex'):
    (OUT/name).mkdir(exist_ok=True)
run(JDK/'bin/javac', '--release', '8', '-cp', SDK/'platforms/android-36/android.jar', '-d', OUT/'java', OUT/'WildInputBootstrap.java')
run(JDK/'bin/jar', 'cf', OUT/'java-input.jar', '-C', OUT/'java', '.')
run(SDK/'build-tools/36.0.0/d8', '--min-api', '24', '--output', OUT/'dex', OUT/'java-input.jar', env={**os.environ, 'JAVA_HOME':str(JDK)})
run(JDK/'bin/jar', 'cf', OUT/'input.jar', '-C', OUT/'dex', 'classes.dex')
base = ROOT/'dist/WildCompanion-Mod-0.4.0-ui.1.dsmod.zip'
target = ROOT/'native-migration'/f'WildCompanion-Mod-{VERSION}.dsmod.zip'
replacements = {
    'dualscreen/modules/android-arm64-v8a/01007EF00011E000.so': (OUT/'01007EF00011E000.so').read_bytes(),
    'dualscreen/wild/input-reader': (OUT/'input-reader').read_bytes(),
    'dualscreen/wild/input.jar': (OUT/'input.jar').read_bytes(),
}
digest = hashlib.sha256(replacements['dualscreen/modules/android-arm64-v8a/01007EF00011E000.so']).hexdigest()
with zipfile.ZipFile(base) as original, zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as output:
    for item in original.infolist():
        data = original.read(item.filename)
        if item.filename in ('package.json', 'dualscreen/manifest.json'):
            document = json.loads(data)
            before = json.loads(data)
            document['module']['libraries']['android-arm64-v8a']['sha256'] = digest
            if item.filename == 'package.json':
                document['version'] = VERSION
            # All widgets, bindings, gestures, actions and load plans stay byte-equivalent as parsed.
            check = json.loads(json.dumps(document))
            check['module']['libraries']['android-arm64-v8a']['sha256'] = before['module']['libraries']['android-arm64-v8a']['sha256']
            if item.filename == 'package.json': check['version'] = before['version']
            assert check == before
            data = json.dumps(document, ensure_ascii=False, separators=(',', ':')).encode()
        elif item.filename in replacements:
            data = replacements[item.filename]
        output.writestr(item, data)
with zipfile.ZipFile(base) as a, zipfile.ZipFile(target) as b:
    changed = [n for n in a.namelist() if a.read(n) != b.read(n)]
    assert set(changed) == set(replacements) | {'package.json', 'dualscreen/manifest.json'}
sha = hashlib.sha256(target.read_bytes()).hexdigest()
target.with_suffix(target.suffix+'.sha256').write_text(sha+'  '+target.name+'\n')
print(json.dumps({'package':str(target), 'sha256':sha, 'changed_entries':changed}, indent=2))
