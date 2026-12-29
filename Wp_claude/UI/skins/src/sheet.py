# Sheet of a skin: all parts and states. python3 sheet.py gold|neon|parch
import sys; which=sys.argv[1]; S=1.5
if which=="gold": from gold import *; MA,LI=G,GL; lite_c={}
elif which=="neon":
    from future import *; C.clear(); C.update(NEON); C.update(bad="#ff9d94",mana="#4a8cff"); MA,LI=N2,NL; lite_c={}
else:
    from future import *; MA,LI=A2,ML; C.update(mana="#2f6fd0",soft="#4a3218",good="#174a2c"); LIT["mana"]="#4f8df0"
    lite_c=dict(text="#fbeed3",num="#ffffff",soft="#e3d3bd",mag="#ffc068",vio="#c79bff",hp="#e0503c",balance="#d18c3e",spirit="#2bb3a0",pool="#9b7fe0",good="#8fe0a8",bad="#ffb3ab",hi="#ffd79a")
P_=dict(gold=dict(acc="#f6e3ab",off="#111b2c",offt="#b9b4a4",dang="#ff9a90",conf=("#c8372c","#7d1712"),field="#050a13",ftext="#ffffff",line="#cda95e"),
 neon=dict(acc="#b8f7ff",off="#0a121d",offt="#9fb6c2",dang="#ff8f86",conf=("#d92f3c","#7d0f24"),field="#02070d",ftext="#ffffff",line="#2fe0f5"),
 parch=dict(acc="#b4560f",off="#d9c598",offt="#4c3a25",dang="#8a1510",conf=("#c5281c","#6d0f0b"),field="#fdf5de",ftext="#1a0e05",line="#3d2410"))[which]
def shp(k,x,y,w,h):
    a=(x+.7,y+.7,w-1.4,h-1.4); return k.facet(*a) if which=="gold" else k.sl(*a) if which=="neon" else k.rr(*a,min(a[3]/2,13))
def state(k,x,y,w,t,st):
    h=26; m=y+h/2; P=shp(k,x,y,w,h); T=lambda c,**a:k.txt(x+w/2,m+4.7,t,13,600,c,"c",fit=w-14,shadow=False,**a)
    if st in("","on","main","dash"): return k.button(x,y,w,h,t,st)
    if st=="hover": k.button(x,y,w,h); k.draw(P,q("#ffffff",.16)); k.draw(P,None,P_["acc"],2); T("text")
    elif st=="press": k.button(x,y,w,h); k.draw(P,q("#000000",.22 if which=="parch" else .42)); k.draw(P,None,P_["acc"],1); k.txt(x+w/2,m+5.7,t,13,600,"text" if which=="parch" else "num","c")
    elif st=="off":
        k.draw(P,P_["off"]); k.p.save(); k.p.setClipPath(P)
        for i in range(-20,int(w),7): L=QPainterPath(QPointF(x+i,y+h)); L.lineTo(x+i+h,y); k.draw(L,None,q(P_["offt"],.14),1)
        k.p.restore(); k.draw(P,None,q(P_["offt"],.55),1); T(P_["offt"])
    elif st=="danger": k.button(x,y,w,h); k.draw(P,None,P_["dang"],1.5); k.poly([(x+20,y+7),(x+26,y+18),(x+14,y+18)],None,q(P_["dang"]),1.6); k.p.fillRect(QRectF(x+19.4,y+10.5,1.3,4),q(P_["dang"])); T(P_["dang"])
    elif st=="confirm": k.glow(x+w/2,m,w*.6,h,"#ff3a2a",.5); k.draw(P,lg(0,y,0,y+h,(0,P_["conf"][0]),(1,P_["conf"][1])),"#ffd9d2",1.6); T("#ffffff")
    elif st=="focus": k.button(x,y,w,h,t); k.draw(k.rr(x-2.5,y-2.5,w+5,h+5,5),None,P_["acc"],2)
