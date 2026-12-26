"""Top-down Blender scenes for card/props: see docs/floor-view.md"""
import bpy,math,random,sys,os
from mathutils import Vector
import os
O=os.environ.get('PROPS_DIR','/tmp/props/')
os.makedirs(O,exist_ok=True)
name=sys.argv[-2];res=int(sys.argv[-1])
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;C=bpy.context
K=1.9/1080
def W(x,y):return ((x-540)*K,(540-y)*K)
def mat(n,col=(.8,.8,.8),rough=.6,tex=None,uv=False,rep=(1,1),bump=0,bs=400,metal=0,sheen=0,noise=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=next(x for x in N if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*[ (c/255)**2.2 if max(col)>1 else c for c in col],1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if sheen:b.inputs['Sheen Weight'].default_value=sheen
    t=N.new('ShaderNodeTexCoord');src=t.outputs['UV' if uv else 'Generated']
    if tex:
        mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(*rep,1);L.new(src,mp.inputs[0]);i=N.new('ShaderNodeTexImage');i.image=bpy.data.images.load(O+tex);L.new(mp.outputs[0],i.inputs[0]);L.new(i.outputs[0],b.inputs['Base Color'])
    elif noise:
        mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(3,40,3);L.new(t.outputs['Object'],mp.inputs[0]);q=N.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=2.2;q.inputs['Detail'].default_value=8;L.new(mp.outputs[0],q.inputs['Vector'])
        r=N.new('ShaderNodeValToRGB');k=[(c/255)**2.2 for c in col];r.color_ramp.elements[0].color=(*[c*(1-noise) for c in k],1);r.color_ramp.elements[1].color=(*[min(1,c*(1+noise)) for c in k],1);r.color_ramp.elements[0].position=.35;r.color_ramp.elements[1].position=.65;L.new(q.outputs[0],r.inputs[0]);L.new(r.outputs[0],b.inputs['Base Color'])
    if bump:
        q=N.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=bs;q.inputs['Detail'].default_value=3;L.new(t.outputs['Object'],q.inputs['Vector']);u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.004;L.new(q.outputs[0],u.inputs['Height']);L.new(u.outputs[0],b.inputs['Normal'])
    return m
def fin(o,m,loc,rot=0,sm=True):
    o.data.materials.clear();o.data.materials.append(m);o.location=loc;o.rotation_euler[2]=math.radians(rot)
    if sm:
        for p in o.data.polygons:p.use_smooth=True
    return o
def mesh(n,v,f,uv=None):
    me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(n,me);sc.collection.objects.link(o)
    if uv:
        l=me.uv_layers.new()
        for p in me.polygons:
            for i,li in enumerate(p.loop_indices):l.data[li].uv=uv[p.index][i]
    return o
def box(x,y,z,w,d,h,m,rot=0,r=.02,seg=5):
    bpy.ops.mesh.primitive_cube_add(size=1);o=C.object;o.scale=(w,d,h);bpy.ops.object.transform_apply(scale=True)
    b=o.modifiers.new('b','BEVEL');b.width=r;b.segments=seg;return fin(o,m,(*W(x,y),z+h/2),rot)
def rev(x,y,z,prof,m,rot=0,n=96,sub=True):
    v=[];f=[];uv=[];P=len(prof);L=[0]
    for i in range(1,P):L.append(L[-1]+math.dist(prof[i],prof[i-1]))
    for r,h in prof:
        for k in range(n):a=2*math.pi*k/n;v.append((r*math.cos(a),r*math.sin(a),h))
    for i in range(P-1):
        for k in range(n):
            q=(k+1)%n;f.append((i*n+k,i*n+q,(i+1)*n+q,(i+1)*n+k));u0,u1=k/n,(k+1)/n;a,b=L[i]/L[-1],L[i+1]/L[-1];uv.append(((u0,a),(u1,a),(u1,b),(u0,b)))
    return fin(mesh('rev',v,f,uv),m,(*W(x,y),z),rot)
def disc(x,y,z,r,h,m,rot=0,b=.004):return rev(x,y,z,[(1e-4,0),(r-b,0),(r,b),(r,h-b),(r-b*.3,h-b*.3),(r-b,h),(1e-4,h)],m,rot)
def cushion(x,y,z,w,d,h,m,rot=0,seed=1,tilt=0):
    n=48;v=[];f=[];rnd=random.Random(seed);ph=[rnd.uniform(0,6) for _ in range(4)]
    for s in(1,-1):
        for i in range(n+1):
            for j in range(n+1):
                a=2*i/n-1;b=2*j/n-1;pinch=1-.07*(1-abs(a)**2)*abs(b)**6;pin2=1-.07*(1-abs(b)**2)*abs(a)**6
                t=max(0,(1-abs(a)**2.6)*(1-abs(b)**2.6))**.45
                wr=.05*math.sin(5*a+ph[0]+3*b)*math.sin(4*b+ph[1])*(abs(a)+abs(b))/2
                v.append((a*w/2*pin2,b*d/2*pinch,s*h/2*t*(1+wr*2)))
    N=(n+1)**2
    for s in range(2):
        for i in range(n):
            for j in range(n):
                q=[s*N+i*(n+1)+j,s*N+(i+1)*(n+1)+j,s*N+(i+1)*(n+1)+j+1,s*N+i*(n+1)+j+1];f.append(q if s==0 else q[::-1])
    o=fin(mesh('cu',v,f),m,(*W(x,y),z+h/2),rot);o.rotation_euler[0]=math.radians(tilt);return o
def rug(x,y,w,d,m,rot=0,fr=None):
    o=box(x,y,0,w,d,.012,m,rot,.004,2)
    if fr:
        v=[];f=[];rnd=random.Random(4)
        for s in(-1,1):
            for i in range(int(w/.0065)):
                a=-w/2+.003+i*.0065;e=rnd.uniform(-.006,.006);l=.05+rnd.uniform(-.008,.006);k=len(v);t=.0022
                v+=[(a-t,s*d/2,.006),(a+t,s*d/2,.006),(a+t+e,s*(d/2+l),.002),(a-t+e,s*(d/2+l),.002)];f.append((k,k+1,k+2,k+3))
        fin(mesh('fr',v,f),fr,(*W(x,y),0),rot)
    return o
wood=mat('w',(122,78,46),.42,noise=.28);dark=mat('dw',(66,40,26),.4,noise=.25);oak=mat('oak',(196,156,108),.5,noise=.15)
white=mat('wh',(244,242,236),.18);gold=mat('g',(190,142,62),.28,metal=1);linen=mat('ln',(226,216,198),.95,bump=.5,sheen=.3);tea=mat('tea',(150,74,18),.05)
brass=mat('br',(170,120,60),.3,metal=1);fringe=mat('fr',(232,220,194),.95);pk=mat('pk',tex='pakhta.png',uv=True,rough=.12);lg=mat('lg',tex='lagan.png',rough=.12);clay=mat('cl',(186,104,68),.8,bump=.2,bs=80);soil=mat('so',(48,34,24),.95,bump=1,bs=90)
def piala(x,y,z,full=True,s=1):
    p=[(.018,0),(.022,.004),(.022,.010),(.036,.022),(.047,.042),(.052,.062),(.0505,.0625),(.045,.042),(.033,.024),(.001,.016)];rev(x,y,z,[(a*s,b*s) for a,b in p[:6]],pk);rev(x,y,z,[(a*s,b*s) for a,b in p[5:]],white)
    if full:disc(x,y,z+.040*s,.0435*s,.001,tea,b=.0002)
def pot(x,y,z,rot=0,s=1):
    p=[(.04,0),(.045,.006),(.072,.03),(.084,.062),(.078,.094),(.056,.114),(.040,.121)];rev(x,y,z,[(a*s,b*s) for a,b in p],pk)
    rev(x,y,z,[(a*s,b*s) for a,b in((.043,.119),(.043,.124),(.034,.133),(.014,.139),(.006,.142),(.011,.149),(.011,.158),(.0001,.163))],pk)
    def tube(P,rs):
        cu=bpy.data.curves.new('t','CURVE');cu.dimensions='3D';cu.bevel_depth=1;cu.bevel_resolution=8;sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(P)-1)
        for b,q,r in zip(sp.bezier_points,P,rs):b.co=Vector(q)*s;b.radius=r*s;b.handle_left_type=b.handle_right_type='AUTO'
        o=bpy.data.objects.new('t',cu);sc.collection.objects.link(o);cu.materials.append(white if len(P)==5 else BL);o.location=(*W(x,y),z);o.rotation_euler[2]=math.radians(rot)
    tube([(.07,0,.04),(.10,0,.06),(.118,0,.10),(.14,0,.124)],[.017,.012,.009,.007]);tube([(-.066,0,.10),(-.10,0,.112),(-.124,0,.085),(-.112,0,.052),(-.074,0,.034)],[.006]*5)
BL=mat('bl',(16,42,120),.12)
def lagan(x,y,z,r):
    rev(x,y,z,[(r*.5,0),(r*.55,.006),(r*.98,.03),(r,.034)],white);v=[(r*.985,.0335),(r*.8,.018),(r*.6,.009),(.0001,.007)];rev(x,y,z,v,lg)
def fruit(x,y,z,r,c,q=.35):
    m=mat('f',c,q,bump=.06,bs=60);rev(x,y,z,[(r*math.sin(t)*(1+.06*math.sin(t)),r-r*.94*math.cos(t)-(.25*r*math.exp(-((math.pi-t)/.22)**2))) for t in[math.pi*i/28 for i in range(29)]],m,random.randint(0,360))
def grapes(x,y,z,rot,c,n=46):
    m=mat('gr',c,.22);rnd=random.Random(7)
    for i in range(n):
        t=rnd.random()**.8;w=.045*(1-t*.75);a=rnd.uniform(-w,w);b=(t-.5)*.15;q=math.radians(rot);dx=a*math.cos(q)-b*math.sin(q);dy=a*math.sin(q)+b*math.cos(q);bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=rnd.uniform(.0095,.012));fin(C.object,m,(W(x,y)[0]+dx,W(x,y)[1]+dy,z+.012+.026*(1-abs(a)/(w+.01))*rnd.random()))
