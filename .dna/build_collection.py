"""从已验证的单文件引擎生成用户分类版，不改动原仓库。"""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
chapters = json.loads((ROOT/'.dna/collection-manifest.json').read_text(encoding='utf-8'))
DISPLAY_NAMES = {
 '晨雾':'雾与岸', '海':'海与天', '极光':'夜与梦', '花卉':'枝与春', '生机':'叶与风',
 '光影':'明与暗', '空间':'线与面', '生活':'朝与暮', '一人':'我与世界', '多人':'你与我',
}
for chapter in chapters:
    chapter['source_folder'] = chapter['zh']
    chapter['zh'] = DISPLAY_NAMES[chapter['source_folder']]
seed = json.loads((ROOT/'.dna/dna-seed.json').read_text(encoding='utf-8'))
text = (ROOT/'.dna/engine-template.html').read_text(encoding='utf-8')

DESCRIPTIONS = [
 ('我等雾散开，也等远处的岸浮现。',['灯塔还没醒。','海面藏起了距离。','鸟先飞进了清晨。','岸边，静得像一口呼吸。']),
 ('我听着浪，把目光交给远处。',['船停在城市的另一边。','海岸把城市轻轻推远。','风贴着水面飞。','我看海鸟掠过浪尖。']),
 ('我抬起头，等夜空缓缓流动。',['夜空打开了一道绿。','山脊上，光在流动。','风把光吹成帷幕。','远处的夜，也有颜色。']),
 ('我凑近枝头，才看见季节经过。',['枝头先于春天醒来。','花开在模糊的风里。','把春天举向天空。','愿望挂在花枝上。']),
 ('我走进绿意，听见细小的生长。',['沿着绿荫慢慢走。','一簇夏天，挨着一簇。','花落下来，也是生长。','抬头，一树透亮的风。']),
 ('我在明暗交界处，停了一会儿。',['一束光落在石头上。','影子把地面分成段落。','窗外的颜色落进来。','黑暗里留了一面窗。','一些光，悬在空中。','一小块明亮的秘密。','光替我们画出轮廓。','我伸手接住一束光。']),
 ('我顺着线条，走进另一种尺度。',['长廊把目光带向深处。','在玻璃屋顶下抬头。','楼层之间，生活在移动。','把天空折进阶梯里。','从高处看一条街。','骨架之外，也是天空。','时间从墙上的空隙穿过。','目光沿着圆弧落下。','光把走廊重复了一遍。']),
 ('我把平常的小事，多看了一眼。',['水落进杯里的片刻。','一杯茶，留住一点暖。','碗沿接住午后的光。','茶香在桌边停留。','把一口日常，认真放好。','水纹里，颜色在游动。','散步走到桥的那一头。','把轻快的颜色挂起来。']),
 ('我看见一个人，也看见一段距离。',['一个人，走过街口。','海边的身影慢慢远去。','窗边留着一个故事。','专心做一件小事。','岸边，一个人的等待。','把背影交给海。','树影之间，短暂停留。']),
 ('我把相遇与同行，留在同一张画面里。',['在安静里，一起停留。','海边的两个人。','隔着街道的相遇。','说话的人，听海的人。','去往同一片海。','桥下，是同行的背影。','在暮色里多站一会儿。']),
]
assert len(chapters)==len(DESCRIPTIONS)
for chapter,(line,caps) in zip(chapters,DESCRIPTIONS):
    chapter['line']=line
    for index,photo in enumerate(chapter['photos']):
        photo.setdefault('cap',caps[index] if len(chapter['photos'])==len(caps) else '目光停留的片刻。')
total_photos=sum(len(c['photos']) for c in chapters)

def block(start,end,value):
    global text
    a,b=text.index(start),text.index(end,text.index(start))
    text=text[:a]+value+text[b:]