def field(k,x,y,w,t,foc=False): P=k.rr(x+.6,y+.6,w-1.2,24.8,4) if which!="neon" else k.path([(x,y),(x+w-6,y),(x+w,y+6),(x+w,y+26),(x,y+26)]); k.draw(P,P_["field"],P_["acc"] if foc else P_["line"],2 if foc else 1.1); k.txt(x+9,y+18,t,14,700,P_["ftext"],shadow=False)
def tick(k,x,y,on,t):
    P=k.circ(x+9,y+9,8.3) if which=="parch" else shp(k,x,y,18,18) if which=="gold" else k.sl(x,y,18,18,4); k.draw(P,P_["field"],P_["line"],1.3)
    if on: L=QPainterPath(QPointF(x+4.5,y+9)); L.lineTo(x+8,y+13); L.lineTo(x+14,y+5); k.draw(L,None,P_["ftext"] if which=="parch" else P_["acc"],2.6)
    k.txt(x+25,y+13.7,t,13)
def cap(k,x,y,t): k.txt(x,y,t,12)
def rows(k,x,y,w,ttl,tot,R,step=20):
    k.txt(x,y,ttl,15,700); k.txt(x+w,y,tot,16,700,"num","r")
    for i,(a,b) in enumerate(R): k.txt(x,y+22+i*step,a,13); k.txt(x+w,y+22+i*step,b,13,700,"num","r")
def arrows_(k,x,y,v): k.arrow(x,y,18,20,"l"); k.txt(x+31,y+15.5,v,16,700,"num","c"); k.arrow(x+44,y,18,20,"r")
def creature(k,x,y,n,v,f,on):
    k.button(x,y,132,26,None,"on" if on else ""); c="#fff6dc" if on else "text"; k.txt(x+14,y+14.5,n,12,700,c); k.txt(x+118,y+14.5,v,12,600,c,"r"); k.p.fillRect(QRectF(x+14,y+18,104,4),q("#0a0604")); k.p.fillRect(QRectF(x+14,y+18,104*f,4),q("hp"))
