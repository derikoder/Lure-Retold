#!/usr/bin/env python3
# Usage: make_map.py <web_dir>
# Builds the map picture: the first frame of the barrel ride, widened to 16:9 (356x200), plus the places the picture lacks:
# Weregate and the caves at the far left, the Severed Arms in West Street, Smithy Street with the forge. Only colours of the picture itself.
from PIL import Image, ImageDraw
import math, os, sys
web = sys.argv[1]
OX = 36                                                                             # original picture starts here
C = dict(K=(0,0,0),D=(81,32,0),B=(113,65,32),T=(146,97,65),O=(195,146,97),W=(195,195,195),L=(146,146,146),M=(113,113,113),S=(81,81,81),X=(65,65,65),g=(0,65,0),h=(0,97,0),i=(16,130,0))
src = Image.open(f'{web}/assets/barrel/frame_000.png').convert('RGB')
ImageDraw.Draw(src).rectangle((288,142,300,149), fill=C['K'])                       # the bird
im = Image.new('RGB',(356,200)); im.paste(src,(OX,0)); p = im.load()
def put(x,y,c):
    if 0<=x+OX<356 and 0<=y<200: p[x+OX,y]=C[c]
def art(x,y,rows,worn=0):
    for j,r in enumerate(rows.strip('\n').split('\n')):
        for i,c in enumerate(r):
            h=(i*7919+j*104729+i*j*31+x)%97/97
            if worn: c={'W':'L' if h<.42 else 'M' if h<.52 else 'W','O':'T' if h<.3 else 'O','T':'B' if h<.22 else 'O' if h>.9 else 'T','L':'M' if h<.35 else 'L'}.get(c,c)
            if c in C: put(x+i,y+j,c)
B4=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
def ramp(x,y,v,cs):                                                                 # v 0..1 over the colours cs, dithered like the picture
    v=max(0,min(.999,v))*(len(cs)-1); return cs[int(v)+(v%1>(B4[y%4][x%4]+.5)/16)]
def path(pts,w,cs):
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        n=int(max(abs(x1-x0),abs(y1-y0))*3)+1
        for k in range(n+1):
            x=x0+(x1-x0)*k/n; y=y0+(y1-y0)*k/n
            for a in range(-w,w+1):
                for b in range(-w,w+1):
                    if a*a+b*b*2<=w*w+.5: put(round(x+a),round(y+b),cs if len(cs)==1 else cs[(round(x+a)+round(y+b))%2])

# --- a little more land behind Weregate, fading out at its edge as the rest of the picture does
for y in range(120,170):
    for x in range(-25,30):
        if p[x+OX,y]!=C['K']: continue
        d=math.hypot((x-4)/22,(y-145)/17)
        if d<.86 or (d<1.02 and (x+y)%2): put(x,y,'g')

def hsh(x,y): return ((x*7919+y*104729+x*y*31)%97)/97
def quad(o,u,v,f):                                                                  # f(s,t,x,y) -> colour, over the parallelogram o + s*u + t*v
    det=u[0]*v[1]-u[1]*v[0]; xs=[o[0],o[0]+u[0],o[0]+v[0],o[0]+u[0]+v[0]]; ys=[o[1],o[1]+u[1],o[1]+v[1],o[1]+u[1]+v[1]]
    for y in range(math.floor(min(ys)),math.ceil(max(ys))+1):
        for x in range(math.floor(min(xs)),math.ceil(max(xs))+1):
            dx,dy=x-o[0],y-o[1]; a=(dx*v[1]-dy*v[0])/det; b=(u[0]*dy-u[1]*dx)/det
            if -.04<=a<=1.04 and -.04<=b<=1.04:
                c=f(a,b,x,y)
                if c: put(x,y,c)
def house(A,u,v,h,r,roof,wall,front,end=1):
    """A lowest front corner, u along the front, v along the end wall (going back), h wall height, r roof rise; end=-1: end wall at the left, 1: at the right"""
    E=A if end<0 else (A[0]+u[0],A[1]+u[1])
    def side(a,b,x,y): return 'D' if b>.88 else ('S' if hsh(x,y)<.5 else 'M') if b<.5 or hsh(x,y)<.4 else 'L'
    quad(E,v,(0,-h),side)
    m=(E[0]+v[0]/2,E[1]+v[1]/2-h)                                                   # the gable
    for k in range(r+1):
        w=(1-k/r)/2
        for i in range(-20,21):
            q=i/20*w; x,y=round(m[0]+v[0]*q),round(m[1]+v[1]*q-k); put(x,y,'D' if abs(i)>17 else 'M' if hsh(x,y)<.5 else 'S')
    quad(A,u,(0,-h),front if front else wall)
    quad((A[0],A[1]-h),u,(v[0]/2,v[1]/2-r),roof)