theme = {
 'title':'MOMENTS · 摄影作品集','logo':['Moments','M'], 'year':'',
 'journal':'在光与日常之间，收集片刻', 'author':{'name':'摄影者','email':'','links':[]},
 'home':{'word':'MOMENTS','sub':'','line':' · '.join(c['zh'] for c in chapters)},
 'font':{'family':'Inter','weight':800,'stretch':'normal','upper':False},
 'scale':[0,2,4,7,9],'base':57,'presence':.6,'soundOn':True,
 'motion':{'drift':.0018,'follow':.05,'spring':.035,'damp':.88,'repel':75,'gather':1200,'develop':1700}
}
block('const THEME = {','// 照片：src 对应','const THEME = '+json.dumps(theme,ensure_ascii=False,indent=2)+';\n')
public_chapters=[{**c,'photos':[{k:p[k] for k in ['src','w','h','cap']} for p in c['photos']]} for c in chapters]
block('const CHAPTERS = [','const STATS =','const CHAPTERS = '+json.dumps(public_chapters,ensure_ascii=False,indent=2)+';\n')
block('const TEXT_TILES = [','/* ============================================================ */','''const TEXT_TILES = [
  { cls:"a", html:'<small>Collected moments</small><p>Stay.<br>Look.<br>Notice<br>the light.</p>' },
  { cls:"b", html:`<small>在光与日常之间</small><p class="jp">收集<br>片刻</p><small>${STATS}</small>` },
];

''')
text=text.replace('<title>AFTERHOURS · 餐桌与微醺</title>','<title>MOMENTS · 摄影作品集</title>')
text=text.replace('</head>', '<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 64 64\'%3E%3Crect width=\'64\' height=\'64\' fill=\'%23121212\'/%3E%3Ctext x=\'5\' y=\'51\' font-family=\'serif\' font-weight=\'700\' font-size=\'56\' fill=\'%2302A1B6\'%3EM%3C/text%3E%3C/svg%3E">\n</head>',1)
text=text.replace('把一顿饭，慢慢过成一个夜晚。8 帧照片里的围坐、木桌与杯光。',f'{total_photos} 帧摄影作品，收录'+ '、'.join(c['zh'] for c in chapters)+f'{len(chapters)}个系列。')
text=text.replace('#121211','#121212').replace('#FFFBF6','#FAFAF8').replace('#237B9A','#02A1B6')
text=text.replace('--on-accent:#FAFAF8;','--on-accent:#121212;')
text=text.replace('rgba(255,251,246,','rgba(250,250,248,').replace('rgba(35,123,154,','rgba(2,161,182,')
text=text.replace('--ph:#282F22;','--ph:#282D2F;')
text=text.replace('.tile.text.b{background:var(--ink);color:var(--accent)}','.tile.text.b{background:var(--accent);color:var(--on-accent)}')
text=text.replace('.tile.text.b{background:var(--ink)}','.tile.text.b{background:var(--accent);color:var(--on-accent)}')
text=text.replace('分析结果的深纸；低光室内与杯光','新照片分析结果的深纸；极光与光影作品需要深色衬底')
text=text.replace('分析结果的暖白；陶器与桌边亮部','新照片分析结果的中性浅色；整组色温 neutral')
text=text.replace('第 08 张绿墙蓝青色，未经色相偏移','生活 01 的茶壶蓝青色 #02A1B6，来自 accent_candidates，未偏移色相')
text=text.replace('陶器、木纹与玻璃曲线的柔和感','用户要求的无衬线字体；保留自然题材的柔缓动效')
text=text.replace('第 01 张照片主色','近中性色照片占位')
text=text.replace('Fraunces','Inter').replace('Noto Serif SC','Noto Sans SC')
text=text.replace('--cjk:"Noto Sans SC",serif;','--cjk:"Noto Sans SC","Microsoft YaHei",sans-serif;')
text=text.replace("font-family='serif'", "font-family='sans-serif'")
text=text.replace('AFTERHOURS','MOMENTS').replace('Afterhours','Moments')
text=text.replace('餐桌与微醺 · 8 帧私人记录',f'{total_photos} 帧作品 · {len(chapters)} 个分类')
text=text.replace('把一顿饭，慢慢过成一个夜晚。<br>旧墙、木桌、围坐的人，和杯里一点舍不得散去的光。','在光与日常之间，收集片刻。<br>从清晨的雾与海，走向光影、空间、生活，以及画面中的人。')
text=text.replace('把一顿饭，慢慢过成一个夜晚','在光与日常之间，收集片刻')
text=text.replace('坐一会。','看见。')
text=text.replace('<p class="author-intro">在光与日常之间，收集片刻。<br>从清晨的雾与海，走向光影、空间、生活，以及画面中的人。</p>','<p class="author-intro">在光与日常之间，收集片刻。<br>从清晨的雾与海，走向光影、空间、生活，以及画面中的人。</p>\n      <p class="author-identity">摄影师 | 许明轩</p>')
text=text.replace('["AFTER","HOURS"]','[HOME.word]')
text=text.replace('1–2 = 第几章','1–10 = 第几章')
text=text.replace('暗部是深纸，中间调取旧墙蓝青，亮部呼应餐具暖白；颗粒像墙面质感','暗部是深纸，中间调取茶壶蓝青，亮部取中性浅色；颗粒呼应照片质感')
text=text.replace('从近距离餐桌和静物里取安静留白','为风景、静物与人物作品保留安静留白')
text=text.replace('>← Prev</button>','>上一张</button>').replace('>Next →</button>','>下一张</button>')
text=text.replace('>Close ✕</button>','>关闭 ✕</button>')

