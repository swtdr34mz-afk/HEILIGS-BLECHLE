"""The front (1 unit = 100 panel units; 15 x 9.6): cheeks of bassoon maple, the case's window, the velvet rail, the grenadilla deck.
   python3 front.py OUTDIR PERCENT SAMPLES panel|knob|pearl|look"""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import common as C; from common import *
out=sys.argv[1]; pct=int(sys.argv[2]); spp=int(sys.argv[3]); what=sys.argv[4]; D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'fonts','')
s=C.reset(8); W,H=15.0,9.6
U=lambda x,y:(x/100-W/2,H/2-y/100)          # panel units -> scene
maple=mat('maple',(.018,.021,.027),.30,.9,.20,14,.12,coat=.3); lac=mat('lac',(.010,.010,.012),.10,0,.01,3,.04,coat=1)
gren=mat('gren',(.020,.023,.029),.42,.75,.45,55,.12); grenk=wood('grenk',(.008,.006,.005),(.036,.022,.015),.24,.6,2,1.6)
def brushed(name,col,rough,an=.75,axis='X'):
    m=mat(name,col,rough,1,.05,60,.05,stretch=(1,46,1),aniso=an); nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTangent'); t.direction_type='RADIAL'; t.axis='Y' if axis=='X' else 'X'; nt.links.new(t.outputs[0],b.inputs['Tangent']); return m
alu=brushed('alu',(.62,.62,.64),.26); chrome=mat('chrome',(.20,.22,.26),.17,1,rvar=.04); black=mat('black',(.17,.165,.16),.30,1,rvar=.04); gap=mat('gap',(.002,.002,.003),.8)
silver=mat('silver',(.95,.62,.26),.5,0,rvar=0,emit=(1,.56,.17),es=.55); dim=mat('dim',(.30,.33,.40),.5,.5,rvar=0); blk=mat('blk',(.026,.025,.025),.30,0,.05,120,.06,coat=.35)
face=turned('face',(.70,.69,.68),.25); edge=turned('edge',(.52,.40,.25),.10,0); rub=mat('rub',(.010,.010,.011),.55,0,.2,120)
letter=mat('letter',(.95,.60,.24),.24,.75,rvar=.03,emit=(1,.50,.14),es=.16)
fonts={}
def text(t,x,y,z,size,font,m,al='CENTER',sp=1.0,ext=0,bev=0,shear=0):
    f=fonts.setdefault(font,bpy.data.fonts.load(D+font+'.ttf')); c=bpy.data.curves.new('t','FONT'); c.body=t; c.font=f; c.size=size; c.align_x=al; c.align_y='CENTER'; c.space_character=sp; c.extrude=ext; c.bevel_depth=bev; c.bevel_resolution=4; c.shear=shear
    o=bpy.data.objects.new('t',c); C.sc.collection.objects.link(o); q=U(x,y); o.location=(*q,z); c.materials.append(m); return o
def rr(x,y,w,h,r,n=10):
    ps=[]
    for cx,cy,a in ((x+w/2-r,y+h/2-r,0),(x-w/2+r,y+h/2-r,90),(x-w/2+r,y-h/2+r,180),(x+w/2-r,y-h/2+r,270)):
        for i in range(n+1): t=math.radians(a+90*i/n); ps.append((cx+r*math.cos(t),cy+r*math.sin(t)))
    return ps
