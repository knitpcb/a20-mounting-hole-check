"""Knit A20 teaching projects. Python 3.9+. Read-only and offline.
This reader is deliberately specific to the supplied Altium 18 PCB format.
It checks the selected placements and pad nets, not a production release.
"""
from pathlib import Path
import sys, re, struct, hashlib, zipfile, io, math, csv, itertools
from collections import Counter
ROOT=Path(__file__).resolve().parent
SLUG='A20-layout-comparison'
KEYS=['manual', 'replay']
def require(condition,message):
    if not condition: raise ValueError(message)
def parse_manifest(b):
    return {line[66:]:line[:64] for line in b.decode('utf-8-sig').splitlines() if line}
def digest(b):
    return hashlib.sha256(b).hexdigest()
def get_pack():
    zpath=ROOT/(SLUG+'.zip')
    if zpath.exists():
        outer=parse_manifest((ROOT/'SHA256SUMS.txt').read_bytes())
        require(digest(zpath.read_bytes())==outer.get(zpath.name),'ZIP checksum mismatch')
        with zipfile.ZipFile(zpath) as z:
            require(z.testzip() is None,'ZIP CRC failed')
            files={name:z.read(name) for name in z.namelist()}
            require(len(files)==len(z.namelist()),'Duplicate file in package')
        manifest=parse_manifest(files.pop('SHA256SUMS.txt'))
    else:
        manifest=parse_manifest((ROOT/'SHA256SUMS.txt').read_bytes())
        for k in manifest:
            require(Path(k).is_absolute()==False and '..' not in Path(k).parts, 'Expected relative project names only')
        files={name:(ROOT/name).read_bytes() for name in manifest}
    altered=[k for k,v in files.items() if digest(v)!=manifest[k]]
    if zpath.exists():
        require(not altered,'ZIP entries changed')
    else:
        require(all(k.startswith('trial/')for k in altered),'Reference SHA-256 mismatch. Keep manual and replay unchanged.')
        if altered:print('Working files changed:',*altered)
    if not altered:
        require(files['trial/Trial.PcbDoc']==files['replay/Replay.PcbDoc'],'Not a clean copy of replay')
    for k in KEYS:
        path=k+'/A20-'+k.capitalize()+'.PrjPcb'
        paths=re.findall(rb'(?im)^DocumentPath=([^\r\n]+)',files[path])
        for v in paths:
            s=v.decode('gbk').replace('\\','/')
            if s.lower().endswith(('.pcbdoc','.schdoc','.pcblib','.schlib')):
                require(k+'/'+s in files,'Missing document '+s)
    print('Verified',len(files),'files and',len(KEYS),'project document lists')
    return files