# 深底上的照片染色保留暗色相，并按原图亮度计算最低可辨亮度。
text=text.replace('// 太浅的颜色压暗一点，免得在米白底上看不见','// 深色背景下适度抬起暗部，保留照片取样色相')
text=text.replace('if (L > 190){ const k = 190/L; r *= k; g *= k; b *= k; }','if (L < 95){ const k = (95-L)/(250-L); r += (INK[0]-r)*k; g += (INK[1]-g)*k; b += (INK[2]-b)*k; }')

# 首页包含全部当前照片；分类入口沿用章内路由。
text=text.replace('<a href="#/ch/1" data-nav="ch">章节</a>','<button type="button" class="chapter-trigger" data-nav="ch" id="openCategories" aria-haspopup="dialog" aria-expanded="false" aria-controls="categoryIndex">分类</button>')
text=text.replace('<p class="places x"></p>','<button type="button" class="places x" id="categoryNames" aria-label="打开作品分类目录" aria-haspopup="dialog" aria-expanded="false" aria-controls="categoryIndex"></button>')
text=text.replace('lineEl.textContent = ci<0 ? HOME.line : ch.line;','lineEl.textContent = ci<0 ? HOME.line : ch.line;\n  lineEl.dataset.description = String(ci>=0);\n  lineEl.scrollLeft = 0;')
dialog='''
<dialog id="categoryIndex" class="category-index" aria-labelledby="categoryHeading">
  <div class="category-top"><div><p>59 photographs · 10 collections</p><h2 id="categoryHeading">作品分类</h2></div><button type="button" id="closeCategories" aria-label="关闭分类目录">关闭 ✕</button></div>
  <div class="category-list" id="categoryList"></div>
</dialog>
'''
dialog=dialog.replace('59 photographs · 10 collections',f'{total_photos} photographs · {len(chapters)} collections')
text=text.replace('</header>','</header>\n'+dialog,1)
css='''
/* 原文件夹分类目录：提供十个类别的直接入口。 */
.chapter-trigger{font-size:14px;padding:0 28px;border-left:1px solid var(--line)}
.chapter-trigger:hover,.chapter-trigger[aria-expanded="true"],.chapter-trigger[aria-current="true"]{color:var(--accent)}
.places{display:block;pointer-events:auto;width:max-content;max-width:90%;min-height:44px;padding:4px 0;font-size:12px;line-height:1.9;text-align:center;letter-spacing:.02em;white-space:nowrap;overflow-x:auto;scrollbar-width:none;touch-action:none;transition:color .25s}
.places::-webkit-scrollbar{display:none}
.author-identity{margin:24px 0 0;padding:0;font-family:var(--cjk);font-size:16px;font-weight:300;line-height:1.9;color:var(--muted);text-align:left}
/* 正文与操作文字调轻，标题、标识和点阵大字保留原字重。 */
body{font-weight:300}
:is(button,.nav a,.about-trigger,.snd,.sub,.places,.hint,.home-byline,.ch-head .back,.ch-count,.ch-line,.ch-foot,.foot,.author-kicker,.author-intro,.author-label,.author-email,.author-status,.fig figcaption,.fig .no,.fig .tag,.styles button,.styles button span,.lb-top,.lb-top .ch,.lb-top button,.lb-no span,.lb-cap,.lb-mode,.lb-mode span,.lb-lbl,.lb-read b,.lb-read.empty b,.lb-pal b,.lb-cred,.lb-cred em,.lb-navs button,.lb-keys,.lp-t,.tile.text small,.ov em,.category-top p,.category-top button,.category-entry small,.category-entry em){font-weight:300}
.places[data-description="true"]{width:90%;white-space:normal;overflow:visible}
.places:hover,.places:focus-visible{color:var(--accent);text-decoration:underline;text-underline-offset:5px}
.category-index{position:fixed;inset:0;margin:auto;width:min(960px,calc(100% - 40px));max-height:88dvh;overflow:auto;background:var(--bg);color:var(--ink);border:1px solid var(--line);padding:32px}
.category-index::backdrop{background:rgba(18,18,18,.9)}
.category-top{display:flex;justify-content:space-between;align-items:center;gap:16px;margin-bottom:24px}
.category-top p{font-size:14px;color:var(--muted);margin-bottom:8px}.category-top h2{font-family:var(--cjk);font-size:28px;font-weight:500}.category-top button{padding:12px 0;font-size:14px}
.category-list{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 28px}
.category-entry{display:grid;grid-template-columns:96px minmax(0,1fr) auto;gap:18px;align-items:center;padding:16px 0;border-top:1px solid var(--line)}
.category-entry img{width:96px;height:64px;object-fit:cover;display:block;background:var(--ph)}
.category-entry strong{display:block;font:500 19px var(--cjk)}.category-entry small{display:block;font-size:14px;color:var(--muted);margin-top:5px}.category-entry em{font-size:14px;font-style:normal;color:var(--muted)}
.category-entry:hover strong,.category-entry:focus-visible strong{color:var(--accent)}
@media(max-width:700px){
 .sub{white-space:normal;max-width:100%;text-align:center;line-height:1.65}
 .chapter-trigger{padding:0 12px}.category-index{padding:20px;width:calc(100% - 24px)}.category-top h2{font-size:24px}
 .category-list{gap:0 18px}.category-entry{grid-template-columns:1fr auto;gap:10px;padding:14px 0}.category-entry img{grid-column:1/-1;width:100%;height:76px}.category-entry strong{font-size:17px}.category-entry small{font-size:13px}.category-entry em{font-size:13px}
}
'''
text=text.replace('</style>',css+'\n</style>',1)
directory_js='''
<script>
(()=>{
 const dialog=document.querySelector('#categoryIndex'), trigger=document.querySelector('#openCategories'), names=document.querySelector('#categoryNames');
 document.querySelector('#categoryList').innerHTML=CHAPTERS.map((c,i)=>`<a class="category-entry" href="#/ch/${i+1}"><img src="photos/sq/${c.photos[0].src}.jpg" alt="" loading="lazy"><span><strong>${c.zh}</strong><small>${c.en}</small></span><em>${c.photos.length} 帧</em></a>`).join('');
 const open=()=>{dialog.showModal();[trigger,names].forEach(el=>el.setAttribute('aria-expanded','true'))};
 let nameDrag=null,nameDragged=false;
 names.addEventListener('pointerdown',e=>{
   if(e.pointerType==='mouse'&&e.button!==0)return;
   nameDragged=false;
   nameDrag={id:e.pointerId,x:e.clientX,left:names.scrollLeft};
   try{names.setPointerCapture(e.pointerId)}catch(err){}
 });
 names.addEventListener('pointermove',e=>{
   if(!nameDrag||e.pointerId!==nameDrag.id)return;
   const dx=e.clientX-nameDrag.x;if(Math.abs(dx)>6)nameDragged=true;
   if(nameDragged)names.scrollLeft=nameDrag.left-dx;
 });
 names.addEventListener('pointerup',e=>{
   if(!nameDrag||e.pointerId!==nameDrag.id)return;
   const dragged=nameDragged||Math.abs(e.clientX-nameDrag.x)>6;
   nameDrag=null;if(!dragged)open();
 });
 names.addEventListener('pointercancel',()=>{nameDrag=null});
 ['touchstart','touchmove','touchend','touchcancel'].forEach(type=>names.addEventListener(type,e=>e.stopPropagation(),{passive:true}));
 names.addEventListener('wheel',e=>{if(names.scrollWidth>names.clientWidth){e.preventDefault();e.stopPropagation();names.scrollLeft+=e.deltaX||e.deltaY}},{passive:false});
 trigger.addEventListener('click',open);names.addEventListener('click',e=>{if(e.detail===0&&!e.pointerType)open();else e.preventDefault()});
 document.querySelector('#closeCategories').addEventListener('click',()=>dialog.close());
 dialog.addEventListener('close',()=>[trigger,names].forEach(el=>el.setAttribute('aria-expanded','false')));
 dialog.addEventListener('keydown',e=>e.stopPropagation());
 dialog.addEventListener('click',e=>{
   if(e.target.closest('.category-entry'))dialog.close();
   else if(e.target===dialog){const r=dialog.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close()}
 });
 addEventListener('hashchange',()=>{if(dialog.open)dialog.close()});
})();
</script>
'''
text=text.replace('</body>',directory_js+'\n</body>')

