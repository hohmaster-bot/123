import sys; from neon2 import *
NEON=dict(C)
import parch2; from parch2 import *
class NL(N2):          # «Неон», «Лайт»: glass shards that narrow towards the middle of the screen, as on a curved visor
    savec="ink"; savel=8; saver=106
    def shape(s,x,y,w,h,left,t=4.5):
        pts=[(0,h*.30),(9,0),(w-16,t),(w-1,h*.5),(w-10,h-t),(w*.46,h-t*.55),(w*.44,h),(14,h),(0,h*.68)]
        return s.path([(x+(a if left else w-a),y+b) for a,b in pts])
    def rail(s,x,y0,y1,left=True):                    # one line in the free margin joins the parts into one interface
        s.neon(s._ln(x,y0,x,y1),"cy",1.2,.8)
        for Y in (y0,y1): s.draw(s.path([(x,Y-3.5),(x+3,Y),(x,Y+3.5),(x-3,Y)]),"mg")
    def ghost(s,P,a=.75):                             # split of colours, the lens of the implant
        s.p.save(); s.p.translate(-1.6,.5); s.draw(P,None,q("mg",a),1); s.p.translate(3.2,-1); s.draw(P,None,q("#3f7bff",a),1); s.p.restore()
    def glass(s,x,y,w,h,orn=True):
        left=x<400
        if not orn:
            P=s.path([(x,y+3),(x+4,y),(x+w,y),(x+w-7,y+h),(x,y+h)]); s.draw(P,lg(x,0,x+w,0,(0,q("#0a2f42",.90)),(1,q("#050d17",.82)))); s.draw(P,None,q("cy",.55),.9); s.rect(x,y+3,2.6,h-3,"cy"); return
        P=s.shape(x,y,w,h,left); a,b=("#082737","#050c16") if left else ("#050c16","#082737")
        s.draw(P,lg(x,y,x+w,y+h,(0,q(a,.88)),(.5,q("#071420",.82)),(1,q(b,.88)))); s.p.save(); s.p.setClipPath(P)
        X=x if left else x+w; s.glow(X,y+h/2,150,60,"cy",.13)
        for i in range(0,int(h),3): s.rect(x,y+i,w,.8,"#7fe9ff",.05)
        s.p.restore(); s.draw(P,None,q("#00141c",.6),3.6); s.ghost(P); s.draw(P,None,q("#b8f7ff",.85),.9)
        e=lambda v:x+v if left else x+w-v; s.neon(s.path([(e(60),y+.4),(e(9),y+.2),(e(0),y+h*.3),(e(0),y+h*.68),(e(14),y+h),(e(w*.44),y+h)],False),"cy",2.1)
        for i in range(7): k=e(w*.47+6+i*7); s.draw(s.path([(k,y+h-1.2),(k+4,y+h-1.2),(k+3,y+h+1),(k-1,y+h+1)]),q("mg" if i<2 else "cy",1-.1*i))
        if w>600:
            for i in range(1,4): c=x+11+i*162-6; s.draw(s._ln(c+2,y+8,c-3,y+h-9),None,q("cy",.55),1)
            s.rail(4,y+8,y+106)
        elif y<60: s.rail(1122,y+8,y+36,False)
        else: s.rail(1122,y+5,y+h-5,False); s.rail(4,y-14,y+h-6)
    def button(s,x,y,w,h,t=None,st="",px=13):
        if st: return super().button(x,y,w,h,t,st,px)
        P=s.path([(x,y+.7),(x+w-1,y+.7),(x+w-1,y+h*.55),(x+w-8,y+h-.7),(x,y+h-.7)]); s.draw(P,lg(x,0,x+w,0,(0,q("#125069",.95)),(1,q("#071521",.92)))); s.draw(P,None,"cy",1.1); s.rect(x,y,3,h,"cy"); s.rect(x+w-20,y+h-1.8,9,1.8,"mg")
        if t: s.txt(x+w/2,y+h/2+px*.36,t,px,600,"text","c",fit=w-10,shadow=False)
    def cell(s,x,y,w,h,hot=False,front=False):
        P=s.path([(x+5,y+.7),(x+w-1,y+.7),(x+w-1,y+h*.62),(x+w-8,y+h-.7),(x,y+h-.7),(x,y+6)]); s.draw(P,lg(x,0,x+w,0,(0,q("#0f4259",.95)),(1,q("#0a2435",.95))))
        c=s.path([(x+w-33,y+.7),(x+w-1,y+.7),(x+w-1,y+h*.62),(x+w-8,y+h-.7),(x+w-38,y+h-.7)]); s.glow(x+w-20,y+h/2,34,20,"cy",.5); s.draw(c,lg(0,y,0,y+h,(0,"#a5f8ff"),(1,"#27d3ea"))); s.neon(P,"cy",1.1,.8)
    def arrow(s,x,y,w,h,d):
        cx,cy=x+w/2,y+h/2; e=-1 if d=="l" else 1; o=[(cx-e*7.6,cy-7.6),(cx+e*2.4,cy-7.6),(cx+e*7.9,cy),(cx+e*2.4,cy+7.6),(cx-e*7.6,cy+7.6)]; s.draw(s.path(o),q("#0d3d53",.95),"cy",1); s.draw(s.path([(cx-e*2.6,cy-3.8),(cx+e*2.4,cy),(cx-e*2.6,cy+3.8)],False),None,"num",2.1)
    def bar(s,x,y,w,h,cur,mx,c,step=5):               # separate plates of light, one for every 5 points
        k=5; X=lambda v:x+k+(w-k)*v/mx; b=q(c); f=X(cur); edges=list(range(0,mx,step))+[mx]
        for a,z in zip(edges,edges[1:]):
            g=.8; l,r=X(a)+g,X(z)-g; O=lambda l,r:s.path([(l,y),(r,y),(r-k,y+h),(l-k,y+h)]); s.draw(O(l,r),q("#02070d",.95),q(b.lighter(130),.85),.8)
            if cur>a: r2=min(r,X(cur)); s.draw(O(l,max(l+1,r2)),lg(0,y,0,y+h,(0,b.lighter(150)),(.5,b),(1,b.darker(130))))
        s.glow(f-k/2,y+h/2,18,13,c,.85); s.draw(s._ln(f+1.4,y-2.5,f-k-1.4,y+h+2.5),None,"num",2.2)
    def status(s,x,y,w,h,t,good,px=13):
        c="good" if good else "bad"; P=s.path([(x,y+.7),(x+w-6,y+.7),(x+w-1,y+7),(x+w-1,y+h-.7),(x+5,y+h-.7),(x,y+h-6)]); s.draw(P,q("#0a3d2a" if good else "#4a141b",.93)); s.neon(P,c,1,.6)
        s.p.save(); s.p.setClipPath(P); s.draw(s.path([(x,y),(x+20,y),(x+16,y+h),(x,y+h)]),q(c)); s.p.restore(); cx,cy=x+9,y+h/2; e=-1 if good else 1
        for o in (-2.6,2.2): s.draw(s.path([(cx-4.5,cy+o-e*2),(cx,cy+o+e*2),(cx+4.5,cy+o-e*2)],False),None,"#07130e" if good else "#24060a",2.2)
        s.txt(x+22,y+h/2+px*.36,t,px,600,"num",fit=w-25,shadow=False)
    def jewel(s,cx,cy,t,free=True,rh=False):          # charges: chevrons one into another; the reaction = a crystal
        if rh:
            P=s.path([(cx,cy-13),(cx+13,cy),(cx,cy+13),(cx-13,cy)]); s.glow(cx,cy,24,24,"mg",.7); s.draw(P,lg(cx,cy-13,cx,cy+13,(0,"#ff9fd0"),(1,"#f03f97"))); s.draw(P,None,"#ffe0f0",1); s.txt(cx,cy+4.4,t,12,700,"#21020f","c",shadow=False); return
        P=s.path([(cx-12.5,cy-11.5),(cx+6,cy-11.5),(cx+13.5,cy),(cx+6,cy+11.5),(cx-12.5,cy+11.5),(cx-5,cy)])
        if free: s.glow(cx,cy,22,20,"cy",.55); s.draw(P,lg(0,cy-12,0,cy+12,(0,"#b0f9ff"),(1,"#22cde6")),"#e4feff",.9); s.txt(cx+2.5,cy+4.7,t,13,700,"ink","c",shadow=False)
        else: s.draw(P,q("#02070d",.85),q("#7fb9c8",.95),1); s.txt(cx+2.5,cy+4.7,t,13,400,"soft","c",shadow=False)
    def key(s,x,y,w,h,t): s.draw(s.path([(x-1,y),(x+w+2,y),(x+w-1,y+h),(x-1,y+h)]),q("cy")); s.txt(x+4,y+11.8,t,12,700,"ink",shadow=False)
    def thin(s,x,y,w,h,f):
        n=10
        for i in range(n): a=x+i*w/n; s.draw(s.sl(a,y,w/n-1.2,h,2),q("#02070d"),q("hp",.8),.6); 
        s.p.save(); s.p.setClipRect(QRectF(x-1,y-1,w*f+1,h+2),Qt.IntersectClip); [s.draw(s.sl(x+i*w/n,y,w/n-1.2,h,2),q("hp")) for i in range(n)]; s.p.restore(); s.rect(x+w*f,y-1.5,1.6,h+3,"num")
