# Parts of the icon builder -> save/icon_builder.json + one picture. Field 512 x 512. No colours inside the parts.
import re,glob,random
from kit import *
from math import pi,sin,cos,hypot
F=lambda v:("%.1f"%v).rstrip("0").rstrip(".")
def poly(P,close=True): return "M"+" L".join(F(x)+" "+F(y) for x,y in P)+("Z" if close else "")
def reg(n,r,a0=-90,cx=256,cy=256,r2=None): m=n*(2 if r2 else 1); return [(cx+(r2 if r2 and i%2 else r)*cos((a0+360*i/m)*pi/180),cy+(r2 if r2 and i%2 else r)*sin((a0+360*i/m)*pi/180)) for i in range(m)]
def circ(x,y,r): return f"M{F(x-r)} {F(y)}a{F(r)} {F(r)} 0 1 0 {F(2*r)} 0a{F(r)} {F(r)} 0 1 0 {F(-2*r)} 0Z"
def cog(): return poly([(256+r*cos((k*36+a-90)*pi/180),256+r*sin((k*36+a-90)*pi/180)) for k in range(10) for r,a in((172,-13),(206,-9),(206,9),(172,13))])
SH={ # id: name, path, sign: centre x, y, size
"circle":("круг",circ(256,256,204),256,256,250),"oval":("овал","M256 44C356 44 424 140 424 256S356 468 256 468 88 372 88 256 156 44 256 44Z",256,256,220),"square":("квадрат","M96 60H416A36 36 0 0 1 452 96V416A36 36 0 0 1 416 452H96A36 36 0 0 1 60 416V96A36 36 0 0 1 96 60Z",256,256,280),
"rhombus":("ромб",poly([(256,36),(476,256),(256,476),(36,256)]),256,256,210),"triangle":("треугольник","M256 48L470 420Q478 452 446 452H66Q34 452 42 420Z",256,320,190),"hexagon":("шестиугольник",poly(reg(6,216)),256,256,250),"octagon":("восьмиугольник",poly(reg(8,214,22.5)),256,256,260),
"shield_heater":("щит рыцаря","M68 60H444V230C444 350 366 430 256 472 146 430 68 350 68 230Z",256,232,240),"shield_round":("щит круглый снизу","M72 60H440V280A184 184 0 0 1 72 280Z",256,248,260),"shield_kite":("щит-капля","M256 40C370 40 420 110 420 190 420 310 340 410 256 476 172 410 92 310 92 190 92 110 142 40 256 40Z",256,210,220),
"shield_notch":("щит с вырезом","M60 84Q120 92 150 48 200 84 256 60 312 84 362 48 392 92 452 84 436 150 444 230C444 350 366 430 256 472 146 430 68 350 68 230Q76 150 60 84Z",256,244,230),"shield_fan":("щит с крыльями","M256 72Q340 28 430 72 470 110 432 176 410 220 432 270 440 380 256 472 72 380 80 270 102 220 80 176 42 110 82 72 172 28 256 72Z",256,240,230),
"star5":("звезда",poly(reg(5,226,-90,256,272,140)),256,276,200),"star8":("звезда 8 лучей",poly(reg(8,220,-90,256,256,164)),256,256,230),"drop":("капля","M256 32C300 120 424 200 424 316A168 164 0 0 1 88 316C88 200 212 120 256 32Z",256,310,210),
"scroll":("свиток","M84 52H428A40 40 0 0 1 428 132H416V380H428A40 40 0 0 1 428 460H84A40 40 0 0 1 84 380H96V132H84A40 40 0 0 1 84 52Z",256,256,220),"pennant":("вымпел","M76 48H436V464L256 384 76 464Z",256,220,240),"quatrefoil":("четырёхлистник","M150 150A112 112 0 0 1 362 150 112 112 0 0 1 362 362 112 112 0 0 1 150 362 112 112 0 0 1 150 150Z",256,256,240),
"cog":("шестерня",cog(),256,256,220),"arch":("арка","M80 460V240C80 130 160 70 256 36 352 70 432 130 432 240V460Z",256,272,240)}
rnd=random.Random(4)
def grid(sx,sy,off=0): return [(x*sx+(off if y%2 else 0),y*sy,x,y) for y in range(-1,int(512/sy)+2) for x in range(-1,int(512/sx)+2)]
def cloud(x,y,s): return f"M{F(x-60*s)} {F(y+24*s)}a{F(26*s)} {F(26*s)} 0 0 1 {F(8*s)} {F(-50*s)} {F(38*s)} {F(38*s)} 0 0 1 {F(70*s)} {F(-8*s)} {F(28*s)} {F(28*s)} 0 0 1 {F(36*s)} {F(58*s)}Z"
def flame(x,y,w,h): return f"M{F(x-w)} {F(y)}C{F(x-w*.9)} {F(y-h*.45)} {F(x-w*.1)} {F(y-h*.5)} {F(x-w*.1)} {F(y-h)} {F(x+w*.5)} {F(y-h*.7)} {F(x+w*.4)} {F(y-h*.5)} {F(x+w*.5)} {F(y-h*.4)} {F(x+w*.8)} {F(y-h*.5)} {F(x+w*.75)} {F(y-h*.6)} {F(x+w*.8)} {F(y-h*.7)} {F(x+w*1.1)} {F(y-h*.35)} {F(x+w)} {F(y-h*.2)} {F(x+w)} {F(y)}Z"
def rune(x,y,s,k): 
    r=random.Random(k*7+1); p=f"M{F(x)} {F(y-s)}V{F(y+s)}"
    for _ in range(2): a=r.choice((-1,-.4,.2)); d=r.choice((-1,1)); p+=f"M{F(x)} {F(y+a*s)}L{F(x+d*s*.6)} {F(y+(a+.5)*s)}"
    return p