def plant(x,y,z,n=26,L=.30,col=(52,92,48),seed=2,R=.10,H=.2):
    rev(x,y,0,[(R*.72,0),(R*.8,.01),(R,H),(R*1.06,H),(R*1.06,H+.02),(R*.93,H+.02),(R*.9,H-.02),(.0001,H-.02)],clay);disc(x,y,H-.025,R*.9,.008,soil);rnd=random.Random(seed)
    ms=[mat('lf%d'%i,tuple(c*k for c in col),.38) for i,k in enumerate((.8,1,1.22))]
    for i in range(n):
        u=i/n;a=i*2.39996;l=L*(.55+.5*u)*rnd.uniform(.85,1.1);w=l*.19;up=.9-.75*u;v=[];f=[];S=14
        for s in range(S+1):
            t=s/S;r=.02+l*t;h=l*(up*t-.75*t*t*(.4+u));wd=w*math.sin(math.pi*min(1,.04+t*.96)**.75)
            for k in(-1,-.5,0,.5,1):v.append((r,k*wd,h+abs(k)*wd*.45))
        for s in range(S):
            for k in range(4):q=s*5+k;f.append((q,q+5,q+6,q+1))
        o=fin(mesh('lf',v,f),rnd.choice(ms),(*W(x,y),H-.01+.02*rnd.random()),math.degrees(a)+rnd.uniform(-12,12))
