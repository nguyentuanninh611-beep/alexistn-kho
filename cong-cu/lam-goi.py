#!/usr/bin/env python3
"""Đóng gói một tháng bài học: python3 cong-cu/lam-goi.py 2027-04 [--chi-kiem]
Đọc nguon/<thang>.json, kiểm tra, thu giọng hai bản Anh và Mỹ, ghi packs/<thang>.json, cập nhật index.json và cong-cu/da-co.json.
Cần: pip install kokoro-onnx soundfile ; ffmpeg ; hai tệp mô hình Kokoro (tự tải vào ~/.cache/kokoro)."""
import json,re,sys,os,subprocess,urllib.request,pathlib
R=pathlib.Path(__file__).resolve().parent.parent;M=sys.argv[1];ONLY='--chi-kiem' in sys.argv
S=json.load(open(R/f'nguon/{M}.json'));K=json.load(open(R/'cong-cu/da-co.json'));LOI=[];BAO=[]
REDO=M in K.get('da_dong',{})
if REDO:  # đóng lại cùng tháng: bỏ phần của chính tháng đó khỏi danh sách đã có
    for k,v in K['da_dong'][M].items():K[k]=[x for x in K[k] if x not in set(v)]
def norm(t):return t.replace('…','').replace('’',"'").strip().lower()
def h(s):
    n=2166136261
    for c in s:n=((n^ord(c))*16777619)&0xffffffff
    o='';d='0123456789abcdefghijklmnopqrstuvwxyz'
    while n:o=d[n%36]+o;n//=36
    return o or '0'
def key(t,w='A'):return h(('' if w=='A' else w.lower()+'|')+norm(t))
cards=[dict(w=c[0],v=c[1],p=c[2],s=[c[3],c[4]],y=c[5].split(';'),f=c[6],t=S['chu_de'],k='w') for c in S['cards']]
dc=S['doc'];sent=[x.strip() for x in re.findall(r'[^.!?]+[.!?]+',dc['text'])]
listen=[dict(lv=dc['lv'],t=S['chu_de'],ti=dc['ti'],kind='doc',d=[['A',x] for x in sent],q=dc['q'])];f=S['film'];D=dict(S['dict'])
# --- kiểm tra ---
E=LOI.append
if len(cards)!=8:E(f'cần 8 từ, đang có {len(cards)}')
for c in cards:
    if c['w'].lower() in [x.lower() for x in K['the']]:E('từ đã có trong app: '+c['w'])
    if not re.fullmatch(r'/.+/',c['p']):E('thiếu phiên âm: '+c['w'])
    if ' ' not in c['w']:D.setdefault(c['w'].lower(),c['v'])
if S['chu_de'] in K['chu_de']:E('chủ đề đã có')
if dc['ti'] in K['bai_nghe'] or f['ti'] in K['phim']:E('tên bài nghe hoặc phim đã có')
if not 70<=len(dc['text'].split())<=130:E('đoạn văn nên dài 70 đến 130 từ')
for q in dc['q']:
    if len(q[1])!=3 or q[2] not in(0,1,2):E('câu hỏi sai dạng: '+q[0])
if f['bg'] not in('kitchen','living','cafe','street'):E('bối cảnh phim không hợp lệ')
if not 17<=len(f['d'])<=22:E('phim nên có 17 đến 22 câu')
for l in f['d']:
    if l[0] not in f['cast'] or l[0] not in 'ABCD' or l[3] not in('smile','flat','worry','angry','doubt'):E('câu phim sai vai hoặc cảm xúc: '+l[1])
for k in f['k']:
    if not any(k[0].lower() in l[1].lower() for l in f['d']):E('cụm không có trong lời thoại: '+k[0])
txt=[x for c in cards for x in c['s']]+sent+[q[0] for q in dc['q']]+[l[1] for l in f['d']]
W=sorted({w.lower().strip("'-") for w in re.split(r"[^A-Za-z'-]+",' '.join(txt).replace('’',"'"))}-{''})
have=set(K['tu_dien'])|set(D)
def known(w):
    c=[w]+[w[:-len(a)]+b for a,b in(('ies','y'),('ied','y'),('ed',''),('ed','e'),('es',''),('s',''),('ing',''),('ing','e'),('ly',''),("'s",'')) if len(w)>len(a)+2 and w.endswith(a)]
    m=re.fullmatch(r'(.*?)(.)\2(ed|ing)',w)
    return any(x in have for x in c+([m[1]+m[2]] if m else []))
NAME={'mai','ben','zoe','tom','tet','linh','hue'};miss=[w for w in W if not known(w) and w not in NAME and len(w)>1]
if miss:E('thiếu nghĩa trong "dict": '+' '.join(miss))
if LOI:print('CẦN SỬA:\n- '+'\n- '.join(LOI));sys.exit(1)
print('Nội dung hợp lệ.')
# --- giọng đọc ---
from kokoro_onnx import Kokoro;import numpy as np
C=pathlib.Path(os.environ.get('KOKORO',pathlib.Path.home()/'.cache/kokoro'));C.mkdir(parents=True,exist_ok=True);U='https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
for n in('kokoro-v1.0.onnx','voices-v1.0.bin'):
    if not (C/n).exists():print('tải',n);urllib.request.urlretrieve(U+n,C/(n+'.tmp'));os.rename(C/(n+'.tmp'),C/n)