def leaf(x,y,s,a): 
    c,d=cos(a),sin(a); T=lambda u,v:F(x+u*c-v*d)+" "+F(y+u*d+v*c); return f"M{T(-s,0)}C{T(-s*.3,-s*.75)} {T(s*.4,-s*.6)} {T(s,0)} {T(s*.4,s*.6)} {T(-s*.3,s*.75)} {T(-s,0)}Z"
spiral=" ".join(("M" if i==0 else "L")+F(256+(8+i*3.1)*cos(i*.22))+" "+F(256+(8+i*3.1)*sin(i*.22)) for i in range(116))
wave=lambda y:f"M-20 {y}"+"q32 -44 64 0t64 0"*5
BG={ # id: name, kind (fill / line width / linear / radial), path
"clouds":("тучи",0,"".join(cloud(x,y,1.15) for x,y in((96,110),(300,70),(450,170),(180,220),(380,300),(60,330),(230,410),(440,440)))),"waves":("волны",20,"".join(wave(y) for y in range(40,540,64))),"flames":("пламя",0,"".join(flame(x,524,82,h) for x,h in((30,250),(180,350),(334,290),(488,370)))),
"rays":("лучи",0,"".join(poly([(256,256)]+[(256+420*cos((i*22.5+d)*pi/180),256+420*sin((i*22.5+d)*pi/180)) for d in(-5.6,5.6)]) for i in range(16))),"stars":("звёзды",0,"".join(poly(reg(5,24 if (x+y)%2 else 15,-90,X,Y,10 if (x+y)%2 else 6.5)) for X,Y,x,y in grid(92,80,46))),"runes":("руны",11,"".join(rune(X,Y,30,x*5+y*11+40) for X,Y,x,y in grid(74,88,37))),
"scales":("чешуя",11,"".join(f"M{X-40} {Y}a40 44 0 0 0 80 0" for X,Y,x,y in grid(80,44,40))),"stripes":("полосы",0,"".join(f"M{x} 0h42v512h-42Z" for x in range(24,512,84))),"diagonal":("косые полосы",0,"".join(f"M{x} 0h56L{x-456} 512h-56Z" for x in range(-20,1030,112))),"checker":("клетка",0,"".join(f"M{x*64} {y*64}h64v64h-64Z" for y in range(8) for x in range(8) if (x+y)%2)),
"gradient":("градиент сверху","linear",""),"glow":("свет из центра","radial",""),"dots":("точки",0,"".join(circ(X,Y,13) for X,Y,x,y in grid(64,56,32))),"bricks":("кирпич",9,"".join(f"M0 {y*56}H512" for y in range(10))+"".join(f"M{x*112+(56 if y%2 else 0)} {y*56}v56" for y in range(10) for x in range(6))),"leaves":("листья",0,"".join(leaf(X,Y,34,(.7 if (x+y)%2 else -.7)) for X,Y,x,y in grid(84,74,42))),
"lightning":("молнии",0,"".join(poly([(x+26,-10),(x-38,150),(x,150),(x-34,300),(x+4,300),(x-50,520),(x+70,250),(x+30,250),(x+74,110),(x+34,110),(x+84,-10)]) for x in(40,200,360,520))),"spiral":("спираль",16,spiral),"web":("паутина",8,"".join(f"M256 256L{F(256+380*cos(i*pi/6))} {F(256+380*sin(i*pi/6))}" for i in range(12))+"".join("M"+" ".join((f"{F(256+r*cos(i*pi/6))} {F(256+r*sin(i*pi/6))}" if i==0 else f"Q{F(256+r*.86*cos((i-.5)*pi/6))} {F(256+r*.86*sin((i-.5)*pi/6))} {F(256+r*cos(i*pi/6))} {F(256+r*sin(i*pi/6))}") for i in range(13)) for r in(70,130,190,250,310))),
"diamonds":("ромбы",0,"".join(poly([(X,Y-46),(X+32,Y),(X,Y+46),(X-32,Y)]) for X,Y,x,y in grid(80,56,40) if y%2==0)+""),"mountains":("горы",0,"M-10 520V330L80 210 150 290 250 130 350 280 420 200 522 330V520ZM250 175L222 222 246 240 262 220 284 236 292 232Z")}
FR={ # layers. band [from,to] px inwards from the edge (negative = outwards); dash adds [on,gap]; beads: shape, distance inwards, size, number round the edge; cut = paint with the background colour
"thin":("тонкая линия",[["band",0,12]]),"medium":("линия",[["band",0,24]]),"heavy":("толстая",[["band",0,42]]),"double":("двойная",[["band",0,14],["band",26,36]]),"triple":("тройная",[["band",0,10],["band",18,28],["band",36,44]]),"thick_thin":("толстая и тонкая",[["band",0,26],["band",36,43]]),
"dashed":("пунктир",[["dash",0,18,44,24]]),"stitched":("стежок",[["band",0,40],["dash",16,23,24,16,"cut"]]),"rope":("верёвка",[["band",0,34],["beads","slash",17,20,44,"cut"]]),"beads":("бусины",[["beads","circle",15,14,34]]),"rivets":("заклёпки",[["band",0,40],["beads","circle",20,9,20,"cut"]]),"pearls":("жемчуг в рамке",[["band",0,10],["beads","circle",26,11,32],["band",42,50]]),
"diamonds":("ромбы",[["band",0,42],["beads","diamond",21,17,18,"cut"]]),"teeth":("зубцы внутрь",[["band",0,20],["beads","tooth_in",18,26,30]]),"spikes":("шипы наружу",[["band",0,24],["beads","tooth_out",4,30,24]]),"scallop":("фестоны",[["band",0,14],["beads","circle",14,20,26]]),"battlement":("крепость",[["band",0,20],["dash",18,42,30,30]]),
"gems":("четыре камня",[["band",0,20],["beads","diamond",10,42,4],["beads","diamond",10,20,4,"cut"]]),"laurel":("венок",[["band",0,8],["beads","leaf",20,30,26]]),"ornate":("узорная",[["band",0,14],["band",40,48],["beads","diamond",27,13,16],["beads","circle",27,6,16,"",.5],["beads","diamond",8,34,4]])}
COL={"white":("белый","#f7f5ef"),"silver":("серебро","#b4bcc6"),"grey":("серый","#737b86"),"black":("чёрный","#17181c"),"yellow":("жёлтый","#ffdf2e"),"gold":("золото","#d2a13a"),"orange":("оранжевый","#ff8b1f"),"rust":("ржавый","#a94a12"),"brown":("коричневый","#5f3a1e"),"sand":("песочный","#e6cb94"),"coral":("коралл","#ff7f6e"),"red":("красный","#dc2626"),"wine":("винный","#7c1028"),"pink":("розовый","#ffabcf"),"magenta":("малиновый","#e02a92"),"lilac":("сиреневый","#b98cf5"),"violet":("фиолетовый","#6d2cc4"),"navy":("тёмно-синий","#1a2a66"),"blue":("синий","#2867e6"),"sky":("голубой","#6cc6ff"),"teal":("бирюза","#0f9c96"),"mint":("мятный","#8ff0c4"),"green":("зелёный","#2f9e3a"),"forest":("тёмно-зелёный","#17492a")}
def qp(d):                                          # svg path -> QPainterPath (M L H V C Q T A Z, both cases)
    P=QPainterPath(); tk=re.findall(r"[MLHVCSQTAZmlhvcsqtaz]|-?\d*\.?\d+",d); i=0; x=y=sx=sy=0; c=None; lc=None
    def n():
        nonlocal i; i+=1; return float(tk[i-1])
    while i<len(tk):
        if tk[i].isalpha(): c=tk[i]; i+=1
        r=c.islower(); C_=c.upper(); ox,oy=(x,y) if r else (0,0)
        if C_=="M": x,y=ox+n(),oy+n(); P.moveTo(x,y); sx,sy=x,y; c="l" if r else "L"
        elif C_=="L": x,y=ox+n(),oy+n(); P.lineTo(x,y)
        elif C_=="H": x=ox+n(); P.lineTo(x,y)
        elif C_=="V": y=oy+n(); P.lineTo(x,y)
        elif C_=="C": a=[n() for _ in range(6)]; P.cubicTo(ox+a[0],oy+a[1],ox+a[2],oy+a[3],ox+a[4],oy+a[5]); x,y=ox+a[4],oy+a[5]; lc=(ox+a[2],oy+a[3])
        elif C_=="S": a=[n() for _ in range(4)]; l=(2*x-lc[0],2*y-lc[1]); P.cubicTo(*l,ox+a[0],oy+a[1],ox+a[2],oy+a[3]); x,y=ox+a[2],oy+a[3]; lc=(ox+a[0],oy+a[1])
        elif C_=="Q": a=[n() for _ in range(4)]; lc=(ox+a[0],oy+a[1]); P.quadTo(*lc,ox+a[2],oy+a[3]); x,y=ox+a[2],oy+a[3]
        elif C_=="T": a=[n(),n()]; lc=(2*x-lc[0],2*y-lc[1]); P.quadTo(*lc,ox+a[0],oy+a[1]); x,y=ox+a[0],oy+a[1]
        elif C_=="A":
            rx,ry,_,la,sw,ex,ey=[n() for _ in range(7)]; ex+=ox; ey+=oy; dx,dy=(x-ex)/2/rx,(y-ey)/2/ry; dd=dx*dx+dy*dy
            if dd>1: rx*=dd**.5; ry*=dd**.5; dx/=dd**.5; dy/=dd**.5; dd=1
            k=((1-dd)/dd)**.5*(-1 if la==sw else 1); cx,cy=(x+ex)/2+k*dy*rx,(y+ey)/2-k*dx*ry
            a0=math.atan2((y-cy)/ry,(x-cx)/rx); a1=math.atan2((ey-cy)/ry,(ex-cx)/rx); da=(a1-a0)%(2*pi); da=da if sw else da-2*pi
            P.arcTo(QRectF(cx-rx,cy-ry,2*rx,2*ry),-a0*180/pi,-da*180/pi); x,y=ex,ey
        elif C_=="Z":
            e=P.currentPosition()
            if hypot(e.x()-sx,e.y()-sy)<.5: P.setElementPositionAt(P.elementCount()-1,sx,sy)
            P.closeSubpath(); x,y=sx,sy
        if C_ not in "CSQT": lc=(x,y)
    return P
