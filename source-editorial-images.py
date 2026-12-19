import requests, json, hashlib, io, urllib.parse
from PIL import Image, ImageOps
from pathlib import Path
out=Path('editorial-images');out.mkdir(exist_ok=True)
files={
'topgun':('US Navy 031025-N-9411J-002 An F-A-18F Super Hornet flies over the Western Pacific Ocean during flight operations.jpg','U.S. Navy','Public domain','https://commons.wikimedia.org/wiki/Template:PD-USGov-Military-Navy',(.5,.5)),
'mission':('Misty Mountain Roads (Unsplash).jpg','Fritz Bielmeier','CC0','https://creativecommons.org/publicdomain/zero/1.0/',(.5,.55)),
'foundation':('V 372 Orionis Hubble.jpg','ESA/Hubble & NASA','CC BY 4.0','https://creativecommons.org/licenses/by/4.0/',(.55,.5)),
'luck':('Five leaved clover.jpg','Hannes wilms','CC BY-SA 4.0','https://creativecommons.org/licenses/by-sa/4.0/',(.5,.5)),
'marvel':('Manhattan skyline at night.jpg','Aromero085','CC BY-SA 4.0','https://creativecommons.org/licenses/by-sa/4.0/',(.5,.5))
}
s=requests.Session();s.headers['User-Agent']='CultureOS editorial prototype/1.0 (https://github.com/Jfundingsland/CultureOS)'
manifest={}
for key,(filename,author,license,license_url,center) in files.items():
 try:
  name=filename.replace(' ','_');h=hashlib.md5(name.encode()).hexdigest()
  url='https://upload.wikimedia.org/wikipedia/commons/'+h[0]+'/'+h[:2]+'/'+urllib.parse.quote(name)
  page='https://commons.wikimedia.org/wiki/File:'+urllib.parse.quote(name)
  r=s.get(url,timeout=40);r.raise_for_status()
  im=ImageOps.exif_transpose(Image.open(io.BytesIO(r.content))).convert('RGB')
  original=im.size
  assert im.width>=2880 and im.height>=1620,original
  im=ImageOps.fit(im,(2880,1620),method=Image.Resampling.LANCZOS,centering=center)
  # No enlargement, sharpening, opacity wash or CSS filter.
  for w in (2880,1440,768):
   a=im if w==2880 else im.resize((w,w*9//16),Image.Resampling.LANCZOS)
   a.save(out/(key+'-'+str(w)+'.jpg'),quality=96,subsampling=0,optimize=True)
  manifest[key]={'title':filename,'source':page,'author':author,'license':license,'licenseUrl':license_url,'originalWidth':original[0],'originalHeight':original[1],'crop':str(center)+'; 16:9; no enlargement','note':'Thematic editorial illustration, not official artwork or a production still.'}
  print(key,original,flush=True)
 except Exception as e: print('FAILED',key,str(e),flush=True)
(out/'manifest.json').write_text(json.dumps(manifest,indent=2))
print('Sourced',len(manifest),'of',len(files),flush=True)
if len(manifest)!=len(files):raise SystemExit(1)
