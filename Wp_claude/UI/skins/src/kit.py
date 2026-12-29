# "Тёмное золото": painting kit (QPainter only, so everything here can be done by the program)
import json, math, os
os.environ["QT_QPA_PLATFORM"]="offscreen"
from PySide6.QtCore import QRectF, QPointF, Qt, QByteArray
from PySide6.QtGui import *
from PySide6.QtSvg import QSvgRenderer
import numpy as np
app=QGuiApplication([])
HERE=os.path.dirname(os.path.abspath(__file__))
for f in ("Inter-400","Inter-600","Inter-700","Philosopher-Bold","MarckScript-Regular","Tektur-600"): 
    i=QFontDatabase.addApplicationFont(f"{HERE}/f/{f}.ttf"); assert i>=0
WI=json.load(open(HERE+"/weapons.json"))["icons"]
C=dict(bg0="#0c1420",bg1="#05080e",sf0="#182742",sf1="#0c1627",cell0="#070d18",cell1="#0e1a2e",
 hi="#f6e3ab",gold="#cda95e",dim="#927540",line="#5c4b29",text="#f0e8d6",soft="#cfc4aa",
 b0="#2a4063",b1="#172741",on0="#80602a",on1="#46330f",ink="#1c1304",
 hp="#dc4a3f",balance="#cf8f4c",spirit="#25ada5",pool="#9a86d4",exp="#4f6590",good="#8fd9ac",bad="#f39a90",blue="#3f86e0")
def q(c,a=1.0):
    c=QColor(C.get(c,c) if isinstance(c,str) else c); c.setAlphaF(a*c.alphaF()); return c
def lg(x0,y0,x1,y1,*st):
    g=QLinearGradient(x0,y0,x1,y1)
    for t,c in st: g.setColorAt(t,c if isinstance(c,QColor) else q(c))
    return g
def lum(a):
    a=a/255.; a=np.where(a<=.03928,a/12.92,((a+.055)/1.055)**2.4); return a@np.array([.2126,.7152,.0722])
