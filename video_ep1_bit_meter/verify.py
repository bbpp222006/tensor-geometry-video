from pathlib import Path
from imageio_ffmpeg import get_ffmpeg_exe
import json,struct,subprocess as sp
p=Path(__file__).resolve().with_name('ep1.mp4')
proc=sp.run([get_ffmpeg_exe(),'-hide_banner','-xerror','-nostats','-i',p,'-map','0:v','-map','0:a','-f','null','-'],stderr=sp.PIPE,check=True)
s=proc.stderr.decode(errors='replace');print(s)
assert '1280x720' in s and '30 fps' in s
raw=p.read_bytes()
def boxes(data,name):
 i=0
 while i+8<=len(data):
  size,tag=struct.unpack_from('>I4s',data,i)
  if size<8:break
  if tag==name:yield data[i+8:i+size]
  i+=size
one=lambda b,n:next(boxes(b,n))
m=one(raw,b'moov');scale=struct.unpack_from('>I',one(m,b'mvhd'),12)[0];report={'bytes':len(raw)}
for tr in boxes(m,b'trak'):
 md=one(tr,b'mdia');kind=one(md,b'hdlr')[8:12].decode();tk=one(tr,b'tkhd');duration=struct.unpack_from('>I',tk,20)[0]/scale
 count=struct.unpack_from('>I',one(one(one(md,b'minf'),b'stbl'),b'stsz'),8)[0];report[kind]={'presentation_seconds':duration,'samples':count}
report['offset_seconds']=abs(report['vide']['presentation_seconds']-report['soun']['presentation_seconds']);print(report);assert report['offset_seconds']<1/30
p.with_name('qc.json').write_text(json.dumps(report,indent=2))
