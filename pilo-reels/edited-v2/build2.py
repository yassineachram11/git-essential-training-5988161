import json,subprocess,sys,os,html,re,math
SC='/tmp/claude-0/s/705880029908/scratchpad'
SRC={'d':'/home/user/git-essential-training-5988161/pilo-ads/ugc-edits/pilo-dahlia-ad-9x16.mp4'}
F=f'{SC}/gal/node_modules/@fontsource/assistant/files'
LOGO='/home/user/git-essential-training-5988161/pilo-brand/logo-navy.png'
spec=json.load(open('spec2.json'))
def run(a): subprocess.check_call(a)
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]).strip())
FPS=30; Z=0.09
css=f"""@font-face{{font-family:A;src:url({F}/assistant-latin-700-normal.woff2);font-weight:700}}
@font-face{{font-family:A;src:url({F}/assistant-latin-800-normal.woff2);font-weight:800}}
html,body{{margin:0;background:transparent}}.f{{position:relative;width:1080px;height:1920px;font-family:A,'Noto Color Emoji',sans-serif;color:#2c3845}}
.cap{{position:absolute;left:70px;right:70px;top:1130px;text-align:center;font-size:92px;line-height:1.05;font-weight:800;color:#fff;letter-spacing:-.01em;-webkit-text-stroke:14px #0f1e33;paint-order:stroke fill;text-shadow:0 8px 24px rgba(0,0,0,.35)}}
.cap span{{display:inline-block;margin:0 .2em}} .cap span.on{{color:#FFD84D;transform:scale(1.1)}}
.hook{{position:absolute;left:0;top:0;width:1080px;height:620px;box-sizing:border-box;padding:120px 50px 40px;background:#fff;color:#2A4C72;border-radius:0 0 48px 48px;display:flex;align-items:center;justify-content:center;text-align:center;font-size:96px;line-height:1.0;font-weight:800;letter-spacing:-.03em;box-shadow:0 20px 50px rgba(0,0,0,.3)}}
.end{{background:#F4F6F9;text-align:center}} .end img{{position:absolute;left:50%;top:300px;transform:translateX(-50%);width:300px}}
.e1{{position:absolute;left:0;right:0;top:530px;font-size:86px;font-weight:800;line-height:1.02;letter-spacing:-.02em}}
.e2{{position:absolute;left:60px;right:60px;top:790px;font-size:42px;font-weight:700;color:#5c6b7d;line-height:1.35}}
.pr{{position:absolute;left:0;right:0;top:960px;font-size:160px;font-weight:800;color:#2A4C72;letter-spacing:-.03em}}
.pr s{{font-size:58px;color:#5c6b7d;font-weight:700;vertical-align:62px;margin-right:18px}}
.p2{{position:absolute;left:0;right:0;top:1170px;font-size:50px;font-weight:800;color:#35608F}}
.p3{{position:absolute;left:0;right:0;top:1270px;font-size:40px;font-weight:700;color:#2c3845}}
.cta{{position:absolute;left:50%;transform:translateX(-50%);top:1400px;background:#2A4C72;color:#fff;font-size:46px;font-weight:800;padding:28px 60px;border-radius:999px;white-space:nowrap}}"""
def chunks(words):
    out=[];cur=[]
    for w in words:
        cur.append(w)
        if len(cur)==3 or re.search(r'[,.?!]$',w) or (len(cur)==2 and len(''.join(cur))>13):
            out.append(cur);cur=[]
    if cur: out.append(cur)
    return out
