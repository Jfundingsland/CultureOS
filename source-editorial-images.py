import requests, os, json, re, io
from PIL import Image,ImageOps
from html import unescape
from pathlib import Path
out=Path('editorial-images');out.mkdir(exist_ok=True)
session=requests.Session()
session.headers['User-Agent']='CultureOS independent editorial prototype/1.0 (https://github.com/Jfundingsland/CultureOS; editorial imagery sourcing)'
queries={
 'topgun':['F/A-18 Super Hornet flying over ocean aerial US Navy','F/A-18 Super Hornet flying clouds'],
 'mission':['mountain road car aerial alpine landscape','motorcycle mountain road aerial'],
 'foundation':['NASA nebula blue stars Hubble','NASA galaxy blue spiral Hubble'],
 'luck':['clover leaves macro green','four leaf clover macro'],
 'marvel':['New York skyline night blue hour','city skyline night blue hour']
}
def strip(s):return unescape(re.sub('<[^>]*>','',s or '')).strip()
manifest={}
for key,qs in queries.items():
 for q in qs:
  try:
   resp=session.get('https://commons.wikimedia.org/w/api.php',params={'action':'query','format':'json','generator':'search','gsrnamespace':6,'gsrsearch':q+' filetype:bitmap','gsrlimit':30,'prop':'imageinfo','iiprop':'url|size|extmetadata|mime'},timeout=25)
   resp.raise_for_status()
   pages=resp.json().get('query',{}).get('pages',{}).values()
   choices=[]
   for p in pages:
    i=p.get('imageinfo',[{}])[0]; w=i.get('width',0);h=i.get('height',0);m=i.get('extmetadata',{});license=strip(m.get('LicenseShortName',{}).get('value',''))
    if w<2880 or h<1620 or w/h<1.2 or i.get('mime') not in ['image/jpeg','image/png'] or not re.search(r'Public domain|CC0|CC BY',license,re.I) or i.get('size',0)>40000000:continue
    choices.append((p.get('index',999),p,i,license))
   for _,p,i,license in sorted(choices,key=lambda a:a[0])[:5]:
    try:
     r=session.get(i['url'],timeout=35);r.raise_for_status()
     im=ImageOps.exif_transpose(Image.open(io.BytesIO(r.content))).convert('RGB')
     if im.width<2880 or im.height<1620:continue
     # Crop without enlargement. Full-detail 16:9 editorial rendition.
     im=ImageOps.fit(im,(2880,1620),method=Image.Resampling.LANCZOS,centering=(.5,.5))
     im.save(out/(key+'-2880.jpg'),quality=95,subsampling=0,optimize=True)
     im.resize((1440,810),Image.Resampling.LANCZOS).save(out/(key+'-1440.jpg'),quality=94,subsampling=0,optimize=True)
     im.resize((768,432),Image.Resampling.LANCZOS).save(out/(key+'-768.jpg'),quality=94,subsampling=0,optimize=True)
     m=i.get('extmetadata',{});manifest[key]={'title':p['title'],'source':i['descriptionurl'],'license':license,'licenseUrl':m.get('LicenseUrl',{}).get('value',''),'author':strip(m.get('Artist',{}).get('value',''))[:500],'originalWidth':i['width'],'originalHeight':i['height'],'crop':'center 16:9; no enlargement','note':'Thematic editorial illustration; not a production still or official artwork.'}
     print(key,manifest[key],flush=True);break
    except Exception as e: print('download',key,str(e),flush=True)
   if key in manifest:break
  except Exception as e:print('query',key,str(e),flush=True)
(out/'manifest.json').write_text(json.dumps(manifest,indent=2))
print('Sourced',len(manifest),'of',len(queries),flush=True)