sound='''const RING_SND = {
 melody:[0,2,4,2,0,1,3,4,2,1,0,-2],
 step:(f,t,d,v)=>V.keys(f/2,t,d,v*.45,1.1),
 chime:(f,t,d,v)=>V.bell(f/2,t,d,v*.5,true),
};
// 每个条目对应一个用户分类；底层、音色和节拍都随题材改变。
const COLLECTION_SOUND = [
 {kind:"keys",ambient:"mist",gap:6,root:-1},
 {kind:"pluck",ambient:"sea",gap:5.5,root:0},
 {kind:"bell",ambient:"aurora",gap:6.5,root:0},
 {kind:"wood",ambient:"flowers",gap:3.7,root:0},
 {kind:"wood",ambient:"life",gap:3.2,root:0},
 {kind:"bell",ambient:"light",gap:7,root:-1},
 {kind:"keys",ambient:"spaces",gap:3,root:-1},
 {kind:"keys",ambient:"everyday",gap:3.8,root:-1},
 {kind:"pluck",ambient:"solitude",gap:6,root:-1},
 {kind:"keys",ambient:"together",gap:2.8,root:0},
];
function collectionNote(ci,deg,oct,t,dest,v,dur=1.8){
 const c=COLLECTION_SOUND[ci],f=hz(deg,oct+c.root);
 if(c.kind==="keys")V.keys(f,t,dest,v,dur);
 else if(c.kind==="bell")V.bell(f,t,dest,v*.8,true);
 else if(c.kind==="wood")V.wood(f,t,dest,v*1.6);
 else V.pluck(f,t,dest,v*2.2,true);
}
const LB_SND = COLLECTION_SOUND.map((c,ci)=>({
 open:t=>{V.wind(t,SND.fx,.022,1.2,180,600,.5,"lowpass");collectionNote(ci,0,-1,t+.1,SND.fx,.07,1.5)},
 step:(t,j)=>collectionNote(ci,j,0,t,SND.fx,.042,.7),
 done:t=>arp(t,[0,2,4],.065,(d,s)=>collectionNote(ci,d,0,s,SND.fx,.062,2.2)),
 look:(t,d,v)=>collectionNote(ci,d,0,t,SND.fx,.025*v,.65),
 swap:t=>arp(t,[2,0],.09,(d,s)=>collectionNote(ci,d,0,s,SND.fx,.042,.8)),
 close:t=>arp(t,[4,2,0],.14,(d,s)=>collectionNote(ci,d,-1,s,SND.fx,.05,1.4)),
}));
const VOICE = COLLECTION_SOUND.map((c,ci)=>(f,t,d)=>{
 if(c.kind==="keys")V.keys(f,t,d,.055,1.5);
 else if(c.kind==="bell")V.bell(f,t,d,.043,true);
 else if(c.kind==="wood")V.wood(f,t,d,.08);
 else V.pluck(f,t,d,.12,true);
});
const SCENES = COLLECTION_SOUND.map((c,ci)=>b=>{
 const nodes=[];let i=0;
 const noise=(freq,gain,type="lowpass",rate=.07,depth=.005)=>{
   const n=loopNoise(b,SND.noise,type,freq,.5,gain);nodes.push(n.s,lfo(n.g.gain,rate,depth));return n;
 };
 const pad=(degrees,oct=-2,gain=.012)=>degrees.forEach(d=>nodes.push(drone(b,hz(d,oct),"sine",gain)));
 if(c.ambient==="mist"){noise(450,.012);pad([0,4],-2,.008)}
 else if(c.ambient==="sea"){const n=noise(500,.035,"lowpass",.085,.028);nodes.push(lfo(n.fl.frequency,.04,170))}
 else if(c.ambient==="aurora"){pad([0,2,4],-2,.016);noise(1300,.008,"bandpass",.035,.005)}
 else if(c.ambient==="flowers"){noise(1100,.009,"bandpass");}
 else if(c.ambient==="life"){noise(720,.02,"bandpass",.1,.013)}
 else if(c.ambient==="light"){pad([0],-2,.006)}
 else if(c.ambient==="spaces"){pad([0,4],-2,.01);noise(220,.013)}
 else if(c.ambient==="everyday"){const n=loopNoise(b,SND.crackle,"lowpass",3500,.5,.14);nodes.push(n.s)}
 else if(c.ambient==="solitude"){pad([0,2],-2,.009);noise(340,.01)}
 else if(c.ambient==="together"){noise(480,.014)}
 return {nodes,tick:t=>{
   if(c.ambient==="everyday"||c.ambient==="together"){
     const chords=[[0,2,4],[-2,1,3],[1,3,5],[0,2,4]];
     chords[i++%4].forEach((d,k)=>collectionNote(ci,d,0,t+k*.08,b,.034,2.8));
   }else{
     const deg=c.ambient==="spaces"?[0,4,2,4][i++%4]:pick([0,2,4,5]);
     collectionNote(ci,deg,0,t,b,.035,2.8);
     if(c.ambient==="life")V.chirp(t+.25,b,.018);
     if(c.ambient==="flowers"&&i++%3===0)V.chirp(t+.4,b,.009);
   }
   return t+c.gap+(c.ambient==="spaces"?0:rnd(-.4,.6));
 }};
});
'''
block('const RING_SND = {','/* ===== 声音：风格区结束 ===== */',sound)
local_fonts=ROOT/'.dna/local-fonts.css'
if local_fonts.exists():
    text=re.sub(r'<link[^>]+https://fonts\.(?:googleapis|gstatic)\.com[^>]*>\s*','',text)
    text=text.replace('<style>','<style>\n'+local_fonts.read_text(encoding='utf-8')+'\n',1)
