# The two fixed views (places and sizes of the Эргономист); a skin object `k` gives only the look
from kit import *
RES=(("ХП","hp",31,42),("Баланс","balance",14,20),("Дух","spirit",15,25),("Темп","pool",3,6))
def main(k,out,W=914,H=525,extra=None):
    p=k.p; k.back(W,H); x=22
    for i,t in enumerate(("Персонаж","Вид","Настройки","Правила","Каталог","Справка")):
        if i: k.dot(x-10,20)
        _,w=k.txt(x,25,t,13,c=k.menu); x+=w+20
    k.panel(8,40,1350,58); k.portrait(17,46,44,46)
    k.title(67,59,"Имя героя",17); k.txt(67,73,"Скаут · 5 уровень · раса",12,fit=216); k.bar(67,77,216,15,620,1000,"exp",step=0); k.txt(175,88.6,"опыт 620 / 1000",12,600,k.expc,"c")
    sw=942/11.9; x=289
    for a,b in (("Сил +2","14"),("Лов +4","18"),("Вын +1","12"),("Инт +0","10"),("Муд +1","12"),("Хар −1","8")):
        k.vsep(round(x-3.5),47,44); k.txt(x+sw/2,61,a,13,al="c"); k.txt(x+sw/2,84,b,20,700,"num","c"); x+=sw+6
    k.vsep(round(x-3.5),47,44); c=x+sw*.65; k.txt(c,61,"Мораль",13,al="c"); k.arrow(c-36,68,18,20,"l"); k.txt(c,84,"−4",19,700,"bad","c"); k.arrow(c+18,68,18,20,"r")
    k.panel(8,104,256,534); k.crest(136,104); k.title(17,125,"Ресурсы",16,255); y=133
    for nm,s,cur,mx in RES:
        k.sign(22,y+11,s); k.txt(32,y+16,nm,14,600,fit=84); k.arrow(122,y+1,18,20,"l"); k.arrow(144,y+1,18,20,"r")
        k.txt(255,y+17,f"{cur} / {mx}",20 if s=="hp" else 18,700,"num","r"); k.bar(17,y+22,238,12,cur,mx,s); y+=41
        if s=="hp": k.button(17,y,116,26,"Получить урон","main"); k.button(139,y,116,26,"Лечить"); y+=31
    def cons(y,t,v): k.txt(17,y+16.5,t,13); k.arrow(183,y+2,18,20,"l"); k.txt(219,y+17.5,v,16,700,"num","c"); k.arrow(237,y+2,18,20,"r")
    k.div(17,255,328); k.title(17,350,"Расходники",16,255); cons(358,"Стрелы","24"); cons(382,"Зелье лечения","3"); cons(406,"Жезл, заряды","11"); k.div(17,255,437); cons(445,"Комфорт","7")
    k.panel(272,104,317,157); k.crest(430.5,104); x=k.title(281,125,"КД",17)+16
    for t,v in (("врасплох","15"),("касание","13")): _,w=k.txt(x,125,t,13); x+=w+6; _,w=k.txt(x,125,v,15,700,"num"); x+=w+16
    k.tail(x-6,580,120)
    cw=(299-12)/3
    for i,v in enumerate(["18 / 20"]*3+["16",None,"16"]+["15"]*3):
        x=281+i%3*(cw+6); y=133+i//3*42
        if v is None: k.you(x,y,cw,37); continue
        k.cell(x,y,cw,37,front=i<3); k.txt(x+cw/2,y+25.3,v,19,700,"num","c")
    k.panel(597,104,317,157); k.crest(755.5,104); k.title(606,125,"Спасброски и параметры",16,905)
    for i,(a,v) in enumerate((("Стойкость","+5"),("Рефлекс","+7"),("Воля","+3"),("Инициатива","+4"),("ББМ","+6"),("БЗМ","19"),("Ближний бой","+6"),("Дальний бой","+8"),("Скорость","30"))):
        x=606+i%3*(cw+6); y=133+i//3*42; k.cell(x,y,cw,37,hot=i<3); f=k.hotc if i<3 else "text"; k.txt(x+cw/2,y+13,a,12,c=f,al="c",fit=cw-6); k.txt(x+cw/2,y+31.8,v,19,700,k.hotn if i<3 else "num","c")
    G=[281,438,596,753]; B=151
    k.panel(272,267,642,40); k.title(281,292,"На герое",16,430); k.status(G[1],274,B,26,"Благословение 3",True); k.status(G[2],274,B,26,"Яд 1d4 · 2",False); k.button(G[3],274,B,26,"+ Статус","dash")
    k.panel(272,313,642,212); k.crest(593,313); x=281
    for t,w,on in (("Атаки",70,1),("Приёмы",78,0),("Способности",104,0)): k.tab(x,320,w,26,t,on); x+=w+4
    k.tabline(355,700,346)
    for i,t in enumerate(("+0","−5","−10","−20")): k.button(717+i*48,320,44,22,t,"on" if i==0 else "")
    for i,(t,s) in enumerate((("Стойка: —",""),("Выстрел в упор",""),("+1d8 урона","on"),("Адаптация",""),("Атака","on"),("Меткая",""),("Агрессивная",""),("Спрятано · 2",'dash'))):
        x=G[i%4]; y=353+i//4*31; k.button(x,y,B,26,t,s)
        if i==0: k.tri(x+B-13,y+13)
        if i==7: k.poly([(x+B-16,y+8.5),(x+B-9,y+13),(x+B-16,y+17.5)],q(k.arr))
    for i,(ic,t,a,d,cr) in enumerate((("sword","Короткий меч","+6","1d6+1d8+2","19–20 ×2"),("bow","Длинный лук","+8","1d8+1d8+2","×3"),("fist","Безоружный","+6","1d3+1d8+2","×2"))):
        y=415+i*31; k.weapon(281,y,123 if i==0 else B,26,ic,t)
        if i==0: k.button(408,y,24,26); k.tri(420,y+13)
        k.txt(482,y+20,a,20,700,"num","r"); k.button(488,y,B,26,d); k.txt(646,y+18,cr,14)
    if extra: extra(k)
    k.over(W,H); k.save(out)
