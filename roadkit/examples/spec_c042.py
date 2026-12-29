# spec_c042.py : what Street View shows on km 42.2-44.2 (Selo), in loop metres; notes in survey/km042_044.md.  Used by plants.py, houses.py, things.py
OPEN_=[(42850,42935,-1,9.),(42200,42640,-1,30.),(42200,42330,1,10.),(42540,42830,1,40.),(43150,43250,-1,22.),(43180,43500,1,35.),(43300,43600,-1,9.),(43600,44200,-1,6.),(43600,44200,1,6.)]
BU=[(42330,42530,1,1.6,6,2.4),(42880,43110,1,1.4,6,2.4),(43050,43150,-1,1.6,6,2.2),(43110,43240,1,1.6,5,1.8),(43390,43500,1,1.6,5,1.8),(43500,43590,1,1.6,5,2.4),(42835,42860,1,2,4,1.6)]
EX=[(43553,-8,15,0),(43772,12,14,0),(43779,14,13,0),(43668,9,7,0),(42762,9,3.5,0),(42772,10,3.2,0),(42783,9,3.8,0),(43460,-9,8,0),(44060,10.5,17,1),(44092,-10,14,0),(43740,13,14,1),(43747,16,12,1)]
VIL=[(43626,43738,1),(43753,43866,1),(43893,43987,1),(44047,44135,1),(42604,42645,1),(43925,43982,-1)]      # kerb there: no crumbling edge
SIGNS=[]
RAILS=[(-1,42213,42245),(-1,42257,42290),(-1,42330,42378),(1,42333,42521),(1,42554,42598),(1,42602,42652,4.9),(1,42658,42788),(1,42880,43000),(1,43080,43200),(1,43500,43559),(1,43628,43734,2.3)]
def houses():
    return {1089434354:S(_c,_br,3,f='wwdww/wbbbw/wbbbw',bal=[(.12,.88,3.05),(.12,.88,6.0)],fl=2,rs=.6),1082420128:S(_w,_br,2,f='wwdww/wwbww',bal=[(.3,.7,3.05)],fl=1),
    1082419834:S('XB_CREAM',_to,2,ev=5.4,fh=2.6,barn=1,f='o.o.B.o/......',g='XB_DKW',bands=[(2.7,2.7,'XB_LOG')],bal=[(.02,.98,2.75)],rs=.7),1082420158:S(_w,_gr,2,hip=6.,rs=.9,pl=('XB_BASE',.9),f='wwdww/wwwww'),1082419986:S('XB_DKW',_br,1,ev=3.6,barn=1,f='.B.',rs=.8),
    1082419851:S('XB_DKW',_br,2,ev=5.6,barn=1,f='.B.B./.h.h.',l='.B./...',r='.h./...',g='XB_DKW',rs=.6,pl=('HX_GREY',1.)),1082420003:S(_y,_br,2,f='wwdww/wwbww',bal=[(.3,.7,3.05)],pl=('HX_GREY',.6)),
    348827586:S(_w,_gr,2,f='wwdww/wbbbw',l='www/wbw',bal=[(.1,.9,3.05)],g='XB_DKW',fl=1),1082419837:S(_w,_br,2,f='wGw/wbw',bal=[(.1,.9,3.05)]),
    916299610:S(_w,_ti,2,f='wwdww/wwbww',bal=[(.3,.7,3.05)]),916299612:S(_w,_br,2,g='XB_DKW',f='wwdwwGw/wbbwwww',bal=[(.1,.5,3.05)],fl=1),
    1082420054:S(_w,_sl,2,g='XB_DKW',f='wwdww/wwwww',l='wwdw/wWw',r='wwdw/wWw',fl=1),1082420119:S(_w,_sl,2,f='wwdwww/wwbbww'),
    1082419841:S('XB_OLDW',_to,2,ev=5.2,fh=2.5,f='o.o.d.o/o.o.o.o',l='o.o/o.o',r='o.o/.o.',fr=None,pl=('HX_OLD',.5),rs=.8,),
    1082420043:S(_w,_to,2,f='wwwdwwww/wwwwwwww',rs=.8),1082419826:S(_w,_sl,2,f='waw/www'),1082419917:S(_w,_sl,2,f='wawaw/wwwww'),1082419993:S(_w,_sl,2,f='wwDdDww/wwbbbww',bal=[(.3,.7,3.05)],dorm=2),
    1082419829:S(_w,_to,2,f='oowdowow/wwwwwwww',pl=('XB_RUB',.8),rs=.75,fl=1),1082420110:S('XB_DKW',_br,1,ev=3.8,barn=1,f='.B.h.',l='.h.',r='.h.',rs=.85,g='XB_DKW'),
    1082419908:S(_w,_br,2,f='wGGdww/wwwwww'),1082420112:S(_c,_br,2,f='wwdww/wbbww',bal=[(.2,.6,3.05)],g='XB_DKW'),1082420214:S(_w,_ti,2,f='wwdww/wbbww',bal=[(.2,.65,3.05)]),1082420188:S(_w,_br,2,g='XB_DKW'),1082419946:S(_w,_br,2,g='XB_DKW'),1082419958:S('XB_DKW',_br,1,barn=1,ev=2.6,f='.B.'),
    1082419983:S('HX_BRICK',_sl,2,ev=5.6,g='XB_DKW',f='wwdBw/wwwww',rs=.85,bands=[(3.0,2.6,'XB_DKW')]),1082420153:S('XB_OLDW',_sl,2,g='XB_DKW'),1082419846:S(_w,_sl,2,g='XB_DKW'),
    1082420176:S('HX_BRICK',_gr,1,ev=4.4,barn=1,f='B.B.B.B',rs=.6,bands=[(1.2,3.2,'XB_DKW')],g='XB_DKW')}