class ML(M):
    savel=8; saver=105
    #           # «Пергамент», «Лайт»: magic as a technology of light. The same idea, but everything is round and flows
    def ir(s,x0,x1,a=1): return lg(x0,0,x1,0,(0,q("#ffc068",a)),(.5,q("#ff8f8a",a)),(1,q("#c79bff",a)))
    def shape(s,x,y,w,h,left,t=4.5):
        e=lambda v:x+v if left else x+w-v
        P=QPainterPath(QPointF(e(16),y)); P.quadTo(e(w*.5),y+.5,e(w-18),y+t); P.quadTo(e(w+16),y+h/2,e(w-18),y+h-t); P.quadTo(e(w*.5),y+h-.5,e(16),y+h); P.quadTo(e(-16),y+h/2,e(16),y); P.closeSubpath(); return P
    def orb(s,x,y,r,c="mag",a=1): s.glow(x,y,r*3.2,r*3.2,c,.7*a); G=QRadialGradient(x-r*.3,y-r*.35,r*1.3); G.setColorAt(0,q("#ffffff")); G.setColorAt(.45,q(c).lighter(118)); G.setColorAt(1,q(c).darker(150)); s.draw(s.circ(x,y,r),G)
    def orbit(s,cx,cy,rx,ry,ang,c,w=1,ball=None):
        p=s.p; p.save(); p.translate(cx,cy); p.rotate(ang); P=QPainterPath(); P.addEllipse(QPointF(0,0),rx,ry); s.draw(P,None,q(c),w)
        if ball is not None: s.orb(rx*math.cos(ball),ry*math.sin(ball),1.9,"mag")
        p.restore()
    def stream(s,x,y0,y1):                            # a stream of light in the free margin
        for ph,c in ((0,"#ffc068"),(math.pi,"#c79bff")):
            P=QPainterPath()
            for i in range(41): Y=y0+(y1-y0)*i/40; X=x+2.3*math.sin(i/40*math.pi*(y1-y0)/16+ph); P.lineTo(X,Y) if i else P.moveTo(X,Y)
            s.lit(P,c,1.1,.9)
        s.orb(x,y0,2.4); s.orb(x,y1,2.4,"vio")
    def glass(s,x,y,w,h,orn=True):
        left=x<400; e=lambda v:x+v if left else x+w-v
        if not orn:
            P=s.pillp(x,y,w,h); s.draw(P,lg(x,0,x+w,0,(0,q("#2a1420",.90)),(1,q("#150b1e",.84)))); s.draw(P,None,q("#12060c",.6),2.6); s.draw(P,None,s.ir(x,x+w),1.1); return
        P=s.shape(x,y,w,h,left); s.draw(P,lg(e(0),0,e(w),0,(0,q("#21100f",.90)),(.45,q("#150a16",.85)),(1,q("#180c28",.87)))); s.p.save(); s.p.setClipPath(P)
        s.glow(e(0),y+h/2,150,56,"mag",.10); s.glow(e(w),y+h/2,130,56,"vio",.14)
        for i in range(3):                            # force lines that flow through the plate
            L=QPainterPath(QPointF(e(0),y+6+i*5)); L.cubicTo(e(w*.3),y+h*1.2-i*9,e(w*.6),y-6+i*12,e(w),y+h*.5+i*4); s.draw(L,None,s.ir(e(0),e(w),.09),1)
        s.p.restore(); s.draw(P,None,q("#12060c",.6),3.4)
        for ww,a in ((7,.06),(4,.13)): s.draw(P,None,s.ir(e(0),e(w),a),ww)
        s.draw(P,None,s.ir(e(0),e(w)),1.3)
        for r,a0,a1,ww in ((h*.5+1,118,242,2.2),(h*.5+4,140,196,1.1),(h*.5-3.5,128,232,.8)):      # instrument rings at the outer end
            R_=QRectF(e(h*.5+1)-r,y+h/2-r,2*r,2*r); a=a0 if left else 540-a1; A_=QPainterPath(); A_.arcMoveTo(R_,a); A_.arcTo(R_,a,a1-a0); s.lit(A_,"mag",ww,.8)
        s.orb(e(0),y+h/2,2.6); s.orb(e(w),y+h/2,2.2,"vio")
        if w>600: s.stream(4,y+52,y+106)
        elif y>60: s.stream(4,y-12,y+h-8)
    def pillp(s,x,y,w,h): return s.rr(x+.6,y+.6,w-1.2,h-1.2,h/2-.6)
    def button(s,x,y,w,h,t=None,st="",px=13):
        P=s.pillp(x,y,w,h)
        if st=="dash": s.draw(P,q("#170c18",.88)); s.draw(P,None,"mag",1.2,[2,2.4])
        else: s.draw(P,lg(x,0,x+w,0,(0,"#6a3018"),(1,"#371a45"))); s.draw(P,None,s.ir(x,x+w),1.2); s.p.save(); s.p.setClipPath(P); s.glow(x+w/2,y,w*.5,8,"#ffffff",.32); s.p.restore()
        if t: s.txt(x+w/2,y+h/2+px*.36,t,px,600,"text","c",fit=w-10)
    def cell(s,x,y,w,h,hot=False,front=False):
        P=s.pillp(x,y,w,h); s.draw(P,lg(x,0,x+w,0,(0,q("#3a1c16",.95)),(1,q("#2a143c",.95)))); s.draw(P,None,s.ir(x,x+w),1.1)
        c=s.pillp(x+w-36,y,36,h); s.glow(x+w-18,y+h/2,34,22,"mag",.55); G=QRadialGradient(x+w-18,y+h/2+3,24); G.setColorAt(0,q("#a34a16")); G.setColorAt(1,q("#4a1c10")); s.draw(c,G); s.lit(c,"mag",1.5); s.p.save(); s.p.setClipPath(c); s.glow(x+w-18,y+1,20,7,"#ffffff",.40); s.p.restore()
        s.orbit(x+w-18,y+h/2,20.5,5,-10,"#ffe2a8",.7) if False else None
    def arrow(s,x,y,w,h,d):
        cx,cy=x+w/2,y+h/2; r=w/2-.7; s.draw(s.circ(cx,cy,r),"#3b1a22"); a=QPainterPath(); e=-1 if d=="l" else 1; R_=QRectF(cx-r,cy-r,2*r,2*r); st=-110 if e>0 else 70; a.arcMoveTo(R_,st); a.arcTo(R_,st,220); s.draw(s.circ(cx,cy,r),None,q("mag",.55),.8); s.lit(a,"mag",1.5,.6); s.poly([(cx-e*2.4,cy-3.9),(cx+e*4,cy),(cx-e*2.4,cy+3.9)],q("#fff0d0"))
    def bar(s,x,y,w,h,cur,mx,c,step=5):               # a flask of force: two threads twist inside
        P=s.pillp(x,y,w,h); s.draw(P,q("#0a0510",.96)); f=(w-3)*cur/mx; b=q(c); m=y+h/2; s.p.save(); s.p.setClipPath(P); s.p.fillRect(QRectF(x+1.5,y,f,h),lg(0,y,0,y+h,(0,b.darker(170)),(.5,b),(1,b.darker(190))))
        s.p.setClipRect(QRectF(x+1.5,y,f,h),Qt.IntersectClip)
        for ph in (0,math.pi):
            T_=QPainterPath()
            for i in range(int(f)+2): X=x+1.5+i; Y=m+2.7*math.sin(i/6.2+ph); T_.lineTo(X,Y) if i else T_.moveTo(X,Y)
            s.draw(T_,None,q("#ffffff",.75),.9)
        s.p.restore(); s.draw(P,None,q(b.lighter(140)),1)
        for v in range(step,mx,step): X=x+1.5+(w-3)*v/mx; s.draw(s._l(X,y-1.2,X,y+h+1.2),None,q("#0a0510"),2.6); s.draw(s._l(X,y-.8,X,y+h+.8),None,q("#ffe2a8" if v<cur else "mag",.95 if v<cur else .7),1)
        s.orb(x+1.5+f,m,4,c); s.draw(s.circ(x+1.5+f,m,4.6),None,"#fff6e0",.9)
    def status(s,x,y,w,h,t,good,px=13):
        c,b=("#8fe0a8","#143a28") if good else ("#ff9d94","#481726"); P=s.pillp(x,y,w,h); s.draw(P,q(b,.94)); s.lit(P,c,1,.7); cx,cy=x+11.5,y+h/2; s.glow(cx,cy,17,17,c,.6); s.draw(s.circ(cx,cy,8),q(c)); d=-1 if good else 1; s.poly([(cx-4.2,cy-d*2.8),(cx+4.2,cy-d*2.8),(cx,cy+d*4)],q("#0c1f14" if good else "#2c0a10")); s.txt(x+22,y+h/2+px*.36,t,px,600,"num",fit=w-26)
    def jewel(s,cx,cy,t,free=True,rh=False):          # an action = a small world with its orbit; the reaction = a crystal
        if rh:
            s.glow(cx,cy,24,24,"vio",.75); o=[(cx,cy-13),(cx+10.5,cy-3),(cx+7,cy+9),(cx,cy+13),(cx-7,cy+9),(cx-10.5,cy-3)]; s.poly(o,lg(cx-8,cy-12,cx+8,cy+12,(0,"#7a40cc"),(1,"#35166c"))); s.poly([o[0],o[1],(cx+4,cy-3),(cx-4,cy-3),o[5]],q("#ffffff",.16)); s.poly(o,None,q("#ead8ff"),1.2); s.txt(cx,cy+5.6,t,12,700,"num","c"); return
        if not free: s.draw(s.circ(cx,cy,9.6),q("#0a0510",.94),q("#b59a86",.9),.9); s.orbit(cx,cy,12.4,4.2,-24,q("#b59a86",.55),.8); s.txt(cx,cy+4.7,t,13,400,"soft","c"); return
        s.glow(cx,cy,24,24,"mag",.75); G=QRadialGradient(cx-3,cy-5,15); G.setColorAt(0,q("#a8500f")); G.setColorAt(.6,q("#7a3209")); G.setColorAt(1,q("#4a1a0a")); s.draw(s.circ(cx,cy,10),G,"mag",1.2); s.orbit(cx,cy,13,4.4,-24,"#ffe2a8",1.1); s.draw(s.circ(cx,cy,7.6),G); s.txt(cx,cy+4.7,t,13,700,"num","c"); b=math.radians(-24); s.orb(cx+12.6*math.cos(b),cy+12.6*math.sin(b),2)
    def thin(s,x,y,w,h,f): s.draw(s.rr(x,y,w,h,2.5),"#0a0510",q("hp",.8),.7); s.draw(s.rr(x,y,w*f,h,2.5),"hp"); s.orb(x+w*f,y+h/2,2.8,"hp")
    def key(s,x,y,w,h,t): s.draw(s.rr(x,y,w,h,h/2),lg(x,0,x+w,0,(0,"#ffd08a"),(1,"#ffa889"))); s.txt(x+4,y+11.8,t,12,700,"#2a1206",shadow=False)
