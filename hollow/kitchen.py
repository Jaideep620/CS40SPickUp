"""HOLLOW, shot 1 (kitchen, 10 s).  python kitchen.py OUTDIR [--still N] [--scale 1.0] [--samples 24]"""
import bpy, math, random, sys, argparse
from mathutils import Vector

a = argparse.ArgumentParser(); a.add_argument("out"); a.add_argument("--still", type=int, nargs="*")
a.add_argument("--scale", type=float, default=1.0); a.add_argument("--samples", type=int, default=24)
a.add_argument("--frames", type=int, nargs=2, default=[1, 300]); a.add_argument("--step", type=int, default=1)
args = a.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:])

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
random.seed(4)

def mat(name, col, rough=0.55, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    lin = [c**2.2 for c in col]
    b.inputs["Base Color"].default_value = (*lin, 1); b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*lin, 1); b.inputs["Emission Strength"].default_value = emit
    return m

def empty(name, loc=(0,0,0), parent=None):
    o = bpy.data.objects.new(name, None); S.collection.objects.link(o)
    o.parent = parent; o.location = loc; return o

def box(size, loc, m, parent=None, bevel=0.05, rot=(0,0,0)):
    x,y,z = (s/2 for s in size)
    v = [(i*x,j*y,k*z) for i in (-1,1) for j in (-1,1) for k in (-1,1)]
    f = [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    me = bpy.data.meshes.new("box"); me.from_pydata(v, [], f); me.materials.append(m)
    o = bpy.data.objects.new("box", me); S.collection.objects.link(o)
    o.parent = parent; o.location = loc; o.rotation_euler = rot
    if bevel:
        md = o.modifiers.new("b", "BEVEL"); md.width = min(bevel, min(size)*0.45); md.segments = 4
        for p in me.polygons: p.use_smooth = True
    return o

def character(name, scale, skin, top, legs, hair, spikes=True):
    r = empty(name); r.scale = (scale,)*3
    J = {"root": r}
    hips = J["hips"] = empty("hips", (0,0,1.0), r)
    for s,n in ((-1,"L"),(1,"R")):
        th = J["leg"+n] = empty("leg", (s*0.24,0,0), hips)
        box((0.42,0.42,0.55), (0,0,-0.25), legs, th)
        kn = J["knee"+n] = empty("knee", (0,0,-0.5), th)
        box((0.41,0.41,0.52), (0,0,-0.24), legs, kn)
        box((0.45,0.58,0.16), (0,-0.07,-0.46), mat("shoe",(0.92,0.9,0.88)), kn)
    ch = J["chest"] = empty("chest", (0,0,0.02), hips)
    box((0.98,0.56,1.0), (0,0,0.5), top, ch, 0.11)
    box((0.62,0.14,0.26), (0,0.3,0.86), top, ch, 0.06)
    for s in (-1,1):
        box((0.035,0.035,0.42), (s*0.13,-0.3,0.66), mat("string",(0.95,0.94,0.9)), ch, 0.015)
    for s,n in ((-1,"L"),(1,"R")):
        sh = J["arm"+n] = empty("arm", (s*0.67,0,0.9), ch)
        box((0.36,0.4,0.52), (0,0,-0.2), top, sh, 0.09)
        el = J["elbow"+n] = empty("elbow", (0,0,-0.44), sh)
        box((0.34,0.38,0.38), (0,0,-0.14), top, el, 0.08)
        J["hand"+n] = box((0.32,0.36,0.24), (0,0,-0.42), skin, el, 0.08)
    hd = J["head"] = empty("head", (0,0,1.06), ch)
    box((0.98,0.86,0.86), (0,0,0.43), skin, hd, 0.28)
    white, dark = mat("eyew",(0.97,0.97,0.97),0.25), mat("eye",(0.07,0.04,0.04),0.15)
    for s,n in ((-1,"L"),(1,"R")):
        e = J["eye"+n] = empty("eye", (s*0.2,-0.435,0.42), hd)
        box((0.19,0.04,0.24), (0,0,0), white, e, 0.09)
        box((0.12,0.04,0.17), (0,-0.018,-0.01), dark, e, 0.06)
        box((0.035,0.02,0.04), (0.025,-0.04,0.035), mat("glint",(1,1,1),0.3,2), e, 0.015)
        J["brow"+n] = box((0.22,0.04,0.05), (s*0.21,-0.44,0.62), hair, hd, 0.02)
    J["mouth"] = box((0.2,0.04,0.05), (0,-0.435,0.19), mat("mouth",(0.3,0.08,0.09)), hd, 0.025)
    hr = J["hair"] = empty("hair", (0,0,0.8), hd)
    box((1.06,0.94,0.3), (0,0.03,0.03), hair, hr, 0.14)
    box((1.02,0.24,0.6), (0,0.4,-0.24), hair, hr, 0.11)
    def lock(base, tip, r):
        d = Vector(tip)-Vector(base); L = d.length
        v = [(r*math.cos(i*math.pi/3), r*0.6*math.sin(i*math.pi/3), 0) for i in range(6)] + [(0,0,L)]
        me = bpy.data.meshes.new("lock"); me.from_pydata(v, [], [(i,(i+1)%6,6) for i in range(6)]+[(5,4,3,2,1,0)]); me.materials.append(hair)
        o = bpy.data.objects.new("lock", me); S.collection.objects.link(o); o.parent = hr; o.location = base
        o.rotation_euler = d.to_track_quat("Z","Y").to_euler()
    for i in range(46):                       # top, swept back and sideways
        x,y = random.uniform(-0.45,0.45), random.uniform(-0.3,0.4)
        lock((x,y,0.1), (x*1.35+random.uniform(-0.12,0.12), y+random.uniform(0.05,0.3), random.uniform(0.2,0.42 if spikes else 0.25)), 0.13)
    for i in range(11):                       # fringe, falls over the forehead
        x = -0.46+i*0.092
        lock((x,-0.34,0.16), (x+0.09+random.uniform(-0.05,0.05), -0.53, random.uniform(-0.12,-0.02)), 0.085)
    for s in (-1,1):
        box((0.14,0.5,0.52 if spikes else 0.95), (s*0.51,0.08,-0.2 if spikes else -0.4), hair, hr, 0.07)
    return J

skin = mat("skin",(0.93,0.73,0.6))
ren = character("Ren", 1.0, skin, mat("hood",(0.86,0.42,0.12),0.8), mat("jeans",(0.16,0.19,0.3),0.85),
                mat("hairR",(0.13,0.1,0.13),0.45))
sia = character("Sia", 0.74, skin, mat("pj",(0.55,0.42,0.82),0.8), mat("pj2",(0.3,0.25,0.5),0.85),
                mat("hairS",(0.36,0.17,0.09),0.45), spikes=False)

# room
wall, cab, top, wood = mat("wall",(0.33,0.42,0.52),0.9), mat("cab",(0.19,0.27,0.36)), mat("counter",(0.72,0.66,0.58),0.3), mat("wood",(0.5,0.32,0.2))
for i in range(-6,7):
    for j in range(-8,5):
        box((0.98,0.98,0.1), (i, j, -0.05), mat("tile",(0.45,0.4,0.37) if (i+j)%2 else (0.33,0.3,0.3),0.4), bevel=0.02)
box((14,0.2,7), (0,2.7,3.5), wall, bevel=0)
for x in (-3.6,-2.4,-1.2,1.9,3.1):
    box((1.15,0.8,1.15), (x,2.2,0.57), cab); box((0.06,0.05,0.35), (x+0.4,1.77,0.75), top)
    box((1.15,0.5,1.0), (x,2.36,3.25), cab)
box((3.8,0.95,0.1), (-2.4,2.15,1.2), top); box((2.5,0.95,0.1), (2.5,2.15,1.2), top)
# window with night city
box((2.5,0.06,2.0), (0.4,2.58,2.75), mat("sky",(0.08,0.1,0.28),1,1.2), bevel=0)
for i in range(9):
    h = random.uniform(0.4,1.15); x = -0.72+i*0.28
    box((0.25,0.05,h), (x,2.53,1.75+h/2), mat("bld",(0.04,0.04,0.11),1), bevel=0)
    for k in range(int(h/0.16)):
        if random.random()<0.5: box((0.05,0.02,0.06), (x+random.choice((-0.06,0.06)),2.49,1.85+k*0.16), mat("lit",(1,0.8,0.45),1,3), bevel=0)
for x,z,w,h in ((0.4,3.8,2.7,0.12),(0.4,1.72,2.7,0.12),(-0.9,2.75,0.12,2.1),(1.7,2.75,0.12,2.1),(0.4,2.75,0.07,2.0)):
    box((w,0.14,h), (x,2.5,z), top)
box((1.25,0.9,3.0), (-4.9,2.1,1.5), mat("fridge",(0.82,0.84,0.86),0.25), bevel=0.12)
# clock reading 2:59
cu = bpy.data.curves.new("t","FONT"); cu.body="2:59"; cu.size=0.34; cu.align_x="CENTER"
t = bpy.data.objects.new("clock",cu); S.collection.objects.link(t); t.location=(2.55,2.5,2.32); t.rotation_euler=(math.pi/2,0,0)
cu.materials.append(mat("led",(1,0.18,0.12),1,6))
box((1.05,0.1,0.55), (2.55,2.58,2.44), mat("clk",(0.03,0.03,0.04)))
box((0.9,0.7,0.09), (1.75,0.75,1.0), wood); box((0.12,0.12,1.0), (1.75,0.75,0.5), wood)

# lights
def light(kind, loc, col, power, size=1.0, rot=(0,0,0)):
    l = bpy.data.lights.new("l",kind); l.color=col; l.energy=power
    if kind=="AREA": l.size=size
    else: l.shadow_soft_size=size
    o = bpy.data.objects.new("l",l); S.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; return o
light("AREA",(-2.5,-3.5,4.2),(1,0.78,0.55),190,2.5,(math.radians(52),0,math.radians(-35)))
light("AREA",(3.5,-1,2.5),(0.35,0.45,1),70,2,(math.radians(80),0,math.radians(75)))
light("AREA",(0.4,2.0,3.2),(0.35,0.5,1),60,1.2,(math.radians(-70),0,0))
light("POINT",(-2.4,1.5,2.5),(1,0.65,0.35),45,0.3)
glow = light("POINT",(0,0,0),(0.2,0.9,1),0,0.12)
w = bpy.data.worlds.new("w"); S.world=w; w.use_nodes=True
bg=w.node_tree.nodes["Background"]; bg.inputs[0].default_value=(0.03,0.035,0.07,1)

# ---------- animation ----------
def key(o, f, **kw):
    for k,v in kw.items():
        setattr(o,k,v); o.keyframe_insert(k, frame=f)
D = math.radians
def pose(J, f, **kw):
    for n,v in kw.items():
        key(J[n], f, rotation_euler=tuple(D(c) for c in v))

ren["root"].location=(-0.78,0.1,0); sia["root"].location=(0.78,-0.25,0)
ren["root"].rotation_euler=(0,0,D(24)); sia["root"].rotation_euler=(0,0,D(-20))

# Ren: relaxed, glances over, startles, steps in, waves his hands "no no no"
rest = dict(armL=(0,7,0), armR=(0,-7,0), elbowL=(-10,0,0), elbowR=(-10,0,0), chest=(0,0,0), head=(0,0,0))
pose(ren,1,**{**rest,"armR":(-40,-10,0),"elbowR":(-75,0,0),"head":(10,0,-10)})
pose(ren,70,**{**rest,"armR":(-40,-10,0),"elbowR":(-75,0,0),"head":(10,0,-10)})
pose(ren,86,**{**rest,"head":(-6,0,22),"chest":(-5,0,6)})
pose(ren,108,**{**rest,"head":(8,-9,26),"chest":(9,0,10),"armR":(-28,-28,0),"elbowR":(-55,0,0)})
pose(ren,150,**{**rest,"head":(10,6,28),"chest":(10,0,12),"armL":(-12,14,0),"elbowL":(-45,0,0)})
pose(ren,188,**{**rest,"head":(8,0,26),"chest":(8,0,10)})
pose(ren,222,**{**rest,"head":(6,0,26)})
pose(ren,232,**{**rest,"chest":(4,0,8),"armL":(12,20,0),"armR":(12,-20,0),"elbowL":(-40,0,0),"elbowR":(-40,0,0),"head":(0,0,22)})
pose(ren,243,**{**rest,"chest":(-9,0,8),"armL":(-78,26,0),"armR":(-78,-26,0),"elbowL":(-62,0,0),"elbowR":(-62,0,0),"head":(-5,0,26)})
for i,f in enumerate(range(252,301,8)):
    s = 1 if i%2 else -1
    pose(ren,f,armL=(-80,26+14*s,0),armR=(-80,-26+14*s,0),head=(2,0,22+13*s),chest=(-3,0,8+4*s),elbowL=(-58,0,0),elbowR=(-58,0,0))

# Sia: holds hand up, shakes it, shoves it toward Ren
pose(sia,1,armL=(-18,8,0),elbowL=(-70,0,0),armR=(0,-8,0),elbowR=(-8,0,0),head=(20,0,0),chest=(4,0,0))
pose(sia,14,armL=(-35,12,0),elbowL=(-88,0,0),head=(18,0,-6),chest=(5,0,0))
pose(sia,24,armL=(-58,16,0),elbowL=(-92,0,0),head=(-10,0,-34),chest=(-8,0,-8))
for i,f in enumerate(range(34,82,6)):
    s = 1 if i%2 else -1
    pose(sia,f,armL=(-64+13*s,18,0),elbowL=(-88-10*s,0,0),armR=(-20,-20-8*s,0),head=(-8,4*s,-34),chest=(-6,0,-8+3*s))
pose(sia,100,armL=(-42,10,0),elbowL=(-80,0,0),armR=(0,-8,0),head=(-4,0,-30),chest=(0,0,-8))
pose(sia,172,armL=(-40,10,0),elbowL=(-80,0,0),head=(-10,8,-32),chest=(0,0,-8))
pose(sia,184,armL=(-12,18,0),elbowL=(-52,0,0),head=(8,0,-26),chest=(8,0,-10))
pose(sia,194,armL=(-102,34,0),elbowL=(-12,0,0),head=(-14,0,-36),chest=(-9,0,-16),armR=(18,-24,0))
pose(sia,230,armL=(-96,30,0),elbowL=(-16,0,0),head=(-10,0,-36),chest=(-6,0,-14),armR=(8,-16,0))
pose(sia,300,armL=(-80,24,0),elbowL=(-40,0,0),head=(-2,0,-34),chest=(0,0,-10),armR=(0,-10,0))

def bob(J, spans, f):
    return any(a<=f<=b for a,b in spans)
TALK = {"sia":[(14,32),(38,76),(188,212)], "ren":[(86,112),(122,168),(242,296)]}
for f in range(1,301):
    for J,n,ph in ((ren,"ren",0.0),(sia,"sia",1.7)):
        talking = bob(J,TALK[n],f)
        br = math.sin(f/30*2.2+ph)
        key(J["hips"], f, location=(0,0,1.0+0.014*br))
        op = 0.15+0.85*abs(math.sin(f*0.82+ph)*math.sin(f*0.31+1)) if talking else 0
        key(J["mouth"], f, scale=(1-0.2*op, 1, 1+3.4*op))
        blink = 0.1 if (f+int(ph*31))%83 in (0,1,2) else 1.0
        wide = 1.2 if (J is sia and 14<=f<=80) or (J is ren and f>=232) else 1.0
        for e in ("eyeL","eyeR"): key(J[e], f, scale=(wide,1,blink*wide))
        key(J["hair"], f, rotation_euler=(D(1.6*math.sin(f/9+ph)+(3*math.sin(f/3) if talking else 0)),0,0))
    g = min(1,max(0,(f-6)/20)); surge = 1+2.2*max(0,1-abs(f-196)/16)
    pulse = g*(0.75+0.25*math.sin(f/3.5))*surge
    bpy.context.view_layer.update() if False else None
    key(glow.data, f, energy=18*pulse)
for J,worried,f0 in ((sia,True,14),(ren,True,232)):
    for n,s in (("browL",-1),("browR",1)):
        key(J[n],1,rotation_euler=(0,0,0)); key(J[n],f0-8,rotation_euler=(0,0,0)); key(J[n],f0,rotation_euler=(0,D(s*17),0))

# glowing mark on Sia's left hand
mk = mat("mark",(0.3,0.95,1),0.4,0.0)
for sz,rz in (((0.2,0.035,0.035),45),((0.2,0.035,0.035),-45),((0.035,0.035,0.19),0)):
    for yy in (-0.192,0.192): box((sz[0]*1.3,sz[1],sz[2]*1.3), (0,yy,0), mk, sia["handL"], 0.01, (0,D(rz),0))
es = mk.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for f,v in ((1,0),(6,0),(26,2),(180,2),(196,6),(214,2.4),(300,3)):
    es.default_value=v; es.keyframe_insert("default_value",frame=f)
glow.parent = sia["handL"]; glow.location=(0,-0.45,0)

# camera: hard cuts between shots, slow push inside each
cam = bpy.data.cameras.new("c"); cam.lens=50; co = bpy.data.objects.new("cam",cam); S.collection.objects.link(co); S.camera=co
cam.dof.use_dof=True; cam.dof.aperture_fstop=1.4
def shot(a_,b_,p0,p1,t0,t1,lens):
    for f,p,t_ in ((a_,p0,t0),(b_,p1,t1)):
        q=(Vector(t_)-Vector(p)).to_track_quat("-Z","Y").to_euler()
        key(co,f,location=p,rotation_euler=q); key(cam,f,lens=lens)
        cam.dof.focus_distance=(Vector(t_)-Vector(p)).length; cam.dof.keyframe_insert("focus_distance",frame=f)
shot(1,83,(0.35,-5.2,2.0),(0.5,-4.5,1.9),(0.55,0,1.45),(0.6,0,1.45),60)      # Sia and the hand
shot(84,171,(0.35,-6.4,2.25),(0.15,-5.9,2.15),(-0.05,0,1.65),(-0.1,0,1.7),50)   # two shot
shot(172,231,(-0.75,-4.3,2.3),(-0.35,-3.6,2.0),(0.55,0,1.5),(0.6,0,1.45),58)    # "It's the mark!"
shot(232,300,(0.15,-5.0,2.2),(-0.55,-3.8,2.3),(-0.6,0,2.05),(-0.75,0,2.2),60)   # Ren panics
# camera shake on the surge
for f in range(194,214):
    co.delta_location=Vector((random.uniform(-1,1),0,random.uniform(-1,1)))*0.035*(1-(f-194)/20); co.keyframe_insert("delta_location",frame=f)
for f in (1,193,214): co.delta_location=(0,0,0); co.keyframe_insert("delta_location",frame=f)

S.frame_start, S.frame_end = args.frames; S.render.fps=30
R=S.render; R.engine="CYCLES"; R.resolution_x=int(720*args.scale); R.resolution_y=int(1280*args.scale)
C=S.cycles; C.device="CPU"; C.samples=args.samples; C.use_denoising=True; C.max_bounces=4; C.use_adaptive_sampling=True
R.use_persistent_data=True; S.view_settings.view_transform="AgX"; S.view_settings.look="AgX - Medium High Contrast"
R.image_settings.file_format="PNG"
frames = args.still if args.still else range(args.frames[0], args.frames[1]+1, args.step)
for f in frames:
    S.frame_set(f); R.filepath=f"{args.out}/f{f:04d}.png"; bpy.ops.render.render(write_still=True)