SKIP=(1082419800,)      # the bus shelter is built in things()
def yards():
    run(42380,42560,-1,4.6,plank(.01) if 0 else wire(.9)) if 0 else None
    board(42270,-9.,2.,1.1); car(gP(42222,-10.5)[[0,2]],1.2,3); [bale(43206+q*1.45,-15-(q%2)*1.4) for q in range(9)]; green(43832,-13.); bin_(43860,-9.,'green',2); firewood(42353,-9.,3.4,1.5)
    bin_(43935,-7.2,'green',3); [car(gP(u,9.5)[[0,2]],a,c) for u,a,c in((43949,.2,4),(43954.5,.25,1))]
    run(43604,43622,1,6.5,thuja(1.6))
def things():      # C = the loop; module more32's functions, plus edge(), capfence(), busword(), yellow() of things.py
    h='C'; R=lambda a,b,d:edge(a,b,1,d); L=lambda a,b,d:edge(a,b,-1,d)
    def walk(s0,s1,l,W):      # raised pavement behind a bus bay, along a line [(s,l),..]
        s,L_,P=K.line(h,s0,s1,rnd(l),1.); n=out(h,s,L_); y=low(h,s,L_,g1(g_(P),2,mode='nearest')); K.run('1ROAD_KTPAVE','KT_CONCMID',P,[(0,-.15),(0,.1),(.02,.12),(.14,.12)],y,2.,side=n); K.run('1ROAD_KTPAVE','KT_CONCMID',P,[(.14,.12),(W,.14),(W,-.03),(W+.4,-.45)],y,2.,side=n); note('pavement',h,s0,s1,l[0][1])
    # km 42.2-42.65
    sign(h,42209,5.6,[('bendl','tri',.9,.8)],'K'); wall(h,42380,42560,L(42380,42560,1.5),1.7,'KT_STONE',.45,cap=.12,weeds=.4,sc=4.4); capfence(42380,42560,L(42380,42560,1.5),1.7,1.0); drain(h,42380,42560,L(42380,42560,.15),.5)
    sign(h,42555,5.6,[('nostop','round',.6,.6)],'K'); wires(h,[(42240,-24),(42290,-23),(42340,-24)],8.5); [bin_(h,s,9.6,c) for s,c in((42536.2,'KT_WDARK'),(42537.6,'KT_WDARK'))]
    # bus stops 42.595 left and 42.63 right: the bays are free to drive (roads_c042.py), pavement and shelter behind the right one
    walk(42619,42636,[(42619,6.2),(42636,6.1)],2.1); shelter(h,42630,7.4,4.); sign(h,42604,5.6,[('busp','rect',.55,.55)],'K'); busword(42626,4.55,w=.62); [yellow(s,s+1.,3.24,3.36) for s in np.arange(42603,42643,2.)]; [yellow(s,s+1.,-3.16,-3.04) for s in np.arange(42568,42601,2.)]
    # 42.66-43.4
    drain(h,42664,42789,R(42664,42789,.1),.4); wall(h,42840,42846,-6.5,2.,'KT_CONCOLD',.4); kerb(h,43120,43200,L(43120,43200,.1)); drain(h,43120,43200,L(43120,43200,.25),.35); [pole(h,s,l,8.) for s,l in((43285,-14),(43292,9.5),(43345,-24),(43340,26))]
    drain(h,43325,43355,L(43325,43355,.15),.4); wall(h,43325,43355,L(43325,43355,.95),.8,'KT_STONE',.4,weeds=.3)
    # 43.5-43.75
    wall(h,43508,43592,L(43508,43592,.8),1.5,'KT_STONE',.45,cap=.14,weeds=.2,sc=4.); drain(h,43508,43592,L(43508,43592,.12),.45); fence(h,43508,43572,L(43508,43572,1.7),'mesh',2.5); lamp(h,43626.5,6.7); kerb(h,43594,43640,L(43594,43640,.08)); hatch(h,[(43597,-1.4,-.6),(43605,-1.1,-.1),(43614,-.45,-.05)])
    pave(43582,43606,1,1.1); pave(43627,43737,1,1.6)      # along the new retaining wall
    sign(h,43735,-6.2,[('blueinfo','rect',1.2,.8)],'K')
    # 43.75-43.98
    zebra(h,43762,-3.0,2.9,6,3.6); sign(h,43759.3,5.6,[('ped','rect',.6,.6)],'K'); kerb(h,43799,43820,L(43799,43820,.08)); pave(43753,43866,1,1.6); pole(h,43822,7.2,8.)
    [wall(h,a,b,L(a,b,.65),.4,'KT_CONCMID',.25,weeds=.1) for a,b in((43853,43865),(43874.5,43889))]
    lamp(h,43834,7.2); lamp(h,43888.5,7.8); board(h,43890.5,6.2); [pave(a,b,1,2.) for a,b in((43894,43916),(43931,43958),(43968,43986.5))]; [wall(h,a,b,R(a,b,2.35),.65,'KT_CONCMID',.3,weeds=.1) for a,b in((43896,43915.5),(43932,43946))]; [hedge(h,a,b,R(a,b,3.3),1.,.7) for a,b in((43898,43914),(43934,43944))]
    [pave(a,b,-1,1.8) for a,b in((43926,43954.5),(43971.5,43981))]; zebra(h,43970.5,-3.6,2.0,6,3.6); sign(h,43967.2,4.7,[('ped','rect',.6,.6)],'K'); sign(h,43974,-6.1,[('ped','rect',.6,.6)],'I'); lamp(h,43955,5.8)
    # bus stops 44.004 left (flush strip to the stone wall) and 44.02 right (lane behind a grass island)
    kerb(h,44011,44027,R(44011,44027,.08)); walk(43997,44031,[(43997,5.1),(44003,6.75),(44011,8.15),(44020,9.05),(44027,8.45),(44031,7.5)],2.4); shelter(h,44019.5,10.5,3.2)
    [yellow(s,s+1.,-2.96,-2.84) for s in np.arange(44004,44030,2.)]; [yellow(s,s+1.,2.68,2.8) for s in (*np.arange(43988,44010,2.),*np.arange(44028,44036,2.))]
    lamp(h,44022,-7.); wall(h,44004,44029,[(44004,-7.15),(44010,-6.35),(44020,-5.35),(44029,-4.5)],.8,'KT_STONE',.4,cap=.08); chapel(h,44043,-6.8,2.8)
    [pave(a,b,1,1.4) for a,b in((44048,44116.5),(44122,44134))]; lamp(h,44122.8,5.6); wall(h,44183.5,44200,[(44183.5,8.3),(44200,10.1)],.8,'KT_CONCNEW',.3,weeds=0)
    lane_cracks(h,43120,43200,1.4); lane_cracks(h,43330,43495,.9,.2); lane_cracks(h,42200,43100,.35,.05); lane_cracks(h,43760,44195,.4,.1)
