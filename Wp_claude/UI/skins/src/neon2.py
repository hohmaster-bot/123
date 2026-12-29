import sys; from neon import *
# second form of «Неон»: nothing square. Slanted plates, arcs, rings, one radar behind the КД
class N2(N):
    def path(s,pts,close=True): P=QPainterPath(); P.addPolygon(QPolygonF([QPointF(*a) for a in pts])); (P.closeSubpath() if close else None); return P
    def sl(s,x,y,w,h,k=None):                        # slanted plate
        k=min(9,h*.32) if k is None else k; return s.path([(x+k,y),(x+w,y),(x+w-k,y+h),(x,y+h)])
    def arc(s,cx,cy,r,a0,a1,c="cy",w=1.2,a=1,glow=False):
        P=QPainterPath(); R_=QRectF(cx-r,cy-r,2*r,2*r); P.arcMoveTo(R_,a0); P.arcTo(R_,a0,a1-a0)
        if glow: s.neon(P,c,w,a)
        else: s.draw(P,None,q(c,a),w)
    def back(s,W,H):
        s.p.fillRect(QRectF(0,0,W,H),lg(0,0,W,H,(0,"#0a1626"),(.55,"#05080f"),(1,"#120818"))); s.glow(60,0,700,300,"#1b7f9f",.40); s.glow(W,H*.9,520,360,"mg",.16)
        r=11                                          # honeycomb
        for j in range(int(H/(r*1.5))+2):
            for i in range(int(W/(r*1.732))+2):
                cx=i*r*1.732+(j%2)*r*.866; cy=j*r*1.5; s.draw(s.path([(cx+r*math.cos(math.radians(30+60*t)),cy+r*math.sin(math.radians(30+60*t))) for t in range(4)],False),None,q("cy",.10),.6)
        s.neon(s.path([(1.5,H),(1.5,34),(9,24),(9,14),(20,2),(300,2),(306,5),(460,5),(466,2),(W,2)],False),"cy",1.3)
        for i in range(12): s.draw(s.sl(820+i*7,15,5,9,3),q("mg" if i>8 else "cy",.9 if i%4 else .45))
    def dot(s,x,y): s.draw(s._ln(x+2.5,y-5,x-2.5,y+5),None,q("cy",.7),1.2)
    def _ln(s,a,b,c,d): return s.path([(a,b),(c,d)],False)
    def panel(s,x,y,w,h):
        x0,y0,x1,y1=x+.6,y+.6,x+w-.6,y+h-.6; big=h>100; c=8 if big else 7; m=x+w*.42; R_=12 if big else 9
        P=QPainterPath(QPointF(x0+c,y0)); P.lineTo(m,y0); P.lineTo(m+4,y0+2.6); P.lineTo(m+w*.16,y0+2.6); P.lineTo(m+w*.16+4,y0); P.lineTo(x1-R_,y0); P.quadTo(x1,y0,x1,y0+R_)
        if big: P.lineTo(x1,y+h*.5); P.lineTo(x1-2.6,y+h*.5+5); P.lineTo(x1-2.6,y+h*.78); P.lineTo(x1,y+h*.78+5)
        P.lineTo(x1,y1-c); P.lineTo(x1-c,y1); P.lineTo(x0+R_,y1); P.quadTo(x0,y1,x0,y1-R_); P.lineTo(x0,y0+c); P.closeSubpath()
        s.draw(P,lg(x,y,x+w*.6,y+h,(0,q("#12283c",.93)),(.4,q("#0a1322",.93)),(1,q("#0d0c1c",.93)))); s.p.save(); s.p.setClipPath(P)
        s.glow(x,y,min(w*.8,300),90,"cy",.17); s.glow(x+w,y+h,min(w*.7,240),80,"mg",.12)
        if w==317 and x<400:                          # radar: the КД is one round instrument
            cx,cy=x+158.5,y+89.5; s.p.setClipRect(QRectF(x,y+27,w,h),Qt.IntersectClip); G=QRadialGradient(cx,cy,120); G.setColorAt(0,q("cy",.36)); G.setColorAt(1,q("cy",.04))
            S_=QPainterPath(QPointF(cx,cy)); S_.arcTo(QRectF(cx-170,cy-170,340,340),40,100); S_.closeSubpath(); s.draw(S_,G)
            for r in (26,48,72,98,126,156): s.arc(cx,cy,r,0,360,"cy",.9,.50)
            for a in range(0,360,10): b=math.radians(a); L=8 if a%30==0 else 4; s.draw(s._ln(cx+126*math.cos(b),cy+126*math.sin(b),cx+(126+L)*math.cos(b),cy+(126+L)*math.sin(b)),None,q("cy",.7),1)
            for a in (40,140,220,320): b=math.radians(a); s.draw(s._ln(cx+26*math.cos(b),cy-26*math.sin(b),cx+170*math.cos(b),cy-170*math.sin(b)),None,q("cy",.45),.8)
        elif w>600 and h>200:
            for r in (90,104,150): s.arc(x+w-20,y+h-20,r,60,215,"cy",1,.22)
            for a in range(70,210,5): b=math.radians(a); s.draw(s._ln(x+w-20+104*math.cos(b),y+h-20-104*math.sin(b),x+w-20+(110 if a%15 else 116)*math.cos(b),y+h-20-(110 if a%15 else 116)*math.sin(b)),None,q("cy",.28),1)
        elif h>400:
            for r in (60,72,110): s.arc(x+30,y+h-60,r,-20,130,"cy",1,.2)
        s.p.restore(); s.draw(P,None,lg(x,y,x+w,y+h,(0,"cy"),(.5,"cyd"),(1,"mg")),1.2)
        L=min(40,h*.45); a=s.path([(x0,y0+L),(x0,y0+c),(x0+c,y0),(x0+L+20,y0)],False); s.neon(a,"cy",2); b=s.path([(x1,y1-L),(x1,y1-c),(x1-c,y1),(x1-L-20,y1)],False); s.neon(b,"mg",2)
    def crest(s,cx,y): pass
    def title(s,x,b,t,px=16,right=None):
        s.draw(s.sl(x-1,b-10.5,5,11,3),q("mg")); s.draw(s.sl(x+4,b-10.5,3.6,11,3),q("mg",.45)); _,W=s.txt(x+11,b,t,px-1,600,"cy",title=True); e=x+11+W
        if right: s.tail(e+8,right,b-5)
        return e
    def tail(s,a,r,y): 
        s.draw(s.path([(a,y+3),(a+10,y+3),(a+16,y-1),(r-22,y-1)],False),None,"cyd",1.2)
        for i in range(3): s.draw(s.sl(r-20+i*7,y-4,6,6,3),q("cy",1-.28*i))
    def vsep(s,x,y,h): s.draw(s._ln(x+5,y+3,x-4,y+h-3),None,lg(0,y,0,y+h,(0,"cy"),(1,q("cy",.15))),1.2)
    def div(s,a,b,y): m=(a+b)/2; s.draw(s.path([(a,y),(m-18,y),(m-12,y+3),(m+12,y+3),(m+18,y),(b,y)],False),None,"cyd",1.2); s.draw(s.sl(m-8,y-2.5,16,3,2),q("cy"))
    def button(s,x,y,w,h,t=None,st="",px=13):
        k=4 if w<30 else min(9,h*.33); P=s.sl(x+.7,y+.7,w-1.4,h-1.4,k); fg="text"
        if st=="main": s.glow(x+w/2,y+h/2,w*.68,h*1.2,"cy",.42); s.draw(P,lg(x,0,x+w,0,(0,"#7df3ff"),(.6,"#2fdcf2"),(1,"#6fb8ff")),"#dcfdff",1.1); fg="ink"
        elif st=="on": s.draw(P,lg(x,0,x+w,0,(0,"#8a1c5f"),(.5,"#54103a"),(1,"#3a0c33"))); s.neon(P,"mg",1.5); s.draw(s.sl(x+1.2,y+1.2,k+5,h-2.4,k),q("mg"))
        elif st=="dash": s.draw(P,q("#050b14",.75),"cy",1.1,[5,3])
        else: s.draw(P,lg(x,0,x+w,0,(0,"#17425a"),(.5,"#10263a"),(1,"#0c1828")),lg(x,0,x+w,0,(0,"cy"),(.4,"#2592a8"),(1,"#2592a8")),1.1)
        if st=="on": fg="#ffffff"
        if t: s.txt(x+w/2+(2 if st=="on" else 0),y+h/2+px*.36,t,px,600,fg,"c",fit=w-2*k,shadow=False)
    def arrow(s,x,y,w,h,d):                           # a ring with an open side and a chevron
        cx,cy=x+w/2,y+h/2; r=min(w,h)/2-.8; s.draw(s._c(cx,cy,r),"#0c2234","#2592a8",.9); e=-1 if d=="l" else 1; s.arc(cx,cy,r,(50 if e<0 else 230),(310 if e<0 else 490),"cy",1.3)
        s.draw(s.path([(cx-e*2,cy-4),(cx+e*2.6,cy),(cx-e*2,cy+4)],False),None,"num",2.2)
    def _c(s,x,y,r): P=QPainterPath(); P.addEllipse(QPointF(x,y),r,r); return P
    def cell(s,x,y,w,h,hot=False,front=False):
        if hot:
            P=s.path([(x+8,y+.7),(x+w-8,y+.7),(x+w-.7,y+h/2),(x+w-8,y+h-.7),(x+8,y+h-.7),(x+.7,y+h/2)]); s.draw(P,lg(0,y,0,y+h,(0,"#1b4f69"),(1,"#0c1f31"))); s.neon(P,"cy",1.3,.8); return
        P=s.path([(x+7,y+1),(x+w-7,y+1),(x+w-1,y+h/2),(x+w-7,y+h-1),(x+7,y+h-1),(x+1,y+h/2)]); s.draw(P,q("#040a13",.72)); c="cy" if front else "#2b9db4"
        for e in (0,1): 
            X=lambda v:x+v if not e else x+w-v
            g=s.path([(X(17),y+1),(X(7),y+1),(X(1),y+h/2),(X(7),y+h-1),(X(17),y+h-1)],False); s.neon(g,c,1.7) if front else s.draw(g,None,c,1.3)
    def you(s,x,y,w,h):
        c=x+w/2; s.draw(s._c(c,y+h/2,20),q("#1a0716",.9)); s.arc(c,y+h/2,20,25,155,"mg",2,1,True); s.arc(c,y+h/2,20,205,335,"mg",1.2,.7); s.glow(c,y+10,26,14,"mg",.4)
        for i in (0,5): s.poly([(c,y+1.5+i),(c+9,y+9+i),(c+9,y+12+i),(c,y+4.5+i),(c-9,y+12+i),(c-9,y+9+i)],q("mg",1 if i==0 else .6))
        s.txt(c,y+29.5,"Вы",13,700,"num","c")
    def bar(s,x,y,w,h,cur,mx,c,step=5):
        k=h*.6; P=s.sl(x+.6,y+.6,w-1.2,h-1.2,k); s.draw(P,"#030810"); b=q(c); f=cur/mx; X=lambda v:x+k+(w-k)*v
        s.p.save(); s.p.setClipPath(s.sl(x+2,y+2,w-4,h-4,k*.7)); s.draw(s.path([(x,y),(X(f),y),(X(f)-k,y+h),(x,y+h)]),lg(x,0,X(f),0,(0,b if not step else b.darker(175)),(1,b if not step else b.lighter(114))))
        if step:
            if mx<=60:
                for v in range(1,mx): s.draw(s._ln(X(v/mx),y,X(v/mx)-k,y+h),None,q("#030810",.5) if v<cur else q("cyd",.55),.7)     # every point
            for v in range(step,mx,step): s.draw(s._ln(X(v/mx),y,X(v/mx)-k,y+h),None,"#030810" if v<cur else q("cy",.8),2.4 if v<cur else 1.3)
        s.p.restore()
        if step: s.glow(X(f)-k/2,y+h/2,16,h,c,.8); s.draw(s._ln(X(f)+1,y-1,X(f)-k-1,y+h+1),None,"num",2)
        s.draw(P,None,lg(x,0,x+w,0,(0,"cy"),(1,"#2592a8")),1.1)
    def thin(s,x,y,w,h,f): s.draw(s.sl(x,y,w,h,3),"#02050a"); s.draw(s.sl(x,y,w*f,h,3),"hp"); s.draw(s._ln(x+w*f+1,y-1,x+w*f-3,y+h+1),None,"num",1.6)
    def status(s,x,y,w,h,t,good,px=13):
        c="good" if good else "bad"; k=h*.2; P=s.sl(x+.7,y+.7,w-1.4,h-1.4,k); s.draw(P,lg(x,0,x+w,0,(0,"#14583f" if good else "#6d1f26"),(1,"#0a2c20" if good else "#34101a"))); s.neon(P,c,1.2,.7)
        cx,cy=x+13.5,y+h/2; e=-1 if good else 1
        for o in (-2.2,2): s.draw(s.path([(cx-4.5,cy+o-e*2),(cx,cy+o+e*2),(cx+4.5,cy+o-e*2)],False),None,c,2)
        s.txt(x+21,y+h/2+px*.36,t,px,600,"num",fit=w-25,shadow=False)
    def tab(s,x,y,w,h,t,on):
        P=s.path([(x+7,y+.7),(x+w-7,y+.7),(x+w+1,y+h),(x-1,y+h)]); s.draw(P,lg(0,y,0,y+h,(0,"#7a1a55"),(1,"#2c0b24")) if on else lg(0,y,0,y+h,(0,"#12304a"),(1,"#0a1626")),None if on else "#2592a8",1)
        if on: s.neon(s.path([(x-1,y+h),(x+7,y+.7),(x+w-7,y+.7),(x+w+1,y+h)],False),"mg",1.6); s.rect(x-1,y+h-2.5,w+2,2.5,"mg")
        s.txt(x+w/2,y+18,t,13,700 if on else 400,"num" if on else "text","c",fit=w-10,shadow=False)
    def weapon(s,x,y,w,h,ic,t):
        P=s.path([(x+.7,y+h/2),(x+7,y+.7),(x+w-1,y+.7),(x+w-1,y+h*.55),(x+w-7,y+h-.7),(x+7,y+h-.7)]); s.draw(P,lg(x,0,x+w,0,(0,"#1c7f98"),(.3,"#14435c"),(1,"#0d1c30"))); s.neon(P,"cy",1.3)
        s.p.save(); s.p.setClipPath(P); s.draw(s.path([(x,y),(x+24,y),(x+18,y+h),(x,y+h)]),q("cy")); s.p.restore(); s.icon(ic,x+3.5,y+5,16,"ink"); s.txt(x+25,y+17.7,t,13,600,"num",fit=w-30,shadow=False)
    def portrait(s,x,y,w,h):
        cx,cy=x+w/2,y+h/2; r=20.5; s.draw(s._c(cx,cy,r),lg(0,y,0,y+h,(0,"#0d3146"),(1,"#050c16"))); s.p.save(); s.p.setClipPath(s._c(cx,cy,r-1))
        for g in ([(cx-6,cy-13),(cx+6,cy-13),(cx+8,cy-5),(cx+4.5,cy+3),(cx-4.5,cy+3),(cx-8,cy-5)],[(cx-5,cy+5),(cx+5,cy+5),(cx+15,cy+11),(cx+19,y+h),(cx-19,y+h),(cx-15,cy+11)]): s.poly(g,q("cy",.28),q("cy"),1.1)
        s.draw(s.path([(cx-6,cy-13),(cx,cy-5),(cx+6,cy-13)],False),None,q("cy",.7),.8); s.draw(s._ln(cx,cy-5,cx,cy+3),None,q("cy",.7),.8); s.rect(x,cy-6,w,1.4,"mg"); s.glow(cx,cy-6,26,6,"mg",.6); s.p.restore()
        s.arc(cx,cy,r,-50,70,"cy",2,1,True); s.arc(cx,cy,r,95,190,"cy",1.4); s.arc(cx,cy,r,205,290,"mg",2,1,True)
    def glass(s,x,y,w,h,orn=True):                    # the edge of a visor
        r=9 if h>30 else 7; m=x+w*.30
        P=QPainterPath(QPointF(x+r+3,y+.7)); P.lineTo(x+w-r-3,y+.7); P.quadTo(x+w+r+1,y+h/2,x+w-r-3,y+h-.7)
        if orn: P.lineTo(m+w*.4+5,y+h-.7); P.lineTo(m+w*.4,y+h-3.2); P.lineTo(m,y+h-3.2); P.lineTo(m-5,y+h-.7)
        P.lineTo(x+r+3,y+h-.7); P.quadTo(x-r-1,y+h/2,x+r+3,y+.7); P.closeSubpath()
        s.draw(P,lg(x,0,x+w,0,(0,q("#0a2636",.88)),(.5,q("#06101a",.77)),(1,q("#0a2636",.88)))); s.draw(P,None,q("#00161c",.7),3); s.draw(P,None,q("cy",.6),1)
        for e in (0,1):
            X=(lambda v:x+v) if not e else (lambda v:x+w-v)
            for o,ww in ((0,2.2),(4,.8)) if orn else ((0,1.8),):
                g=QPainterPath(QPointF(X(r+3+(12 if o==0 else 0)+o),y+(.8 if o==0 else 5))); g.lineTo(X(r+3+o),y+(.8 if o==0 else 5)) if o==0 else None; g.quadTo(X(-r-1+o),y+h/2,X(r+3+o),y+h-(.8 if o==0 else 5)); g.lineTo(X(r+15),y+h-.8) if o==0 else None
                s.neon(g,"cy",ww,.7) if o==0 else s.draw(g,None,q("cy",.8),ww)
        if orn:
            for i in range(int(w*.36/6)): s.rect(m+10+i*6,y+h-2.6,1.1,2.6 if i%5 else 4,"cy",.8)
    def jewel(s,cx,cy,t,free=True,rh=False):
        if rh or not free: super().jewel(cx,cy,t,free,rh)
        else:
            s.draw(s._c(cx,cy,9.3),"#12607a"); s.draw(s._c(cx,cy,9.3),None,q("cy",.6),.8); s.arc(cx,cy,12,-60,60,"cy",2,1,True); s.arc(cx,cy,12,120,240,"cy",2,1,True); s.txt(cx+.2,cy+4.6,t,13,700,"num","c",shadow=False)
    def key(s,x,y,w,h,t): s.draw(s.sl(x-2,y,w+4,h,4),q("cy")); s.txt(x+4,y+11.8,t,12,700,"ink",shadow=False)
if __name__=="__main__":
    S=float(sys.argv[1]); k=N2(914,525,S); main(k,f"out/neon_main{S:g}.png"); report(k); k=N2(1126,720,S); lite(k,f"out/neon_lite{S:g}.png"); report(k)