for k,s in spec.items():
    if len(sys.argv)>1 and k not in sys.argv[1:]: continue
    d=f'out-{k}'; os.makedirs(f'{d}/p',exist_ok=True)
    # audio: speed up VO
    auds=[];t=0;n=len(s['lines']);plan=[];capev=[];hookend=0;endstart=None;bounds=[]
    for i,l in enumerate(s['lines']):
        w=f'{d}/l{i}.wav'; run(['ffmpeg','-v','error','-y','-i',f'{SC}/tof/{k}/l{i}.wav','-af','atempo=1.08,silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse',w])
        a=dur(w); slot=a+0.14+(2.3 if i==n-1 else 0)
        auds.append((w,t)); bounds.append(t)
        # caption word timing, proportional to letters
        words=l['t'].split(); wts=[len(x)+2 for x in words]; tot=sum(wts); acc=t
        times=[]
        for x,wt in zip(words,wts): times.append(acc); acc+=a*wt/tot
        times.append(t+a+0.1)
        wi=0
        for ch in chunks(words):
            for j in range(len(ch)):
                capev.append((times[wi+j],times[wi+j+1] if j<len(ch)-1 else times[wi+len(ch)],ch,j))
            wi+=len(ch)
        if l.get('hook'): hookend=t+slot
        if 'endAt' in l: endstart=t+l['endAt']
        # visual pieces
        src=sum(c[2]-c[1] for c in l['clips']); sp=max(min(src/slot,1.0),0.5)
        remain=slot
        for c in l['clips']:
            od=min((c[2]-c[1])/sp,remain)
            if od<=0.05: break
            npieces=max(1,math.ceil(od/1.25)); pl=od/npieces
            for q in range(npieces):
                plan.append(dict(src=c[0],b=c[1]+q*pl*sp,sl=pl*sp,od=pl,sp=sp,x=c[3] if len(c)>3 else 152))
            remain-=od
        if remain>0.05: plan[-1]['od']+=remain; plan[-1]['sl']=min(plan[-1]['sl']+remain*sp, 99)
        t+=slot
    total=t
    # render pieces
    lst=[]; cum=0.0
    for pi,p in enumerate(plan):
        nf=max(2,round((cum+p['od'])*FPS)-round(cum*FPS)); cum+=p['od']; zin=(pi%2==0)
        z=f"1+{Z}*on/{nf}" if zin else f"1+{Z}-{Z}*on/{nf}"
        out=f'{d}/p/{pi:03d}.mp4'
        run(['ffmpeg','-v','error','-y','-ss',f"{p['b']:.3f}",'-t',f"{p['sl']+0.2:.3f}",'-i',SRC[p['src']],'-an','-vf',
             f"crop=776:1380:{p['x']}:0,trim=start=0.05,setpts=(PTS-STARTPTS)/{p['sp']:.4f},fps={FPS},scale=2160:3840,zoompan=z='{z}':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps={FPS},trim=end_frame={nf},setsar=1,format=yuv420p",
             '-c:v','libx264','-crf','17','-preset','fast',out])
        lst.append(f"file 'p/{pi:03d}.mp4'")
    open(f'{d}/list.txt','w').write('\n'.join(lst))
    run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{d}/list.txt','-c','copy',f'{d}/base.mp4'])
    # caption + hook + end pngs
    divs=[]
    for ci,(a0,a1,ch,j) in enumerate(capev):
        txt=''.join(f'<span class="on">{html.escape(x)}</span>' if q==j else f'<span>{html.escape(x)}</span>' for q,x in enumerate(ch))
        divs.append(f'<div class="f" id="c{ci}"><div class="cap">{txt}</div></div>')
    divs.append('<div class="f" id="blank"></div>')
    divs.append(f'<div class="f" id="hook"><div class="hook">{s["hook"]}</div></div>')
    divs.append(f'<div class="f end" id="end"><img src="{LOGO}"><div class="e1">{s["end"][0]}</div><div class="e2">{s["end"][1]}</div><div class="pr"><s>$80</s>$49</div><div class="p2">or 2 for $79</div><div class="p3">🚚 Free delivery across Lebanon · 💵 Pay on delivery</div><div class="cta">Order at piloshop.com</div></div>')
    open(f'{d}/o.html','w').write(f'<html><head><style>{css}</style></head><body>{"".join(divs)}</body></html>')
    ids=[f'c{i}' for i in range(len(capev))]+['blank','hook','end']
    js="const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+process.argv[1]);await p.evaluate(()=>document.fonts.ready);for(const id of JSON.parse(process.argv[2])){await (await p.$('#'+id)).screenshot({path:process.argv[3]+'/'+id+'.png',omitBackground:id!=='end'})}await b.close()})()"
    run(['node','-e',js,os.path.abspath(f'{d}/o.html'),json.dumps(ids),os.path.abspath(d)])
    # caption track via concat with durations (cut off at endstart)
    seq=[];cur=0.0
    for ci,(a0,a1,ch,j) in enumerate(capev):
        a1=min(a1,endstart); 
        if a0>=endstart: break
        if a0>cur+0.01: seq.append(('blank',a0-cur))
        seq.append((f'c{ci}',a1-a0)); cur=a1
    seq.append(('blank',total-cur+0.5))
    open(f'{d}/caps.txt','w').write('ffconcat version 1.0\n'+''.join(f"file '{x}.png'\nduration {dd:.4f}\n" for x,dd in seq)+f"file 'blank.png'\n")
    # sfx: whoosh at each line boundary, pop at start
    sfx=[]
    for b in bounds[1:]:
        sfx.append(('anoisesrc=d=0.4:c=pink:a=0.6,highpass=f=300,lowpass=f=5000,afade=t=in:d=0.18,afade=t=out:st=0.18:d=0.22,volume=0.22',max(b-0.18,0)))
    sfx.append(('sine=f=1200:d=0.09,afade=t=out:st=0.0:d=0.09,volume=0.35',0.05))
    sfx.append(('anoisesrc=d=0.5:c=pink:a=0.6,highpass=f=300,lowpass=f=5000,afade=t=in:d=0.2,afade=t=out:st=0.2:d=0.3,volume=0.25',max(endstart-0.2,0)))
    args=['ffmpeg','-v','error','-y','-i',f'{d}/base.mp4','-f','concat','-safe','0','-i',f'{d}/caps.txt','-i',f'{d}/hook.png','-loop','1','-t',f'{total-endstart+0.5:.3f}','-i',f'{d}/end.png']
    for w,a0 in auds: args+=['-i',w]
    fc=[f'[1:v]fps={FPS},format=rgba[cap]',
        f"[0:v][cap]overlay=0:0:shortest=0[v1]",
        f"[v1][2:v]overlay=0:0:enable='lt(t,{hookend+0.1:.3f})'[v2]",
        f"[3:v]fps={FPS},format=yuva420p,fade=in:st=0:d=0.3:alpha=1,setpts=PTS+{endstart:.3f}/TB[ec]",
        f"[v2][ec]overlay=0:0:eof_action=pass,trim=0:{total:.3f},format=yuv420p[v]"]
    base=4
    for m,(w,a0) in enumerate(auds): fc.append(f'[{base+m}:a]aresample=48000,adelay={int(a0*1000)}|{int(a0*1000)},apad[a{m}]')
    for m,(src,a0) in enumerate(sfx): fc.append(f'{src},aresample=48000,adelay={int(a0*1000)}|{int(a0*1000)},apad[s{m}]')
    na=len(auds); ns=len(sfx)
    fc.append(''.join(f'[a{m}]' for m in range(na))+''.join(f'[s{m}]' for m in range(ns))+f'amix=inputs={na+ns}:normalize=0,atrim=0:{total:.3f},loudnorm=I=-14:TP=-1.5,aformat=channel_layouts=stereo[aout]')
    args+=['-filter_complex',';'.join(fc),'-map','[v]','-map','[aout]','-t',f'{total:.3f}','-c:v','libx264','-crf','18','-preset','medium','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart',f'{d}/pilo-reel-{s["name"]}.mp4']
    run(args)
    print(k,'total',round(total,2),'pieces',len(plan),'caps',len(capev))