SP={k:qp(v[1]) for k,v in SH.items()}; BP={k:qp(v[2]) for k,v in BG.items() if v[2]}
def stroke(P,w,dash=None):
    z=QPainterPathStroker(); z.setWidth(max(.1,w)); z.setJoinStyle(Qt.MiterJoin); z.setMiterLimit(3)
    return z.createStroke(P)
def ring(P,a,b):                                    # band from a to b inwards
    if a<=0 and b<=0: return stroke(P,-2*a).subtracted(P)
    B=stroke(P,2*b).intersected(P); return B.subtracted(stroke(P,2*a)) if a>0 else B
def at(P,f): 
    f%=1; p=P.pointAtPercent(f); q0,q1=P.pointAtPercent((f-.006)%1),P.pointAtPercent((f+.006)%1); dx,dy=q1.x()-q0.x(),q1.y()-q0.y(); l=hypot(dx,dy) or 1; nx,ny=-dy/l,dx/l
    if not P.contains(QPointF(p.x()+nx*8,p.y()+ny*8)): nx,ny=-nx,-ny
    return p.x(),p.y(),nx,ny
def bead(P,t,d,s,n,shift=0):
    out=QPainterPath(); out.setFillRule(Qt.WindingFill); s0=top(P)
    for i in range(n):
        x,y,nx,ny=at(P,s0+(i+shift)/n); x+=nx*d; y+=ny*d; tx,ty=-ny,nx; V=lambda u,v:QPointF(x+tx*u+nx*v,y+ty*u+ny*v)
        if t=="circle": out.addEllipse(QPointF(x,y),s,s); continue
        pts=dict(diamond=[(0,-s),(s*.75,0),(0,s),(-s*.75,0)],slash=[(-s*.75,-s),(-s*.35,-s),(s*.75,s),(s*.35,s)],tooth_in=[(-s*.7,-2),(s*.7,-2),(0,s)],tooth_out=[(-s*.55,4),(s*.55,4),(0,-s)],leaf=[(-s*.7,-s*.3),(-s*.1,-s*.42),(s*.75,s*.25),(0,s*.3)])[t]
        out.addPolygon(QPolygonF([V(*a) for a in pts])); out.closeSubpath()
    return out
