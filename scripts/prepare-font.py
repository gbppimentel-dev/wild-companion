#!/usr/bin/env python3
"""Copy an owner-downloaded heading font into the ignored build-only location."""
from pathlib import Path
import argparse,hashlib,json,shutil
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__);p.add_argument('font',type=Path);args=p.parse_args()
meta=json.loads((ROOT/'packaging/font-source.json').read_text())
if hashlib.sha256(args.font.read_bytes()).hexdigest()!=meta['sha256']:
 raise SystemExit('This is not the pinned Hylia Serif0.009 file. See packaging/font-source.json and the creator download page.')
target=ROOT/meta['localPath'];target.parent.mkdir(parents=True,exist_ok=True)
if args.font.resolve()!=target.resolve():shutil.copy2(args.font,target)
print('Verified heading font installed for local builds only:',meta['localPath'])
