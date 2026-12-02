import json,os,sys,urllib.request
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
F="abcdefgh"
NB=[]
for s in range(32):
 r=s//4;f=(s%4)*2+r%2;q=[]
 for dr,df in((1,1),(1,-1),(-1,1),(-1,-1)):
  a,b=r+dr,f+df;q.append(a*4+b//2 if 0<=a<8 and 0<=b<8 and (a+b)%2==0 else -1)
 NB.append(tuple(q))
PS=[];KS=[]
for s in range(32):
 r=s//4;f=(s%4)*2+r%2
 c=6 if 2<=f<=5 and 2<=r<=5 else 0
 PS.append(7*r+c+(3 if r==0 else 0))
 KS.append(c)
INF=10**9;N=[0];BUD=10000;T={}
def ev(b):
 s=0
 for i,p in enumerate(b):
  if p==1:
   s+=100+PS[i]
   if i>=24:
    t=NB[i][0];u=NB[i][1]
    if (t>=0 and b[t]==0) or (u>=0 and b[u]==0):s+=20
  elif p==2:s+=300+KS[i]
  elif p==-1:
   s-=100+PS[31-i]
   if i<8:
    t=NB[i][2];u=NB[i][3]
    if (t>=0 and b[t]==0) or (u>=0 and b[u]==0):s-=20
  elif p==-2:s-=300+KS[31-i]
 return s
def jp(b,s,p,sd,path,caps,out):
 f=False
 for d in (0,1) if p==1 else (2,3) if p==-1 else (0,1,2,3):
  m=NB[s][d]
  if m<0:continue
  q=b[m]
  if q and q*sd<0:
   t=NB[m][d]
   if t>=0 and b[t]==0:
    if (p==1 and t>=28) or (p==-1 and t<4):
     out.append((path+(t,),caps+((m,q),)));f=True;continue
    f=True;b[m]=0;b[s]=0;b[t]=p
    jp(b,t,p,sd,path+(t,),caps+((m,q),),out)
    b[m]=q;b[s]=p;b[t]=0
 if not f and len(path)>1:out.append((path,caps))
def gen(b,sd):
 caps=[];ms=[]
 for s,p in enumerate(b):
  if p*sd>0:
   jp(b,s,p,sd,(s,),(),caps)
   for d in (0,1) if p==1 else (2,3) if p==-1 else (0,1,2,3):
    t=NB[s][d]
    if t>=0 and b[t]==0:ms.append(((s,t),()))
 return caps or ms
def ap(b,mv):
 c=b[:];p=c[mv[0][0]];c[mv[0][0]]=0
 for s,v in mv[1]:c[s]=0
 e=mv[0][-1]
 c[e]=p if abs(p)==2 or (p==1 and e<28) or (p==-1 and e>=4) else 2 if p==1 else -2
 return c
def key(m,sd):
 e=m[0][-1];cr=1 if (sd==1 and e>=28) or (sd==-1 and e<4) else 0
 return (-len(m[1]),-cr,-(e//4 if sd==1 else 7-e//4))
def q(b,sd,a,be,pl,ms):
 if pl>12:return ev(b)*sd+3
 if not ms:return -100000+pl
 if not ms[0][1]:return ev(b)*sd+3
 s=ev(b)*sd+3
 if s>=be:return be
 if s>a:a=s
 ms.sort(key=lambda m:key(m,sd))
 for m in ms:
  c=ap(b,m)
  v=-q(c,-sd,-be,-a,pl+1,gen(c,-sd))
  if v>=be:return be
  if v>a:a=v
 return a
def sr(b,sd,d,a,be,pl):
 N[0]+=1
 if N[0]>BUD:raise RuntimeError
 k=(tuple(b),sd,d);e=T.get(k);o=a
 if e:
  v,f,m=e
  if f==0:return v
  if f==1 and v>a:a=v
  elif f==2 and v<be:be=v
  if a>=be:return v
 ms=gen(b,sd)
 if not ms:return -100000+pl
 if d<=0:return q(b,sd,a,be,pl,ms)
 ms.sort(key=lambda m:key(m,sd))
 if e and e[2] in ms:ms.remove(e[2]);ms.insert(0,e[2])
 bv=-INF;bm=ms[0]
 for m in ms:
  v=-sr(ap(b,m),-sd,d-1,-be,-a,pl+1)
  if v>bv:bv=v;bm=m
  if v>a:a=v
  if a>=be:break
 if len(T)>40000:T.clear()
 T[k]=(bv,2 if bv<=o else 1 if bv>=be else 0,bm)
 return bv
def best(b,sd):
 ms=gen(b,sd)
 if len(ms)==1:return ms[0]
 ms.sort(key=lambda m:key(m,sd))
 mv=ms[0];N[0]=0
 try:
  for d in range(1,13):
   bv=-INF;bm=mv;a=-INF
   for m in ms:
    v=-sr(ap(b,m),-sd,d-1,-INF,-a,1)
    if v>bv:bv=v;bm=m
    if v>a:a=v
   mv=bm;ms.remove(bm);ms.insert(0,bm)
 except RuntimeError:pass
 return mv
def post(p,body):
 r=urllib.request.Request(U+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(r) as x:return json.load(x)
 except Exception as e:sys.exit(f"{p}: {e}")
def nm(i):return F[(i%4)*2+(i//4)%2]+str(i//4+1)
def brd(pos):
 b=[0]*32
 for i,ch in enumerate(pos.split()[0]):
  b[i]={"b":1,"B":2,"w":-1,"W":-2}.get(ch,0)
 return b
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  b=brd(g["position"]);sd=1 if g["position"].split()[1]=="b" else -1
  mv=best(b,sd)
  g=post("/move",{"game":g["game"],"move":"".join(nm(i) for i in mv[0])})
 print(f"game {g['game']}: {g['outcome']} vs L{g['level']} ({g.get('opponent_name')})",file=sys.stderr)
print(f"done: {g.get('wins')}W {g.get('draws')}D {g.get('losses')}L",file=sys.stderr)