def main_sheet():
    W,H=1366,742; k=MA(W,H,S); k.back(W,H); p=k.p
    if which=="parch": k.sign=(lambda o:lambda cx,cy,kd,r=5: k.draw(k._rect(cx-4.3,cy-4.3,8.6,8.6),"mana","inkc",.9) if kd=="mana" else o(cx,cy,kd,r))(k.sign); k._rect=lambda x,y,w,h:k.rr(x,y,w,h,.1)
    if which=="neon": k.sign=(lambda o:lambda cx,cy,kd,r=5:(k.rect(cx-4.3,cy-4.3,8.6,8.6,"mana")) if kd=="mana" else o(cx,cy,kd,r))(k.sign)
    k.txt(22,25,"Лист скина: "+dict(gold="«Тёмное золото»",neon="«Неон»",parch="«Пергамент»")[which],14,600,k.menu)
    k.panel(8,40,664,196); k.title(17,61,"Кнопки",16,660)
    for i,(t,st,c) in enumerate((("Меткая","","обычная"),("Меткая","hover","мышь над ней"),("Меткая","press","нажата"),("Атака","on","включена"),("Получить урон","main","главная"),("Ускорение","off","нельзя: темп 1 из 2"),("Удалить","danger","опасная"),("Подтвердить?","confirm","второе нажатие"),("+ Статус","dash","добавить"),("Спрятано · 2","dash","открыть"),("Меткая","focus","выбрана клавишей"),("Стойка: —","","список закрыт"))):
        x=17+i%4*160; y=74+i//4*52; state(k,x,y,151,t,st); cap(k,x+4,y+41,c)
        if i==11: k.tri(x+134,y+13)
        if i==9: k.poly([(x+133,y+8.5),(x+140,y+13),(x+133,y+17.5)],q(k.arr))
    k.panel(680,40,678,196); k.title(689,61,"Выбор и ввод",16,1346); k.button(689,74,151,26,"Стойка: Дуга","on"); k.poly([(822,90),(831,90),(826.5,83)],q("#ffe6b4"))
    P=k.rr(689.5,103.5,150,103,6); k.draw(P,P_["field"],P_["line"],1.2)
    for i,t in enumerate(("—","Дуга","Защита","Натиск")):
        y=107+i*24
        if i==1: k.draw(k.rr(692,y,137,23,4),q(P_["line"],.28)); k.p.fillRect(QRectF(692,y+3,3,17),q(P_["acc"]))
        k.txt(702,y+16.5,t,13,700 if i==1 else 400,P_["ftext"],shadow=False)
    k.p.fillRect(QRectF(833,108,3,94),q(P_["line"],.4)); k.draw(k.rr(831.5,110,6,38,3),P_["line"]); cap(k,689,223,"список открыт, полоса прокрутки")
    field(k,862,74,110,"12"); cap(k,866,115,"поле числа"); field(k,862,126,110,"+8",True); cap(k,866,167,"поле, пишешь сюда"); tick(k,1000,78,True,"Мораль"); tick(k,1000,106,False,"Боль"); cap(k,1000,143,"галочка"); arrows_(k,1000,156,"3"); cap(k,1000,193,"стрелки")
    k.txt(1140,87,"Рамка правки блока",13,600); R=k.rr(1140,98,204,84,8); k.draw(R,None,P_["acc"],2,[4,2.5]); [k.draw(k.rr(a-4,b-4,8,8,2),P_["acc"]) for a in(1140,1344) for b in(98,182)]; k.txt(1156,124,"блок двигают",13); k.button(1186,140,112,26,"Готово","main"); cap(k,1140,203,"включён режим правки")
    k.panel(8,242,256,280); k.title(17,263,"Полосы",16,255); y=270
    for nm,s,c,m in (("ХП","hp",31,42),("Баланс","balance",14,20),("Дух","spirit",15,25),("Мана","mana",9,12),("Темп","pool",3,6)): k.sign(22,y+11,s); k.txt(32,y+16,nm,14,600); k.txt(255,y+17,f"{c} / {m}",18,700,"num","r"); k.bar(17,y+22,238,12,c,m,s); y+=41
    k.bar(17,y+6,238,15,620,1000,"exp",step=0); k.txt(136,y+17.6,"опыт 620 / 1000",12,600,k.expc,"c")
    k.panel(272,242,400,280); k.title(281,263,"Числа и статусы",16,660)
    for i,(a,v,h,c) in enumerate((("Скорость","30",0,"обычное"),("Воля","+3",1,"можно бросить"),("ББМ","+8",0,"повышено"),("БЗМ","15",0,"понижено"))):
        x=281+i*96; k.cell(x,276,90,37,hot=bool(h)); k.txt(x+45,289,a,12,c=k.hotc if h else "text",al="c"); col=k.hotn if h else "num" if i<2 else "good" if i==2 else "bad"; k.txt(x+45,307.8,v,19,700,col,"c"); cap(k,x+2,327,c)
        if i>1: e=-1 if i==2 else 1; k.poly([(x+72,301.5-e*4),(x+82,301.5-e*4),(x+77,301.5+e*4)],q(col))
    for i,(ic,c) in enumerate(((None,"пусто"),("bow","быстрая"),(None,"слот"),("sword","надето"))):
        x=281+i*96; k.cell(x,340,52,40); 
        if i<2: k.txt(x+8,353,str(i+1),12,700)
        if ic: k.icon(ic,x+17,348,24,k.arr)
        elif i==2: k.draw(k.circ(x+26,360,9) if which!="neon" else k._c(x+26,360,9),None,q(k.arr,.7),1.4,[2.5,2])
        cap(k,x+2,395,c)
    k.status(281,410,182,26,"Благословение 3",True); k.status(479,410,182,26,"Яд 1d4 · 2 раунда",False); k.button(281,444,182,26); k.txt(372,461.7,"Обычный статус",13,600,al="c"); k.status(479,444,182,26,"Уязвимость ×2",False); cap(k,281,488,"хороший: вверх · плохой: вниз · обычный: без знака")
    k.panel(680,242,678,120); k.title(689,263,"Вкладки и существа",16,1346)
    for i,t in enumerate(("Навыки","Магия","Вещи","Существа","Герой","Ещё ▾")): k.tab(689+i*110,274,106,28,t,i==2) if i<5 else (k.tab(689+i*110,274,106,28,"Ещё",False),k.tri(689+i*110+82,288))
    creature(k,689,320,"Герой","31 / 42",.74,True); creature(k,829,320,"Волк","9 / 13",.7,False); creature(k,969,320,"Орёл ×3","12 / 15",.8,False); k.button(1109,320,34,26,"+")
    k.panel(680,368,226,154); rows(k,692,392,202,"Воля","+3",(("Основа","+2"),("Мудрость","+1"))); k.button(692,446,202,26,"против паралича +11","main"); k.button(692,478,202,26,"Изменить")
    k.panel(914,368,218,110); rows(k,926,392,194,"Попадание","+6",(("ББА","+4"),("Ловкость","+4"),("Мораль","−2"))); k.txt(918,500,"подсказка атаки",12,c=k.menu)
    k.panel(1140,368,218,110); rows(k,1152,392,194,"Урон","1d6+1d8+2",(("Короткий меч","1d6"),("Усиление Скаута","+1d8"),("Сила","+2"))); k.txt(1144,500,"подсказка урона",12,c=k.menu)
    k.panel(8,528,664,206); k.title(17,549,"Приёмы короткого меча",16,620); k.arrow(640,534,18,20,"r"); p.fillRect(QRectF(0,0,0,0),q("hi")); y=562
    for t,a,d,c,off in (("Приём стиля 1","+6","2d6+2","1 действие · 5 баланса",0),("Приём стиля 2","+4","1d6+4","2 действия",0),("Приём стиля 3","+6","3d6","нужна стойка стиля",1),("Прессинг","+6","1d6+2","шаг серии −4",0)):
        state(k,17,y,151,t,"off" if off else ""); k.txt(218,y+19,a,18,700,"num","r"); state(k,230,y,130,d,"off" if off else ""); k.txt(372,y+17.7,c,13); y+=31
    k.button(17,y+2,151,26,"Спрятано · 1","dash")
    k.panel(680,528,678,206); k.title(689,549,"Окно",16,1310); k.button(1322,535,26,22); L=QPainterPath(QPointF(1331,542)); L.lineTo(1339,550); L.moveTo(1339,542); L.lineTo(1331,550); k.draw(L,None,k.arr,2)
    k.txt(689,580,"Куда",13); [k.button(760+i*146,562,140,26,t,"on" if i==0 else "") for i,t in enumerate(("Герой","Баланс","Оружие","Доспех"))]; k.txt(689,614,"Сколько",13); field(k,760,597,140,"12",True); k.button(1198,597,140,26,"Применить","main")
    k.div(689,1346,640); k.txt(689,664,"Обычный текст. Число 24, крупное 28:",13); k.txt(960,668,"24",24,700,"num"); k.txt(1005,669,"28",28,700,"num"); k.txt(689,692,"Выигрыш +2",13,700,"good"); k.txt(790,692,"Потеря −2",13,700,"bad"); k.txt(689,716,"Объяснение, второй по важности текст",13,c="soft")
    k.over(W,H); report(k); k.save(f"out/sheet_{which}_1.png")