def table(x,y,r,h,m):
    disc(x,y,h-.028,r,.028,m,30,.008)
    for a in(45,135,225,315):
        q=math.radians(a);X,Y=x+math.cos(q)*r*.7/K,y+math.sin(q)*r*.7/K;disc(X,Y,0,.018,h-.02,m)
def books(x,y,z,rot,cols):
    for i,c in enumerate(cols):
        box(x+i*3,y-i*2,z+i*.026,.15-.01*i,.21-.012*i,.025,mat('bk',c,.7,bump=.15,bs=300),rot+i*9,.002,2)
    return z+len(cols)*.026
def chair(x,y,rot,m,cu,leg):
    q=math.radians(rot)
    def P(a,b):return x+(a*math.cos(q)-b*math.sin(q))/K,y-(a*math.sin(q)+b*math.cos(q))/K
    box(*P(0,0),.22,.60,.60,.16,m,rot,.05,8)
    box(*P(0,.33),.12,.76,.16,.62,m,rot,.07,8)
    for s in(-1,1):box(*P(s*.36,-.03),.12,.13,.66,.44,m,rot,.055,8)
    cushion(*P(.02,.13),.40,.44,.40,.16,cu,rot+6,3,28)
def pouf(x,y,r,h,m,top):
    rev(x,y,0,[(.0001,0),(r*.86,0),(r*.99,.04),(r*1.03,h*.5),(r*.97,h-.05),(r*.84,h-.008),(r*.8,h)],m);rev(x,y,0,[(r*.86,h-.012),(r*.84,h+.004),(r*.6,h+.02),(.0001,h+.026)],top)