def head(k,cls,S,H=104):                             # proof: the pain is in the header
    p=k.p; k.back(1366,H); k.panel(8,40,1350,58); k.portrait(17,46,44,46); k.title(67,59,"Имя героя",17); k.txt(67,73,"Скаут · 5 уровень · раса",12); k.bar(67,77,216,15,620,1000,"exp",step=0); k.txt(175,88.6,"опыт 620 / 1000",12,600,k.expc,"c")
    sw=942/11.9; x=289
    for a,b in (("Сил +2","14"),("Лов +4","18"),("Вын +1","12"),("Инт +0","10"),("Муд +1","12"),("Хар −1","8")): k.vsep(round(x-3.5),47,44); k.txt(x+sw/2,61,a,13,al="c"); k.txt(x+sw/2,84,b,20,700,"num","c"); x+=sw+6
    for a,b,c in (("Мораль","−4","bad"),("Боль","1","num"),("ОТ","3","num")): k.vsep(round(x-3.5),47,44); m=x+sw*.65; k.txt(m,61,a,13,al="c"); k.arrow(m-36,68,18,20,"l"); k.txt(m,84,b,19,700,c,"c"); k.arrow(m+18,68,18,20,"r"); x+=sw*1.3+6
    k.vsep(round(x-3.5),47,44); k.txt(x+sw/2,61,"Вес",13,al="c"); k.txt(x+3,84,"42",19,700,"num"); k.txt(x+30,84,"из 109",12); x+=sw+6; k.vsep(round(x-3.5),47,44); k.txt(x+sw/2,61,"Раунд",13,al="c"); k.txt(x+sw/2,84,"2",20,700,"num","c"); x+=sw+6; k.button(x,46,52,46,"Лист")
if __name__=="__main__":
    S=float(sys.argv[1]); w=sys.argv[2]
    if w=="n":
        C.clear(); C.update(NEON); C["bad"]="#ff9d94"; k=NL(1126,720,S); lite(k,f"out/neon_lite{S:g}.png"); report(k); k=N2(1366,104,S); head(k,N2,S); k.save("out/head_n.png")
    else:
        C.update(parch2.C); k=parch2.A2(1366,104,S); head(k,parch2.A2,S); k.save("out/head_p.png")
        C.update(text="#fbeed3",num="#ffffff",soft="#e3d3bd",mag="#ffc068",vio="#c79bff",hp="#e0503c",balance="#d18c3e",spirit="#2bb3a0",pool="#9b7fe0",good="#8fe0a8",bad="#ffb3ab",hi="#ffd79a"); k=ML(1126,720,S); lite(k,f"out/parch_lite{S:g}.png"); report(k)