_T={}
def top(P):                                         # start of the count: the point above the centre
    k=id(P)
    if k not in _T: _T[k]=min((i/400 for i in range(400)),key=lambda f:abs(P.pointAtPercent(f).x()-256)*3+P.pointAtPercent(f).y())
    return _T[k]
_c={}
def frame(sh,fr,small=False):
    if (sh,fr,small) in _c: return _c[sh,fr,small]
    P=SP[sh]; out=[]
    for L in ([["band",0,44]] if small else FR[fr][1]):
        if L[0]=="band": G=ring(P,L[1],L[2]); cut=len(L)>3
        elif L[0]=="dash":
            G=ring(P,L[1],L[2]); n=max(8,round(P.length()/(L[3]+L[4]))); K_=QPainterPath(); K_.setFillRule(Qt.WindingFill); s0=top(P); hw=L[3]/2
            for i in range(n): x,y,nx,ny=at(P,s0+i/n); tx,ty=-ny,nx; K_.addPolygon(QPolygonF([QPointF(x+tx*u+nx*v,y+ty*u+ny*v) for u,v in((-hw,-9),(hw,-9),(hw,L[2]+9),(-hw,L[2]+9))])); K_.closeSubpath()
            G=G.intersected(K_.simplified()); cut=len(L)>5 and L[5]=="cut"
        else: G=bead(P,L[1],L[2],L[3],L[4],L[6] if len(L)>6 else 0); cut=len(L)>5 and L[5]=="cut"
        out.append((G,cut))
    _c[sh,fr,small]=out; return out
