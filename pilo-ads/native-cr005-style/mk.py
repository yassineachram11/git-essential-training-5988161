import json,subprocess,os,html
V='/home/user/git-essential-training-5988161/pilo-ads/ugc-edits/pilo-dahlia-ad-9x16.mp4'
F='/tmp/claude-0/s/705880029908/scratchpad/gal/node_modules/@fontsource/assistant/files'
spec=json.load(open('spec.json'))
def run(a): subprocess.check_call(a)
css=f"""@font-face{{font-family:A;src:url({F}/assistant-latin-800-normal.woff2);font-weight:800}}@font-face{{font-family:A;src:url({F}/assistant-latin-700-normal.woff2);font-weight:700}}
html,body{{margin:0;background:transparent}}.f{{position:relative;width:1080px;height:1920px;font-family:A,'Noto Color Emoji',sans-serif}}
.t{{position:absolute;left:50%;transform:translateX(-50%);max-width:900px;width:max-content;text-align:center;background:#fff;color:#111;font-size:64px;line-height:1.18;font-weight:800;padding:18px 34px;border-radius:22px;box-decoration-break:clone}}
.top{{top:300px}}.mid{{top:1180px}}
.end{{position:absolute;left:60px;right:60px;top:1240px;text-align:center;background:rgba(255,255,255,.96);border-radius:30px;padding:34px 30px}}
.end b{{display:block;font-size:84px;color:#1F3550}}.end span{{display:block;font-size:38px;color:#35608F;font-weight:700;margin-top:8px}}"""
for k,s in spec.items():
    d=f'out-{k}';os.makedirs(d,exist_ok=True)
    # pieces at real speed, cropped above old captions, gentle zoom
    lst=[];total=0;starts=[]
    src=sum(c[2]-c[1] for c in s['segs']); sp=max(0.72,min(1.0,src/10.0))
    for i,c in enumerate(s['segs']):
        x=c[3] if len(c)>3 else 152; dur=c[2]-c[1]; nf=round(dur/sp*30); z=f"1+0.06*on/{nf}" if i%2==0 else f"1.06-0.06*on/{nf}"
        run(['ffmpeg','-v','error','-y','-ss',str(c[1]),'-t',str(dur+0.2),'-i',V,'-an','-vf',f"crop=776:1380:{x}:0,trim=start=0.05,setpts=(PTS-STARTPTS)/{sp:.4f},fps=30,scale=2160:3840,zoompan=z='{z}':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,trim=end_frame={nf},setsar=1,format=yuv420p",'-c:v','libx264','-crf','17','-preset','fast',f'{d}/p{i}.mp4'])
        starts.append(total); lst.append(f"file 'p{i}.mp4'"); total+=nf/30
    open(f'{d}/l.txt','w').write('\n'.join(lst))
    run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{d}/l.txt','-c','copy',f'{d}/base.mp4'])
    divs=[f'<div class="f" id="t{i}"><div class="t {p}">{html.escape(tx)}</div></div>' for i,(a,b,p,tx) in enumerate(s['texts'])]
    divs.append(f'<div class="f" id="end"><div class="end"><b>{s["end"][0]}</b><span>{s["end"][1]}</span></div></div>')
    open(f'{d}/o.html','w').write(f'<html><head><style>{css}</style></head><body>{"".join(divs)}</body></html>')
    ids=[f't{i}' for i in range(len(s['texts']))]+['end']
    js="const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+process.argv[1]);await p.evaluate(()=>document.fonts.ready);for(const id of JSON.parse(process.argv[2])){await (await p.$('#'+id)).screenshot({path:process.argv[3]+'/'+id+'.png',omitBackground:true})}await b.close()})()"
    run(['node','-e',js,os.path.abspath(f'{d}/o.html'),json.dumps(ids),os.path.abspath(d)])
    starts.append(total); endst=starts[s['endSeg']]
    args=['ffmpeg','-v','error','-y','-i',f'{d}/base.mp4']
    for i in range(len(s['texts'])): args+=['-i',f'{d}/t{i}.png']
    args+=['-i',f'{d}/end.png','-f','lavfi','-t',f'{total:.2f}','-i','anullsrc=r=48000:cl=stereo']
    fc=[];cur='0:v'
    for i,(a,b,p,tx) in enumerate(s['texts']):
        a,b=starts[a],min(starts[b],endst); fc.append(f"[{cur}][{i+1}:v]overlay=0:0:enable='between(t,{a},{b})'[v{i}]"); cur=f'v{i}'
    n=len(s['texts'])+1
    fc.append(f"[{cur}][{n}:v]overlay=0:0:enable='gte(t,{endst:.2f})',format=yuv420p[v]")
    args+=['-filter_complex',';'.join(fc),'-map','[v]','-map',f'{n+1}:a','-t',f'{total:.2f}','-c:v','libx264','-crf','18','-c:a','aac','-movflags','+faststart',f'{d}/pilo-native-{k}.mp4']
    run(args); print(k,round(total,2))
