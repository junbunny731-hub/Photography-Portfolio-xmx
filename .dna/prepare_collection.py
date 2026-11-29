"""按用户的目录分类运行相册 skill 的整理、测量流程。"""
from pathlib import Path
from datetime import datetime
import subprocess
import sys
import json
import shutil
import zipfile
import hashlib

SITE = Path(__file__).resolve().parents[1]
WORKSPACE = SITE.parent
REPO = WORKSPACE/'travel-album'
SOURCE = WORKSPACE/'照片'
ORDER = [('晨雾','Mist'),('海','Sea'),('极光','Aurora'),('花卉','Flowers'),('生机','Life'),('光影','Light'),('空间','Spaces'),('生活','Everyday'),('一人','Solitude'),('多人','Together')]
actual = {p.name for p in SOURCE.iterdir() if p.is_dir()}
assert actual == {n for n,_ in ORDER}, f'Folder mismatch: {actual}'
backups = WORKSPACE/'.album-backups'
backups.mkdir(exist_ok=True)
archive = backups/f'album-snapshot-{datetime.now():%Y%m%d-%H%M%S}.zip'
previous = SITE/'.dna/photo-manifest.json'
captions = {p['original']:p['cap'] for c in json.loads(previous.read_text(encoding='utf-8')) for p in c['photos'] if p.get('original') and p.get('cap')} if previous.exists() else {}
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for f in SITE.rglob('*'):
        if f.is_file():
            z.write(f,f.relative_to(SITE))
print('BACKUP',archive,flush=True)

stage = SITE/'.dna/prepared-collection'
stage.mkdir(exist_ok=False)
chapters=[]
for ci,(name,en) in enumerate(ORDER,1):
    folder = SOURCE/name
    # 原脚本读取当前目录；本次每个用户分类均直接包含照片。
    files = [p for p in folder.rglob('*') if p.is_file() and p.suffix.lower() in {'.jpg','.jpeg','.png','.webp','.heic','.tif','.tiff'}]
    assert all(p.parent==folder for p in files), f'Nested photos require explicit handling: {name}'
    dest=stage/en.lower()
    process = subprocess.run([sys.executable,'-B',str(REPO/'skills/photo-album/scripts/prepare_photos.py'),str(folder),'--out',str(dest)],capture_output=True,encoding='utf-8',env={**__import__('os').environ,'PYTHONIOENCODING':'utf-8'})
    if process.returncode:
        raise RuntimeError(process.stderr)
    items=json.loads(process.stdout)
    assert len(items)==len(files), f'Unexpected skipped photo: {name}'
    photos=[]
    for pi,item in enumerate(items,1):
        original=str((folder/item['from']).relative_to(WORKSPACE))
        identity=hashlib.sha256(original.encode('utf-8')).hexdigest()[:12]
        stem=f'{ci:02d}-{en.lower()}-{identity}'
        for size in ['full','sq']:
            target=stage/'photos'/size
            target.mkdir(parents=True,exist_ok=True)
            shutil.move(str(dest/'photos'/size/f"{item['src']}.jpg"),str(target/f'{stem}.jpg'))
        photo={'src':stem,'w':item['w'],'h':item['h'],'original':original}
        if original in captions:
            photo['cap']=captions[original]
        photos.append(photo)
    chapters.append({'en':en,'zh':name,'photos':photos})
    print(f'{ci:02d} {name}: {len(photos)} photos',flush=True)

# 所有照片整理成功后才替换成品素材；旧素材在上面的 ZIP 中完整保留。
old = SITE/'photos'
assert old.resolve().parent==SITE.resolve()
if (old/'fonts').exists():
    shutil.copytree(old/'fonts',stage/'photos/fonts')
if old.exists():
    shutil.rmtree(old)
shutil.move(str(stage/'photos'),str(old))
subprocess.run([sys.executable,'-B',str(REPO/'skills/photo-album/scripts/bake_tints.py'),str(SITE)],check=True,env={**__import__('os').environ,'PYTHONIOENCODING':'utf-8'})
(SITE/'.dna/collection-manifest.json').write_text(json.dumps(chapters,ensure_ascii=False,indent=2),encoding='utf-8')
subprocess.run([sys.executable,'-B',str(REPO/'skills/photo-album/scripts/analyze_photos.py'),str(SITE/'photos/full'),'--out',str(SITE/'.dna')],check=True,env={**__import__('os').environ,'PYTHONIOENCODING':'utf-8'})
assert stage.resolve().parent==(SITE/'.dna').resolve()
shutil.rmtree(stage)
print('DONE',sum(len(c['photos']) for c in chapters),'photos',flush=True)