def sec(cx,cy,r0,r1,a0,a1,g=1.0):                    # degrees clockwise from the top; g = gap in px
    f=lambda r,a:QPointF(cx+r*math.sin(math.radians(a)),cy-r*math.cos(math.radians(a))); d0,d1=math.degrees(g/r0),math.degrees(g/r1); P=QPainterPath(f(r1,a0+d1)); R1,R0=QRectF(cx-r1,cy-r1,2*r1,2*r1),QRectF(cx-r0,cy-r0,2*r0,2*r0)
    P.arcTo(R1,90-a0-d1,-(a1-a0-2*d1)); P.lineTo(f(r0,a1-d0)); P.arcTo(R0,90-a1+d0,(a1-a0-2*d0)); P.closeSubpath(); return P
SL=dict(attack=None,aimed="M12 5a7 7 0 1 0 0 14 7 7 0 0 0 0-14z M12 2v6 M12 16v6 M2 12h6 M16 12h6",aggr="M13 2 5 13h6l-2 9 10-13h-6z",double="M4 4l14 14 M20 4 6 18 M4 15l5 5 M20 15l-5 5")
def line(k,d,x,y,s,c,w=1.9): QSvgRenderer(QByteArray(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="none" stroke="{QColor(C.get(c,c)).name()}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" d="{d}"/></svg>'.encode())).render(k.p,QRectF(x,y,s,s))
WH=dict(gold=("#1b2e4e","#0a1323","#cda95e","#8a6426","#fff3cc"),neon=("#0e3a50","#06121f","#2fe0f5","#9a2168","#ff9fd0"),parch=("#3a1c16","#1a0d18","#ffb86c","#a34a16","#fff0d0"))[which]
def sector(k,P,st=""):
    a,b,l,h,hl=WH; r=P.boundingRect(); g=lg(r.x(),r.y(),r.right(),r.bottom(),(0,q(h if st=="over" else a,.93)),(1,q(h if st=="over" else b,.93)))
    if st=="off": k.draw(P,q("#0a0a0e",.86)); k.draw(P,None,q("#b9b4a4",.8),1.2,[4,3]); return
    k.draw(P,g); k.draw(P,None,q("#000000",.5),3); [k.draw(P,None,q(l,al),ww) for ww,al in ((5,.10),)]; k.draw(P,None,hl if st=="over" else l,2.2 if st=="over" else 1.2)
def tpos(cx,cy,r,a): return cx+r*math.sin(math.radians(a)),cy-r*math.cos(math.radians(a))
def lite_sheet():
    W,H=1366,420; k=LI(W,H,S); k.sheet=1; C.update(lite_c); p=k.p
    for x,d in ((0,1),(683,0)): p.fillRect(QRectF(x,0,683,H),q("#26313a" if d else "#d6c9ab")); [p.fillRect(QRectF(x+i*50,0,1,H),q("#5d7383" if d else "#8a7a58",.4)) for i in range(14)]
    for i in range(0,H,50): p.fillRect(QRectF(0,i,683,1),q("#5d7383",.4)); p.fillRect(QRectF(683,i,683,1),q("#8a7a58",.4))
    cx,cy=190,210                                     # wheel of attacks
    for i,(t,u,ic,st) in enumerate((("Атака",("+6","1d6+4"),0,"over"),("Двойная",("+2/−3","1d6+4"),"double","off"),("Меткая",("+8","1d6+4"),"aimed",""),("Агрессивная",("+4","1d6+8"),"aggr",""))):
        a=i*90; sector(k,sec(cx,cy,62,128,a-45,a+45),st)
        for j in(0,1): sector(k,sec(cx,cy,128,168,a-45+45*j,a+45*j),st if j==0 or st=="off" else ""); X,Y=tpos(cx,cy,148,a-22.5+45*j); k.txt(X,Y+4.5,u[j],12,700,"num" if st!="off" else "#ece8de","c")
        X,Y=tpos(cx,cy,96,a); c="num" if st!="off" else "#ece8de"
        if ic: line(k,SL[ic],X-10,Y-22,20,c)
        else: k.icon("sword",X-10,Y-22,20,"#ffffff")
        if t=="Агрессивная": k.txt(X,Y+11,"Агрес-",12,600,c,"c"); k.txt(X,Y+25,"сивная",12,600,c,"c")
        else: k.txt(X,Y+14,t,12,600,c,"c")
    P=k.circ(cx,cy,56) if which!="neon" else k._c(cx,cy,56); sector(k,P); L=QPainterPath(QPointF(cx-54,cy-12)); L.lineTo(cx+54,cy-12); L.moveTo(cx,cy-12); L.lineTo(cx,cy-55); k.draw(L,None,WH[2],1.1); k.txt(cx-24,cy-22,"+6",13,700,"num","c"); k.txt(cx+24,cy-22,"Урон",12,600,al="c"); k.icon("sword",cx-10,cy-4,20,"#ffffff"); k.txt(cx,cy+31,"Меч",12,600,al="c")
    cx,cy=1166,210                                    # wheel of a pet
    A=(("Укус","бросок",-36,36,1),("Стойкость","+5",36,108,0),("Рефлекс","+5",108,180,0),("Воля","+1",180,252,0),("ББМ","+2",252,324,0))
    for t,b,a0,a1,at in A:
        sector(k,sec(cx,cy,60,135 if at else 190,a0,a1),"over" if at else "")
        if at:
            for j,(v,n) in enumerate((("+2","попад."),("1d6+1","урон"))): sector(k,sec(cx,cy,135,190,-36+36*j,36*j)); X,Y=tpos(cx,cy,163,-18+36*j); k.txt(X,Y,v,14,700,"num","c"); k.txt(X,Y+15,n,12,al="c")
        X,Y=tpos(cx,cy,100 if at else 126,(a0+a1)/2); k.txt(X,Y,t,14,700,"num","c"); k.txt(X,Y+17,b,13 if at else 15,700,"num","c")
    P=k.circ(cx,cy,54) if which!="neon" else k._c(cx,cy,54); sector(k,P); k.txt(cx,cy-2,"Волк",15,700,"num","c"); k.txt(cx,cy+16,"9 / 13",13,al="c")
    def pop(x,y,w,h):
        P=k.notch(x+.5,y+.5,w-1,h-1,8) if which=="gold" else k.path([(x+10,y),(x+w,y),(x+w,y+h-12),(x+w-12,y+h),(x,y+h),(x,y+10)]) if which=="neon" else k.rr(x+.5,y+.5,w-1,h-1,16); k.draw(P,lg(0,y,0,y+h,(0,q(WH[0],.97)),(1,q(WH[1],.97)))); k.draw(P,None,q("#000000",.5),3); k.draw(P,None,q(WH[2],.15),6); k.draw(P,None,WH[2],1.4)
    pop(400,20,250,116); k.txt(414,43,"ХП",14,700); k.txt(636,43,"31 / 42",15,700,"num","r"); field_l=k.rr(414,54,222,26,5); k.draw(field_l,"#05060a",WH[2],1.6); k.txt(423,72,"12",14,700,"num"); [k.button(414+i*76,94,70,25,t,"",12) for i,t in enumerate(("Урон","Лечить","Задать"))]
    pop(400,150,226,100); rows(k,414,173,198,"Попадание","+6",(("ББА","+4"),("Ловкость","+4"),("Мораль","−2")))
    x=412; [k.jewel(x+i*28,282,t,i<2) for i,t in enumerate("123")]; k.jewel(x+88,282,"Р",True,True); k.button(530,270,102,25,"Раунд 2","",12); k.txt(400,322,"действия, реакция, раунд",12,600,"#ffffff")
    k.status(400,336,140,24,"Благословение 3",True,12); k.button(548,336,86,24,"+ Статус","dash",12); k.button(400,372,118,25,"Остальное","",13)
    k.p.setOpacity(1); pop(705,20,240,116); k.txt(719,43,"Воля",14,700); k.txt(931,43,"+3",16,700,"num","r"); k.txt(719,66,"Основа",13); k.txt(931,66,"+2",13,700,"num","r"); k.txt(719,86,"Мудрость",13); k.txt(931,86,"+1",13,700,"num","r"); k.button(719,100,212,25,"против страха +5","",12)
    # «насквозь»: the plate is lighter, the mark says that clicks go through
    k.p.setOpacity(.62); k.glass(705,160,240,40,False); k.p.setOpacity(1); k.txt(720,184.5,"КД",12); k.txt(742,186,"18 / 20",16,700,"num"); k.draw(k.rr(822,169,112,22,11),"#101014","#ffffff",1.2,[3,2]); k.txt(846,184.3,"насквозь",12,700,"#ffffff"); k.poly([(832,173),(841,181),(836.8,181.5),(839,186),(836.6,187),(834.6,182.6),(832,185)],q("#ffffff"))
    k.status(705,220,132,24,"Уязвимость ×1",False,12); k.button(845,220,100,24,"Начать бой","",12)
    x=717; [k.jewel(x+i*28,272,t,i<2) for i,t in enumerate("123")]; k.jewel(x+88,272,"Р",True,True); k.cell(833,260,112,24,hot=True); k.txt(842,276.3,"Рефлекс",12,600); k.txt(938,277.3,"+7",15,700,getattr(k,"savec","num"),"r",shadow=False)
    k.glass(705,300,118,29,False); k.txt(715,315.5,"Волк",12,600); k.txt(813,315.5,"9 / 13",12,600,"num","r"); k.thin(715,320,98,5,.7)
    report(k); k.save(f"out/sheet_{which}_2.png")
if __name__=='__main__': main_sheet(); lite_sheet()
if __name__=='__main__': import cv2; cv2.imwrite(f"out/sheet_{which}.png",np.vstack([cv2.imread(f"out/sheet_{which}_{i}.png") for i in(1,2)]))