def draw(p,X,Y,S,sh,bg,fr,sign,cb,cp,cs,cf,op=1):    # colours: background, pattern, sign, frame
    small=S<=24; p.save(); p.translate(X,Y); p.scale(S/512,S/512); p.setPen(Qt.NoPen); P=SP[sh]; p.fillPath(P,q(cb)); p.save(); p.setClipPath(P)
    if bg:
        kd=BG[bg][1]
        if kd in("linear","radial"): g=QLinearGradient(0,40,0,472) if kd=="linear" else QRadialGradient(256,256,250); g.setColorAt(0,q(cp)); g.setColorAt(1,q(cp,0)); p.fillPath(P,g)
        else:
            if small: p.translate(256,256); p.scale(2,2); p.translate(-256,-256); p.setOpacity(.55)
            if kd==0: p.fillPath(BP[bg],q(cp))
            else: p.strokePath(BP[bg],QPen(q(cp),kd,Qt.SolidLine,Qt.RoundCap,Qt.RoundJoin))
            p.setOpacity(1)
    p.restore()
    if sign:
        _,_,cx,cy,sz=SH[sh]; sz*=1.12 if small else 1; p.save(); p.translate(cx-sz/2,cy-sz/2); p.scale(sz/512,sz/512); G=GI[sign]; p.strokePath(G,QPen(q(cb),44 if not small else 60,Qt.SolidLine,Qt.RoundCap,Qt.RoundJoin)); p.fillPath(G,q(cs)); p.restore()
    if fr:
        for G,cut in frame(sh,fr,small): p.fillPath(G,q(cb if cut else cf))
    p.restore()