(ROOT/'index.html').write_text(text,encoding='utf-8')
(ROOT/'.dna/photo-manifest.json').write_text(json.dumps(chapters,ensure_ascii=False,indent=2),encoding='utf-8')

# 风格决定有新照片证据；A 的深色、衬线与轻声偏好来自用户之前的确认。
chapter_yaml='\n'.join(f'  - {{ name: "{c["zh"]}", en: "{c["en"]}", count: {len(c["photos"])}, source: "../照片/{c["source_folder"]}" }}' for c in chapters)
dna=f'''status: regenerated-from-user-folders
trip: "在光与日常之间，收集片刻" # 新照片包含自然、空间、静物与人物，不沿用试作餐桌主题
source: "../照片"
classification: "严格按用户人工分类，不用色彩聚类重新分组"
style_preference: "深底、柔缓；用户本轮要求改为无衬线字体"
sound_choice: "沿用用户确认的若有若无"
hero: {{word: MOMENTS, sub: "", categories_entry: "点击分类名称一行打开目录"}}
evidence:
  count: {total_photos}
  tone: {seed['summary']['tone']}
  contrast: {seed['summary']['contrast']}
  chroma: {seed['summary']['chroma']}
  temperature: {seed['summary']['temperature']}
  hue_spread: {seed['summary']['hue_spread']}
  night_share_guess: {seed['summary']['night_share']}
  portrait_share: {seed['summary']['portrait_share']}
  source: .dna/dna-seed.json
color:
  paper: "#121212" # 新分析的 paper_dark_option；极光与光影的大面积暗部适合深底，用户已选择深底
  ink: "#FAFAF8" # 新分析的 ink_on_dark_option；整组 neutral
  accent: "#02A1B6" # 生活第 01 张茶壶，accent_candidates[0]，色相187°，不偏移；海与天空呼应
  on_accent: "#121212" # 新强调色偏亮，深色字比浅色字对比更高
type:
  display: Inter
  weight: 800
  cjk: Noto Sans SC
  stretch: normal
  case: mixed
  evidence: "用户明确要求无衬线字体；Inter 与 Noto Sans SC 同步应用于界面和点阵标题"
motion: {{character: 柔软, drift: 0.0018, follow: 0.05, spring: 0.035, damp: 0.88, repel: 75, gather: 1200, develop: 1700}}
texture: {{dots: circle, styles: [orig, ink, dot, block]}}
sound:
  scale: [0, 2, 4, 7, 9] # 没有统一地域，以大调五声对应作品集的平和基调
  base: 57
  presence: 0.6
  evidence: "用户明确确认声音若有若无；各分类的风、浪、持续音、电钢、鸟鸣与拨弦根据照片题材重新配方"
chapters:
{chapter_yaml}
swaps: [] # 保留照片环和横向章节，新增分类目录不替换部件
differences_from_example: [深底, 蓝青强调色, Inter字体, 柔软动效, 大调五声, 按用户文件夹的十类题材]
'''
(ROOT/'style-dna.yaml').write_text(dna,encoding='utf-8')
print('Generated MOMENTS:',len(chapters),'chapters,',sum(len(c['photos']) for c in chapters),'photos')
