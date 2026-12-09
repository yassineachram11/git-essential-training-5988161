import json,subprocess,sys,os,html
V='/home/user/git-essential-training-5988161/pilo-ads/ugc-edits/pilo-dahlia-ad-9x16.mp4'
F=os.path.abspath('../../gal/node_modules/@fontsource/assistant/files')
spec=json.load(open('spec.json'))
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]).strip())
css=f"""@font-face{{font-family:A;src:url({F}/assistant-latin-700-normal.woff2);font-weight:700}}
@font-face{{font-family:A;src:url({F}/assistant-latin-800-normal.woff2);font-weight:800}}
html,body{{margin:0;background:transparent}} .f{{position:relative;width:1080px;height:1920px;font-family:A,'Noto Color Emoji',sans-serif;color:#2c3845}}
.cap{{position:absolute;left:50%;transform:translateX(-50%);top:1318px;min-width:780px;max-width:960px;min-height:210px;box-sizing:border-box;padding:30px 44px;background:#fff;border-radius:34px;box-shadow:0 14px 40px rgba(20,40,70,.25);display:flex;align-items:center;justify-content:center;text-align:center;font-size:56px;line-height:1.1;font-weight:800;letter-spacing:-.01em}}
.hook{{position:absolute;left:50%;transform:translateX(-50%);top:110px;width:960px;min-height:320px;box-sizing:border-box;padding:40px 50px;background:#2A4C72;color:#fff;border-radius:34px;display:flex;align-items:center;justify-content:center;text-align:center;font-size:76px;line-height:1.04;font-weight:800;letter-spacing:-.02em;box-shadow:0 14px 40px rgba(0,0,0,.25)}}
.end{{background:#F4F6F9;text-align:center}} .end img{{position:absolute;left:50%;top:300px;transform:translateX(-50%);width:300px}}
.e1{{position:absolute;left:0;right:0;top:530px;font-size:86px;font-weight:800;line-height:1.02;letter-spacing:-.02em}}
.e2{{position:absolute;left:60px;right:60px;top:790px;font-size:42px;font-weight:700;color:#5c6b7d;line-height:1.35}}
.pr{{position:absolute;left:0;right:0;top:960px;font-size:160px;font-weight:800;color:#2A4C72;letter-spacing:-.03em}}
.pr s{{font-size:58px;color:#5c6b7d;font-weight:700;vertical-align:62px;margin-right:18px}}
.p2{{position:absolute;left:0;right:0;top:1170px;font-size:50px;font-weight:800;color:#35608F}}
.p3{{position:absolute;left:0;right:0;top:1270px;font-size:40px;font-weight:700;color:#2c3845}}
.cta{{position:absolute;left:50%;transform:translateX(-50%);top:1400px;background:#2A4C72;color:#fff;font-size:46px;font-weight:800;padding:28px 60px;border-radius:999px;white-space:nowrap}}"""
for k,s in spec.items():
    if len(sys.argv)>1 and k not in sys.argv[1:]: continue
    d=f'out-{k}'; os.makedirs(d,exist_ok=True)
    divs=[f'<div class="f" id="cap{i}"><div class="cap">{html.escape(l["cap"])}</div></div>' for i,l in enumerate(s['lines'])]
    divs.append(f'<div class="f" id="hook"><div class="hook">{s["hook"]}</div></div>')
    divs.append(f'<div class="f end" id="end"><img src="../logo-navy.png"><div class="e1">{s["end"][0]}</div><div class="e2">{s["end"][1]}</div><div class="pr"><s>$80</s>$49</div><div class="p2">or 2 for $79</div><div class="p3">🚚 Free delivery across Lebanon · 💵 Pay on delivery</div><div class="cta">Order at piloshop.com</div></div>')
    open(f'{d}/o.html','w').write(f'<html><head><style>{css}</style></head><body>{"".join(divs)}</body></html>')
    ids=[f'cap{i}' for i in range(len(s['lines']))]+['hook','end']
    js="const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+process.argv[1]);await p.evaluate(()=>document.fonts.ready);for(const id of JSON.parse(process.argv[2])){await (await p.$('#'+id)).screenshot({path:process.argv[3]+'/'+id+'.png',omitBackground:id!=='end'})}await b.close()})()"
    subprocess.check_call(['node','-e',js,os.path.abspath(f'{d}/o.html'),json.dumps(ids),os.path.abspath(d)])
    # timeline
    t=0; segs=[]; caps=[]; auds=[]; hookend=0; endstart=None
    n=len(s['lines'])
    for i,l in enumerate(s['lines']):
        w=f'../{k}/l{i}.wav'; a=dur(w)
        slot=a+0.22 + (2.2 if i==n-1 else 0)
        src=sum(e-b for b,e in l['clips'])
        sp=src/slot
        for b,e in l['clips']: segs.append((b,e,sp))
        caps.append((i,t,t+a+0.22)); auds.append((w,t))
        if l.get('hook'): hookend=t+slot
        if 'endAt' in l: endstart=t+l['endAt']
        t+=slot
    total=t
    args=['ffmpeg','-v','error','-y']
    fc=[]
    for j,(b,e,sp) in enumerate(segs):
        args+=['-ss',str(b),'-t',str(e-b),'-i',V]
        fc.append(f'[{j}:v]setpts=(PTS-STARTPTS)/{sp:.4f},fps=30,scale=1080:1920,setsar=1,format=yuv420p[s{j}]')
    nseg=len(segs)
    fc.append(''.join(f'[s{j}]' for j in range(nseg))+f'concat=n={nseg}:v=1:a=0,trim=0:{total:.3f}[base]')
    idx=nseg; cur='base'
    for i,a0,a1 in caps:
        args+=['-i',f'{d}/cap{i}.png']
        if endstart is not None and a1>endstart: a1=endstart
        fc.append(f'[{cur}][{idx}:v]overlay=0:0:enable=\'between(t,{a0:.3f},{a1:.3f})\'[c{idx}]'); cur=f'c{idx}'; idx+=1
    args+=['-i',f'{d}/hook.png']; fc.append(f'[{cur}][{idx}:v]overlay=0:0:enable=\'lt(t,{hookend:.3f})\'[h]'); cur='h'; idx+=1
    args+=['-loop','1','-t',f'{total-endstart:.3f}','-i',f'{d}/end.png']
    fc.append(f'[{idx}:v]fps=30,format=yuva420p,fade=in:st=0:d=0.35:alpha=1,setpts=PTS+{endstart:.3f}/TB[ec]')
    fc.append(f'[{cur}][ec]overlay=0:0:eof_action=pass,format=yuv420p[v]'); idx+=1
    for w,a0 in auds:
        args+=['-i',w]
    fc.append(''.join(f'[{idx+m}:a]aresample=48000,adelay={int(a0*1000)}|{int(a0*1000)},apad[a{m}];' for m,(w,a0) in enumerate(auds))[:-1])
    fc.append(''.join(f'[a{m}]' for m in range(len(auds)))+f'amix=inputs={len(auds)}:normalize=0,atrim=0:{total:.3f},loudnorm=I=-14:TP=-1.5,aformat=channel_layouts=stereo[aout]')
    args+=['-filter_complex',';'.join(fc),'-map','[v]','-map','[aout]','-t',f'{total:.3f}','-c:v','libx264','-crf','19','-preset','medium','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart',f'{d}/pilo-tof-{k}.mp4']
    subprocess.check_call(args)
    print(k,'total',round(total,2),'end at',round(endstart,2))
