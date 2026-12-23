"""The night city (1 unit = 100 panel units; the window is 14 x 5.76): eight black nickel bells in the front of a gothic machine, cold light from above,
   amber out of the depth, fog. Our own city, no emblem and no figure of anybody else's.   python3 night.py OUT.png PERCENT SAMPLES"""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import common as C; from common import *
out=sys.argv[1]; pct=int(sys.argv[2]); spp=int(sys.argv[3]); s=C.reset(7); W,H=14.0,5.76; rnd=random.Random(3)
nickel=mat('nickel',(.115,.125,.145),.10,1,.010,9,rvar=.05,coat=.4); inner=mat('inner',(.46,.27,.105),.115,1,.012,8,rvar=.05,coat=.3); rimm=mat('rimm',(.66,.46,.24),.10,1,rvar=.04); amberm=mat('amberm',(.80,.42,.12),.14,1,rvar=.05)
steel=mat('steel',(.030,.034,.042),.36,.85,.22,16,rvar=.13); stone=mat('stone',(.006,.007,.010),.6,.2,.6,9,rvar=.12); pipe_=mat('pipe',(.10,.11,.13),.20,1,.05,20,rvar=.08); throat=mat('throat',(.001,.001,.001),1); black=mat('blk',(.002,.0025,.004),.9)
lit=mat('lit',(0,0,0),1,rvar=0,emit=(1,.42,.09),es=2.2); hot=mat('hot',(0,0,0),1,rvar=0,emit=(1,.36,.055),es=3.2)
def ringed(pr,m,n,sharp=80):
    me=lathe(pr,m,n,sharp=sharp); bm=bmesh.new(); bm.from_mesh(me); f=max(bm.faces,key=lambda f:len(f.verts)); bmesh.ops.delete(bm,geom=[f],context='FACES_ONLY'); bm.to_mesh(me); bm.free(); me.update(); return me
def bell(x,y,z,R,bore,L,tilt=(0,0),n=192):
    g=.72; d0=(bore/R)**(1/g); d0=L*d0/(1-d0); a=R*d0**g; e=bpy.data.objects.new('b',None); C.sc.collection.objects.link(e); e.location=(x,y,z); e.rotation_euler=(*tilt,0)
    pr=[(a/(L*((1-i/64)**2.4)+d0)**g,-L*((1-i/64)**2.4)) for i in range(65)]; pr[-1]=(R*.985,-.004); link(ringed(pr,inner,n),'bell',None,par=e)
    rr=R*.018+.010; link(ringed([(R-rr*.6+rr*math.cos(q)*1.25,rr*.2+rr*math.sin(q)) for q in [math.pi*1.15-2*math.pi*i/20*.92 for i in range(21)]],rimm,n),'rim',None,par=e)
    for q,m in ((.80,black),(.785,amberm),(.77,black)): d=(a/(R*q))**(1/g)-d0; link(ringed([(R*q-.006,-d+.0),(R*q-.002,-d+.007),(R*q+.006,-d+.005)],m,n),'line',None,par=e)
    if R>2:
        link(ringed([(R*1.02,-.55),(R*1.10,-.55),(R*1.115,-.50),(R*1.115,-.36),(R*1.09,-.30),(R*1.04,-.30),(R*1.02,-.34)],steel,160),'col',None,par=e); rv=lathe([(.026,0),(.026,.010),(.020,.024),(.008,.030)],rimm,16)
        for i in range(48): q=2*math.pi*(i+.5)/48; link(rv,'rv',None,(R*1.068*math.cos(q),R*1.068*math.sin(q),-.30),par=e)
    link(lathe([(bore*1.4,-L*.995),(.001,-L*.995)],throat,48),'throat',None,par=e); return e