def game_map(k,dark,W,MH):
    p=k.p; fl,ro,wa=("#101317","#26313a","#5d7383") if dark else ("#e9e1cf","#d6c9ab","#8a7a58"); p.fillRect(QRectF(0,0,W,MH),q(fl))
    for r in ((120,150,300,200),(500,60,230,215),(830,110,250,170),(420,215,80,40),(730,180,100,40)): p.fillRect(QRectF(*r),q(ro)); P=QPainterPath(); P.addRect(QRectF(*r)); k.draw(P,None,wa,3)
    for r in ((417,217,8,36),(496,217,8,36),(727,182,8,36),(826,182,8,36)): p.fillRect(QRectF(*r),q(ro))
    for v in range(0,W,50): p.fillRect(QRectF(v,0,1,MH),q(wa,.27))
    for v in range(0,MH,50): p.fillRect(QRectF(0,v,W,1),q(wa,.27))
    for x,y,c in ((575,125,"#3f7fd0"),(625,175,"#3f7fd0"),(675,225,"#b5382f"),(925,175,"#b5382f"),(975,225,"#b5382f"),(325,275,"#4d8a4f")):
        P=QPainterPath(); P.addEllipse(QPointF(x,y),20,20); k.draw(P,c,"#ffffff" if dark else "#2a2418",2)