ko=Kokoro(str(C/'kokoro-v1.0.onnx'),str(C/'voices-v1.0.bin'));T=ko.tokenizer
V={'uk':('en-gb',dict(A='bf_emma',B='bm_george',C='bf_isabella',D='bm_fable')),'us':('en-us',dict(A='af_heart',B='am_michael',C='af_bella',D='am_puck'))}
# giọng Anh: nhóm ask, class, last... đọc /ɑː/
BATH=[(r'(?<!\w)([ˈˌ]?)aft(ə)',r'\1ɑːft\2'),(r'(?<!\w)([ˈˌ]?)ask',r'\1ɑːsk'),(r'(?<!\w)((?:kl|ɡl|ɡɹ)[ˈˌ]?)as',r'\1ɑːs'),(r'(?<!\w)([lfvk][ˈˌ]?)ast(?!\w)',r'\1ɑːst'),(r'(?<!\w)([pb][ˈˌ]?)aθ',r'\1ɑːθ'),(r'(?<!\w)(p[ˈˌ]?)as(t?)(?!\w)',r'\1ɑːs\2'),(r'(?<!\w)([ˈˌ]?)ansə',r'\1ɑːnsə'),(r'(dv[ˈˌ]?)antɪdʒ',r'\1ɑːntɪdʒ'),(r'(ɡɹ[ˈˌ]?)af(?!\w)',r'\1ɑːf'),(r'(dɪm[ˈˌ]?)and',r'\1ɑːnd'),(r'((?:dk|ɔːk|ɔːdk)[ˈˌ]?)ast',r'\1ɑːst'),(r'(?<!\w)((?:pl|tʃ|ɡɹ|dˈ?)[ˈˌ]?)ant?s(?!\w)',lambda m:m[0].replace('a','ɑː')),(r'(?<!\w)(tʃ[ˈˌ]?)ans',r'\1ɑːns'),(r'(ɐkɹˈ|klˈ|bɹˈ)ast',r'\1ɑːst')]
SUA=S.get('doc_lai',{})  # {"uk":{"từ hoặc câu":"phiên âm"},"us":{...}} để sửa chỗ máy đọc sai
need={}
for t,w in [(c['w'],'A') for c in cards]+[(x,'A') for x in txt[:16]+sent]+[(l[1],l[0]) for l in f['d']]+[(w,'A') for w in W]:
    i=key(t,w)
    if i not in K['am_thanh']:need[i]=(t,w)
film={key(l[1],l[0]) for l in f['d']};env={'uk':{},'us':{}}
for acc,(lang,vo) in V.items():
    for i,(t,w) in need.items():
        one=' ' not in t;p=T.phonemize(t+('.' if one and t[-1] not in '.?!' else ''),lang)
        if acc=='uk':
            for a,b in BATH:p=re.sub(a,b,p)
        p=SUA.get(acc,{}).get(t,p)
        if acc=='uk':
            c=next((c for c in cards if c['w']==t),None)
            if c:BAO.append(f"{t}: ghi {c['p']} , máy đọc {p}")
        if ONLY:continue
        s,r=ko.create(p,voice=vo[w],speed=.9 if one else 1.02 if i in film else .95,lang=lang,is_phonemes=True)
        s=np.concatenate([np.zeros(int(r*.06)),s,np.zeros(int(r*.12))]);s=s/max(.01,np.abs(s).max())*.85
        if i in film:
            n=r//12;e=[float(np.sqrt((s[j:j+n]**2).mean())) for j in range(0,len(s),n)];env[acc][i]=''.join(str(min(9,int(v/max(e)*9.9))) for v in e)
        subprocess.run(['ffmpeg','-loglevel','error','-y','-f','f32le','-ar',str(r),'-ac','1','-i','-','-c:a','libmp3lame','-b:a','40k',str(R/f'audio/{acc}/{i}.mp3')],input=s.astype('<f4').tobytes(),check=True)
print('Đối chiếu phiên âm (xem trọng âm và nguyên âm):\n  '+'\n  '.join(BAO))
if ONLY:sys.exit()
json.dump(dict(cards=cards,listen=listen,films=[f],dict=D,env=env,ids=list(need)),open(R/f'packs/{M}.json','w'),ensure_ascii=False,separators=(',',':'))
ix=json.load(open(R/'index.json'));ix['packs']=sorted([p for p in ix['packs'] if p['id']!=M]+[dict(id=M,file=f'packs/{M}.json',**{'from':S['from']})],key=lambda p:p['id']);json.dump(ix,open(R/'index.json','w'),indent=1)
moi=dict(the=[c['w'] for c in cards],tu_dien=sorted(set(D)-set(K['tu_dien'])),am_thanh=list(need),chu_de=[S['chu_de']],bai_nghe=[dc['ti']],phim=[f['ti']])
for k,v in moi.items():K[k]=K[k]+v
K.setdefault('da_dong',{})[M]=moi;json.dump(K,open(R/'cong-cu/da-co.json','w'),ensure_ascii=False)
dur=sum(os.path.getsize(R/f'audio/uk/{key(l[1],l[0])}.mp3')/5000+.35 for l in f['d']);print(f'XONG {M}: {len(need)} tệp mỗi giọng, phim {dur:.0f} giây')
