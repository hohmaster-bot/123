import sys; from layout import *
import cv2
R=np.random.default_rng(11)
def noise(h,w,cx,cy,o=5,tile=False):
    a=np.zeros((h,w),np.float32); amp=1
    for i in range(o):
        a+=amp*cv2.resize(R.random((max(2,cy<<i),max(2,cx<<i)),np.float32),(w,h),interpolation=cv2.INTER_CUBIC); amp*=.55
    a-=a.min(); return a/a.max()
def qimg(rgb,S): 
    rgb=np.clip(rgb,0,255).astype(np.uint8).copy(); h,w=rgb.shape[:2]; im=QImage(rgb.tobytes(),w,h,w*3,QImage.Format_RGB888).copy(); im.setDevicePixelRatio(S); return im
def mixc(a,b,t): a=np.array(a,np.float32); b=np.array(b,np.float32); return a+(b-a)*t[...,None]
def wood(W,H,S):
    w,h=int(W*S),int(H*S); out=np.zeros((h,w,3),np.float32); ph=int(66*S); y0=0; i=0
    while y0<h:
        n=min(ph,h-y0); yy=np.linspace(0,1,ph,dtype=np.float32)[:n,None]; warp=noise(ph,w,4,2,4)[:n]
        rings=np.sin((yy*7+warp*5.5+i*1.7)*6.28)*.5+.5; fib=noise(ph,w,12,ph//3,2)[:n]
        t=.45*rings+.55*fib; c=mixc((38,21,12),(92,56,32),t)*(.82+.3*R.random()); e=np.minimum(yy*ph,ph-yy*ph)/S
        c*=np.clip(.25+e/2.2,.25,1)[...,None]; out[y0:y0+n]=c; y0+=ph; i+=1
    return qimg(out,S)
def paper(W,H,S):
    w,h=int(W*S),int(H*S); big=noise(h,w,5,4,5); fine=noise(h,w,w//5,h//5,2); fib=noise(h,w,w//40,h//3,2)
    c=mixc((236,219,178),(212,186,134),big**1.4); c*=(.955+.06*fine+.03*fib)[...,None]; return qimg(c,S)
C.update(text="#2b1a0c",num="#1a0e05",soft="#4a3218",inkc="#3d2410",ink="#fff4dc",cream="#fff1d2",red="#7f1510",wax="#a3241c",lapis="#1f3f66",leather="#55311a",
 hp="#a8261c",balance="#8c5614",spirit="#0d6b60",pool="#5b3c96",exp="#d0ac68",good="#1f5a38",bad="#7f1510",hi="#f6e3ab",gold="#cda95e",dim="#8c7038")
class A(K):
    menu="cream"; expc="text"; hotc="text"; hotn="num"; arr="inkc"
    def __init__(s,w,h,S):
        super().__init__(w,h,S); s.tfont="Marck Script"; s.shade=False; s.wood=wood(w,h,S); s.pap=paper(max(w,1366),800,S); s.n=0
    def back(s,W,H):
        s.p.drawImage(QPointF(0,0),s.wood); s.glow(520,120,760,420,"#ffb765",.20); s.p.fillRect(QRectF(0,0,W,3.5),lg(0,0,0,3.5,(0,"#1c0f07"),(1,"#6b4123"))); s.p.fillRect(QRectF(0,0,3.5,H),lg(0,0,3.5,0,(0,"#1c0f07"),(1,"#6b4123")))
        s.p.setPen(QPen(q("#d9b071",.75),1,Qt.DashLine)); s.p.drawLine(QPointF(5,5),QPointF(W,5)); s.p.drawLine(QPointF(5,5),QPointF(5,H))
    def over(s,W,H): pass
    def dot(s,x,y): s.gem(x,y,1.8,"gold")
    def torn(s,x,y,w,h):
        r=np.random.default_rng(100+s.n); s.n+=1; pts=[]
        def side(x0,y0,x1,y1,nx,ny):
            L=math.hypot(x1-x0,y1-y0); m=int(L/4.5); a=np.interp(np.arange(m),np.arange(0,m+8,8),r.normal(size=len(np.arange(0,m+8,8)))*1.0)+r.normal(size=m)*.45
            for j in r.integers(3,max(4,m-3),max(1,m//32)): a[j]+=2.0; a[j-1]+=.8
            a=np.clip(a+.4,-1.8,3.4)
            for j in range(m): f=j/m; pts.append((x0+(x1-x0)*f+nx*a[j],y0+(y1-y0)*f+ny*a[j]))
        side(x+2,y,x+w-2,y,0,1); side(x+w,y+2,x+w,y+h-2,-1,0); side(x+w-2,y+h,x+2,y+h,0,-1); side(x,y+h-2,x,y+2,1,0)
        P=QPainterPath(); P.addPolygon(QPolygonF([QPointF(*a) for a in pts])); P.closeSubpath(); return P
    def panel(s,x,y,w,h):
        P=s.torn(x,y,w,h); p=s.p
        p.save(); p.translate(0,1.6); 
        for ww,a in ((7,.10),(4.5,.16),(2,.3)): s.draw(P,None,q("#000000",a),ww)
        s.draw(P,q("#000000",.5)); p.restore()
        p.save(); p.setClipPath(P); p.drawImage(QPointF(0,0),s.pap)
        for ww,a in ((26,.07),(15,.10),(7,.18),(3,.32)): s.draw(P,None,q("#6b3a12",a),ww)
        p.restore(); s.draw(P,None,q("#4a270d",.75),.7)
    def crest(s,cx,y): pass
    def stroke(s,x0,x1,y,c="inkc",t=1.7,wob=.6):     # a line of a quill: thick in the middle, thin at the end
        n=24; r=np.random.default_rng(int(x0*7+y)); d=np.interp(np.arange(n),np.arange(0,n+6,6),r.normal(size=5)*wob*.6); up=[];dn=[]
        for i in range(n):
            f=i/(n-1); th=t*(.25+.75*math.sin(math.pi*min(1,f*.85+.12)))/2; X=x0+(x1-x0)*f; up.append((X,y+d[i]-th)); dn.append((X,y+d[i]+th))
        s.poly(up+dn[::-1],q(c))
    def title(s,x,b,t,px=16,right=None):
        P=px+(5 if px<17 or t=="КД" else 2); dark=getattr(s,"liteon",False)
        X,W0=s.txt(x,b,t[0],P,400,"red" if not dark else "hi",title=True); X,W=s.txt(x+W0-(1.2 if len(t)>2 else -1.5),b,t[1:],P,400,"text" if not dark else "hi",title=True)
        if not dark: s.log2=s.log[:]; s.bad2=s.bad[:]; s.txt(x+W0-(.85 if len(t)>2 else -1.85),b,t[1:],P,400,"text",title=True); s.log=s.log2; s.bad=s.bad2
        e=x+W0+W
        if right: s.tail(e+8,right,b-4)
        return e
    def tail(s,a,r,y):
        s.stroke(a+9,r,y); P=QPainterPath(QPointF(a+11,y)); P.cubicTo(a+3,y-1,a,y-7,a+4,y-6.5); P.cubicTo(a+8,y-6,a+5,y+1,a+1,y+2); s.draw(P,None,"inkc",1)
    def vsep(s,x,y,h): s.p.fillRect(QRectF(x,y+3,1,h-6),lg(0,y,0,y+h,(0,q("inkc",.15)),(.5,q("inkc",.9)),(1,q("inkc",.15))))
    def div(s,a,b,y): m=(a+b)/2; s.stroke(a,m-9,y+.5,t=1.3); s.stroke(b,m+9,y+.5,t=1.3); s.poly([(m,y-3),(m+4,y+.5),(m,y+4),(m-4,y+.5)],q("red"))
    def rr(s,x,y,w,h,r=5): P=QPainterPath(); P.addRoundedRect(QRectF(x,y,w,h),r,r); return P
    def hand(s,x,y,w,h,r,c="inkc",ww=1.25):          # ink outline drawn twice by hand
        s.draw(s.rr(x+.6,y+.6,w-1.2,h-1.2,r),None,c,ww); s.draw(s.rr(x+1.1,y+.9,w-1.6,h-2.2,r+1.5),None,q(c,.35),.7)
    def button(s,x,y,w,h,t=None,st="",px=13):
        P=s.rr(x+.6,y+.6,w-1.2,h-1.2,5); fg="text"
        if st=="main":
            s.draw(s.rr(x+.6,y+1.4,w-1.2,h-1.2,6),q("#2a0805",.55)); s.draw(P,lg(0,y,0,y+h,(0,"#c43a2e"),(.5,"#a3241c"),(1,"#7c1611")),"#5e0f0b",1.2); s.draw(s.rr(x+3,y+2.8,w-6,h-5.6,4),None,q("#ffb9a6",.5),.8); fg="cream"
        elif st=="on": 
            s.draw(P,lg(0,y,0,y+h,(0,"#2b5384"),(1,"#183454")),"#0e2138",1.2); s.draw(s.rr(x+2.6,y+2.6,w-5.2,h-5.2,3.5),None,"#e6c176",1); fg="cream"
            for e in ((x+2.6,),(x+w-2.6,)): s.poly([(e[0],y+h/2-3.6),(e[0]+3.6,y+h/2),(e[0],y+h/2+3.6),(e[0]-3.6,y+h/2)],q("#f0cf86"),q("#0e2138"),.7)
        elif st=="dash": s.draw(P,q("#fff3cf",.25)); s.draw(s.rr(x+1.5,y+1.5,w-3,h-3,4),None,"#7a3d14",1.4,[4,2.6])
        else: s.draw(s.rr(x+.6,y+1.5,w-1.2,h-1.2,5),q("#5a3513",.35)); s.draw(P,lg(0,y,0,y+h,(0,"#f8ebc6"),(1,"#d9ba80"))); s.hand(x,y,w,h,5)
        if t: s.txt(x+w/2,y+h/2+px*.36,t,px,600,fg,"c",fit=w-10)
    def arrow(s,x,y,w,h,d): s.draw(s.rr(x+.6,y+.6,w-1.2,h-1.2,4),lg(0,y,0,y+h,(0,"#f8ebc6"),(1,"#d9ba80")),"inkc",1); cx,cy=x+w/2,y+h/2; e=-1 if d=="l" else 1; s.poly([(cx-e*3,cy-4.5),(cx+e*4,cy),(cx-e*3,cy+4.5)],q("inkc"))
    def tri(s,cx,cy,r=4.5,c="inkc"): super().tri(cx,cy,r,c)
    def cell(s,x,y,w,h,hot=False,front=False):
        if hot: s.button(x,y,w,h); return
        s.p.fillRect(QRectF(x,y,w,h),q("#8a5a22",.13)); c="inkc"; P=QPainterPath(); P.addRect(QRectF(x+.5,y+.5,w-1,h-1)); s.draw(P,None,q("inkc",.95 if front else .72),1.5 if front else .9)
        if front: P=QPainterPath(); P.addRect(QRectF(x+3,y+3,w-6,h-6)); s.draw(P,None,q("red",.7),.7)
    def you(s,x,y,w,h):      # a small compass rose
        s.cell(x,y,w,h); c=x+w/2; r=math.pi/180
        for sx in (-1,1):
            s.poly([(c+sx*13,y+11),(c+sx*25,y+9.2),(c+sx*37,y+11),(c+sx*25,y+12.8)],q("inkc",.55))
        s.poly([(c,y+2.5),(c+8,y+18.5),(c,y+15)],q("#6e120e")); s.poly([(c,y+2.5),(c-8,y+18.5),(c,y+15)],q("#c23b2f")); s.txt(c,y+32,"Вы",13,700,"num","c")
    def bar(s,x,y,w,h,cur,mx,c,step=5):
        P=s.rr(x+.6,y+.6,w-1.2,h-1.2,3); s.draw(P,q("#fbf0d0") if not getattr(s,"liteon",0) else q("#0d0805")); f=(w-2)*min(1,cur/mx); b=q(c); s.p.save(); s.p.setClipPath(P)
        s.p.fillRect(QRectF(x+1,y,f,h),lg(0,y,0,y+h,(0,b.lighter(125) if step else b),(.5,b),(1,b.darker(125) if step else b)))
        if step:
            r=np.random.default_rng(int(y+cur))                                 # uneven pigment
            for i in range(int(f/7)): X=x+1+r.random()*f; s.p.fillRect(QRectF(X,y,1+r.random()*5,h),q("#ffffff" if i%2 else "#000000",.05))
            for v in range(step,mx,step): s.p.fillRect(QRectF(x+1+(w-2)*v/mx-.5,y,1.1,h),q("#fff1d2",.75) if v<cur else q("inkc",.8))
            s.p.fillRect(QRectF(x+f-.5,y,1.6,h),q("inkc"))
        s.p.restore(); s.hand(x,y,w,h,3)
    def sign(s,cx,cy,kd,r=5):
        c=q(kd); P=QPainterPath(); i="inkc"
        if kd=="hp": P.addEllipse(QPointF(cx,cy),r,r); s.draw(P,c,i,.9)
        elif kd=="balance": s.poly([(cx,cy-r),(cx+r,cy+r*.8),(cx-r,cy+r*.8)],c,q(i),.9)
        elif kd=="spirit": s.poly([(cx,cy-r),(cx+r,cy),(cx,cy+r),(cx-r,cy)],c,q(i),.9)
        else: s.poly([(cx,cy-r),(cx+r,cy),(cx,cy+r),(cx-r,cy)],q("#fbf0d0"),c,2)
    def status(s,x,y,w,h,t,good,px=13):
        a,b,e=("#2f7049","#1c4a2f","#0f2e1c") if good else ("#74304a","#4f1b32","#320d1e"); s.draw(s.rr(x+.6,y+.6,w-1.2,h-1.2,5),lg(0,y,0,y+h,(0,a),(1,b)),e,1.1)
        cx,cy=x+12,y+h/2; d=-1 if good else 1; s.poly([(cx-4.5,cy-d*3.5),(cx+4.5,cy-d*3.5),(cx,cy+d*4)],q("cream")); s.txt(x+21,y+h/2+px*.36,t,px,600,"cream",fit=w-25)
    def tab(s,x,y,w,h,t,on):   # ribbons: the chosen one is a red bookmark
        n=5; pts=[(x+.5,y+.5),(x+w-.5,y+.5),(x+w-.5,y+h),(x+w/2,y+h-n),(x+.5,y+h)] if on else [(x+.5,y+3),(x+w-.5,y+3),(x+w-.5,y+h-1),(x+.5,y+h-1)]
        s.poly(pts,lg(x,0,x+w,0,(0,"#7c1611"),(.15,"#a8281f"),(.85,"#a8281f"),(1,"#7c1611")) if on else lg(0,y,0,y+h,(0,"#efdcae"),(1,"#c9a566")),q("#5e0f0b" if on else "inkc"),1.1)
        if on:
            for X in (x+3.5,x+w-3.5): s.p.setPen(QPen(q("#ffd9a8",.8),.9,Qt.DashLine)); s.p.drawLine(QPointF(X,y+2),QPointF(X,y+h-4))
        s.txt(x+w/2,y+16.5 if on else y+18,t,13,700 if on else 400,"cream" if on else "text","c",fit=w-8)
    def tabline(s,a,b,y): s.stroke(a,b,y+.5,t=1.2)
    def weapon(s,x,y,w,h,ic,t):
        P=s.rr(x+.6,y+.6,w-1.2,h-1.2,5); s.draw(s.rr(x+.6,y+1.5,w-1.2,h-1.2,5),q("#2a1508",.45)); s.draw(P,lg(0,y,0,y+h,(0,"#754626"),(1,"#4a2914")),"#2c1608",1.2)
        s.p.save(); s.p.setClipPath(P); s.p.fillRect(QRectF(x,y,20,h),lg(0,y,0,y+h,(0,"#fdf2d2"),(1,"#dcbf86"))); s.p.fillRect(QRectF(x+20,y,1,h),q("#2c1608")); s.p.restore(); [s.draw(s._l(x+24,Y,x+w-5,Y),None,q("#e8bf80",.8),.9,[4,3]) for Y in (y+3.2,y+h-3.2)]; s.icon(ic,x+2,y+4.5,17,"#2b1a0c"); s.txt(x+25,y+17.7,t,13,600,"cream",fit=w-31)
    def portrait(s,x,y,w,h):
        P=s.rr(x+.6,y+.6,w-1.2,h-1.2,3); s.draw(P,lg(0,y,0,y+h,(0,"#f8ebc6"),(1,"#cfae72"))); s.p.save(); s.p.setClipPath(P); cx=x+w/2
        Q=QPainterPath(); Q.addEllipse(QPointF(cx,y+17),7.5,9); s.draw(Q,q("#8a5a2a",.45),"inkc",1.1); Q=QPainterPath(QPointF(cx-19,y+h+1)); Q.cubicTo(cx-17,y+31,cx-7,y+31,cx-5,y+26); Q.lineTo(cx+5,y+26); Q.cubicTo(cx+7,y+31,cx+17,y+31,cx+19,y+h+1); s.draw(Q,q("#8a5a2a",.45),"inkc",1.1)
        for i in range(7): s.draw(s._l(cx+3+i*2.2,y+34+i*.8,cx-3+i*2.2,y+h),None,q("inkc",.6),.7)
        s.p.restore(); s.hand(x,y,w,h,3,ww=1.5); X,Y=x+w-7,y+h-7
        r=np.random.default_rng(5); pts=[(X+(7.2+r.normal()*.5)*math.cos(a),Y+(7.2+r.normal()*.5)*math.sin(a)) for a in np.linspace(0,6.28,18,endpoint=False)]
        s.poly(pts,lg(X-6,Y-7,X+6,Y+7,(0,"#d24b3d"),(1,"#7c1611")),q("#4e0b08"),.8); P=QPainterPath(); P.addEllipse(QPointF(X,Y),4.6,4.6); s.draw(P,None,q("#4e0b08",.8),.9); s.poly([(X,Y-3),(X+2.4,Y+2),(X-2.4,Y+2)],None,q("#ffc2b0",.8),.8)
    def _l(s,a,b,c,d): P=QPainterPath(QPointF(a,b)); P.lineTo(c,d); return P
# «Лайт» of the skin: a spell, not paper
class M(A):
    liteon=True; arr="mag"; capbg="#17100b"
    def __init__(s,w,h,S): K.__init__(s,w,h,S); s.tfont="Marck Script"; s.shade=True; s.n=0
    def circ(s,x,y,r): P=QPainterPath(); P.addEllipse(QPointF(x,y),r,r); return P
    def lit(s,P,c="mag",w=1.1,a=1):
        for ww,al in ((8,.05),(5,.10),(2.8,.20)): s.draw(P,None,q(c,al*a),ww)
        s.draw(P,None,c,w)
    def rune(s,cx,cy,sz,seed,c,a,w=.9,rot=0):         # own invented signs: a staff and two or three twigs
        r=np.random.default_rng(seed); p=s.p; p.save(); p.translate(cx,cy); p.rotate(rot); P=QPainterPath(QPointF(0,-sz)); P.lineTo(0,sz)
        for _ in range(2+seed%2): y0=(r.integers(0,4)/3*2-1)*sz; d=r.choice([-1,1]); P.moveTo(0,y0); P.lineTo(d*sz*.8,y0+r.choice([-1,1])*sz*.6)
        if seed%3==0: P.addEllipse(QPointF(0,0),sz*.4,sz*.4)
        s.draw(P,None,q(c,a),w); p.restore()
    def wheel(s,cx,cy,r,a,seed=0):                     # a spell circle, seen faintly through the plate
        for k,w in ((1,1),(.93,.6),(.70,.8),(.36,.7)): s.draw(s.circ(cx,cy,r*k),None,q("mag",a),w)
        for t in (0,60):
            pts=[(cx+r*.70*math.cos(math.radians(t+90+i*120)),cy+r*.70*math.sin(math.radians(t+90+i*120))) for i in range(3)]; s.poly(pts,None,q("mag",a),.7)
        for i in range(20): A_=math.radians(i*18); s.rune(cx+r*.815*math.cos(A_),cy+r*.815*math.sin(A_),r*.075,seed+i,"mag",a*1.25,.9,i*18+90)
    def glass(s,x,y,w,h,orn=True):
        r=h/2 if h<34 else 11; P=s.rr(x+.5,y+.5,w-1,h-1,r); s.draw(P,lg(x,0,x+w,0,(0,q("#24120c",.88)),(.5,q("#170d10",.80)),(1,q("#24120c",.88))))
        s.p.save(); s.p.setClipPath(P)
        if orn: s.wheel(x+w-10,y+h/2,62,.17,3); s.wheel(x+10,y+h/2,62,.17,40); s.glow(x+w/2,y+h,w*.5,16,"mag",.16)
        s.p.restore(); s.draw(P,None,q("#1a0b05",.7),3); s.lit(P)
        if orn:
            s.draw(s.rr(x+3.5,y+3.5,w-7,h-7,8),None,q("mag",.30),.7)
            for X in (x+.5,x+w-.5): s.draw(s.circ(X,y+h/2,3.6),"#2a140c","mag",1.1); s.draw(s.circ(X,y+h/2,1.3),"#fff3d6")
    def button(s,x,y,w,h,t=None,st="",px=13):
        P=s.rr(x+.6,y+.6,w-1.2,h-1.2,h/2-.6)
        if st=="dash": s.draw(P,q("#1c0f0c",.85),"mag",1.1,[4,3])
        else: s.draw(P,lg(0,y,0,y+h,(0,"#6a2a1c"),(1,"#3a140f"))); s.lit(P,w=1.1,a=.7)
        if t: s.txt(x+w/2,y+h/2+px*.36,t,px,600,"text","c",fit=w-10)
    def cell(s,x,y,w,h,hot=False,front=False): s.button(x,y,w,h); s.draw(s.circ(x+.6,y+h/2,2),"#ffe9bd"); s.draw(s.circ(x+w-.6,y+h/2,2),"#ffe9bd")
    def arrow(s,x,y,w,h,d): s.draw(s.circ(x+w/2,y+h/2,w/2-.6),"#4a1b13","mag",1); cx,cy=x+w/2,y+h/2; e=-1 if d=="l" else 1; s.poly([(cx-e*2.6,cy-4),(cx+e*3.6,cy),(cx-e*2.6,cy+4)],q("#ffe9bd"))
    def bar(s,x,y,w,h,cur,mx,c,step=5):               # a thread of light with knots every 5 points
        P=s.rr(x+.6,y+.6,w-1.2,h-1.2,h/2-.6); s.draw(P,"#0c0605"); f=(w-3)*cur/mx; b=q(c); s.p.save(); s.p.setClipPath(P); s.p.fillRect(QRectF(x+1.5,y,f,h),lg(0,y,0,y+h,(0,b.darker(135)),(.45,b.lighter(116)),(1,b.darker(150))))
        for v in range(step,mx,step): s.p.fillRect(QRectF(x+1.5+(w-3)*v/mx-.6,y,1.3,h),q("#0c0605",.9) if v<cur else q("mag",.55))
        s.p.restore(); s.draw(P,None,q("mag",.85),1); s.glow(x+1+f,y+h/2,12,11,c,.7); s.draw(s.circ(x+1+f,y+h/2,3),"#fff6e0",b,1)
    def thin(s,x,y,w,h,f): s.draw(s.rr(x,y,w,h,2.5),"#0c0605"); s.draw(s.rr(x,y,w*f,h,2.5),"hp"); s.draw(s.circ(x+w*f,y+h/2,2.6),"#fff6e0")
    def status(s,x,y,w,h,t,good,px=13):
        c,b=("good","#173c26") if good else ("bad","#4d1720"); P=s.rr(x+.6,y+.6,w-1.2,h-1.2,h/2-.6); s.draw(P,b); s.lit(P,c,1.1,.8)
        cx,cy=x+13,y+h/2; d=-1 if good else 1; s.poly([(cx-4.5,cy-d*3.5),(cx+4.5,cy-d*3.5),(cx,cy+d*4)],q(c)); s.txt(x+21,y+h/2+px*.36,t,px,600,"num",fit=w-25)
    def jewel(s,cx,cy,t,free=True,rh=False):          # sigils: a circle = action, a star of two squares = reaction
        c="vio" if rh else "mag"
        if not free: s.draw(s.circ(cx,cy,11.4),q("#0f0807",.9),"#8a6a4c",1,[2.2,2.2]); s.txt(cx,cy+4.6,t,13,400,"soft","c"); return
        s.glow(cx,cy,19,19,c,.5)
        if rh:
            P=QPainterPath()
            for t0 in (0,45): 
                G=QPainterPath(); G.addPolygon(QPolygonF([QPointF(cx+13*math.cos(math.radians(t0+i*90)),cy+13*math.sin(math.radians(t0+i*90))) for i in range(4)])); G.closeSubpath(); P=P.united(G)
            s.draw(P,"#3f2063"); s.lit(P,c,1.4)
        else:
            s.draw(s.circ(cx,cy,11.4),"#7a3512"); s.lit(s.circ(cx,cy,11.4),c,1.3); s.draw(s.circ(cx,cy,8.4),"#5c260f",q("mag",.7),.7)
            for i in range(8): a=math.radians(i*45+22); s.draw(s._l(cx+8.6*math.cos(a),cy+8.6*math.sin(a),cx+11*math.cos(a),cy+11*math.sin(a)),None,q("#ffe9bd"),.9)
        s.txt(cx+.3,cy+4.5,t,12 if rh else 13,700,"num","c")
    def key(s,x,y,w,h,t): s.draw(s.rr(x,y,w,h,h/2),"mag"); s.txt(x+4,y+11.8,t,12,700,"#2a1206",shadow=False)
if __name__=="__main__":
    S=float(sys.argv[1]); base=dict(C); k=A(914,525,S); main(k,f"out/parch_main{S:g}.png"); report(k)
    C.update(text="#fbeed3",num="#ffffff",soft="#d8c3a0",mag="#ffc068",vio="#c79bff",hp="#dd4a37",balance="#d18c3e",spirit="#2bb3a0",pool="#9b7fe0",good="#8fe0a8",bad="#ff9d94",hi="#ffd79a"); k=M(1126,720,S); lite(k,f"out/parch_lite{S:g}.png"); report(k)
