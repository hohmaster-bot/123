import sys; from layout import *
C.update(num="#ffffff",cy="#f6e3ab",mana="#3f86e0")
class G(K):
    menu="text"; expc="num"; hotc="text"; hotn="num"; arr="hi"; capbg="#0b111b"
    def __init__(s,*a): super().__init__(*a); s.tex=texture()
    def path(s,pts,close=True): P=QPainterPath(); P.addPolygon(QPolygonF([QPointF(*a) for a in pts])); (P.closeSubpath() if close else None); return P
    def circ(s,x,y,r): P=QPainterPath(); P.addEllipse(QPointF(x,y),r,r); return P
    def facet(s,x,y,w,h,k=None): k=min(10,h*.34) if k is None else k; return s.path([(x+k,y),(x+w-k,y),(x+w,y+h/2),(x+w-k,y+h),(x+k,y+h),(x,y+h/2)])
    def rim(s,y,h): return lg(0,y,0,y+h,(0,"hi"),(.5,"gold"),(1,"dim"))
    def back(s,W,H):
        p=s.p; p.fillRect(QRectF(0,0,W,H),lg(0,0,0,698,(0,"bg0"),(1,"bg1"))); s.glow(683,0,760,330,"#2f4f86",.38); p.fillRect(QRectF(0,0,W,H),QBrush(s.tex))
        p.fillRect(QRectF(0,0,W,3),lg(0,0,0,3,(0,"#5f4a20"),(.5,"hi"),(1,"#7a6030"))); p.fillRect(QRectF(0,0,3,H),lg(0,0,3,0,(0,"#5f4a20"),(.5,"hi"),(1,"#7a6030"))); s.gem(3,3,5); s.rule(14,W,36.5,"gold",.5)
    def over(s,W,H): pass
    def dot(s,x,y): s.gem(x,y,1.7,"dim")
    def dial(s,cx,cy,r,a):                            # an astrolabe engraved in the plate
        for k,w in ((1,1.4),(.93,.7),(.72,1),(.40,1)): s.draw(s.circ(cx,cy,r*k),None,q("gold",a),w)
        for i in range(48): b=math.radians(i*7.5); L=.86 if i%4==0 else .895; s.draw(s.path([(cx+r*L*math.cos(b),cy+r*L*math.sin(b)),(cx+r*.93*math.cos(b),cy+r*.93*math.sin(b))],False),None,q("gold",a),1.1)
        for i in range(8):
            b=math.radians(i*45); R_=r*(.72 if i%2==0 else .56); c=b+math.pi/2
            s.poly([(cx+R_*math.cos(b),cy+R_*math.sin(b)),(cx+r*.07*math.cos(c),cy+r*.07*math.sin(c)),(cx-r*.07*math.cos(c),cy-r*.07*math.sin(c))],q("gold",a*.45),q("gold",a),.7)
    def panel(s,x,y,w,h):
        super().panel(x,y,w,h,tex=s.tex); s.p.save(); s.p.setClipPath(s.notch(x+4,y+4,w-8,h-8,4))
        if w==317 and x<400: s.p.setClipRect(QRectF(x,y+27,w,h),Qt.IntersectClip); s.dial(x+158.5,y+89.5,126,.45)
        elif w==642 and h==212: s.dial(x+w-60,y+h-40,96,.24)
        elif h==534: s.dial(x+w/2,y+h-60,104,.22 if w<300 else .13)
        s.p.restore()
    def tail(s,a,r,y): s.gem(a+3,y,2.2,"gold"); s.rule(a+8,r,y-.5,"gold",.75)
    def vsep(s,x,y,h): s.p.fillRect(QRectF(x,y,1,h),lg(0,y,0,y+h,(0,q("gold",0)),(.5,"gold"),(1,q("gold",0)))); s.gem(x+.5,y+h/2,1.8,"gold")
    def div(s,a,b,y): s.rule(a,b,y,"gold",.8,both=True); s.gem((a+b)/2,y+.5,2.6,"gold")
    def title(s,x,b,t,px=16,right=None):
        _,W=s.txt(x,b,t,px,700,"hi",title=True)
        if right: s.tail(x+W+7,right,b-5)
        return x+W
    def button(s,x,y,w,h,t=None,st="",px=13):
        P=s.facet(x+.6,y+.6,w-1.2,h-1.2); k=min(10,h*.34); fg="text"
        if st=="main": s.glow(x+w/2,y+h/2,w*.62,h,"#e9b95a",.26); s.draw(P,lg(0,y,0,y+h,(0,"#fbeec2"),(.48,"#dcb869"),(.52,"#cfa655"),(1,"#b58a3c")),"#fff2c6",1); fg="ink"
        elif st=="on": s.glow(x+w/2,y+h/2,w*.6,h,"#e9b95a",.22); s.draw(P,lg(0,y,0,y+h,(0,"on0"),(1,"on1")),"hi",1.4); fg="#fff6dc"
        elif st=="dash": s.draw(P,q("#0a1322",.5),"gold",1.1,[4,3])
        else: s.draw(P,lg(0,y,0,y+h,(0,"b0"),(1,"b1")),s.rim(y,h) if h>30 else "dim",1.1)
        if st in("","on","main"):                     # facets of the stone at both ends
            for e in (0,1):
                X=(lambda v:x+v) if not e else (lambda v:x+w-v); s.poly([(X(.8),y+h/2),(X(k),y+1),(X(k*1.5),y+h/2)],q("#ffffff",.20 if st!="main" else .35)); s.poly([(X(.8),y+h/2),(X(k),y+h-1),(X(k*1.5),y+h/2)],q("#000000",.22))
            s.p.fillRect(QRectF(x+k+1,y+1.3,w-2*k-2,1),q("#ffffff",.25))
        if st=="on" and w>30: s.gem(x+1.5,y+h/2,2.8); s.gem(x+w-1.5,y+h/2,2.8)
        if t: s.txt(x+w/2,y+h/2+px*.36,t,px,700 if st=="on" else 600,fg,"c",fit=w-14,shadow=st!="main")
    def arrow(s,x,y,w,h,d): cx,cy=x+w/2,y+h/2; r=min(w,h)/2-.6; s.draw(s.circ(cx,cy,r),lg(0,y,0,y+h,(0,"b0"),(1,"b1")),s.rim(y,h),1.2); e=-1 if d=="l" else 1; s.poly([(cx-e*2.6,cy-4.2),(cx+e*4,cy),(cx-e*2.6,cy+4.2),(cx-e*1,cy)],q("hi"))
    def cell(s,x,y,w,h,hot=False,front=False):
        if hot: s.glow(x+w/2,y+h/2,w*.6,h*.7,"#5b84c4",.35); s.button(x,y,w,h); s.draw(s.facet(x+.6,y+.6,w-1.2,h-1.2),None,"gold",1.3); s.gem(x+1.5,y+h/2,2.4); s.gem(x+w-1.5,y+h/2,2.4); return
        P=s.notch(x+.5,y+.5,w-1,h-1,7); s.draw(P,lg(0,y,0,y+h,(0,q("cell0",.93)),(1,q("cell1",.93))),"hi" if front else "dim",1.4 if front else 1)
        for a,b in ((x+2,y+2),(x+w-2,y+2),(x+2,y+h-2),(x+w-2,y+h-2)): s.gem(a,b,1.7 if not front else 2.3,"gold")
    def you(s,x,y,w,h): c=x+w/2; m=y+h/2; s.glow(c,m,38,32,"#e9b95a",.45); s.draw(s.circ(c,m,20),lg(0,y,0,y+h,(0,"#20355a"),(1,"#070d18")),s.rim(y,h),1.8); s.draw(s.circ(c,m,17),None,q("gold",.6),.7); [s.gem(c+e*20,m,2.6) for e in(-1,1)]; s.poly([(c,y+2),(c+8,y+16.5),(c,y+13)],q("#b98a3a")); s.poly([(c,y+2),(c-8,y+16.5),(c,y+13)],q("#fff3cc")); s.txt(c,y+29.5,"Вы",13,700,"hi","c")
    def bar(s,x,y,w,h,cur,mx,c,step=5):
        words=step==0; P=s.facet(x+.6,y+.6,w-1.2,h-1.2,h*.45); s.draw(P,lg(0,y,0,y+h,(0,"#02040a"),(1,"#0c1422"))); f=(w-3)*min(1,cur/mx); b=q(c); s.p.save(); s.p.setClipPath(P)
        s.p.fillRect(QRectF(x+1.5,y,f,h),lg(0,y,0,y+h,(0,b if words else b.lighter(130)),(.45,b),(.52,b.darker(112)),(1,b.darker(165)))); s.p.fillRect(QRectF(x+1.5,y+2,f,h*.24),q("#ffffff",.06 if words else .30))
        for v in (range(step,mx,step) if step else ()): X=x+1.5+(w-3)*v/mx; s.p.fillRect(QRectF(X-.5,y,1.1,h),q("#000000",.65) if v<cur else q("dim",.9))
        s.p.restore(); s.draw(P,None,s.rim(y,h),1.1)
        if step: s.glow(x+1.5+f,y+h/2,13,11,c,.6); s.poly([(x+1.5+f,y-1.5),(x+4.8+f,y+h/2),(x+1.5+f,y+h+1.5),(x-1.8+f,y+h/2)],q("#fff3cc"),q("#3a2a0c"),.6)
    def thin(s,x,y,w,h,f): s.p.fillRect(QRectF(x,y,w,h),q("#02040a")); s.p.fillRect(QRectF(x,y,w*f,h),lg(0,y,0,y+h,(0,q("hp").lighter(125)),(1,q("hp").darker(140)))); s.gem(x+w*f,y+h/2,3,"hi")
    def sign(s,cx,cy,kd,r=5):
        if kd=="mana": s.draw(s.path([(cx-4.4,cy-4.4),(cx+4.4,cy-4.4),(cx+4.4,cy+4.4),(cx-4.4,cy+4.4)]),lg(0,cy-5,0,cy+5,(0,"#8fc0ff"),(1,"#1f55a8")),"hi",.8)
        else: super().sign(cx,cy,kd,r)
    def status(s,x,y,w,h,t,good,px=13):
        a,b,c=("#2c6a50","#17402f","good") if good else ("#84332d","#4c1b1a","bad"); s.draw(s.facet(x+.6,y+.6,w-1.2,h-1.2,h*.26),lg(0,y,0,y+h,(0,a),(1,b)),c,1.1); cx,cy=x+13,y+h/2; e=-1 if good else 1; s.poly([(cx-4.5,cy-e*3.5),(cx+4.5,cy-e*3.5),(cx,cy+e*4)],q(c)); s.txt(x+21,y+h/2+px*.36,t,px,600,"text",fit=w-25)
    def tab(s,x,y,w,h,t,on):
        P=QPainterPath(QPointF(x+.6,y+h)); P.lineTo(x+.6,y+9); P.arcTo(QRectF(x-7.4,y+.6-7.4,16,16),270,90) if False else P.lineTo(x+8,y+.6); P.lineTo(x+w/2-8,y+.6); P.lineTo(x+w/2,y-1.6 if on else y+.6); P.lineTo(x+w/2+8,y+.6); P.lineTo(x+w-8,y+.6); P.lineTo(x+w-.6,y+9); P.lineTo(x+w-.6,y+h)
        s.draw(P,lg(0,y,0,y+h,(0,"on0"),(1,"on1")) if on else lg(0,y,0,y+h,(0,"#1a2a45"),(1,"#101b2e")),"hi" if on else "dim",1.3 if on else 1); s.txt(x+w/2,y+18,t,13,700 if on else 400,"#fff6dc" if on else "text","c",fit=w-8)
        if on: s.p.fillRect(QRectF(x,y+h-1.8,w,2.4),q("hi")); s.gem(x+w/2,y,2.6)
    def tabline(s,a,b,y): s.rule(a,b,y,"gold",.8)
    def weapon(s,x,y,w,h,ic,t):
        P=s.facet(x+.6,y+.6,w-1.2,h-1.2); s.draw(P,lg(0,y,0,y+h,(0,"#304a74"),(1,"#182a49")),"hi",1.2); s.draw(s.circ(x+13,y+h/2,11.4),lg(0,y,0,y+h,(0,"#fbeec2"),(.5,"#d8b365"),(1,"#ad8237")),"#3a2a0c",.8); s.icon(ic,x+5.2,y+5.2,15.6,"ink"); s.txt(x+27,y+17.7,t,13,600,"num",fit=w-30)
    def portrait(s,x,y,w,h):
        cx,cy=x+w/2,y+h/2; s.glow(cx,cy,30,30,"#e9b95a",.3); s.draw(s.circ(cx,cy,20.5),lg(0,y,0,y+h,(0,"#2c4570"),(1,"#080f1b"))); s.p.save(); s.p.setClipPath(s.circ(cx,cy,20)); s.draw(s.circ(cx,cy-4,7),lg(0,y,0,y+h,(0,"hi"),(1,"#7a5c28"))); Q=QPainterPath(); Q.addEllipse(QPointF(cx,cy+18),15,13); s.draw(Q,lg(0,y,0,y+h,(0,"gold"),(1,"#4d3b19"))); s.p.restore(); s.draw(s.circ(cx,cy,20.5),None,s.rim(y,h),2); [s.gem(cx+20.5*a,cy+20.5*b,2.8) for a,b in((1,0),(-1,0),(0,1),(0,-1))]
