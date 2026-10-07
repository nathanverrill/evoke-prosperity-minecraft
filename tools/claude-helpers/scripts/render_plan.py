import html
XMIN,XMAX = -220, 790
ZMIN,ZMAX = -420, 1170
COLS, ROWS = 70, 56
def cc(x): return min(COLS-1, max(0, round((x-XMIN)/(XMAX-XMIN)*(COLS-1))))
def rr(z): return min(ROWS-1, max(0, round((ZMAX-z)/(ZMAX-ZMIN)*(ROWS-1))))
grid=[[(' ',None)]*COLS for _ in range(ROWS)]
def put(r,c,ch,cls):
    if 0<=r<ROWS and 0<=c<COLS: grid[r][c]=(ch,cls)
def box(x1,z1,x2,z2,cls):
    c1,c2 = cc(x1),cc(x2); r1,r2 = rr(z2),rr(z1)   # z2 is top
    for c in range(c1,c2+1):
        put(r1,c,'-',cls); put(r2,c,'-',cls)
    for r in range(r1,r2+1):
        put(r,c1,'|',cls); put(r,c2,'|',cls)
    for (r,c) in ((r1,c1),(r1,c2),(r2,c1),(r2,c2)): put(r,c,'+',cls)
def label(x,z,s,cls):
    r,c = rr(z),cc(x)
    for i,ch in enumerate(s): put(r,c+i,ch,cls)

# protected towns (gold)
box(-160,130,30,240,'prot');   label(-120,185,"KEEL",'lbl')
box(-45,60,45,129,'prot');     label(60,95,"HALYARD",'lbl')
box(30,980,130,1110,'prot');   label(45,1045,"OASIS",'lbl')
box(484,232,674,342,'prot');   label(530,287,"GHOST KEEL",'lbl')
box(603,60,693,129,'prot');    label(705,95,"GHOST HALYARD",'lbl')
# landmarks (dim)
box(-140,-125,-95,-70,'dim'); label(-80,-95,"mines",'dim')
label(295,-130,"factory",'dim')
label(382,769,"* gauntlet",'dim')
label(25,501,"* shrine",'dim')
label(700,-367,"* plots",'dim')
label(-12,193,"",'dim')
# the cavern complex (underground, dashed)
for c in range(cc(-105),cc(35)+1,2): put(rr(76),c,'.','cav'); put(rr(-132),c,'.','cav')
for r in range(rr(76),rr(-132)+1,1):
    if r%2==0: put(r,cc(-105),'.','cav'); put(r,cc(35),'.','cav')
label(-95,-25,"cavern",'cav')
# the secret conduit (blue dots), oasis riser to ghost pump
S=(84,1008); E=(542,292)
n=40
for i in range(n+1):
    t=i/n
    x = S[0]+(E[0]-S[0])*t; z = S[1]+(E[1]-S[1])*t
    if i%2==0: put(rr(z),cc(x),'~','wat')
label(260,700,"conduit",'wat')
# spawn
put(rr(193),cc(-12),'S','go')

out=[]
for row in grid:
    line=''
    for (ch,cls) in row:
        e=html.escape(ch)
        line += f'<span class="{cls}">{e}</span>' if cls and ch!=' ' else e
    out.append(line.rstrip())
open('world_plan.html','w').write('\n'.join(out))
print("rows",len(out),"max",max(len(''.join(c for c,_ in r)) for r in [ [g for g in row] for row in grid ]))
