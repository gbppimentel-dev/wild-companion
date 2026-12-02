#!/usr/bin/env python3
"""Create the OFL compatibility atlas needed by host callback tests only."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import struct
ROOT=Path(__file__).resolve().parents[1]
f=ImageFont.truetype(str(ROOT/'native-mod/design/fonts/Rajdhani-SemiBold.ttf'),40)
atlas=Image.new('RGBA',(1024,384));d=ImageDraw.Draw(atlas);records=[]
for n,cp in enumerate(range(32,127)):
 x=n%16*64;y=n//16*64;advance=max(1,round(f.getlength(chr(cp))));d.text((x,y-7),chr(cp),font=f,fill='white');records.append((cp,x,y,min(advance+2,64),48,advance))
out=ROOT/'native-mod/build/package/dualscreen/wild/typeface.raw';out.parent.mkdir(parents=True,exist_ok=True)
with out.open('wb') as stream:
 stream.write(struct.pack('<5I',0x32544657,1024,384,len(records),48))
 for row in records:stream.write(struct.pack('<6I',*row))
 stream.write(atlas.tobytes())
print('Prepared test-only OFL bitmap atlas')