def _lite(k,MH):
    p=k.p; T=lambda *a,**b:k.txt(*a,**b); k.glass(8,8,658,44)
    for i,(nm,s,cur,mx) in enumerate(RES):
        x=19+i*162; _,w=T(x,29.5,nm,13,600); a=x+w+6; k.arrow(a,16,17,17,"l"); k.arrow(a+20,16,17,17,"r"); T(x+150,30.5,f"{cur} / {mx}",15,700,"num","r",fit=x+150-(a+37)-2); k.bar(x,36,150,9,cur,mx,s)
    x=8
    for t,g in (("Благословение 3",1),("Яд 1d4 · 2",0),("Уязвимость ×1",0)): w=k.tw(t,12,600)+29; k.status(x,58,w,24,t,g,12); x+=w+6
    k.button(x,58,k.tw("+ Статус",12,600)+22,24,"+ Статус","dash",12); k.button(8,90,118,25)
    for j in range(3): p.fillRect(QRectF(20,97+j*5,12,1.8),q(k.arr))
    T(38,107,"Остальное",13,600,fit=82)
    g=12; rw=k.tw("Раунд 2",12,600)+36; ml,bl=k.tw("Мораль",12),k.tw("Боль",12); mn,bn=k.tw("−4",16,700),k.tw("1",16,700); w=112+g+rw+g+ml+mn+46+g+bl+bn+46+22; X=1118-w; k.glass(X,8,w,44); x=X+11
    for i,t in enumerate("123"): k.jewel(x+12+i*28,30,t,i<2)
    k.jewel(x+100,30,"Р",True,True); x+=112+g; k.button(x,17.5,rw,25); T(x+9,34.3,"Раунд 2",12,600); cx=x+rw-14
    P=QPainterPath(); P.arcMoveTo(QRectF(cx-5,25,10,10),60); P.arcTo(QRectF(cx-5,25,10,10),60,290); k.draw(P,None,k.arr,1.6); k.poly([(cx+.2,22.2),(cx+6,25.2),(cx+.6,28.8)],q(k.arr)); x+=rw+g
    for t,l,v,vw,c in (("Мораль",ml,"−4",mn,"bad"),("Боль",bl,"1",bn,"num")): T(x,34.3,t,12); x+=l+4; k.arrow(x,21.5,17,17,"l"); x+=21; T(x,35.8,v,16,700,c); x+=vw+4; k.arrow(x,21.5,17,17,"r"); x+=17+g
    y=MH-48; wk=k.tw("КД",12)+4+k.tw("18 / 20",16,700); w=wk+394; X=1118-w; k.glass(X,y,w,40); _,a=T(X+11,y+24.3,"КД",12); T(X+15+a,y+25.8,"18 / 20",16,700,"num"); x=X+23+wk
    for t,v in (("Стойкость","+5"),("Рефлекс","+7"),("Воля","+3")): k.cell(x,y+8,112,24,hot=True); T(x+getattr(k,"savel",10),y+24.3,t,12,600); T(x+getattr(k,"saver",102),y+25.3,v,15,700,getattr(k,"savec","num"),"r",shadow=getattr(k,"savec","num")=="num"); x+=124
    for i,(n,cur,mx) in enumerate((("Волк",9,13),("Орёл ×3",12,15))):
        x=8+i*124; y=MH-65; k.glass(x,y,118,29,False); T(x+8,y+15.5,n,12,600); T(x+110,y+15.5,f"{cur} / {mx}",12,600,"num","r"); k.thin(x+8,y+20,102,5,cur/mx)
    ks=(("F2","Атаки"),("F3","Навыки"),("F4","Моё"),("F5","Волк")); y=MH-29; tw=[k.tw(a,12,700)+12+k.tw(b,12) for a,b in ks]; k.glass(8,y,sum(tw)+56,21,False); x=18
    for (a,b),ww in zip(ks,tw): aw=k.tw(a,12,700)+8; k.key(x,y+3,aw,15,a); T(x+aw+4,y+14.8,b,12); x+=ww+12
def lite(k,out):
    p=k.p; W,MH,CAP=1126,330,30; p.fillRect(QRectF(0,0,W,720),q(k.capbg))
    for n,(d,t) in enumerate(((1,"Тёмная карта"),(0,"Светлая карта"))):
        Y=n*(MH+CAP); p.save(); p.translate(0,Y); k.oy=Y; k.title(8,21,t,16); p.translate(0,CAP); k.oy=Y+CAP; p.setClipRect(QRectF(0,0,W,MH)); game_map(k,d,W,MH); _lite(k,MH); p.restore()
    k.save(out)
def report(k): print("\n".join(sorted(set(k.bad))) or "ок"); print(sorted(k.log)[:5])
