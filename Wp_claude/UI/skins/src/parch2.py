import sys; from parch import *; import parch
# second form of «Пергамент»: the sheet is enchanted. Paper = the place; everything that works = a spell with light in it
C.update(mag="#ffc068",magi="#b4560f",night="#1d0f0a",vio="#c79bff",red="#6d100c",bad="#7f1510")
class A2(A):
    circ=M.circ; rune=M.rune; hotc="#fbeed3"; hotn="#ffffff"
    def lit(s,P,c="mag",w=1.2,a=1):
        for ww,al in ((9,.07),(5.5,.13),(3,.26)): s.draw(P,None,q(c,al*a),ww)
        s.draw(P,None,c,w)
    def pill(s,x,y,w,h,r=None): return s.rr(x+.7,y+.7,w-1.4,h-1.4,(h/2-.7) if r is None else r)
    def node(s,x,y,r=2.2): s.glow(x,y,8,8,"mag",.7); s.draw(s.circ(x,y,r),"#fff3d6","#8a3d0a",.7)
    def txt(s,x,b,t,px=13,w=400,c="text",*a,**k):
        s.shade=q(c).lightnessF()>.6; return super().txt(x,b,t,px,w,c,*a,**k)
    def back(s,W,H):
        super().back(W,H)
        for i in range(13): s.glow(664+i*18,20,11,13,"mag",.45); s.rune(664+i*18,20,5.5,200+i,"#ffdca0",1,1.3)        # signs burnt into the desk
    def panel(s,x,y,w,h):
        P=s.torn(x,y,w,h); p=s.p
        for ww,a in ((13,.06),(9,.10),(6,.16),(3.4,.26)): s.draw(P,None,q("#ff9a2e",a),ww)     # light from under the sheet
        p.save(); p.setClipPath(P); p.drawImage(QPointF(0,0),s.pap)
        for ww,a in ((26,.07),(15,.10),(7,.18),(3,.32)): s.draw(P,None,q("#6b3a12",a),ww)
        s.glow(x+w/2,y+h/2,w*.55,h*.55,"#fff3c8",.35)
        if w==317 and x<400: p.setClipRect(QRectF(x,y+28,w,h),Qt.IntersectClip); s.spell(x+158.5,y+89.5,118,.60)
        elif w>600 and h>200: s.spell(x+w-66,y+h-46,92,.42)
        elif h>400: s.spell(x+w/2,y+h-60,100,.34)
        p.restore(); s.draw(P,None,q("#4a270d",.8),.7)
        r=8; F=s.rr(x+4,y+4,w-8,h-8,r); s.draw(F,None,q("magi",.22),3); s.draw(F,None,q("magi",.95),1)               # the living ink line
        for X,Y in ((x+w/2,y+4),(x+w/2,y+h-4)): s.draw(s.circ(X,Y,3.2),"#f3e2b6","magi",1); s.draw(s.circ(X,Y,1.2),"magi")
    def spell(s,cx,cy,r,a):
        for k,w in ((1,1.3),(.96,.6),(.80,1),(.42,1),(.38,.6)): s.draw(s.circ(cx,cy,r*k),None,q("magi",a),w)
        for t0 in (22.5,67.5): s.poly([(cx+r*.8*math.cos(math.radians(t0+i*90)),cy+r*.8*math.sin(math.radians(t0+i*90))) for i in range(4)],None,q("magi",a*.8),.8)
        for i in range(24): b=math.radians(i*15); s.rune(cx+r*.88*math.cos(b),cy+r*.88*math.sin(b),r*.055,s.n*31+i,"magi",min(1,a*1.4),1,i*15+90)
    def title(s,x,b,t,px=16,right=None):
        if t=="Имя героя": _,W=s.txt(x,b-1,t,15,700,"red"); return x+W
        return super().title(x,b,t,px,right)
    def tail(s,a,r,y): s.stroke(a+9,r-6,y,"magi"); s.draw(s.circ(a+5,y,2.6),None,"magi",1.1); s.poly([(r-4,y-3.5),(r-.5,y),(r-4,y+3.5),(r-7.5,y)],q("magi"))
    def div(s,a,b,y): m=(a+b)/2; s.stroke(a,m-11,y+.5,"magi",1.3); s.stroke(b,m+11,y+.5,"magi",1.3); s.draw(s.circ(m,y+.5,5),None,"magi",1); s.poly([(m,y-2.6),(m+3,y+.5),(m,y+3.6),(m-3,y+.5)],q("red"))
    def button(s,x,y,w,h,t=None,st="",px=13):
        P=s.pill(x,y,w,h,None if w>30 else 6); fg="text"; m=y+h/2
        if st=="main": s.glow(x+w/2,m,w*.62,h*1.0,"#ff7a3a",.55); s.draw(P,lg(0,y,0,y+h,(0,"#d2452f"),(.5,"#a3241c"),(1,"#74130f"))); s.lit(P,w=1.4); fg="#fff6e2"
        elif st=="on": s.glow(x+w/2,m,w*.60,h*1.0,"#ff9a2e",.60); s.draw(P,lg(0,y,0,y+h,(0,"#4b2410"),(.5,"night"),(1,"#4b2410"))); s.lit(P,w=1.6); s.draw(s.pill(x+2.6,y+2.6,w-5.2,h-5.2),None,q("mag",.45),.8); fg="#ffe6b4"
        elif st=="dash": s.draw(P,q("#fff3cf",.35)); s.draw(P,None,"magi",1.4,[4,2.6])
        else: s.draw(s.pill(x,y+1,w,h,None if w>30 else 6),q("#5a3513",.35)); s.draw(P,lg(0,y,0,y+h,(0,"#fbf0cf"),(1,"#dfc28a")),"inkc",1.2); s.draw(s.pill(x+2.4,y+2.4,w-4.8,h-4.8,None if w>30 else 4),None,q("magi",.55),.7)
        if w>30:
            if st in ("on","main"): s.node(x+.8,m); s.node(x+w-.8,m)
            elif st=="": [s.draw(s.circ(X,m,2),"#f7e6ba","magi",1) for X in (x+.8,x+w-.8)]
            if st=="on" and w>100 and t:
                for X,n in ((x+14,7),(x+w-14,12)): s.rune(X,m,4.6,n,"mag",.95,1.2)
        if t: s.txt(x+w/2,m+px*.36,t,px,700 if st=="on" else 600,fg,"c",fit=w-(38 if st=="on" and w>100 else 12))
    def arrow(s,x,y,w,h,d):
        cx,cy=x+w/2,y+h/2; r=min(w,h)/2-.7; s.draw(s.circ(cx,cy,r),lg(0,y,0,y+h,(0,"#fbf0cf"),(1,"#dfc28a")),"inkc",1.1); s.draw(s.circ(cx,cy,r-2),None,q("magi",.6),.7); e=-1 if d=="l" else 1; s.poly([(cx-e*2.6,cy-4),(cx+e*3.8,cy),(cx-e*2.6,cy+4)],q("red"))
    def cell(s,x,y,w,h,hot=False,front=False):
        if hot:
            P=s.pill(x,y,w,h,12); s.glow(x+w/2,y+h/2,w*.55,h*.75,"#ff9a2e",.35); s.draw(P,lg(0,y,0,y+h,(0,"#5a2a17"),(1,"#2a120b"))); s.lit(P,w=1.3); s.node(x+.8,y+h/2); s.node(x+w-.8,y+h/2); return
        P=s.pill(x,y,w,h,9); s.draw(P,q("#f3e3b8",.86)); s.draw(P,None,"inkc" if not front else "red",1.0 if not front else 1.6)
        if front: s.draw(s.pill(x+3,y+3,w-6,h-6,6),None,q("magi",.9),.8); s.poly([(x+w/2-6,y),(x+w/2+6,y),(x+w/2,y+4)],q("red"))
    def you(s,x,y,w,h):
        c=x+w/2; m=y+h/2; s.glow(c,m,40,34,"#ff9a2e",.75); s.draw(s.circ(c,m,20),"night"); s.lit(s.circ(c,m,20),w=1.6); s.draw(s.circ(c,m,17.2),None,q("mag",.55),.7)
        for sx in (-1,1): s.rune(c+sx*30,m,6,5+sx,"red",.9,1.4)
        s.poly([(c,y+2.5),(c+8,y+16.5),(c,y+13.2)],q("#d9822b")); s.poly([(c,y+2.5),(c-8,y+16.5),(c,y+13.2)],q("#ffe2a8")); s.txt(c,y+29.5,"Вы",13,700,"#ffe6b4","c")
    def bar(s,x,y,w,h,cur,mx,c,step=5):
        if not step: 
            P=s.pill(x,y,w,h); s.draw(P,"#fbf0d0"); s.p.save(); s.p.setClipPath(P); s.p.fillRect(QRectF(x,y,w*cur/mx,h),q("exp")); s.p.restore(); s.draw(P,None,"inkc",1.1); s.draw(s.pill(x+2,y+2,w-4,h-4),None,q("magi",.45),.6); return
        P=s.pill(x,y,w,h); s.draw(P,"#140a06"); f=(w-3)*cur/mx; b=q(LIT[c]); s.p.save(); s.p.setClipPath(P); s.p.fillRect(QRectF(x+1.5,y,f,h),lg(0,y,0,y+h,(0,b.darker(125)),(.4,b.lighter(122)),(1,b.darker(165)))); s.p.fillRect(QRectF(x+1.5,y+2.4,f,1.5),q("#ffffff",.45))
        for v in range(step,mx,step): s.p.fillRect(QRectF(x+1.5+(w-3)*v/mx-.6,y,1.3,h),q("#140a06",.9) if v<cur else q("mag",.6))
        s.p.restore(); s.draw(P,None,"mag",1.2); s.draw(s.pill(x-.9,y-.9,w+1.8,h+1.8),None,q("#3d1d0a",.85),.8); X=min(x+w-4,x+1+f); s.glow(X,y+h/2,17,14,LIT[c],.9); s.draw(s.circ(X,y+h/2,4),"#fff6e0",b,1.3)
    def status(s,x,y,w,h,t,good,px=13):
        a,b,c=("#1f5a38","#123420","#8fe0a8") if good else ("#6a2038","#3a0f1f","#ff9d94"); P=s.pill(x,y,w,h); s.glow(x+w/2,y+h/2,w*.55,h*.85,c,.30); s.draw(P,lg(0,y,0,y+h,(0,a),(1,b))); s.lit(P,c,1.2,.8)
        cx,cy=x+14,y+h/2; d=-1 if good else 1; s.poly([(cx-4.5,cy-d*3.5),(cx+4.5,cy-d*3.5),(cx,cy+d*4)],q(c)); s.txt(x+23,y+h/2+px*.36,t,px,600,"#ffffff",fit=w-28)
    def tab(s,x,y,w,h,t,on):
        P=QPainterPath(QPointF(x+.7,y+h)); P.lineTo(x+.7,y+11); P.quadTo(x+.7,y+.7,x+11,y+.7); P.lineTo(x+w-11,y+.7); P.quadTo(x+w-.7,y+.7,x+w-.7,y+11); P.lineTo(x+w-.7,y+h)
        if on: s.glow(x+w/2,y+h/2,w*.62,h*.95,"#ff9a2e",.5); s.draw(P,lg(0,y,0,y+h,(0,"#a3241c"),(1,"#5a100c"))); s.lit(P,w=1.5); s.p.fillRect(QRectF(x,y+h-2,w,2),q("mag"))
        else: s.draw(P,lg(0,y,0,y+h,(0,"#fbf0cf"),(1,"#d9ba80")),"inkc",1.1)
        s.txt(x+w/2,y+18,t,13,700 if on else 400,"#fff6e2" if on else "text","c",fit=w-8)
    def tabline(s,a,b,y): s.stroke(a,b,y+.5,"magi",1.3)
    def weapon(s,x,y,w,h,ic,t):
        P=s.pill(x,y,w,h,12); s.draw(P,lg(x,0,x+w,0,(0,"#7a3d1c"),(.35,"#4a2413"),(1,"#331608"))); s.lit(P,w=1.2,a=.8); s.glow(x+12.5,y+13,15,15,"#ffb14a",.8); s.draw(s.circ(x+12.8,y+13,10.6),"night","mag",1.1); s.icon(ic,x+5.4,y+5.6,14.8,"#ffe2a8"); s.txt(x+26,y+17.7,t,13,600,"#fff6e2",fit=w-30)
    def portrait(s,x,y,w,h):
        cx,cy=x+w/2,y+h/2; s.glow(cx,cy,32,32,"#ff9a2e",.7); s.draw(s.circ(cx,cy,21),"night"); s.lit(s.circ(cx,cy,21),w=1.4); s.p.save(); s.p.setClipPath(s.circ(cx,cy,15.5)); s.p.fillRect(QRectF(x,y,w,h),lg(0,y,0,y+h,(0,"#f8ebc6"),(1,"#cfae72")))
        s.draw(s.circ(cx,cy-4,5.6),"#7a4a22"); Q=QPainterPath(); Q.addEllipse(QPointF(cx,cy+14),12,11); s.draw(Q,"#7a4a22"); s.p.restore(); s.draw(s.circ(cx,cy,15.5),None,"mag",1)
        for i in range(12): b=math.radians(i*30); s.rune(cx+18.3*math.cos(b),cy+18.3*math.sin(b),1.8,i+60,"#ffdca0",1,.8,i*30+90)
LIT=dict(hp="#dd4a37",balance="#d18c3e",spirit="#2bb3a0",pool="#9b7fe0")
class M2(M):                                          # «Лайт»: runes now stand on the line of the plate
    def glass(s,x,y,w,h,orn=True):
        super().glass(x,y,w,h,orn)
        if orn:
            n=4 if w>600 else 2
            for i in range(n+1):
                X=x+45+i*(w-90)/n
                for Y in (y+h-.5,): s.glow(X,Y,9,9,"mag",.6); s.draw(s.circ(X,Y,4),"#2a140c","mag",1); s.rune(X,Y,2.5,i+int(x),"#fff0cc",1,.9)
if __name__=="__main__":
    S=float(sys.argv[1]); k=A2(914,525,S); main(k,f"out/parch_main{S:g}.png"); report(k)
    C.update(text="#fbeed3",num="#ffffff",soft="#d8c3a0",hp="#dd4a37",balance="#d18c3e",spirit="#2bb3a0",pool="#9b7fe0",good="#8fe0a8",bad="#ff9d94",hi="#ffd79a"); k=M2(1126,720,S); lite(k,f"out/parch_lite{S:g}.png"); report(k)
