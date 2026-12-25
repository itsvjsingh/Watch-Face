"""The ship of the dim screen: the same model as sea.py with the cargo sunk into black, the rail catching the light.

    python dim.py x out.png 932 64          (needs Blender's bpy, like sea.py)
"""
import os, sys
sys.argv[1] = "dim"
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sea.py")).read()
i = s.index("    for x in bays[1:]:\n"); j = s.index("    for y in (-15, -5, 5, 15): lamp(H0"); s = s[:i] + s[j:]          # no lamps between the containers
a = "cam = bpy.data.cameras.new"; assert s.count(a) == 1
exec(compile(s.replace(a, """for q in ms: P_=q.node_tree.nodes["Principled BSDF"]; [q.node_tree.links.remove(l) for l in list(P_.inputs["Base Color"].links)]; P_.inputs["Base Color"].default_value=(.012,.014,.017,1); P_.inputs["Roughness"].default_value=.42
for nm in ("deck","g","g2"): bpy.data.materials[nm].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.05,.05,.055,1)
su.energy=2.6; su.color=(.80,.89,1); so.rotation_euler=(math.radians(74),0,math.radians(196)); bg.inputs[1].default_value=.05
rail=mat("rail","#cfd8de",.4,emit=.32); N_=140
for sd in (1,-1):
    ring=[]
    for i in range(N_+1): x=L*i/N_; up=3.2*max(0,(x/L-.86)/.14)**1.3; ring.append((x+9*max(0,x/L-.8)/.2, sd*half(x,1), DK+1.1+up))
    v_=[]; [v_.extend(((x,y,z-1.3),(x,y,z+.25),(x,y-sd*.75,z+.25),(x,y-sd*.75,z-1.3))) for x,y,z in ring]; f_=[(4*i+a,4*i+(a+1)%4,4*i+4+(a+1)%4,4*i+4+a) for i in range(N_) for a in range(4)]; add("rail",v_,f_,rail)
hb=half(0,1); boxes("transom",[(-.4,-hb,DK-.2,.5,hb,DK+1.3)],rail)
""" + a), "sea.py", "exec"))
