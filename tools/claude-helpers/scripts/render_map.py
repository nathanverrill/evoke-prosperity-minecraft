import math, html

HALL=(-55,-80,40,35); GARDEN=(-45,-15,28,32); BRINE=(-70,45,30,28)
def in_e(e,x,z):
    cx,cz,rx,rz=e
    return ((x-cx)/rx)**2+((z-cz)/rz)**2<=1.0
path=[]; pz=-5
for i,px in enumerate(range(-17,29)):
    pz += [0,0,1,0,0,-1,0,0,0,1,0,0,0,0,-1][i % 15]
    path.append((px,pz))
GROTTO=(28,-1,7,6)

XMIN,XMAX,XST = -108,34,2
ZTOP,ZBOT,ZST = 76,-136,4
cols=list(range(XMIN,XMAX+1,XST)); rows=list(range(ZTOP,ZBOT-1,-ZST))
grid=[[' ']*len(cols) for _ in rows]
def put(x,z,ch):
    if XMIN<=x<=XMAX and ZBOT<=z<=ZTOP:
        c=round((x-XMIN)/XST); r=round((ZTOP-z)/ZST)
        if 0<=r<len(rows) and 0<=c<len(cols): grid[r][c]=ch

for r,z in enumerate(rows):
    for c,x in enumerate(cols):
        if any(in_e(e,x,z) for e in (HALL,GARDEN,BRINE,GROTTO)): grid[r][c]='.'
for z in range(-56,-33): put(-48,z,'.')
for z in range(7,27):    put(-62,z,'.')
for (px,pz_) in path:    put(px,pz_,'.')
for z in range(-82,-57):
    for x in range(-84,-55):
        if ((x+70)/14)**2+((z+70)/12)**2<=1: put(x,z,'~')
put(-70,-70,'H')
for x in range(-45,-23,4):
    for z in range(-74,-51,6): put(x,z,'v')
for (sx,sz) in ((-60,-30),(-30,-28),(-55,2),(-33,-2),(-45,-14),(-64,-8)): put(sx,sz,'*')
for (tx,tz,tr) in ((-78,40,9),(-66,52,8),(-57,38,6)):
    for z in range(tz-tr,tz+tr+1):
        for x in range(tx-tr,tx+tr+1):
            if (x-tx)**2+(z-tz)**2<=tr*tr: put(x,z,'=')
    for a in (0.8,2.9,4.6):
        put(tx+int((tr+2)*math.cos(a)), tz+int((tr+2)*math.sin(a)), '^')
put(-78,40,'@')
for z in range(-100,-49): put(-92,z,'!')
put(-92,-55,'O')
for x in range(-102,-92):
    for z in range(-78,-66): put(x,z,'#')
for x in range(-60,-29): put(x,-101,'~')
for x in range(-84,-76):
    for z in range(-100,-93): put(x,z,'W')
for z in range(-131,-92): put(-75,z,':')
put(-75,-131,'X')
for x in range(-104,-40,2): put(x,-90,'>')
put(-104,-90,'E')
put(28,-1,'*')

OUT=[''.join(r) for r in grid]
def label(x,z,s):
    c=round((x-XMIN)/XST); r=round((ZTOP-z)/ZST)
    row=list(OUT[r].ljust(len(cols))); row[c:c+len(s)]=list('\x01'+s+'\x02')
    OUT[r]=''.join(row)
label(-100,70,"SALT WORKS")
label(-30,36,"CRYSTAL")
label(-30,32,"GARDEN")
label(2,8,"ORE GROTTO")
label(-44,-120,"GREAT HALL")
label(-108,-82,"MINES")
label(-70,-136,"GALLERY")

CLS={'~':'wat','=':'wat','@':'wat','*':'cry','H':'cry','#':'mch','!':'mch',
     'O':'mch','W':'mch','^':'stm','>':'go','E':'go',':':'rail','X':'rail',
     'v':'drip','.':'dot'}
out=[]
for line in OUT:
    s=''; lbl=False
    for ch in line.rstrip():
        if ch=='\x01': s+='<span class="lbl">'; lbl=True; continue
        if ch=='\x02': s+='</span>'; lbl=False; continue
        if lbl: s+=html.escape(ch); continue
        k=CLS.get(ch)
        s+= f'<span class="{k}">{html.escape(ch)}</span>' if k else html.escape(ch)
    if lbl: s+='</span>'
    out.append(s)
open('underground_map.html','w').write('\n'.join(out))
print("rows:", len(out), "max width:", max(len(l.rstrip()) for l in OUT))