class GL(G):
    def button(s,x,y,w,h,t=None,st="",px=13):
        if st=="dash": s.draw(s.facet(x+.6,y+.6,w-1.2,h-1.2),q("#0a1322",.88))
        super().button(x,y,w,h,t,st,px)
    #                                        # «Лайт»: dark glass drawn out like a jewel to the middle of the screen
    savec="ink"; savel=9; saver=105
    def shape(s,x,y,w,h,left,t=4.5):
        e=lambda v:x+v if left else x+w-v; P=QPainterPath(QPointF(e(0),y+h/2)); P.lineTo(e(6),y+7); P.quadTo(e(12),y+7,e(12),y); P.lineTo(e(w-13),y+t); P.lineTo(e(w),y+h/2); P.lineTo(e(w-13),y+h-t); P.lineTo(e(12),y+h); P.quadTo(e(12),y+h-7,e(6),y+h-7); P.closeSubpath(); return P
    def chain(s,x,y0,y1):
        s.draw(s.path([(x,y0),(x,y1)],False),None,lg(0,y0,0,y1,(0,"hi"),(.5,"dim"),(1,"hi")),1.2); s.sapph(x,y0,3.6); s.sapph(x,y1,3.6); s.gem(x,(y0+y1)/2,2.4)
    def sapph(s,x,y,r): s.glow(x,y,r*3,r*3,"#4fa0ff",.6); s.poly([(x,y-r),(x+r,y),(x,y+r),(x-r,y)],lg(0,y-r,0,y+r,(0,"#a9d2ff"),(1,"#1c55b0")),q("hi"),.9)
    def glass(s,x,y,w,h,orn=True):
        left=x<400; e=lambda v:x+v if left else x+w-v
        if not orn: P=s.facet(x+.5,y+.5,w-1,h-1,6); s.draw(P,lg(0,y,0,y+h,(0,q("#15263f",.90)),(1,q("#060b14",.86)))); s.draw(P,None,q("#000000",.5),2.6); s.draw(P,None,s.rim(y,h),1); return
        P=s.shape(x,y,w,h,left); s.draw(P,lg(e(0),0,e(w),0,(0,q("#142744",.90)),(.5,q("#0a1220",.82)),(1,q("#142744",.88)))); s.p.save(); s.p.setClipPath(P); s.glow(e(0),y+h/2,150,60,"#4f86d8",.16); s.p.restore(); s.draw(P,None,q("#000000",.5),3.4)
        for ww,a in ((6,.07),(3.4,.14)): s.draw(P,None,q("hi",a),ww)
        s.draw(P,None,lg(e(0),0,e(w),0,(0,"hi"),(.35,"gold"),(.75,"dim"),(1,"hi")),1.4)
        for Y,d in ((y+4,.5),(y+h-4,-.5)): s.draw(s.path([(e(22),Y),(e(w*.55),Y+d*4*.55)],False),None,lg(e(22),0,e(w*.55),0,(0,"gold"),(1,q("gold",0))),.8)
        s.sapph(e(0),y+h/2,4.6); s.gem(e(w),y+h/2,3); s.gem(e(12),y,2.6); s.gem(e(12),y+h,2.6)
        if w>600: s.chain(4,y+52,y+106)
        elif y>60: s.chain(4,y-12,y+h-8)
    def cell(s,x,y,w,h,hot=False,front=False):
        super().button(x,y,w,h); c=s.path([(x+w-33,y+1),(x+w-9,y+1),(x+w-1,y+h/2),(x+w-9,y+h-1),(x+w-33,y+h-1),(x+w-39,y+h/2)]); s.glow(x+w-19,y+h/2,30,20,"#e9b95a",.4); s.draw(c,lg(0,y,0,y+h,(0,"#fbeec2"),(.5,"#dcb869"),(1,"#bb9142")),"#fff2c6",.9); s.draw(s.facet(x+.6,y+.6,w-1.2,h-1.2),None,"gold",1.1)
    def jewel(s,cx,cy,t,free=True,rhomb=False):
        if rhomb: o=[(cx,cy-13),(cx+13,cy),(cx,cy+13),(cx-13,cy)]; i=[(cx,cy-10.5),(cx+10.5,cy),(cx,cy+10.5),(cx-10.5,cy)]; sh=[.55,.05,-.45,-.1]; A,B="#8a3fd0","#4a1a86"
        else: o=[(cx+12.4*math.cos(math.radians(22.5+j*45)),cy+12.4*math.sin(math.radians(22.5+j*45))) for j in range(8)]; i=[(cx+8.8*math.cos(math.radians(22.5+j*45)),cy+8.8*math.sin(math.radians(22.5+j*45))) for j in range(8)]; sh=[-.45,-.5,-.25,.1,.5,.65,.3,-.1]; A,B="#2f74d0","#174a94"
        n=len(o)
        if not free: s.poly(o,q("#060a12",.94),q("gold",.8),1.1); s.poly(i,None,q("dim",.6),.7); s.txt(cx,cy+4.6,t,13,400,"soft","c"); return
        s.glow(cx,cy,22,22,A,.6)
        for j in range(n): v=sh[j]; c=q(A); c=c.lighter(int(100+90*v)) if v>=0 else c.darker(int(100-160*v)); s.poly([o[j],o[(j+1)%n],i[(j+1)%n],i[j]],c)
        s.poly(i,lg(0,cy-9,0,cy+9,(0,q(A).darker(115)),(1,B)),q("#ffffff",.5),.7); s.poly(o,None,q("hi"),1.4); s.txt(cx,cy+4.4,t,12 if rhomb else 13,700,"num","c")
    def key(s,x,y,w,h,t): s.draw(s.facet(x-2,y,w+4,h,4),lg(0,y,0,y+h,(0,"#fbeec2"),(1,"#c79a48"))); s.txt(x+4,y+11.8,t,12,700,"ink",shadow=False)
if __name__=="__main__":
    S=float(sys.argv[1]); k=G(914,525,S); main(k,f"out/gold_main{S:g}.png"); report(k); k=GL(1126,720,S); lite(k,f"out/gold_lite{S:g}.png"); report(k)