def u32(b,i):return struct.unpack_from('<I',b,i)[0]
def u16(b,i):return struct.unpack_from('<H',b,i)[0]
def streams(b):
    require(b[:8]==bytes.fromhex('D0CF11E0A1B11AE1'),'Expected a binary PcbDoc, not a PDF or text file')
    width=1<<u16(b,30)
    require(width in [512,4096],'Unsupported sector size')
    def sect(j):
        require(0<=j<len(b)//width-1,'Invalid sector index')
        return b[width*(1+j):width*(2+j)]
    def ints(x):return list(struct.unpack('<%dI'%(len(x)//4),x))
    pointers=ints(b[76:512])
    key=u32(b,68)
    for n in range(u32(b,72)):
        extra=ints(sect(key));pointers.extend(extra[:-1]);key=extra[-1]
    fat=[]
    for pt in pointers[:u32(b,44)]:fat.extend(ints(sect(pt)))
    def stream(pt):
        parts=[];visited=set()
        while pt<0xFFFFFFFA:
            require(pt not in visited,'Loop in compound document')
            visited.add(pt);parts.append(sect(pt));pt=fat[pt]
        return b''.join(parts)
    directory=stream(u32(b,48))
    records=[]
    for j in range(0,len(directory),128):
        entry=directory[j:j+128];name=entry[:max(0,u16(entry,64)-2)].decode('utf-16-le')
        records.append((name,entry))
    def lookup(pt,dest):
        visited=set()
        while pt<len(records):
            require(pt not in visited,'Invalid stream hierarchy')
            visited.add(pt);name,e=records[pt]
            if name.lower()==dest.lower():return e
            right=(len(dest),dest.upper())>(len(name),name.upper())
            pt=u32(e,72 if right else 68)
        raise ValueError('Missing '+dest+' stream in PcbDoc')
    def read(section):
        folder=next(e for name,e in records if name==section+'6' and e[66]==1)
        obj=lookup(u32(folder,76),'Data')
        size=u32(obj,120)
        require(size>=4096,'Small streams are outside this case reader')
        return stream(u32(obj,116))[:size]
    return read
def board(b):
    read=streams(b)
    def obj(data):
        return dict(x.split('=',1) for x in data.decode('gbk','replace').rstrip('\0').split('|') if '=' in x)
    def items(key,pads=False):
        chunk=read(key);i=0
        while i<len(chunk):
            if pads:i+=1
            row=[]
            for j in range(6 if pads else 1):
                length=u32(chunk,i);i+=4;row.append(chunk[i:i+length]);i+=length
            yield row if pads else obj(row[0])
        require(i==len(chunk),key+' stream format mismatch')
    def mil(v):return float(v.removesuffix('mil'))*.0254
    out=obj(read('Board'))
    vx,vy=([mil(s)for k,s in out.items() if re.fullmatch(a+r'\d+',k)]for a in ['VX','VY'])
    ox,oy=min(vx),min(vy)
    wh=[max(vx)-ox,max(vy)-oy]
    require(math.dist(wh,[197,100])<.01,'Unexpected board extent')
    parts={};ids=[];nets=[a['NAME'] for a in items('Nets')]
    for a in items('Components'):
        ref=a['SOURCEDESIGNATOR'];ids.append(ref)
        parts[ref]=(round(mil(a['X'])-ox,5),round(mil(a['Y'])-oy,5),round(float(a.get('ROTATION','0')),5)%360,a['LAYER'])
    pads=[]
    for name,_,_,_,p,_ in items('Pads',True):
        x,y=struct.unpack_from('<ii',p,13);ix=u16(p,3);j=u16(p,7)
        pads.append((ids[j] if j<len(ids)else '',name[1:].decode('gbk','replace'),nets[ix]if ix<len(nets)else '',round(.00000254*x-ox,5),round(.00000254*y-oy,5),round(.00000254*struct.unpack_from('<i',p,45)[0],5)))
    require(len(parts)==len(ids)==205 and len(pads)==772,'Expected 205 parts and 772 pads')
    return parts,pads

def pairs(pads):
    by={}
    for p in pads:
        if p[2]:by.setdefault(p[2],[]).append(p)
    return {k:sorted(v)for k,v in by.items() if len(v)==2 and v[0][0]!=v[1][0]}
def signature(d):
    return Counter((p[0],p[1],p[2]) for p in d[1])
def pcoords(p):
    return p[3:5]
def groups(pair,sheets):
    for group in ('BUFF_IN','BUFF_OUT','SSR_A','LED_A_'):
        if pair[0][2].startswith(group):return group
    return 'Ethernet sheet' if any(sheets[p[0]]==3 for p in pair)else 'Other'
def readnets(b0,b1,sheets):
    require(set(b0[0])==set(b1[0]) and signature(b0)==signature(b1),'Part/pin/net mapping differs')
    x,y=pairs(b0[1]),pairs(b1[1])
    require(x.keys()==y.keys() and len(x)==115,'Expected 115 nets with two pads on two different components')
    out={}
    for name in sorted(x):
        aa,bb=[math.dist(pcoords(v[0]),pcoords(v[1]))for v in (x[name],y[name])]
        out[name]=(aa,bb,groups(x[name],sheets))
    return out
def summaries(s):
    groups=['All','BUFF_IN','BUFF_OUT','SSR_A','LED_A_','Ethernet sheet','Other','SSR_A11-20','Excluding SSR_A11-20','W TX RX','Closer','Farther','Same','Except CB']
    rows=[]
    def keep(n,t,k):
        upper=n in {'SSR_A'+str(m) for m in range(11,21)}
        if k=='SSR_A11-20':return upper
        if k=='Excluding SSR_A11-20':return not upper
        if k=='W TX RX':return n in ('W_TX_P','W_TX_N','W_RX_P','W_RX_N')
        if k=='Except CB':return n!='CB'
        if k=='Closer':return t[1]<t[0]
        if k=='Farther':return t[1]>t[0]
        if k=='Same':return t[1]==t[0]
        return k=='All' or t[2]==k
    for k in groups:
        sub=[t for n,t in s.items() if keep(n,t,k)]
        a,b=[sum(t[i]for t in sub)for i in range(2)]
        rows.append([k,len(sub),sum(v<u for u,v,g in sub),sum(v>u for u,v,g in sub),sum(v==u for u,v,g in sub),a,b,b-a,100*(b/a-1)if a else 0])
    return rows
def center(d,r):
    pts=[h[3:5]for h in d[1]if h[0]==r]
    require(len(pts)==6,'Expected six pads on '+r)
    return tuple(sum(pt[j]for pt in pts)/6 for j in range(2))
def dist(d,r,p,t,q):
    def point(r,p):
        v=[z for z in d[1] if z[:2]==(r,p)]
        require(len(v)==1,'Ambiguous pad '+r+'.'+p)
        return pcoords(v[0])
    return math.dist(point(r,p),point(t,q))
def run():
    from statistics import median
    files=get_pack()
    def table(name):
        return list(csv.DictReader(io.StringIO(files['data/'+name+'.csv'].decode('utf-8-sig'))))
    sheets={z['ref']:int(z['sheet']) for z in table('schematic')}
    data=[]
    for k in KEYS:
        parts,pads=board(files[k+'/'+k.capitalize()+'.PcbDoc'])
        rows=table(k)
        expected={r['ref']:(float(r['x_mm']),float(r['y_mm']),float(r['deg']),r['side'])for r in rows}
        require(parts==expected and parts.keys()==sheets.keys(),'Placement CSV mismatch '+k)
        require(len(set(p[2]for p in pads if p[2]))==161 and sum(bool(p[2])for p in pads)==719,'Check connectivity')
        print(k,'205 parts, 161 nets, 719 connected pads. CSV matches.')
        data.append((parts,pads))
    a,b=data
    s=readnets(a,b,sheets)
    out=table('pairs')
    require(len(out)==len(s)and set(x['net']for x in out)==s.keys(),'Pair table missing a net')
    for z in out:
        k=z['net']
        for i,key in enumerate(KEYS):
            pp=pairs(data[i][1])[k]
            require([p[0]+'.'+p[1]for p in pp]==[z['pad_A'],z['pad_B']],'Wrong pad label')
            coords=[v for p in pp for v in pcoords(p)]+[s[k][i]]
            require(max(abs(float(z[key+'_'+h])-v) for h,v in zip(['ax','ay','bx','by','mm'],coords))<.00001,'Geometry differs on '+k)
    print('Pad centers in mm, top view. Positive delta means farther apart. No routed lengths or DRC.')
    print('Group                      N  Closer Farther Same    Manual     Replay      Delta        %')
    for r in summaries(s):
        print('%-24s %3d %6d %6d %4d %10.3f %10.3f %+10.3f %+8.3f'%tuple(r))
    print('Median component origin offset (all 205 designators) %.5f mm'%median(math.dist(a[0][r][:2],b[0][r][:2])for r in a[0]))
    print('Max relay origin offset %.5f mm'%max(math.dist(a[0][r][:2],b[0][r][:2])for r in a[0]if r.startswith('K5')))
    for n in ['SSR_A6','SSR_A16','W_TX_P','CB']:
        print(n,'%.5f -> %.5f mm'%s[n][:2])
    for r,p,t,q in [('U102','3','C107','2'),('U102','2','L101','1'),('U102','4','R103','1')]:
        print('Separate tap on a multi-pad net (outside 115)',r,p,t,q,*[round(dist(d,r,p,t,q),5)for d in data])
    if len(sys.argv)>2:raise SystemExit('python verify.py [path/to/your/copy.PcbDoc]')
    if len(sys.argv)==2:
        new=board(Path(sys.argv[1]).read_bytes());su=readnets(b,new,sheets)
        print('Practice copy versus replay. Connectivity unchanged.')
        print('Changed placement records',sorted(k for k,v in new[0].items()if v!=b[0][k]))
        for i in range(11,21):
            r='K'+str(i+500)
            print(r,'six-pad centroid shift %.5f mm'%math.dist(center(b,r),center(new,r)),'deg',b[0][r][2],new[0][r][2],'SSR_A%d'%i,'%.5f -> %.5f mm'%su['SSR_A'+str(i)][:2])
        chosen={'K'+str(i)for i in range(511,521)}
        untouched=all(v==new[0][r]for r,v in b[0].items()if r not in chosen)
        rest=Counter(h for h in b[1]if h[0]not in chosen)==Counter(h for h in new[1]if h[0]not in chosen)
        print('Other 195 placements unchanged',untouched,'and pad records unchanged',rest)
        print('115 total in practice copy %.4f mm'%sum(v[1] for v in su.values()))
if __name__=='__main__':run()