def pipe(ps,r,m):
    c=bpy.data.curves.new('p','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=6; c.resolution_u=20; sp=c.splines.new('BEZIER'); sp.bezier_points.add(len(ps)-1)
    for b,p in zip(sp.bezier_points,ps): b.co=p; b.handle_left_type=b.handle_right_type='AUTO'
    o=bpy.data.objects.new('pipe',c); C.sc.collection.objects.link(o); c.materials.append(m); return o
B=[('CONTRABASS',0,-.42,0,2.06,.15,4.6),('TUBA',-3.62,-1.12,.35,1.50,.13,3.8),('HORN',3.62,-1.12,.35,1.50,.075,3.2),('EUPH',-5.85,.42,.1,1.06,.09,3.0),('BASSBONE',5.85,.42,.1,1.06,.08,2.8),('TROMBONE',5.95,-1.92,.75,.78,.065,2.4),('FLUGEL',-5.95,-1.92,.75,.78,.055,1.9),('TRUMPET',-3.02,1.12,.2,.56,.05,1.6)]
for n,x,y,z,R,bore,L in B: bell(x,y,z,R,bore,L,(-y*.02,x*.014))
# ---- the front: fins like a skyscraper of the thirties, stepped towards the middle, ribs, rivets, pointed arches
box(0,-2.1,-2.4,16,4.2,.3,stone,.02); rw=random.Random(11); xw=-7.6
while xw<7.6: ww=rw.uniform(.16,.42); hw=rw.uniform(.25,1.35)*(.75+.35*math.cos(xw*.42)); box(xw+ww/2,hw/2-.05,-2.45-.1*rw.random(),ww*1.02,hw+.1,.3,stone,.012); (link(lathe([(ww*.16,0),(.003,.22+.3*rw.random())],stone,6),'spire',None,(xw+ww/2,hw,-2.45),(math.radians(-90),0,0)) if rw.random()<.4 else None); xw+=ww
def fin(x,top,w,z,m=steel):
    h=top+3.2; box(x,top-h/2,z,w,h,.5,m,.03); box(x,top-h/2,z+.28,w*.42,h+.1,.16,m,.03)
    for k,(ww,hh) in enumerate(((.74,.34),(.46,.36),(.22,.46))): box(x,top+.17+k*.33,z,w*ww,hh,.40-.08*k,m,.02)
    link(lathe([(w*.10,0),(w*.05,.35),(.004,.95)],m,8),'spire',None,(x,top+1.1,z),(math.radians(-90),0,0))
    for j in range(int(h/.32)): 
        for sx in (-1,1): link(RV,'rv',None,(x+sx*w*.36,top-.2-j*.32,z+.25))
RV=lathe([(.026,0),(.026,.008),(.018,.022),(.006,.026)],pipe_,12)
for k in range(9):
    x=.0+k*.86; t=1.55-.22*k+(.45 if k%2==0 else 0)+(.7 if k in(5,8) else 0)
    for sx in ((1,) if k==0 else (-1,1)): fin(sx*x,min(t,2.0),.52 if k%2 else .66,-1.75-.10*(k%2))
for sx in (-1,1):      # flying buttresses and pipes
    for r,z in ((2.50,-.75),(2.68,-.95)): pipe([(sx*r*math.cos(q),-.42+r*math.sin(q),z) for q in [math.radians(a) for a in range(-80,81,20)]],.075 if r<2.8 else .055,pipe_)
    for i,x in enumerate((2.05,2.25,2.45)): pipe([(sx*x,-3.2,-.5-.1*i),(sx*x,-2.0,-.5-.1*i),(sx*(x+.25),-1.5,-.9),(sx*(x+.3),-.2,-1.2)],.06,pipe_)
    pipe([(sx*7.2,-.35,-.6),(sx*5.4,-.38,-.5),(sx*4.9,.2,-.7),(sx*4.75,3.2,-.9)],.09,pipe_); pipe([(sx*7.2,-.55,-.6),(sx*5.3,-.58,-.55),(sx*4.65,.2,-.8),(sx*4.52,3.2,-1.0)],.06,pipe_)
# pointed windows, lit from inside, in the machine's front
def lancet(x,y,w,h,z):
    bm=bmesh.new(); ps=[(-w/2,0),(w/2,0),(w/2,h*.70),(w*.30,h*.88),(0,h),(-w*.30,h*.88),(-w/2,h*.70)]; bm.faces.new([bm.verts.new((*p,0)) for p in ps]); me=bpy.data.meshes.new('w'); bm.to_mesh(me); bm.free(); link(me,'lan',hot,(x,y,z)); 
    for k in (-1,1): box(x+k*(w/2+.022),y+h*.36,z+.03,.05,h*.80,.10,steel,.008)
    box(x,y+h*.45,z+.02,.018,h*.95,.03,steel,0); box(x,y+h*.34,z+.02,w,.018,.03,steel,0); box(x,y+h*.62,z+.02,w,.018,.03,steel,0)
for x,y,w,h in ((-4.72,1.05,.17,.62),(-4.40,1.05,.17,.78),(4.72,1.05,.17,.62),(4.40,1.05,.17,.78),(-4.90,-2.62,.13,.62),(4.90,-2.62,.13,.62),(-5.02,-.62,.11,.40),(5.02,-.62,.11,.40),(-2.28,.42,.12,.46),(3.02,.80,.16,.60),(3.30,.80,.16,.78),(3.58,.80,.16,.60),(2.28,.42,.12,.46)): lancet(x,y,w,h,-1.05)
# valves: three big pistons left and right of the great bell, the slide of a trombone
def valve(x,y,z,r,h):
    q=(math.radians(-90),0,0); link(lathe([(r*1.08,0),(r*1.18,.02),(r*1.18,.11),(r*1.02,.14),(r,.17),(r,h-.17),(r*1.02,h-.14),(r*1.2,h-.12),(r*1.2,h-.03),(r*1.05,h),(r*.5,h+.04),(.001,h+.04)],nickel,64),'case',None,(x,y,z),q)
    link(lathe([(r*.2,0),(r*.2,.20),(r*.62,.21),(r*.70,.24),(r*.68,.30),(r*.5,.32),(.001,.325)],rimm,48),'stem',None,(x,y+h,z),q)
for sx in (-1,1):
    for k in range(3): valve(sx*(2.02+.0)+(k-1)*.30,-3.05,.75-.0,.115,.62)
# ---- the city behind, and the sky
def tower(x,w,h,z,seed):
    r=random.Random(seed); y0=-1; box(x,y0+h/2,z,w,h,.6,black,0); box(x,y0+h+.12,z,w*.62,.3,.5,black,0); box(x,y0+h+.36,z,w*.34,.4,.4,black,0); link(lathe([(w*.08,0),(.004,.7)],black,6),'sp',None,(x,y0+h+.5,z),(math.radians(-90),0,0))
    for i in range(int(w/.10)):
        for j in range(int(h/.15)):
            if r.random()<.10: box(x-w/2+.07+i*.10,y0+.1+j*.15,z+.31,.034,.065,.01,lit,0)
for i in range(26): tower(-7.4+i*.6+rnd.uniform(-.1,.1),rnd.uniform(.38,.70),rnd.uniform(1.9,3.35),-4.2-.4*(i%3),i)
sky=mat('sky',(0,0,0),1,rvar=0,emit=(1,1,1),es=1); nt=sky.node_tree; L=nt.links.new; tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.22,.55,1); L(tc.outputs['Object'],mp.inputs[0]); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.4; n.inputs['Detail'].default_value=9; n.inputs['Distortion'].default_value=.7; L(mp.outputs[0],n.inputs[0]); rp=nt.nodes.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].position=.36; e[0].color=(.006,.012,.026,1); e[1].position=.72; e[1].color=(.085,.165,.30,1); L(n.outputs['Fac'],rp.inputs[0]); L(rp.outputs[0],nt.nodes['Principled BSDF'].inputs['Emission Color']); box(0,0,-6.5,22,12,.1,sky,0)
# ---- fog and beams: thin veils of light between the layers
def veil(ps,z,col,st,soft=1.6):
    me=bpy.data.meshes.new('v'); bm=bmesh.new(); vs=[bm.verts.new((*p,z)) for p in ps]; uv=bm.loops.layers.uv.new('u'); f=bm.faces.new(vs)
    for l,u in zip(f.loops,((0,0),(1,0),(1,1),(0,1))): l[uv].uv=u
    bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=24,use_grid_fill=True); bm.to_mesh(me); bm.free(); m=bpy.data.materials.new('v'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); L=nt.links.new; o=nt.nodes.new('ShaderNodeOutputMaterial'); ad=nt.nodes.new('ShaderNodeAddShader'); em=nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=(*col,1); L(em.outputs[0],ad.inputs[0]); L(nt.nodes.new('ShaderNodeBsdfTransparent').outputs[0],ad.inputs[1]); L(ad.outputs[0],o.inputs[0])
    t=nt.nodes.new('ShaderNodeUVMap'); x=nt.nodes.new('ShaderNodeSeparateXYZ'); L(t.outputs[0],x.inputs[0]); M=lambda op,a,b: (lambda q:([L(v,q.inputs[i]) if hasattr(v,'links') else setattr(q.inputs[i],'default_value',v) for i,v in enumerate((a,b))],q.outputs[0])[1])(nt.nodes.new('ShaderNodeMath')) if False else None
    def ma(op,a,b=0.):
        q=nt.nodes.new('ShaderNodeMath'); q.operation=op
        for i,v in enumerate((a,b)):
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: L(v,q.inputs[i])
        return q.outputs[0]
    side=ma('POWER',ma('SINE',ma('MULTIPLY',x.outputs[0],math.pi)),soft); fall=ma('POWER',ma('SUBTRACT',1.,x.outputs[1]),1.3); L(ma('MULTIPLY',ma('MULTIPLY',side,fall),st),em.inputs[1]); ob=link(me,'veil',m); ob.visible_glossy=False; ob.visible_diffuse=False; ob.visible_shadow=False