T=name
if T=='choy':
    suz=mat('suz',tex='suzani.png',rough=.95,bump=.6,sheen=.2);disc(872,262,0,.62,.012,suz,10,.004);table(872,262,.33,.40,wood);z=.40
    lagan(868,205,z,.135);fruit(850,196,z+.012,.040,(196,44,36));fruit(893,196,z+.012,.038,(214,150,46));fruit(872,232,z+.012,.037,(176,36,44));grapes(838,232,z+.02,20,(74,30,62),20)
    pot(955,320,z,205);piala(838,330,z);piala(900,372,z);plant(60,770,0,L=.27)
elif T=='kilim':
    rug(905,330,.95,1.50,mat('buk',tex='bukhara.png',rough=.95,bump=.6,sheen=.2),0,fringe);chair(935,215,-24,linen,mat('ikb',tex='ikat_blue.png',rough=.7,bump=.2),dark)
    disc(700,470,.42,.17,.02,dark,0,.006);disc(700,470,0,.10,.42,dark);piala(655,432,.44);h=books(728,498,.44,20,((150,40,40),(28,60,96)))
elif T=='kurpacha':
    m=mat('ikr',tex='ikat_red.png',rough=.8,bump=.3,rep=(1,1.6));box(985,175,0,.62,1.50,.09,m,0,.04,8)
    v=mat('vel',(120,20,40),.85,sheen=.6,bump=.2);cushion(985,60,.08,.56,.30,.17,v,0,2);cushion(975,190,.08,.44,.42,.15,mat('suz2',tex='suzani.png',rough=.9,bump=.4),14,5)
    box(690,290,.27,.40,.62,.03,wood,0,.012);[box(690+a*85,290+b*140,0,.05,.05,.28,wood,0,.008) for a in(-1,1) for b in(-1,1)]
    lagan(690,205,.30,.12);[fruit(a,b,.31,r_,c) for a,b,r_,c in((674,193,.034,(204,116,44)),(712,198,.035,(176,46,40)),(690,227,.034,(214,162,66)))];pot(672,350,.30,75);piala(738,318,.30);piala(742,392,.30)
elif T=='pouf':
    pouf(900,385,.25,.36,mat('v2',(24,58,104),.9,sheen=.4,bump=.3),mat('suz3',tex='suzani.png',rough=.95,bump=.4));plant(1010,60,0,n=30,L=.32,R=.12,H=.3)
    disc(765,130,.40,.17,.022,oak,20,.006);disc(765,130,0,.03,.40,oak);h=books(745,112,.422,-18,((222,214,196),(150,40,40)));piala(806,172,.422)
sc.render.engine='CYCLES';sc.cycles.samples=int(os.environ.get('SPP','64'));sc.cycles.use_denoising=True;sc.render.film_transparent=True;sc.cycles.max_bounces=5
bpy.ops.mesh.primitive_plane_add(size=6);p=C.object;p.is_shadow_catcher=True;fin(p,mat('fl',(170,145,115),.6),(0,0,0))
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;H=3.6;co.location=(0,0,H);cam.sensor_width=36;cam.lens=36*H/1.9
s=bpy.data.lights.new('s','SUN');s.energy=2.6;s.angle=.22;s.color=(1,.95,.88);so=bpy.data.objects.new('s',s);sc.collection.objects.link(so);so.rotation_euler=(math.radians(-30),math.radians(-34),0)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.86,.93,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.75
sc.view_settings.view_transform='Standard';sc.render.resolution_x=sc.render.resolution_y=res;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.render.filepath=O+name+'.png';bpy.ops.render.render(write_still=True)