def tiles(cs):
    def f(a,b,x,y):
        if b<.12: return cs[0]
        return cs[2] if (x+y)%2 and hsh(x,y)<.75 else cs[1] if hsh(x,y)<.8 else cs[0]
    return f
tan=tiles('BTO'); grey=tiles('SMW')
def timber(n,gap=None,fire=None,win=()):
    """front wall: timber posts and beams over worn plaster; gap/fire: a dark passage or a glowing doorway (from, to, height)"""
    def f(a,b,x,y):
        for g,c in ((gap,'K'),(fire,None)):
            if g and g[0]<=a<=g[1] and b<g[2]: return c or ('O' if b<g[2]*.75 and hsh(x,y)<.6 else 'T')
        if b>.9: return 'D'
        if abs(a*n-round(a*n))<.13*n/6: return 'D' if hsh(x,y)<.6 else 'B'
        for wn in win:
            if abs(a-wn)<.07 and .5<b<.8: return 'K'
        return 'W' if hsh(x,y)<.25 else 'L' if hsh(x,y)<.65 else 'M'
    return f
def stone(fire):
    def f(a,b,x,y):
        if fire[0]<=a<=fire[1] and b<fire[2]: return 'O' if b<fire[2]*.7 else 'T'
        if fire[0]-.09<=a<=fire[1]+.09 and b<fire[2]+.12: return 'D'
        return 'S' if b>.88 else 'L' if hsh(x,y)<.35 else 'M' if hsh(x,y)<.8 else 'S'
    return f

# --- Weregate, after room 15; the caves lie unseen in the rock behind it. The gate stands across the end of the road, turned towards it
def lin(pts,x):
    for (a,b),(c,d) in zip(pts,pts[1:]):
        if a<=x<=c: return b+(d-b)*(x-a)/(c-a)
# the caves reach far to the west: the rock runs on as a long broken ridge and leaves the map at its left edge
for y in range(118,176):
    for x in range(-36,16):
        if p[x+OX,y]!=C['K']: continue
        low=164+.8*math.sin(x*.31+1)-max(0,-x-8)*.13; hi=132+2*math.sin(x*.3)      # grass below and behind the ridge
        if hi<y<low or (hi-3<y<low+4 and (x+y)%2): put(x,y,ramp(x,y,.95-abs(y-155)*.17+.12*math.sin(x*.35),'gh') if 148<y<162 else 'g')
rk=[(-37,133),(-33,129),(-30,131),(-27,126),(-24,122),(-21,123),(-19,127),(-16,128),(-13,123),(-10,121),(-7,123),(-4,127),(-1,127),(2,122),(5,119),(8,120),(11,117),(14,115),(17,117),(20,121),(23,121),(26,125),(29,128),(33,133),(37,136)]
crags=[-33,-24,-10,5,14,24]                                                          # the shoulders of the ridge; light from the right, as on the castle
for x in range(-36,37):
    t=lin(rk,x); foot=150-max(0,x-6)*.5+(1.5*math.sin(x*.5) if x<4 else 0)
    for y in range(round(t),round(foot)):
        k=x-(y-t)*.22; c0=max([q for q in crags if q<=k] or [-40]); n0=min([q for q in crags if q>k] or [38]); w=(k-c0)/(n0-c0)
        v=(.74-w*1.05 if w<.5 else .1+(w-.5)*.35)+.14*math.sin(x*.9+y*.6)+.09*math.sin(x*2.1-y*1.3)-(y-t)*.006
        c=ramp(x,y,v,'XSML')
        if math.sin(x*.55+2)+math.sin(y*.8+x*.3)>1.35: c='gghh'[int(hsh(x,y)*4)]      # ivy and scrub in the clefts
        if y-t<1.5 and hsh(x,y)<.4: c='g' if hsh(y,x)<.6 else 'h'
        if y>foot-3 and hsh(x,y)<.5: c='gh'[(x+y)%2]
        put(x,y,c)
GX,GY=9,150
def base(i): return round(GY-i*.5)
hang=[1,3,0,2,1]                                                                    # vines hanging into the opening
top=[9,11,12,11,10, 9,9,9,9,9, 11,12,13,11,9]
for i in range(15):
    x=GX+i; b0=base(i); op=5<=i<10
    for k in range(top[i]+1):
        y=b0-k
        if op and k<8:
            c='K' if k>0 else 'D'
            if k>=8-hang[i-5]: c='h' if (k+i)%3 else 'i'
        else:
            q=hsh(x,y)-(.2 if i in (0,4,10,14) else 0)-(.15 if k<2 else 0)
            c='i' if q>.48 else 'h' if q>.1 else 'g'
        put(x,y,c)