veil(((-4.4,-.8),(-3.9,-.8),(.2,4.2),(-2.6,4.2)),-3.9,(.35,.60,1.),.42); veil(((4.6,-.6),(5.0,-.6),(4.4,4.2),(1.9,4.2)),-4.0,(.35,.60,1.),.30)
veil(((-8,-3.2),(8,-3.2),(8,.2),(-8,.2)),-2.02,(1.,.36,.07),.03,.4); veil(((-8,-1.6),(8,-1.6),(8,3.2),(-8,3.2)),-3.2,(.20,.38,.66),.42,.3)
# ---- light: hard and cold from the upper left like a searchlight, amber from the street, a thin blue edge from the right
world((.05,.09,.16),.10)
area((-7,8,9),(0,0,0),2.6,1.6,1050,(.58,.76,1)); area((8,6,5),(1,0,0),1.2,5,380,(.42,.62,1)); area((0,-7.5,7.5),(0,-.3,0),14,1.6,300,(1,.46,.14)); area((-10,-2,3),(-2,0,0),.8,5,240,(1,.48,.16)); area((0,7,3),(0,2,-1),12,.7,300,(.45,.66,1)); area((2.5,3.5,13),(0,0,0),3.5,1.0,120,(.75,.86,1))
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=W; o=bpy.data.objects.new('c',c); C.sc.collection.objects.link(o); C.sc.camera=o; o.location=(0,0,20); r=C.sc.render; r.resolution_x=2800; r.resolution_y=1152; r.resolution_percentage=pct; C.sc.view_settings.exposure=.35; C.sc.cycles.transparent_max_bounces=12
go(out,spp)