GI={}
for f in glob.glob(HERE+"/gi/*.svg"): d=[m for m in re.findall(r' d="([^"]+)"',open(f).read()) if not m.startswith("M0 0h512v512H0")]; GI[f.split("/")[-1][:-4]]=d[-1]
for k in ("sword","bow","shield","hammer","fist","dagger"): GI[k]=WI[k]["path"]
from PySide6.QtSvg import QSvgRenderer as _R
def full(d):                                        # full SVG grammar for foreign paths
    return qp(re.sub(r"(?<=[aA])([^a-zA-Z]*)",lambda m:fixa(m.group(1)),d))
def fixa(s):                                        # arc flags may be glued: "0 01-5 3"
    out=[];pos=0;num=re.compile(r"[\s,]*(-?\d*\.?\d+(?:e-?\d+)?)");fl=re.compile(r"[\s,]*([01])")
    while pos<len(s.rstrip()):
        for j in range(7): m=(fl if j in(3,4) else num).match(s,pos); out.append(m.group(1)); pos=m.end()
    return " "+" ".join(out)+" "
GI={k:full(v) for k,v in GI.items()}
if __name__=="__main__":
    J=dict(format=1,note="Parts of the icon builder. Field 512 x 512, no colours inside. The player sets four colours: background, pattern, sign, frame. Drawing order: shape filled with background; pattern clipped to the shape; sign with an outline of 44 in the background colour (keeps it apart from the pattern); frame. Drawn for this program, no licence needed. Signs come from game-icons.net (CC BY 3.0, name the author).",
      small=dict(up_to_px=24,frame=[["band",0,44]],pattern_scale=2,pattern_opacity=.55,sign_scale=1.12,sign_outline=60),
      layers=dict(band="[from, to] distance inwards from the edge",dash="[from, to, length, gap]; the number of pieces is rounded so that they close evenly",beads="[shape, distance inwards, size, number round the edge, cut?, shift?]; counted from the top; turned to the edge",cut="painted with the background colour"),
      shapes={k:dict(name=v[0],path=v[1],sign=[v[2],v[3],v[4]]) for k,v in SH.items()},patterns={k:dict(name=v[0],kind=v[1] if isinstance(v[1],str) else "line" if v[1] else "fill",**({"width":v[1]} if v[1] and not isinstance(v[1],str) else {}),**({"path":v[2]} if v[2] else {})) for k,v in BG.items()},frames={k:dict(name=v[0],layers=v[1]) for k,v in FR.items()},colors={k:dict(name=v[0],hex=v[1]) for k,v in COL.items()})
    EX=[("shield_heater","rays","ornate","crowned-skull","wine","red","white","gold"),("circle","flames","spikes","small-fire","black","rust","yellow","orange"),("hexagon","lightning","double","ice-bolt","navy","blue","white","sky"),("rhombus","runes","gems","book-cover","violet","magenta","white","gold"),("shield_kite","diagonal","rivets","wolf-head","forest","green","white","silver"),("quatrefoil","leaves","laurel","linden-leaf","forest","teal","mint","gold"),
        ("star8","glow","beads","sword","navy","violet","white","yellow"),("scroll","gradient","thick_thin","raven","sand","gold","black","brown"),("drop","waves","pearls","heart-drop","teal","sky","white","silver"),("shield_notch","checker","stitched","dragon-head","black","wine","coral","red"),("cog","dots","heavy","anvil","brown","rust","sand","silver"),("arch","web","battlement","hanging-spider","black","violet","lilac","grey")]
    J["examples"]=[dict(zip(("shape","pattern","frame","sign","background","pattern_color","sign_color","frame_color"),e)) for e in EX]
    json.dump(J,open("save/icon_builder.json","w"),ensure_ascii=False,indent=0)
    W,H=1420,1240; k=K(W,H,1.5); k.shade=False; p=k.p; p.fillRect(QRectF(0,0,W,H),q("#1b1f27")); C.clear(); T=lambda x,y,t,z=12,w=400,al="c",c="#e8eaee":k.txt(x,y,t,z,w,c,al)
    hx=lambda c:COL[c][1]
    def head(y,t): T(20,y,t,16,700,"l","#ffffff")
    def rowx(i): return 20+i%10*139.5,i//10
    head(28,"Формы: 20")
    for i,s in enumerate(SH): x,r=rowx(i); draw(p,x+32,42+r*92,66,s,None,"medium",None,"#5b6b84","#000","#fff","#e8eaee"); T(x+65,122+r*92,SH[s][0])
    head(250,"Фоны: 20")
    for i,s in enumerate(BG): x,r=rowx(i); draw(p,x+32,262+r*92,68,"square",s,None,None,"#26406e","#8fb7ee","#fff","#fff"); T(x+65,343+r*92,BG[s][0])
    head(472,"Рамки: 20, подходят к любой форме")
    for i,s in enumerate(FR): x,r=rowx(i); draw(p,x+4,484+r*98,60,"shield_heater",None,s,None,"#26303f","#000","#fff","#f0cf7a"); draw(p,x+66,484+r*98,60,("circle","hexagon","rhombus","star8","square")[i%5],None,s,None,"#26303f","#000","#fff","#f0cf7a"); T(x+65,562+r*98,FR[s][0])
    head(700,"Цвета: 24 и любой свой")
    for i,s in enumerate(COL): x=20+i%12*116; y=712+i//12*50; p.fillRect(QRectF(x,y,106,28),q(hx(s))); T(x+53,y+42,COL[s][0])
    head(840,"Готовые примеры: 128, 64, 32 и 20 точек")
    for i,e in enumerate(EX):
        x=20+i%6*232; y=856+i//6*196; o=(*e[:4],*[hx(c) for c in e[4:]]); draw(p,x,y,128,*o); draw(p,x+136,y,64,*o); draw(p,x+136,y+72,32,*o); draw(p,x+176,y+78,20,*o); T(x+100,y+152,f"{SH[e[0]][0]} · {BG[e[1]][0]}"); T(x+100,y+169,FR[e[2]][0])
    k.save("out/icon_builder.png")
    from skimage.color import rgb2lab,deltaE_ciede2000; L={c:rgb2lab(np.array([[[int(v[1][i:i+2],16)/255 for i in(1,3,5)]]])) for c,v in COL.items()}
    import itertools; print(sorted((round(float(deltaE_ciede2000(L[a],L[b])[0,0]),1),a,b) for a,b in itertools.combinations(L,2))[:5]); print(len(SH),len(BG),len(FR),len(COL),len(EX))