class K:
    def __init__(s,w,h,scale=2):
        s.s=scale; s.im=QImage(int(w*scale),int(h*scale),QImage.Format_ARGB32_Premultiplied); s.im.fill(Qt.black)
        s.p=QPainter(s.im); s.p.scale(scale,scale); s.p.setRenderHints(QPainter.Antialiasing|QPainter.TextAntialiasing|QPainter.SmoothPixmapTransform)
        s.log=[]; s.bad=[]; s.tfont='Philosopher'; s.shade=True; s.ox=s.oy=0
    # --- text with a measured contrast against the real pixels under it
    def font(s,px,w=400,title=False):
        f=QFont(s.tfont if title else "Inter"); f.setPixelSize(px); f.setWeight(QFont.Weight(w)); f.setHintingPreference(QFont.PreferNoHinting)
        if not title: f.setFeature(QFont.Tag("tnum"),1)
        return f
    def tw(s,t,px=13,w=400,title=False): return QFontMetricsF(s.font(px,w,title)).horizontalAdvance(t)
    def txt(s,x,base,t,px=13,w=400,c="text",al="l",title=False,fit=None,shadow=True):
        assert px>=12,t
        f=s.font(px,w,title); W=QFontMetricsF(f).horizontalAdvance(t)
        if fit and W>fit: s.bad.append(f"НЕ ВЛЕЗЛО {t!r} {W:.0f}>{fit:.0f}")
        X=x-(W if al=="r" else W/2 if al=="c" else 0)
        col=q(c); r=[int(v*s.s) for v in (X+s.ox,base-px*.72+s.oy,W,px*.74)]
        cr=s.im.copy(*r).convertToFormat(QImage.Format_RGB888)
        if cr.width() and cr.height():
            a=np.frombuffer(cr.constBits(),np.uint8).reshape(cr.height(),cr.bytesPerLine())[:,:cr.width()*3].reshape(-1,3)
            L=lum(a.astype(float)); l=lum(np.array([[col.red(),col.green(),col.blue()]],float))[0]
            k=np.where(L>l,(L+.05)/(l+.05),(l+.05)/(L+.05)); m=float(np.percentile(k,1)); s.log.append((round(m,2),t,px))
            if m<(3 if (px>=19 and w>=700) or px>=24 else 4.5): s.bad.append(f"КОНТРАСТ {t!r} {m:.2f}")
        p=s.p; path=QPainterPath(); path.addText(0,0,f,t) if False else None
        p.setFont(f)
        if shadow and s.shade and col.lightnessF()>.5: p.setPen(q("#000000",.55)); p.drawText(QPointF(X,base+1),t)
        p.setPen(col); p.drawText(QPointF(X,base),t); return X,W
    # --- shapes
    def rr(s,x,y,w,h,r=5): P=QPainterPath(); P.addRoundedRect(QRectF(x,y,w,h),r,r); return P
    def cut(s,x,y,w,h,c=5):
        P=QPainterPath(); pts=[(x+c,y),(x+w-c,y),(x+w,y+c),(x+w,y+h-c),(x+w-c,y+h),(x+c,y+h),(x,y+h-c),(x,y+c)]
        P.addPolygon(QPolygonF([QPointF(*a) for a in pts])); P.closeSubpath(); return P
    def notch(s,x,y,w,h,r=5):   # concave ("ticket") corners: the noble corner of the skin
        P=QPainterPath(QPointF(x+r,y)); P.lineTo(x+w-r,y); P.arcTo(QRectF(x+w-r,y-r,2*r,2*r),180,90); P.lineTo(x+w,y+h-r)
        P.arcTo(QRectF(x+w-r,y+h-r,2*r,2*r),90,90); P.lineTo(x+r,y+h); P.arcTo(QRectF(x-r,y+h-r,2*r,2*r),0,90); P.lineTo(x,y+r)
        P.arcTo(QRectF(x-r,y-r,2*r,2*r),270,90); P.closeSubpath(); return P
    def draw(s,P,fill=None,pen=None,w=1.0,dash=None):
        s.p.setBrush(QBrush(q(fill) if isinstance(fill,str) else fill) if fill is not None else Qt.NoBrush)
        if pen is None: s.p.setPen(Qt.NoPen)
        else:
            z=QPen(QBrush(pen) if not isinstance(pen,str) else QBrush(q(pen)),w); z.setJoinStyle(Qt.MiterJoin); z.setCapStyle(Qt.FlatCap)
            if dash: z.setDashPattern(dash)
            s.p.setPen(z)
        s.p.drawPath(P)
    def poly(s,pts,fill=None,pen=None,w=1.0):
        P=QPainterPath(); P.addPolygon(QPolygonF([QPointF(*a) for a in pts])); P.closeSubpath(); s.draw(P,fill,pen,w)
    def gem(s,cx,cy,r,c="hi"):  # small faceted diamond
        s.poly([(cx,cy-r),(cx+r,cy),(cx,cy+r),(cx-r,cy)],q(c),q("#3a2a0c"),.6)
        s.poly([(cx,cy-r*.8),(cx+r*.8,cy),(cx,cy)],q("#ffffff",.45)); s.poly([(cx,cy+r*.8),(cx-r*.8,cy),(cx,cy)],q("#000000",.28))
    def glow(s,cx,cy,rx,ry,c,a):
        p=s.p; p.save(); p.translate(cx,cy); p.scale(rx,ry); g=QRadialGradient(0,0,1)
        for t,k in ((0,1),(.35,.6),(.7,.16),(1,0)): g.setColorAt(t,q(c,a*k))
        p.fillRect(QRectF(-1,-1,2,2),g); p.restore()
    def rule(s,x0,x1,y,c="gold",a=1.0,both=False,w=1):
        st=((0,q(c,0)),(.5,q(c,a)),(1,q(c,0))) if both else ((0,q(c,a)),(1,q(c,0)))
        s.p.fillRect(QRectF(x0,y,x1-x0,w),lg(x0,0,x1,0,*st))
    def panel(s,x,y,w,h,orn=True,tex=None):
        r=5; P=s.notch(x+.5,y+.5,w-1,h-1,r)
        s.draw(s.notch(x-.5,y+.5,w+1,h+1,r),None,q("#000000",.55),2)           # shadow in the gap
        s.draw(P,lg(0,y,0,y+h,(0,"sf0"),(min(.5,70/h),"#122039"),(1,"sf1")))
        s.p.save(); s.p.setClipPath(P)
        s.glow(x+w/2,y,w*.6,min(h,90),"#5b84c4",.20)
        if tex: s.p.setOpacity(.5); s.p.fillRect(QRectF(x,y,w,h),QBrush(tex)); s.p.setOpacity(1)
        s.p.restore()
        s.draw(P,None,lg(x,y,x,y+h,(0,"gold"),(.5,"dim"),(1,"#6f5930")),1)
        s.draw(s.notch(x+3.5,y+3.5,w-7,h-7,4),None,q("gold",.17),1)
        if orn:
            L=min(30,h*.4)                                                      # bright strokes that fade from the corner
            for sx,sy,ex,ey in ((x,y,1,1),(x+w,y,-1,1),(x,y+h,1,-1),(x+w,y+h,-1,-1)):
                a,b=sx+ex*r,sx+ex*(r+L)
                for off,al in ((0,1),):
                    s.p.fillRect(QRectF(min(a,b),sy+(0 if ey>0 else -1.6),L,1.6),lg(a,0,b,0,(0,"hi"),(1,q("hi",0))))
                    a2,b2=sy+ey*r,sy+ey*(r+L)
                    s.p.fillRect(QRectF(sx+(0 if ex>0 else -1.6),min(a2,b2),1.6,L),lg(0,a2,0,b2,(0,"hi"),(1,q("hi",0))))
                s.gem(sx+ex*1.2,sy+ey*1.2,2.9)
    def crest(s,cx,y,L=54):   # ornament in the middle of the upper edge of a large block
        for e in (-1,1): s.poly([(cx+e*5,y-1.1),(cx+e*L,y+.5),(cx+e*5,y+2.1)],lg(cx+e*5,0,cx+e*L,0,(0,"hi"),(1,"dim")))
        s.gem(cx,y+.5,3.4)
    def title(s,x,base,t,px=16,right=None):
        X,W=s.txt(x,base,t,px,700,"hi",title=True)
        if right: s.gem(x+W+10,base-5,2.2,"gold"); s.rule(x+W+15,right,base-5.5,"gold",.75)
        return x+W
    def button(s,x,y,w,h,t=None,st="",px=13,al="c",sign=True):
        c=5 if h>=24 else 4; P=s.cut(x+.5,y+.5,w-1,h-1,c); fg="text"; wt=600
        if st=="main":
            s.glow(x+w/2,y+h/2,w*.62,h*.95,"#e9b95a",.22)
            s.draw(P,lg(0,y,0,y+h,(0,"#fbeec2"),(.48,"#dcb869"),(.52,"#cfa655"),(1,"#b58a3c")),"#fff2c6",1); fg="ink"
            s.draw(s.cut(x+2.5,y+2.5,w-5,h-5,c-1.2),None,q("#5a3f10",.55),1)
        elif st=="on":
            s.glow(x+w/2,y+h/2,w*.6,h*.95,"#e9b95a",.16)
            s.draw(P,lg(0,y,0,y+h,(0,"on0"),(1,"on1")),"hi",1.3); fg="#fff6dc"
            if sign: s.poly([(x+w/2-6,y),(x+w/2+6,y),(x+w/2,y+5)],q("hi"))
            wt=700
        elif st=="dash": s.draw(P,q("#0a1322",.5),"gold",1,[4,3])
        else:
            s.draw(P,lg(0,y,0,y+h,(0,"b0"),(1,"b1")),"dim",1)
            s.p.fillRect(QRectF(x+c+1,y+1.2,w-2*c-2,1),q("#cfe0ff",.22))
        if t: s.txt(x+w/2 if al=="c" else x+9,y+h/2+px*.36,t,px,wt,fg,al,fit=w-10,shadow=st!="main")
    def arrow(s,x,y,w,h,d):
        s.draw(s.cut(x+.5,y+.5,w-1,h-1,3),lg(0,y,0,y+h,(0,"b0"),(1,"b1")),"dim",1)
        cx,cy=x+w/2,y+h/2; e=-1 if d=="l" else 1; s.poly([(cx-e*3,cy-4.5),(cx+e*4,cy),(cx-e*3,cy+4.5)],q("hi"))
    def tri(s,cx,cy,r=4.5,c="hi"): s.poly([(cx-r,cy-r*.6),(cx+r,cy-r*.6),(cx,cy+r*.75)],q(c))
    def cell(s,x,y,w,h,hot=False,front=False):
        P=s.cut(x+.5,y+.5,w-1,h-1,5) if hot else QPainterPath()
        if not hot: P.addRect(QRectF(x+.5,y+.5,w-1,h-1))
        if hot: s.draw(P,lg(0,y,0,y+h,(0,"b0"),(1,"b1")),"gold",1.2); s.p.fillRect(QRectF(x+6,y+1.4,w-12,1),q("#cfe0ff",.22))
        else:
            s.draw(P,lg(0,y,0,y+h,(0,"cell0"),(1,"cell1")),"gold" if front else "dim",1)
    def bar(s,x,y,w,h,cur,mx,c,step=5,cap=True):
        words=(step==0)
        s.draw(s.cut(x+.5,y+.5,w-1,h-1,3),lg(0,y,0,y+h,(0,"#02040a"),(1,"#0c1422")))
        P=s.cut(x+1.5,y+1.5,w-3,h-3,2.4); f=(w-3)*min(1,cur/mx); b=q(c)
        s.p.save(); s.p.setClipPath(P)
        s.p.fillRect(QRectF(x+1.5,y,f,h),lg(0,y,0,y+h,(0,b if words else b.lighter(128)),(.45,b),(1,b.darker(165))))
        s.p.fillRect(QRectF(x+1.5,y+2,f,(h-3)*.3),q("#ffffff",.06 if words else .30))
        if f<w-4 and not words: s.p.fillRect(QRectF(x+f-.5,y,2,h),q("#fff1d0",.9)); s.p.fillRect(QRectF(x+f-10,y,10,h),lg(x+f-10,0,x+f,0,(0,q("#fff",0)),(1,q("#ffffff",.28))))
        if step:
            for v in range(step,mx,step):
                X=round((x+1.5+(w-3)*v/mx)*2)/2; s.p.fillRect(QRectF(X,y+1,1,h-2),q("#000000",.62) if v<cur else q("dim",.75))
        s.p.restore(); s.draw(s.cut(x+.5,y+.5,w-1,h-1,3),None,lg(0,y,0,y+h,(0,"hi"),(.5,"gold"),(1,"dim")),1)
    def sign(s,cx,cy,k,r=5):
        if k=="hp": g=QRadialGradient(cx-1.5,cy-1.5,r*1.2); g.setColorAt(0,q("#ff9c8f")); g.setColorAt(1,q("#b22c22")); P=QPainterPath(); P.addEllipse(QPointF(cx,cy),r,r); s.draw(P,g,"hi",.8)
        elif k=="balance": s.poly([(cx,cy-r),(cx+r,cy+r*.8),(cx-r,cy+r*.8)],lg(0,cy-r,0,cy+r,(0,"#f0bf82"),(1,"#a2652a")),"hi",.8)
        elif k=="spirit": s.poly([(cx,cy-r),(cx+r,cy),(cx,cy+r),(cx-r,cy)],lg(0,cy-r,0,cy+r,(0,"#6fe6dc"),(1,"#13766f")),"hi",.8)
        elif k=="pool": s.poly([(cx,cy-r),(cx+r,cy),(cx,cy+r),(cx-r,cy)],q("#1b1730"),q("pool").lighter(125),1.8)
        elif k=="comfort": P=QPainterPath(); P.addEllipse(QPointF(cx,cy),r-.8,r-.8); s.draw(P,None,"#f0954a",1.8)
    def icon(s,name,x,y,sz,c):
        svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><path fill="{QColor(C.get(c,c)).name()}" d="{WI[name]["path"]}"/></svg>'
        QSvgRenderer(QByteArray(svg.encode())).render(s.p,QRectF(x,y,sz,sz))
    def status(s,x,y,w,h,t,good,px=13):
        a,b,c=("#2c6a50","#17402f","good") if good else ("#84332d","#4c1b1a","bad")
        s.draw(s.cut(x+.5,y+.5,w-1,h-1,5),lg(0,y,0,y+h,(0,a),(1,b)),c,1)
        cx,cy=x+11,y+h/2; e=-1 if good else 1; s.poly([(cx-4.5,cy-e*3.5),(cx+4.5,cy-e*3.5),(cx,cy+e*4)],q(c))
        s.txt(x+20,y+h/2+px*.36,t,px,600,"text",fit=w-25)
    def save(s,f): s.p.end(); s.im.save(f)
def texture():
    # quiet woven damask, made by formula: seamless 128 x 128, transparent gold and black
    n=256; y,x=np.mgrid[0:n,0:n]/n*2*np.pi
    d=np.cos(4*x)*np.cos(4*y); ring=np.exp(-((d-.28)/.10)**2)+.8*np.exp(-((d+.45)/.08)**2)
    rng=np.random.default_rng(3); no=rng.normal(size=(n,n)); no=(no+np.roll(no,1,1)+np.roll(no,2,1)+np.roll(no,3,1))/2
    a=np.zeros((n,n,4),np.uint8); g=ring*13+np.clip(no,0,3)*3.2; k=np.clip(-no,0,3)*9
    a[...,0]=np.where(g>k,96,0); a[...,1]=np.where(g>k,168,0); a[...,2]=np.where(g>k,205,0); a[...,3]=np.clip(np.maximum(g,k),0,60)  # BGRA
    im=QImage(a.tobytes(),n,n,n*4,QImage.Format_ARGB32).copy(); im.setDevicePixelRatio(2); return im
