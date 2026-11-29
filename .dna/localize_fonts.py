"""为作品集下载 Google Fonts 的实际用字子集，避免在线字体阻塞。"""
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import re
import hashlib
import json

root=Path(__file__).resolve().parents[1]
html=(root/'index.html').read_text(encoding='utf-8')
cjk=''.join(sorted(set(re.findall(r'[\u3400-\u9fff]',html))))
latin=''.join(chr(i) for i in range(32,127))+'·×—…✕←→'
headers={'User-Agent':'Mozilla/5.0 Chrome/131.0.0.0 Safari/537.36'}
folder=root/'photos/fonts';folder.mkdir(exist_ok=True)
print('CJK subset:',len(cjk),'characters',flush=True)
styles=[];resources=[]
for name,family,chars in [
 ('display','Inter:wght@300;400;500;700;800',latin),
 ('cjk','Noto Sans SC:wght@300;400;500;700',cjk),
]:
    url='https://fonts.googleapis.com/css2?'+urlencode({'family':family,'display':'swap','text':chars})
    with urlopen(Request(url,headers=headers),timeout=30) as response:
        css=response.read().decode('utf-8')
    for font_url in dict.fromkeys(re.findall(r'url\((https://[^)]+)\)',css)):
        with urlopen(Request(font_url,headers=headers),timeout=30) as response:
            data=response.read()
        suffix='.woff2' if data[:4]==b'wOF2' else '.woff' if data[:4]==b'wOFF' else '.ttf'
        filename=f'{name}-{hashlib.sha256(data).hexdigest()[:12]}{suffix}'
        (folder/filename).write_bytes(data)
        css=css.replace(font_url,f'photos/fonts/{filename}')
        resources.append({'family':family.split(':')[0],'file':filename,'bytes':len(data),'source':font_url})
        print(filename,len(data),'bytes',flush=True)
    styles.append(css)
(root/'.dna/local-fonts.css').write_text('\n'.join(styles),encoding='utf-8')
(root/'.dna/font-sources.json').write_text(json.dumps(resources,ensure_ascii=False,indent=2),encoding='utf-8')
print('Local fonts ready',flush=True)
