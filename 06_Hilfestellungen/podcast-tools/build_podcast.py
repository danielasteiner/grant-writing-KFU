import re, subprocess, sys, wave, os
src, out = sys.argv[1], sys.argv[2]
T='/tmp/claude-0/tts'
V={'M':f'{T}/voice-de-thorsten-low/de-thorsten-low.onnx','B':f'{T}/voice-de-kerstin-low/de-kerstin-low.onnx'}
rep=[("Skłodowska","Sklodowska"),("msca@uni-graz.at","m s c a at uni minus graz punkt a t"),("MSCA","M S C A"),("FFG","F F G"),
("uniGPT","uni G P T"),("Part B1","Part B eins"),("Part B2","Part B zwei"),("B1","B eins"),("CV","C V"),("KI-Tool","K I Tool"),("KI","K I"),
("Funding-and-Tenders-Portal","Funding and Tenders Portal"),("Post-Docs","Postdocs"),("223.000","223 tausend"),("600 Euro","sechshundert Euro"),("EU-","E U ")]
lines=[]
for l in open(src,encoding='utf8'):
    l=l.strip()
    if l.startswith('## Shownotes'): break
    if l.startswith('## '): lines.append(('PAUSE',1.2)); continue
    m=re.match(r'\*\*(M|B):\*\*\s*(.*)',l)
    if m:
        t=re.sub(r'[*_]','',m.group(2))
        for a,b in rep: t=t.replace(a,b)
        lines.append((m.group(1),t))
os.makedirs('/tmp/claude-0/ttsbuild/seg',exist_ok=True)
files=[];rate=None
def silence(sec,i):
    p=f'/tmp/claude-0/ttsbuild/seg/s{i}.wav'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','lavfi','-i',f'anullsrc=r=16000:cl=mono','-t',str(sec),p],check=True); return p
for i,(who,t) in enumerate(lines):
    if who=='PAUSE': files.append(silence(t,i)); continue
    p=f'/tmp/claude-0/ttsbuild/seg/{i}.wav'
    subprocess.run([sys.executable,'-m','piper','-m',V[who],'-f',p,'--sentence-silence','0.3','--length-scale','1.05'],input=t.encode(),check=True,capture_output=True)
    files.append(p); files.append(silence(0.45,f'g{i}'))
# jingle
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','lavfi','-i','sine=f=523:d=0.35','-f','lavfi','-i','sine=f=659:d=0.35','-f','lavfi','-i','sine=f=784:d=0.6',
 '-filter_complex','[0][1][2]concat=n=3:v=0:a=1,afade=t=out:st=0.9:d=0.4,volume=0.25,aresample=16000','-ac','1','/tmp/claude-0/ttsbuild/seg/jingle.wav'],check=True)
j='/tmp/claude-0/ttsbuild/seg/jingle.wav'
allf=[j,silence(0.6,'a')]+files+[silence(0.4,'b'),j]
with open('/tmp/claude-0/ttsbuild/list.txt','w') as f:
    for p in allf: f.write(f"file '{p}'\n")
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','/tmp/claude-0/ttsbuild/list.txt','-ar','22050','-ac','1','-af','aresample=22050,loudnorm=I=-16:TP=-1.5','-b:a','96k',out],check=True)
print(len(lines))