statue=['L.L','LSL','MWM','SWS','.L.','M.M','LLM']                                        # wings raised, on its block
for sx in (1,11):
    for j,r in enumerate(statue):
        for i,c in enumerate(r): put(GX+sx+i,base(sx+1)-1-(6-j),c if c!='.' else 'g')
path([(17,148),(20,149),(24,148)],1,'D')
# --- the broken stone wall to the right of the gate, along the far side of the road
for x in range(24,42):
    b0=141.5-(x-24)*.52; n=[5,6,6,6,5,5,6,5,5,4,5,4,3,3,2,2,1,1][x-24]
    for k in range(n):
        y=round(b0-k); joint=k%3==2 or (x+(k//3)*2)%4==0
        put(x,y,'g' if k==0 and hsh(x,y)<.6 else 'S' if joint else 'W' if hsh(x,y)<.25 else 'L' if hsh(x,y)<.75 else 'M')
    if hsh(x,3)<.35: put(x,round(b0-n),'h')
# --- the old tree to its left: thick trunk, spreading roots, its crown over the corner of the rock
for y in range(129,147):
    for x in range(-13,7):
        d=math.hypot((x+1)/5.6,(y-141)/5)+.16*math.sin(x*1.9+y)+.1*math.sin(y*2.3-x)
        if 1<=d<1.14 and x>-1 and y>138: put(x,y,'K')
        if d<1:
            l=1.1-d*.6-(y-141)*.06-(x+1)*.03+(hsh(x,y)-.5)*.7
            put(x,y,'i' if l>1 else 'h' if l>.72 else 'g' if l>.35 else 'K')
for j,r in enumerate(('..DTB..','..DTB..','..DBT..','..DTB..','.DBTBD.','DB.T.DB')):
    for i,c in enumerate(r):
        if c!='.': put(-4+i,145+j,c)

# ======== the south-west corner, redrawn after the real exits of the game:
#   Weregate -south-> West Street -east-> Market Place;  West Street -south-> Smithy Street;
#   alleys: West Street -west-> 21,22,23 -> Smithy Street;  Smithy Street -east-> 24,25 -north-> Market Place
from PIL import ImageFilter
def mask(polys):
    m=Image.new('L',(356,200)); d=ImageDraw.Draw(m)
    for q in polys: d.polygon([(x+OX,y) for x,y in q],fill=255)
    return m
def cobble(x,y):
    q=hsh(x*3+1,y*5+2)+((x+y*2)%3-1)*.07; return 'L' if q<.1 else 'M' if q<.55 else 'S' if q<.93 else 'X'
# --- the land, fading out at its edge
LAND=mask([[(20,150),(17,160),(14,170),(14,181),(20,189),(32,195),(50,198),(74,198),(94,196),(112,194),(118,186),(104,170),(60,160),(40,150)]])
soft=LAND.filter(ImageFilter.GaussianBlur(3)).load()
for y in range(150,200):
    for x in range(8,120):
        if p[x+OX,y]!=C['K'] or (y<172 and x>34): continue
        v=soft[x+OX,y]/255
        if v>.62: put(x,y,'g' if v<.93 or (B4[y%4][x%4]+.5)/16>.45 else 'h')
        elif v>.3 and (x+y)%2: put(x,y,'g')
# --- the old road into the corner goes back to grass
for y in range(153,176):
    for x in range(26,66):
        if p[x+OX,y] in (C['D'],C['B']): put(x,y,'gggh'[int(hsh(x,y)*4)])
def tree(cx,cy,r):
    for y in range(cy-r-1,cy+r+3):
        for x in range(cx-r-2,cx+r+3):
            d=math.hypot((x-cx)/(r+.6),(y-cy)/r)+.16*math.sin(x*1.9+y)+.1*math.sin(y*2.3-x)
            if 1<=d<1.25 and y>cy: put(x,y,'K')
            if d<1:
                l=1.05-d*.6-(y-cy)*.05-(x-cx)*.03+(hsh(x,y)-.5)*.7; put(x,y,'i' if l>.95 else 'h' if l>.7 else 'g' if l>.32 else 'K')
def alley(pts):                                                                     # narrow paved way between low walls
    w=Image.new('L',(356,200)); d=ImageDraw.Draw(w); d.line([(x+OX,y) for x,y in pts],fill=255,width=5,joint='curve'); w=w.load()
    n=Image.new('L',(356,200)); d=ImageDraw.Draw(n); d.line([(x+OX,y) for x,y in pts],fill=255,width=3,joint='curve'); n=n.load()
    for y in range(150,200):
        for x in range(5,125):
            if n[x+OX,y]: put(x,y,'S' if hsh(x,y)<.6 else 'X')
            elif w[x+OX,y]: put(x,y,'L' if hsh(x,y)<.45 else 'M' if hsh(x,y)<.8 else 'g')
def street(poly,soil=None):                                                         # cobbles from side to side with a worn edge
    mk=mask([poly]).load()
    for y in range(150,199):
        for x in range(20,110):
            n=sum(mk[x+OX+i,y+j]>0 for i,j in ((0,0),(1,0),(-1,0),(0,1),(0,-1)))
            if not n or (n<5 and hsh(x,y)<.45): continue
            if soil and (x-soil)/10>(B4[y%4][x%4]+.5)/16:
                if p[x+OX,y] not in (C['D'],C['B']) and n==5: put(x,y,'B')
                continue
            put(x,y,cobble(x,y) if n==5 else 'S')
path([(25,150),(32,152),(40,157)],2,'D')                                            # from Weregate south to the back of the inn
alley([(35,168),(29,170),(25,176),(26,184),(34,190)])                               # 21, 22, 23
alley([(60,191),(80,192),(96,190),(104,183),(107,173)])                             # 24, 25
street([(34,167),(37,166),(50,161),(56,163),(66,165),(88,164),(88,170),(74,172),(56,173),(36,174)],soil=66)
street([(47,171),(54,171),(54,178),(47,178)])                                       # the way south, under the smithy
street([(34,187),(40,187),(54,184),(61,186),(66,189),(60,193),(48,195),(36,193)])
# --- the Severed Arms: over the lane to Weregate, facing south on West Street
def inn(a,b,x,y):
    if .14<a<.44 and b<.55-abs(a-.29)*.8: return 'K'
    if .1<a<.48 and b<.6: return 'D'
    if .66<a<.76 and b<.42: return 'K'
    if b>.92 or .52<b<.62: return 'D'
    if min(abs(a-q) for q in (0,.2,.4,.6,.8,1))<.035: return 'D'
    if abs(a-.7)<.05 and .66<b<.86: return 'K'
    if b<.5: return 'M' if hsh(x,y)<.6 else 'S'
    return 'W' if hsh(x,y)<.4 else 'L'
house((36,168),(15,-5),(-3,-4),7,3,tan,None,inn,end=-1)
for k in range(4):                                                                  # its gable, right of the lane
    for i in range(-3+k,4-k): put(47+i,157-k-(i>1)+(i<-1),'O' if abs(i)==3-k else 'W' if (i+k)%3 else 'D')
for y in range(162,168): put(36,y,'D')
for x,y,c in ((38,154,'L'),(39,154,'M'),(38,155,'M'),(39,155,'S'),(33,164,'h'),(34,166,'i'),(35,167,'h'),(33,165,'g'),(34,165,'g')): put(x,y,c)
# --- the smithy: the lane from West Street comes out under it; stone below, the forge left of the arch
def smithy(a,b,x,y):
    if .58<a<.86 and b<.52-abs(a-.72)*.7: return 'K'
    if .53<a<.91 and b<.58: return 'D'
    if .28<a<.44 and b<.42: return 'O' if b<.28 else 'T'
    if .23<a<.49 and b<.48: return 'D'
    if b<.5: return 'L' if hsh(x,y)<.35 else 'M' if hsh(x,y)<.75 else 'S'
    if b<.62 or b>.92: return 'D'
    if min(abs(a-q) for q in (0,.25,.5,.75,1))<.035: return 'D'
    if abs(a-.62)<.04: return 'K'
    return 'W' if hsh(x,y)<.35 else 'L' if hsh(x,y)<.8 else 'M'
house((39,189),(15,-3),(-2,-4),7,3,tan,None,smithy,end=-1)
for y in range(183,189): put(39,y,'D')
for x,y,c in ((37,186,'h'),(38,188,'i'),(37,187,'g'),(36,185,'h')): put(x,y,c)
put(43,175,'L'); put(44,175,'M'); put(43,176,'M'); put(44,176,'S'); put(43,177,'M'); put(44,177,'S')
for t in ((-30,153,3),(-17,155,3),(-25,156,2),(4,158,2),(67,180,4),(75,183,4),(84,181,4),(71,186,3),(31,179,3),(92,178,3)): tree(*t)
path([(144,128),(148,134),(152,141),(155,146),(155,149)],1,'DB')                    # Castle Wall -south-> Blackfriars Row
os.makedirs(f'{web}/assets/map', exist_ok=True); im.save(f'{web}/assets/map/town.png')
# the marker on the map: Diermot's head, cut out of his repainted sheet (frame 34, he looks at us)
f = Image.open(f'{web}/handdrawn/room1/sprite_03e8.png').convert('RGBA'); k = f.width // (36 * 32); f = f.crop((34 * 32 * k, 0, 35 * 32 * k, 48 * k)); b = f.getbbox(); cx = (b[0] + b[2]) // 2; s = 14 * k; y = b[1] - int(1.5 * k)
f.crop((cx - s // 2, y, cx - s // 2 + s, y + s)).save(f'{web}/assets/map/diermot.png')
