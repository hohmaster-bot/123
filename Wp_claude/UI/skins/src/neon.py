import sys; from layout import *
C.update(bg0="#070b14",bg1="#03050a",sf0="#0c1524",sf1="#080e19",text="#dcecf5",soft="#b4c9d6",num="#ffffff",cy="#2fe0f5",cyd="#1a8296",mg="#ff4fa3",b0="#10263a",b1="#0b1a29",on0="#5a1440",on1="#380b29",ink="#021318",
 hp="#f2453d",balance="#e08a3c",spirit="#1fb89a",pool="#9d7bf0",exp="#1c5f7a",good="#5ff0a8",bad="#ff8a80")
class N(K):
    menu="text"; expc="num"; hotc="text"; hotn="num"; arr="cy"; capbg="#05080f"
    def __init__(s,*a): super().__init__(*a); s.tfont="Tektur"
    def cc(s,x,y,w,h,c=7,both=True):     # cut corners on one diagonal
        P=QPainterPath(); d=c if both else 0; P.addPolygon(QPolygonF([QPointF(*a) for a in ((x+d,y),(x+w,y),(x+w,y+h-c),(x+w-c,y+h),(x,y+h),(x,y+d))])); P.closeSubpath(); return P
    def neon(s,P,c,w=1.2,a=1):           # a luminous line: three strokes, no blur needed
        for ww,al in ((7,.06),(4,.13),(2.4,.25)): s.draw(P,None,q(c,al*a),ww)
        s.draw(P,None,c,w)
    def line(s,x0,y0,x1,y1): P=QPainterPath(QPointF(x0,y0)); P.lineTo(x1,y1); return P
    def rect(s,x,y,w,h,c,a=1): s.p.fillRect(QRectF(x,y,w,h),q(c,a))
    def back(s,W,H):
        s.p.fillRect(QRectF(0,0,W,H),lg(0,0,0,698,(0,"bg0"),(1,"bg1"))); s.glow(683,0,800,300,"#1b6f8f",.35); s.glow(W,H,420,300,"mg",.10)
        for v in range(0,W,16): s.rect(v,0,.5,H,"cy",.09 if v%80 else .2)
        for v in range(0,H,16): s.rect(0,v,W,.5,"cy",.09 if v%80 else .2)
        s.neon(s.line(1.5,H,1.5,16),"cy",1.2); s.neon(s.line(1.5,16,16,1.5),"cy",1.2); s.neon(s.line(16,1.5,W,1.5),"cy",1.2)
        for i in range(9): s.rect(886-i*7,18,4,4 if i%3 else 8,"cy",.75 if i<6 else .3)
    def over(s,W,H):
        pass
    def dot(s,x,y): s.rect(x-1,y-4,1.4,8,"cyd")
    def panel(s,x,y,w,h):
        P=s.cc(x+.5,y+.5,w-1,h-1); s.draw(P,lg(0,y,0,y+h,(0,q("sf0",.96)),(1,q("sf1",.96)))); s.p.save(); s.p.setClipPath(P)
        s.glow(x,y,min(w,260),70,"cy",.13)
        for v in range(int(y),int(y+h),3): s.rect(x,v,w,1,"#000000",.16)
        s.p.restore(); s.draw(P,None,"cyd",1)
        L=min(34,h*.5); a=QPainterPath(QPointF(x+.5,y+L)); a.lineTo(x+.5,y+7.5); a.lineTo(x+7.5,y+.5); a.lineTo(x+L+14,y+.5); s.neon(a,"cy",1.6)
        a=QPainterPath(QPointF(x+w-.5,y+h-L)); a.lineTo(x+w-.5,y+h-7.5); a.lineTo(x+w-7.5,y+h-.5); a.lineTo(x+w-L-14,y+h-.5); s.neon(a,"cy",1.6)
    def crest(s,cx,y):
        for i in range(5): s.rect(cx+40+i*6,y-1,3.5,3,"cy",.9 if i<3 else .4)
    def portrait(s,x,y,w,h):
        P=s.cc(x+.5,y+.5,w-1,h-1); s.draw(P,"#04101a"); s.p.save(); s.p.setClipPath(P); cx=x+w/2
        head=[(cx-7,y+9),(cx+7,y+9),(cx+9,y+18),(cx+5,y+27),(cx-5,y+27),(cx-9,y+18)]; b=[(cx-5,y+28),(cx+5,y+28),(cx+17,y+36),(cx+20,y+h),(cx-20,y+h),(cx-17,y+36)]
        for g in (head,b): s.poly(g,q("cy",.16),q("cy"),1)
        for a,c in ((0,3),(1,4),(2,5),(0,4),(1,3)): s.draw(s.line(*head[a],*head[c]),None,q("cy",.35),.6)
        for a,c in ((0,3),(1,4),(2,5)): s.draw(s.line(*b[a],*b[c]),None,q("cy",.35),.6)
        for v in range(int(y),int(y+h),3): s.rect(x,v,w,1,"#000000",.35)
        s.rect(x,y+17,w,1.4,"mg"); s.glow(cx,y+17,26,6,"mg",.5); s.p.restore(); s.neon(P,"cy",1.1)
    def title(s,x,b,t,px=16,right=None):
        s.rect(x,b-10.5,3,11,"mg"); _,W=s.txt(x+8,b,t,px-1,600,"cy",title=True); e=x+8+W
        if right: s.tail(e+8,right,b-5)
        return e
    def tail(s,x,r,y): s.rect(x,y,r-x,1,"cyd"); s.rect(x,y-1.5,8,4,"cy"); s.rect(r-14,y-1.5,3,4,"cy"); s.rect(r-9,y-1.5,3,4,"cy"); s.rect(r-4,y-1.5,3,4,"cy")
    def vsep(s,x,y,h): s.rect(x,y,1,h,"cyd",.8); s.rect(x-1,y,3,3,"cy"); s.rect(x-1,y+h-3,3,3,"cy")
    def div(s,a,b,y): s.rect(a,y,b-a,1,"cyd"); s.rect(a,y-1,14,3,"cy"); s.rect(b-14,y-1,14,3,"cy")
    def button(s,x,y,w,h,t=None,st="",px=13):
        P=s.cc(x+.5,y+.5,w-1,h-1,6,False); fg="text"
        if st=="main": s.glow(x+w/2,y+h/2,w*.65,h*1.1,"cy",.35); s.draw(P,lg(0,y,0,y+h,(0,"#8bf5ff"),(.5,"#35dcf0"),(1,"#1fb6cc")),"#d2fcff",1); s.rect(x+3,y+3,2.5,h-6,"ink"); fg="ink"
        elif st=="on": s.draw(P,lg(0,y,0,y+h,(0,"on0"),(1,"on1"))); s.neon(P,"mg",1.4); s.rect(x+1,y+1,4,h-2,"mg"); s.rect(x+w-9,y+4,5,5,"mg"); fg="#ffffff"
        elif st=="dash": s.draw(P,q("#050b14",.8),"cy",1,[5,3])
        else: s.draw(P,lg(0,y,0,y+h,(0,"b0"),(1,"b1")),"#2592a8",1); s.poly([(x+w-7,y+h),(x+w,y+h-7),(x+w,y+h)],q("cy"))
        if t: s.txt(x+w/2+(1 if st in("on","main") else 0),y+h/2+px*.36,t,px,600,fg,"c",fit=w-10,shadow=False)
    def arrow(s,x,y,w,h,d):
        P=QPainterPath(); P.addRect(QRectF(x+.5,y+.5,w-1,h-1)); s.draw(P,"b1","#2592a8",1); cx,cy=x+w/2,y+h/2; e=-1 if d=="l" else 1; s.poly([(cx-e*3,cy-4.5),(cx+e*4,cy),(cx-e*3,cy+4.5)],q("cy"))
    def tri(s,cx,cy,r=4.5,c="cy"): super().tri(cx,cy,r,c)
    def cell(s,x,y,w,h,hot=False,front=False):
        if hot: s.button(x,y,w,h); s.rect(x+4,y+h-1.5,18,1.5,"cy"); return
        s.rect(x,y,w,h,"#03070e",.85); c="cy" if front else "#2592a8"; L=9
        for X,Y,a,b in ((x,y,1,1),(x+w,y,-1,1),(x,y+h,1,-1),(x+w,y+h,-1,-1)):
            s.rect(min(X,X+a*L),Y-(b<0),L,1.2,c); s.rect(X-(a<0),min(Y,Y+b*L),1.2,L,c)
        if front: s.rect(x+w/2-12,y,24,2,"cy")
    def you(s,x,y,w,h):
        s.cell(x,y,w,h); c=x+w/2; s.p.save(); s.p.setClipRect(QRectF(x+1,y+1,w-2,h-2))
        for r in (14,24,34,44): P=QPainterPath(); P.addEllipse(QPointF(c,y+17),r,r); s.draw(P,None,q("cy",.28),.8)
        s.p.restore(); s.glow(c,y+11,24,14,"mg",.35)
        for i in (0,6): s.poly([(c,y+3+i),(c+9,y+11+i),(c+9,y+14.5+i),(c,y+6.5+i),(c-9,y+14.5+i),(c-9,y+11+i)],q("mg",1 if i==0 else .6))
        s.txt(c,y+33,"Вы",13,700,"num","c")
    def bar(s,x,y,w,h,cur,mx,c,step=5):
        s.rect(x,y,w,h,"#02050a"); f=(w-4)*min(1,cur/mx); b=q(c); s.p.save(); s.p.setClipRect(QRectF(x+2,y+2,w-4,h-4))
        for v in range(0,int(w),6): s.draw(s.line(x+v,y+h,x+v+h,y),None,q("cyd",.45),.8)          # hatch = empty part
        s.p.fillRect(QRectF(x+2,y,f,h),lg(x,0,x+f,0,(0,b if not step else b.darker(150)),(1,b if not step else b.lighter(112))))
        if step:
            s.rect(x+2,y+2,f,1.2,"#ffffff",.35)
            for v in range(step,mx,step): s.rect(x+2+(w-4)*v/mx-.8,y,1.8,h,"#02050a"); 
        s.p.restore()
        if step: s.glow(x+2+f,y+h/2,14,h*.9,c,.7); s.rect(x+1+f,y-1,2,h+2,"#ffffff")
        P=QPainterPath(); P.addRect(QRectF(x+.5,y+.5,w-1,h-1)); s.draw(P,None,"#2592a8",1)
    def thin(s,x,y,w,h,f): s.rect(x,y,w,h,"#02050a"); s.rect(x,y,w*f,h,"hp"); s.rect(x+w*f,y-1,1.6,h+2,"#ffffff")
    def sign(s,cx,cy,kd,r=5):
        c=q(kd).lighter(118); s.glow(cx,cy,10,10,kd,.5); P=QPainterPath()
        if kd=="hp": P.addEllipse(QPointF(cx,cy),r-.6,r-.6); s.draw(P,c)
        elif kd=="balance": s.poly([(cx,cy-r),(cx+r,cy+r*.8),(cx-r,cy+r*.8)],c)
        elif kd=="spirit": s.poly([(cx,cy-r),(cx+r,cy),(cx,cy+r),(cx-r,cy)],c)
        else: s.poly([(cx,cy-r),(cx+r,cy),(cx,cy+r),(cx-r,cy)],None,c,1.8)
    def status(s,x,y,w,h,t,good,px=13):
        c="good" if good else "bad"; P=s.cc(x+.5,y+.5,w-1,h-1,6,False); s.draw(P,"#0b3a2a" if good else "#471418",c,1.1); s.rect(x+1,y+1,3,h-2,c)
        cx,cy=x+12.5,y+h/2; e=-1 if good else 1; s.poly([(cx-4.5,cy-e*3.5),(cx+4.5,cy-e*3.5),(cx,cy+e*4)],q(c)); s.txt(x+21,y+h/2+px*.36,t,px,600,"num",fit=w-25,shadow=False)
    def tab(s,x,y,w,h,t,on):
        P=QPainterPath(); P.addPolygon(QPolygonF([QPointF(*a) for a in ((x+.5,y+h),(x+.5,y+.5),(x+w-7.5,y+.5),(x+w-.5,y+7.5),(x+w-.5,y+h))])); s.draw(P,"#3a0d2b" if on else "b1",None if on else "#2592a8",1)
        if on: s.neon(P,"mg",1.3); s.rect(x,y+h-3,w,3,"mg")
        s.txt(x+w/2,y+18,t,13,700 if on else 400,"num" if on else "text","c",fit=w-8,shadow=False)
    def tabline(s,a,b,y): s.rect(a,y-1,b-a,1,"cyd")
    def weapon(s,x,y,w,h,ic,t):
        P=s.cc(x+.5,y+.5,w-1,h-1,6,False); s.draw(P,lg(x,0,x+w,0,(0,"#14506a"),(1,"#0d2438"))); s.neon(P,"cy",1.3); s.rect(x+1,y+1,19,h-2,"cy"); s.icon(ic,x+2,y+4.5,17,"ink"); s.txt(x+25,y+17.7,t,13,600,"num",fit=w-30,shadow=False)
    # «Лайт»: the eye implant
    def glass(s,x,y,w,h,orn=True):
        s.p.fillRect(QRectF(x,y,w,h),lg(x,0,x+w,0,(0,q("#06131f",.88)),(.5,q("#06101a",.76)),(1,q("#06131f",.88)))); s.rect(x,y,w,1,"cy",.45); s.rect(x,y+h-1,w,1,"cy",.45); L=min(12,h*.42)
        for X,Y,a,b in ((x,y,1,1),(x+w,y,-1,1),(x,y+h,1,-1),(x+w,y+h,-1,-1)):
            P=QPainterPath(QPointF(X+a*L*1.6,Y+b*.8)); P.lineTo(X+a*.8,Y+b*.8); P.lineTo(X+a*.8,Y+b*L); s.draw(P,None,q("#00161c",.8),4); s.neon(P,"cy",1.8,.7)
        if orn:
            for i in range(int((w-80)/8)): s.rect(x+40+i*8,y+h-(4 if i%5==0 else 2.5),1,3 if i%5==0 else 1.5,"cy",.7)
    def jewel(s,cx,cy,t,free=True,rh=False):
        o=[(cx+12.5*math.cos(a),cy+12.5*math.sin(a)) for a in [math.pi/6+i*math.pi/3 for i in range(6)]] if not rh else [(cx,cy-13),(cx+13,cy),(cx,cy+13),(cx-13,cy)]
        P=QPainterPath(); P.addPolygon(QPolygonF([QPointF(*a) for a in o])); P.closeSubpath()
        if free:
            c="mg" if rh else "cy"; s.draw(P,"#4a1035" if rh else "#0f5468"); s.neon(P,c,1.6); s.txt(cx+.3,cy+4.5,t,12 if rh else 13,700,"num","c",shadow=False)
        else: s.draw(P,q("#03070e",.9),"#4a7280",1,[2.5,2]); s.txt(cx,cy+4.5,t,13,400,"soft","c",shadow=False)
    def key(s,x,y,w,h,t): s.rect(x,y,w,h,"cy"); s.txt(x+4,y+11.8,t,12,700,"ink",shadow=False)
if __name__=="__main__":
    S=float(sys.argv[1]); k=N(914,525,S); main(k,f"out/neon_main{S:g}.png"); report(k); k=N(1126,720,S); lite(k,f"out/neon_lite{S:g}.png"); report(k)