def slab(outer,holes,z0,z1,m,r=.03):
    cu=bpy.data.curves.new('s','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'
    for ps in [outer]+holes:
        sp=cu.splines.new('POLY'); sp.points.add(len(ps)-1); sp.use_cyclic_u=True
        for p,q in zip(sp.points,ps): p.co=(q[0],q[1],0,1)
    cu.extrude=(z1-z0)/2-r; cu.bevel_depth=r; cu.bevel_resolution=4; cu.offset=-r
    o=bpy.data.objects.new('slab',cu); C.sc.collection.objects.link(o); o.location.z=(z0+z1)/2; cu.materials.append(m); return o
def prect(x,y,w,h,r): q=U(x+w/2,y+h/2); return rr(*q,w/100,h/100,r)
def screw(x,y,z,m=black):
    q=U(x,y); link(lathe([(.082,0),(.082,.02),(.066,.036)],m,40),'s',None,(*q,z)); 
    a=random.uniform(0,3)
    for k in (0,1): box(q[0],q[1],z+.034,.085,.018,.008,gap,0,(0,0,a+k*math.pi/2))
gold=mat('gold',(.80,.50,.20),.16,1,rvar=.04); pearlm=mat('pearlm',(.030,.034,.042),.16,.4,rvar=.05,coat=1)
velvet=mat('velvet',(.012,.014,.019),.45,.8,.35,60,rvar=.08); velvet.node_tree.nodes['Principled BSDF'].inputs['Sheen Tint'].default_value=(.60,.05,.09,1)
KN=.43
def knob(x,y,v=0,par=None):
    """the cap of a big valve: knurled brass, a polished ring, a disc of mother of pearl under the finger"""
    q=U(x,y) if par is None else (0,0); e=bpy.data.objects.new('k',None); C.sc.collection.objects.link(e); e.location=(*q,.0); k=KN; kw=turned('kbrass',(.085,.092,.108),.20,.5)
    kn=lambda t,h:(.017*(abs(((t*56)%1)*2-1))**1.4 if .08<h<.36 else 0)
    link(lathe([(k*1.06,.0),(k*1.09,.02),(k*1.09,.05),(k*1.04,.07),(k*1.0,.075)],chrome,128),'b',None,(0,0,0),par=e)
    link(lathe([(k*1.0,.07),(k*1.02,.10),(k*1.02,.34),(k*.99,.375),(k*.95,.39)],kw,448,flute=kn),'b',None,(0,0,0),par=e)
    link(lathe([(k*.97,.38),(k*.985,.40),(k*.975,.44),(k*.93,.462),(k*.87,.458),(k*.83,.435),(k*.80,.425),(k*.72,.428)],edge,160),'e',None,(0,0,0),par=e)
    link(lathe([(k*.73,.42),(k*.735,.445),(k*.70,.462),(k*.665,.455),(k*.655,.435)],edge,128),'e',None,(0,0,0),par=e)
    link(lathe([(k*.655,.43),(k*.63,.447),(k*.42,.440),(k*.2,.434),(.003,.433)],pearlm,96),'pp',None,(0,0,0),par=e)
    wh=mat('ink',(1,.55,.16),.35,rvar=0,emit=(1,.44,.10),es=1.6); box(0,k*.42,.447,.050,k*.44,.012,wh,.004,par=e); box(0,k*.905,.462,.046,k*.14,.016,wh,.004,par=e)
    e.rotation_euler[2]=math.radians(135-270*v); return e
# ---- the layout (panel units), shared with src/PluginEditor.cpp
YK=818; PX=lambda i:round(50+1400/12*(i+.5))
KN_=[('SLIDE',1),('TONGUE',2),('METAL',3),('BODY',4),('LIFE',5),('VIBRATO',6),('RATE',7),('HALL',8),('SIZE',9),('TAPE',10),('VOLUME',11)]
PEARLS=[(PX(0)-34,y) for y in (776,820,864)]+[(450,661),(1050,661)]
def ticks(x,y,n=11,m=silver):
    for k in range(n):
        a=math.radians(225-270*k/(n-1)); q=U(x,y); L=.055 if k in (0,n//2,n-1) else .032; r=KN*1.24+L/2
        box(q[0]+r*math.cos(a),q[1]+r*math.sin(a),.002,L,.013,.004,m,0,(0,0,a))
def pearl(q):
    link(lathe([(.205,0),(.205,.03),(.19,.055),(.165,.065),(.150,.055),(.146,.02)],chrome,80),'z',None,(*q,0))
    link(lathe([(.143,.0),(.140,.045),(.115,.062),(.06,.052),(.003,.046)],pearlm,64),'l',None,(*q,0))
def panel():
    for sx in (-1,1): box(sx*(W/2-.16),0,-.1,.40,H+.2,.72,maple,.09)
    x0,x1=34,1466
    slab(prect(x0,6,x1-x0,630,.10),[prect(50,44,1400,576,.13)],-.3,.20,gren,.05)
    slab(prect(43,37,1414,590,.19),[prect(51,45,1398,574,.12)],.12,.26,chrome,.03)
    slab(prect(44.5,14,1411,12,.03),[],.1,.206,chrome,.004) if False else None
    # the rail: the case's velvet, the name in gold, the maker's plate and the display
    slab(prect(x0,636,x1-x0,60,.03),[],-.2,.02,gap,.01); q=U(750,657)
    me=bpy.data.meshes.new('v'); bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=400,y_segments=20,size=1)
    for v in bm.verts: xx,yy=v.co.x*7.14,v.co.y*.32; v.co=Vector((xx,yy+q[1]+.0,.045+.008*math.sin(xx*3.1)*math.sin(yy*9+xx)))
    bm.to_mesh(me); bm.free(); link(me,'velvet',velvet,smooth=True)
    for x,w in ((192,2.60),(1278,3.22)):
        q=U(x,661); slab(rr(*q,w,.48,.09),[rr(*q,w-.18,.32,.05)],.05,.19,chrome,.025); box(q[0],q[1],.06,w-.14,.36,.05,gap,0)
    text('HEILIGS BLECHLE',750,661,.085,.36,'BigShoulders-ExtraBold',letter,ext=.012,bev=.0035,sp=1.42)
    # the deck
    slab(prect(x0,692,x1-x0,262,.04),[],-.2,.0,gren,.03)
    a=U(47,705); b=U(1453,941)      # an inlaid line of silver, as on a jewel case
    for xx,yy,ww,hh in ((0,a[1],b[0]-a[0]-.3,.014),(0,b[1],b[0]-a[0]-.3,.014),(a[0],(a[1]+b[1])/2,.014,a[1]-b[1]-.3),(b[0],(a[1]+b[1])/2,.014,a[1]-b[1]-.3)): box(xx,yy,.002,ww,hh,.006,dim,0)
    for x,y in ((47,705),(1453,705),(47,941),(1453,941)): screw(x+(8 if x<700 else -8),y+(8 if y<800 else -8),0,edge)
    def line(xa,xb,y): a=U(xa,y); b=U(xb,y); box((a[0]+b[0])/2,a[1],.002,b[0]-a[0],.012,.004,dim,0)
    def head(tx,i,j):
        xa,xb,y=PX(i)-46,PX(j)+46,734; w=len(tx)*5.7+13; m=(xa+xb)/2; text(tx,m,y,.004,.185,'Barlow-SemiBold',silver,sp=1.35)
        if m-w-6>xa+14: (line(xa,m-w-6,y), line(m+w+6,xb,y))
    for t,i,j in (('PLAY',0,2),('SOUND',3,5),('VIBRATO',6,7),('ROOM',8,9),('OUT',10,11)): head(t,i,j)
    for n,i in KN_: ticks(PX(i),YK); text({'VIBRATO':'DEPTH'}.get(n,n),PX(i),YK+78,.004,.185,'Barlow-Bold',silver,sp=1.04)
    for x,y in PEARLS: q=U(x,y); q=(q[0],q[1]); o0=len(C.sc.objects); pearl(q); 
    for o in C.sc.objects:
        if o.name[:1] in 'zl' and abs(o.location.y-U(0,661)[1])<.01: o.location.z=.05
    for i,ns in ((0,('SOLO','POLY','MPE')),):
        for t,y in zip(ns,(776,820,864)): text(t,PX(i)-6,y,.004,.17,'Barlow-Bold',silver,'LEFT',1.02)
    text('SAG',476,661,.066,.185,'Barlow-Bold',silver,'LEFT',1.06); text('CL',1024,661,.066,.185,'Barlow-Bold',silver,'RIGHT',1.06)
def lights():
    world((.10,.095,.09),.35); room=set(bpy.data.objects)
    area((-7,7,8),(0,0,0),5,2.4,700,(1,.94,.86)); area((8,5,5),(2,-1,0),3,6,40,(1,.92,.84)); area((-13,-3,3),(0,-2,0),3,8,300,(1,.88,.74)); area((0,-13,4),(0,-2,0),14,2,170,(1,.80,.60)); o=area((-3,-1,14),(-1,-1.5,0),10,6,300,(1,.93,.85)); o.visible_glossy=False
    # the turned caps mirror nothing but their own two lamps
    c=bpy.data.collections.new('room')
    for o in C.sc.objects:
        if o.type in('MESH','FONT','CURVE') and not any(m and m.name.split('.')[0]=='none' for m in o.data.materials): c.objects.link(o)
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o not in room: o.light_linking.receiver_collection=c
    def only(names,ls):
        c=bpy.data.collections.new('x')
        for o in C.sc.objects:
            if getattr(o.data,'materials',None) and any(m and m.name.split('.')[0] in names for m in o.data.materials): c.objects.link(o)
        for l in ls:     # an empty collection would mean: everything
            if len(c.objects): l.light_linking.receiver_collection=c
            else: bpy.data.objects.remove(l)
    only(('chrome','wash','edge','gold'),(area((0,0,16),(0,0,0),16,12,85,(1,.95,.90)),area((-5,3,13),(-3,1,0),5,2,170,(1,.95,.88)),area((-6,7,11),(0,0,0),7,3,430,(1,.95,.88)),area((7,-5,10),(0,0,0),4,5,190,(1,.82,.62)),area((1,2,15),(0,0,0),9,5,90,(1,.96,.92)),area((-12,3,2.5),(0,0,0),4,8,600,(1,.93,.84)),area((12,-6,2.5),(0,0,0),4,8,200,(1,.80,.60)),area((0,-12,3),(0,0,0),14,3,170,(1,.90,.80)),area((0,13,4),(0,0,0),14,2,240,(1,.95,.90))))
    g=float(os.environ.get('CAP','1'))
    only(('none',),(area((-4.2,5.6,14),(0,0,0),1.6,1.2,190*g,(1,.95,.88)),area((4.6,-5.2,14),(0,0,0),1.2,1.4,95*g,(1,.84,.66)),area((0,0,16),(0,0,0),12,12,56*g,(1,.96,.92))))
    only(('black',),(area((-3,4,12),(0,0,0),9,5,260,(1,.94,.86)),area((9,-7,7),(4,-2,0),5,5,120,(1,.88,.74))))
    only(('gren',),(area((-6,3,9),(-3,-3,0),6,2.5,240,(1,.86,.66)),area((6,-8,8),(3,-3.5,0),6,2,120,(1,.70,.45)),area((-6.5,-1.2,13),(-4.2,-2.4,0),5,3.2,62,(1,.93,.84)),area((3,-6,17),(2,-3,0),13,6,26,(1,.90,.80)),area((7.5,-2,13),(6,-3.4,0),3,3,14,(.80,.88,1))))
    only(('velvet','pearlm'),(area((-3,6,11),(-1,-.6,0),12,2.5,150,(1,.94,.86)),))
    only(('grenk',),(area((-3.2,4.2,14),(0,0,0),5,3,330,(1,.94,.86)),area((8,-4,9),(0,0,0),3,5,90,(1,.86,.70))))
C.sc.view_settings.exposure=.35
def camera(x,y,w,h,ppu):
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=max(w,h); o=bpy.data.objects.new('c',c); C.sc.collection.objects.link(o); C.sc.camera=o; o.location=(x,y,20); r=C.sc.render; r.resolution_x=round(w*ppu); r.resolution_y=round(h*ppu); r.resolution_percentage=pct
def catch():
    o=box(0,0,-.05,30,30,.1,gren,0); o.is_shadow_catcher=True; C.sc.render.film_transparent=True; C.sc.render.image_settings.color_mode='RGBA'
if what in('panel','look'):
    panel(); camera(0,0,W,H,200)
    if what=='look':
        random.seed(3)
        for n,i in KN_: knob(PX(i),YK,.5+random.uniform(-.25,.25))
    box(0,0,-1,40,40,.1,gap,0); lights(); r=C.sc.render
    if len(sys.argv)>5: x,y,w,h=map(float,sys.argv[5:9]); r.use_border=True; r.use_crop_to_border=True; r.border_min_x=x/1500; r.border_max_x=(x+w)/1500; r.border_min_y=1-(y+h)/960; r.border_max_y=1-y/960
    go(f'{out}/{sys.argv[9] if len(sys.argv)>9 else what}.png',spp)
elif what=='knob':
    catch(); e=knob(750,480); lights(); camera(.07,-.07,1.40,1.40,190); n=96
    for k in (range(n) if len(sys.argv)<6 else map(int,sys.argv[5:])): e.rotation_euler[2]=math.radians(135-270*k/(n-1)); go(f'{out}/knob{k:02d}.png',spp)
# ---- the mixer of the ENSEMBLE: it takes the place of the window (1400 x 576 units from 50,44); shared with src/PluginEditor.cpp
elif what in('mixer','cap'):
    MX=(175,525,875,1225); NAMES=('TUBA','TROMBONE','FRENCH HORN','TRUMPET'); Y0,Y1=246,472; W_=lambda x,y:(50+x,44+y)
    if what=='mixer':
        q=U(750,332); slab(rr(*q,14.2,5.96,.13),[rr(*U(*W_(x,110)),1.66,1.66,.829,24) for x in MX]+[rr(*U(*W_(x,(Y0+Y1)/2)),.085,(Y1-Y0+44)/100,.042) for x in MX],-.3,.0,gren,.012); box(q[0],q[1],-.5,14.4,6.2,.05,gap,0)
        for x in MX:
            c=U(*W_(x,110)); link(lathe([(.80,-.02),(.80,.05),(.825,.085),(.87,.09),(.905,.06),(.915,.0)],chrome,160),'ring',None,(*c,0))
            for k in range(4): a=math.radians(45+90*k); link(lathe([(.030,0),(.030,.010),(.02,.024),(.004,.028)],edge,24),'rv',None,(c[0]+1.02*math.cos(a),c[1]+1.02*math.sin(a),0))
            for db in (6,3,0,-3,-6,-12,-18,-24,-30):
                y=Y1-(db+30)/36*(Y1-Y0); big=db in(0,); e=U(*W_(x,y))
                for sx in (-1,1): box(e[0]+sx*(.37+(.05 if big else 0)),e[1],.002,.20 if big else .12,.018 if big else .012,.004,silver,0)
                if db not in(3,-3): text({-30:'OFF',0:'0'}.get(db,('+' if db>0 else '')+str(db)),W_(x,y)[0]-66,W_(x,y)[1],.004,.15,'Barlow-SemiBold',silver,'RIGHT')
            n=NAMES[MX.index(x)]; text(n,W_(x,522)[0],W_(x,522)[1],.004,.20,'Barlow-Bold',silver,sp=1.08)
        for x in (350,700,1050): e=U(*W_(x,270)); box(e[0],e[1],.002,.012,4.3,.004,dim,0)
        for x,y in ((22,22),(1378,22),(22,554),(1378,554)): screw(*W_(x,y),0,edge)
        lights(); camera(*U(750,332),14,5.76,200); go(f'{out}/mixer.png',spp)
    else:      # a tall, ribbed cap with a hollow for the finger and one lit line
        catch()
        cu=bpy.data.curves.new('c','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; sp=cu.splines.new('POLY'); h=.40; pr=[(-h,0),(-h,.20),(-h+.05,.34),(-.15,.36),(-.07,.325),(0,.305),(.07,.325),(.15,.36),(h-.05,.34),(h,.20),(h,0)]
        sp.points.add(len(pr)-1); sp.use_cyclic_u=True
        for p,(a,b) in zip(sp.points,pr): p.co=(a,b,0,1)
        cu.extrude=.205; cu.bevel_depth=.018; cu.bevel_resolution=4; o=bpy.data.objects.new('capb',cu); C.sc.collection.objects.link(o); o.rotation_euler=(math.radians(90),0,math.radians(90)); cu.materials.append(blk); e=bpy.data.objects.new('k',None); C.sc.collection.objects.link(e); o.parent=e; e.location=(*U(750,480),.0)
        for sy in (-1,1):
            for k in range(4): b=box(0,sy*(.185+.045*k),.374-.004*k,.40,.016,.022,edge if False else black,.004,par=e)
        wh=mat('ink',(1,.55,.16),.35,rvar=0,emit=(1,.44,.10),es=1.6); box(0,0,.331,.415,.028,.012,wh,.003,par=e); lights(); camera(.05,-.05,1.30,1.30,200)
        for k in range(4): e.rotation_euler[2]=math.radians((-.7,.5,.2,-.4)[k]); go(f'{out}/cap{k}.png',spp)
