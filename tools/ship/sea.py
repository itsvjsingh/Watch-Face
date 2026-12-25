import bpy, bmesh, math, random, sys, numpy as np, time
from mathutils import Vector
mode, out, res, spp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); NIGHT = mode in ("night", "dim"); ALONE = mode in ("mask", "dim")
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; rnd = random.Random(7); L, B, DK = 300., 42.8, 12.
def mat(name, h, rough=.55, metal=0, emit=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]; c = [((int(h[i:i+2], 16) / 255) ** 2.2) for i in (1, 3, 5)] + [1]; p.inputs["Base Color"].default_value = c; p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal
    if emit: p.inputs["Emission Color"].default_value = c; p.inputs["Emission Strength"].default_value = emit
    return m
root = bpy.data.objects.new("ship", None); sc.collection.objects.link(root)
def add(name, vs, fs, m, bevel=0):
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.materials.append(m); me.update(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.parent = root
    if bevel: q = o.modifiers.new("b", "BEVEL"); q.width = bevel; q.segments = 2
    return o
def boxes(name, L_, m, bevel=0):
    vs, fs = [], []
    for x0, y0, z0, x1, y1, z1 in L_:
        n = len(vs); vs += [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]; fs += [(n+3,n+2,n+1,n),(n+4,n+5,n+6,n+7),(n,n+1,n+5,n+4),(n+1,n+2,n+6,n+5),(n+2,n+3,n+7,n+6),(n+3,n,n+4,n+7)]
    return add(name, vs, fs, m, bevel)
def half(x, fl):                                      # half breadth along the ship, wider on deck than at the water near the bow
    t = x / L; b = B / 2
    if t < .10: b *= .80 + .20 * math.sin(t / .10 * math.pi / 2)
    s = (.74 if not fl else .82)
    if t > s: u = (t - s) / (1 - s); b *= (1 - u ** (1.7 if not fl else 2.4)) ** (1.0 if not fl else .72)
    return max(b, .02)
xs = [i * L / 90 for i in range(91)]; lv = [(-3, 0), (0, 0), (DK * .55, .45), (DK, 1), (DK + 1.1, 1)]; vs, fs = [], []
for z, f in lv:
    for sd in (1, -1):
        for x in xs: zz = z + (3.2 * max(0, (x / L - .86) / .14) ** 1.3 if z > 5 else 0); vs.append((x + (f * 9 * max(0, x / L - .8) / .2), sd * (half(x, 0) * (1 - f) + half(x, 1) * f), zz))
n = len(xs)
for a in range(len(lv) - 1):
    for s in (0, 1):
        for i in range(n - 1): p = (2 * a + s) * n + i; q = p + 2 * n; fs.append((p, p + 1, q + 1, q) if s else (p + 1, p, q, q + 1))
    p = 2 * a * n; fs.append((p, p + n, p + 3 * n, p + 2 * n))
add("hull", vs, fs, mat("hull", "#16222e", .5))
a = 3; vs2 = vs[2 * a * n:2 * a * n + 2 * n]; add("deck", [(x, y * .985, z) for x, y, z in vs2], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], mat("deck", "#5a3a34", .85))
# containers
cols = ["#7d2f27","#8a4632","#6d2a28","#2d4a68","#3c617f","#24384f","#a9aba8","#8f8c82","#c3c3bd","#3a5a4e","#9a6a34","#5c6468","#4b2730","#33505c"]; wt = [16, 9, 9, 11, 9, 9, 7, 5, 5, 4, 3, 6, 4, 3]
ms = [mat("c%d" % i, h, .62) for i, h in enumerate(cols)]; lots = {i: [] for i in range(len(cols))}; CL, CW, CH = 12.19, 2.44, 2.6
bays = [8 + i * 14.6 for i in range(3)] + [76 + i * 14.6 for i in range(14)]; pick = lambda: rnd.choices(range(len(cols)), wt)[0]
for b, x in enumerate(bays):
    base = 7 if 3 <= b < 13 else 6 if b < 3 else 19 - b; base = max(2, base); lead = pick(); lead2 = pick(); drop = [rnd.choice([0, 0, 0, 0, 0, 1, 1, 2]) for _ in range(17)]
    if rnd.random() < .3: c0 = rnd.randrange(2, 12); drop[c0:c0 + 4] = [2] * 4
    for r in range(16):
        y = (r - 8) * 2.52
        if max(abs(y), abs(y + CW)) > min(half(x + CL, 1), half(x, 1)) - .2: continue
        for k in range(max(1, base - drop[r])):
            c = lead if rnd.random() < .22 else lead2 if rnd.random() < .2 else pick(); z = DK + 1.8 + k * (CH + .02); jx = rnd.uniform(-.05, .05)
            if rnd.random() < .80: lots[c].append((x + jx, y, z, x + CL + jx, y + CW, z + CH))
            else: lots[c].append((x, y, z, x + 6.05, y + CW, z + CH)); lots[pick()].append((x + 6.14, y, z, x + CL, y + CW, z + CH))
for i, q in lots.items():
    if not q: continue
    o = boxes("cargo%d" % i, q, ms[i]); nt = ms[i].node_tree; nn = nt.nodes.new; ln = nt.links.new; P = nt.nodes["Principled BSDF"]
    geo = nn("ShaderNodeNewGeometry"); tc = nn("ShaderNodeTexCoord"); hs = nn("ShaderNodeHueSaturation"); hs.inputs["Color"].default_value = P.inputs["Base Color"].default_value; mr = nn("ShaderNodeMapRange"); mr.inputs[3].default_value = .55; mr.inputs[4].default_value = 1.35; ln(geo.outputs["Random Per Island"], mr.inputs[0]); ln(mr.outputs[0], hs.inputs["Value"]); mu = nn("ShaderNodeMath"); mu.operation = "FRACT"; m7 = nn("ShaderNodeMath"); m7.operation = "MULTIPLY"; m7.inputs[1].default_value = 7.31; ln(geo.outputs["Random Per Island"], m7.inputs[0]); ln(m7.outputs[0], mu.inputs[0]); m3 = nn("ShaderNodeMapRange"); m3.inputs[3].default_value = .45; m3.inputs[4].default_value = 1.1; ln(mu.outputs[0], m3.inputs[0]); ln(m3.outputs[0], hs.inputs["Saturation"])
    d1 = nn("ShaderNodeTexNoise"); d1.inputs["Scale"].default_value = .45; d1.inputs["Detail"].default_value = 8; d1.inputs["Roughness"].default_value = .7; ln(tc.outputs["Object"], d1.inputs["Vector"]); d2 = nn("ShaderNodeMapRange"); d2.inputs[1].default_value = .48; d2.inputs[2].default_value = .75; d2.inputs[4].default_value = .6; ln(d1.outputs[0], d2.inputs[0]); mx = nn("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[7].default_value = (.085, .07, .058, 1); ln(d2.outputs[0], mx.inputs[0]); ln(hs.outputs[0], mx.inputs[6]); ln(mx.outputs[2], P.inputs["Base Color"])
    w = nn("ShaderNodeTexWave"); w.bands_direction = "X"; w.inputs["Scale"].default_value = 1.15; bp = nn("ShaderNodeBump"); bp.inputs["Strength"].default_value = .6; bp.inputs["Distance"].default_value = .12; ln(tc.outputs["Object"], w.inputs["Vector"]); ln(w.outputs[0], bp.inputs["Height"]); ln(bp.outputs[0], P.inputs["Normal"])
white, grey, glass, orange, red = mat("w", "#eef0ee", .45), mat("g", "#8d9599", .6), mat("gl", "#0b1a26", .1), mat("o", "#f26411", .4), mat("r", "#a8301f", .5)
white = mat("w2", "#c9ccc8", .6); grey = mat("g2", "#6d7376", .7)
boxes("coam", [(x - .5, -min(half(x, 1), half(x + CL, 1)) + 1.4, DK, x + CL + .5, min(half(x, 1), half(x + CL, 1)) - 1.4, DK + 1.7) for x in bays], grey)
boxes("lash", [(x - 1.7, -min(half(x, 1), 20) + .3, DK, x - .8, min(half(x, 1), 20) - .3, DK + 10.5) for x in bays if x < 262], grey)
H0 = 54; boxes("house", [(H0, -17, DK, H0 + 13, 17, DK + 8), (H0 + .6, -15.5, DK + 8, H0 + 12.6, 15.5, DK + 24), (H0 + 2, -14, DK + 24, H0 + 12.2, 14, DK + 27.4), (H0 + 5.6, -B / 2 - .6, DK + 27.4, H0 + 12, B / 2 + .6, DK + 28), (H0 + 5.4, -10, DK + 28, H0 + 11.4, 10, DK + 31), (H0 + 1, -9, DK + 24, H0 + 4, -5, DK + 26.6), (H0 + 6.4, 4, DK + 31, H0 + 8.4, 6.4, DK + 32.2)], white, .1)
boxes("win", [(H0 + 11.35, -9.7, DK + 28.8, H0 + 11.5, 9.7, DK + 30.4), (H0 + 5.6, -10.08, DK + 28.8, H0 + 11, 10.08, DK + 30.4)] + [(H0 + 1.2, -15.6, DK + 9.6 + 2.9 * q, H0 + 12, 15.6, DK + 10.6 + 2.9 * q) for q in range(5)], glass); boxes("roof", [(H0 + 5.8, -9.4, DK + 31, H0 + 11, 9.4, DK + 31.1), (H0 + .9, -15, DK + 24, H0 + 1.95, 15, DK + 24.1)], mat("gr", "#47635a", .8))
boxes("funnel", [(H0 - 7, -5, DK, H0 - 1.4, 5, DK + 27)], mat("fu", "#2b3a4c", .6), .6); boxes("fband", [(H0 - 7.06, -5.06, DK + 19, H0 - 1.34, 5.06, DK + 22.5)], white); boxes("ftop", [(H0 - 6.2, -3.8, DK + 27, H0 - 2.2, 3.8, DK + 28.2)] + [(H0 - 5.6 + 1.9 * q, y, DK + 28, H0 - 4.4 + 1.9 * q, y + 1.2, DK + 30) for q in range(2) for y in (-2.6, 0, 1.6)], mat("bk", "#101010", .9))
boxes("boats", [(H0 + 1.5, -20.4, DK + 7, H0 + 10, -17.6, DK + 9.8), (H0 + 1.5, 17.6, DK + 7, H0 + 10, 20.4, DK + 9.8)], mat("ob", "#b8501f", .5), .8); boxes("mast", [(H0 + 8, -.35, DK + 31, H0 + 8.7, .35, DK + 41), (H0 + 7.8, -3.4, DK + 35, H0 + 8.3, 3.4, DK + 35.4), (H0 + 8.8, -2.2, DK + 37.5, H0 + 9.2, 2.2, DK + 38)], white)
boxes("bowgear", [(283, -6, DK + 3, 286.4, -3, DK + 5.4), (283, 3, DK + 3, 286.4, 6, DK + 5.4), (276, -1, DK + 2, 279, 1, DK + 4), (293, -.3, DK + 4, 293.7, .3, DK + 18), (272, -13, DK + 1, 272.7, 13, DK + 6)] + [(278 + 3 * q, yy_, DK + 2, 279 + 3 * q, yy_ + .9, DK + 3.4) for q in range(3) for yy_ in (-9, 8)], grey, .1); boxes("stern", [(1.5, -13, DK, 5, -9.5, DK + 1.8), (1.5, 9.5, DK, 5, 13, DK + 1.8)], grey, .1)
HEAD = math.radians(19); root.rotation_euler[2] = HEAD; mid = Vector((L / 2, 0, 0)); mid.rotate(root.rotation_euler); root.location = -mid
# sea: simulated waves, the wake painted as foam and as humps
N = 2400; S = 760.; ax = (np.arange(N) + .5) / N * S - S / 2; X, Y = np.meshgrid(ax, ax); c, s = math.cos(HEAD), math.sin(HEAD); U = X * c + Y * s + L / 2; V = -X * s + Y * c; av = abs(V); rg = np.random.default_rng(3)
def fbm(cell, o=6, asp=1):
    t = 0; am = 1; tot = 0; from PIL import Image
    for _ in range(o): g = rg.random((int(S / cell) + 3, int(S / cell) + 3)).astype("float32"); t = t + am * np.array(Image.fromarray(g).resize((N, N), Image.BICUBIC)); tot += am; am *= .62; cell = max(.8, cell / 2)
    return t / tot
sm = lambda q: np.clip(q, 0, 1) ** 2 * (3 - 2 * np.clip(q, 0, 1)); f1, f2 = fbm(14), fbm(5, 5); l1 = 1 - abs(2 * fbm(9, 6) - 1); l2 = 1 - abs(2 * fbm(3.4, 4) - 1); lace = np.maximum(sm((l1 - .86) * 9), .8 * sm((l2 - .86) * 9)); fine = fbm(1.8, 3); back = np.clip(8 - U, 0, None)
Z_ = 1.65; hw = np.interp(np.clip(U, 0, L), xs, [half(x, 0) for x in xs]); f3 = fbm(3, 4); cap = fbm(46, 3)
streak = lambda q, w: np.exp(-(q / w) ** 2)
wk = 17 + back * .085 + 5 * (f1 - .5) * sm(back / 30); churn = sm((wk - av) / 12) * (U < 10) * np.exp(-back / 330); edge = streak(av - wk, 2.6 + back * .02) * (U < 10) * np.exp(-back / 260)
near = np.clip(av - hw, 0, None); side = np.exp(-near / (1.1 + np.clip(L - U, 0, None) * .012)) * sm((U + 150) / 150) * (U < L + 1) * (av > hw - 1.5); bd = np.clip(L - 3 - U, 0, None); arm = streak(av - 3 - bd * .26, 1.2 + bd * .035) * (U < L - 1) * np.exp(-bd / 95); inner = sm((3 + bd * .26 - av) / 14) * (av > hw - 1) * (U < L) * np.exp(-bd / 130) * sm((U + 170) / 170)
tex = sm((f3 - .40) * 4.5) * (.35 + .65 * np.maximum(lace, sm((fine - .48) * 6)))
foam = np.clip(churn * (.22 + .8 * tex) * (.45 + .8 * sm((f1 - .36) * 4)) + edge * tex * .9 + side * (.35 + .9 * tex) + arm * tex * 1.25 + inner * lace * .55 * sm((f1 - .42) * 5), 0, 1); aer = np.clip(churn * .95 + side * .5 + arm * .3 + inner * .28, 0, 1); hgt = .5 + .3 * arm + .15 * edge + .10 * churn * (f3 - .5)
def img(name, chans):
    im = bpy.data.images.new(name, N, N, float_buffer=True, is_data=True); a = np.ones((N, N, 4), "float32"); [a.__setitem__((..., i), q) for i, q in enumerate(chans)]; im.pixels.foreach_set(a.ravel()); im.pack(); return im
I = img("wake", (foam, aer, hgt))
bpy.ops.mesh.primitive_plane_add(size=1); sea = bpy.context.object; om = sea.modifiers.new("o", "OCEAN"); om.geometry_mode = "GENERATE"; om.repeat_x = om.repeat_y = 2; om.resolution = om.viewport_resolution = 24; om.spatial_size = 380; om.size = 1; om.wave_scale = 1.5; om.choppiness = 1.2; om.wind_velocity = 8.5; om.wave_alignment = .35; om.wave_direction = math.radians(200); om.random_seed = 4; om.time = 3; om.use_normals = False; om.wave_scale_min = .01
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); bb = [sea.matrix_world @ Vector(q) for q in sea.evaluated_get(dg).bound_box]; print("sea", min(q.x for q in bb), max(q.x for q in bb)); sea.location.x -= (min(q.x for q in bb) + max(q.x for q in bb)) / 2; sea.location.y -= (min(q.y for q in bb) + max(q.y for q in bb)) / 2
m = bpy.data.materials.new("sea"); m.use_nodes = True; nt = m.node_tree; P = nt.nodes["Principled BSDF"]; nd = nt.nodes.new; lk = nt.links.new; sea.data.materials.append(m)
geo = nd("ShaderNodeNewGeometry"); mp = nd("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / S, 1 / S, 0); mp.inputs["Location"].default_value = (.5, .5, 0); tx = nd("ShaderNodeTexImage"); tx.image = I; tx.extension = "CLIP"; lk(geo.outputs["Position"], mp.inputs[0]); lk(mp.outputs[0], tx.inputs[0]); sep = nd("ShaderNodeSeparateColor"); lk(tx.outputs[0], sep.inputs[0])
sx = nd("ShaderNodeSeparateXYZ"); lk(geo.outputs["Position"], sx.inputs[0]); rp = nd("ShaderNodeMapRange"); rp.inputs[1].default_value = -1.6; rp.inputs[2].default_value = 1.9; lk(sx.outputs[2], rp.inputs[0])
def rgb(h): return [((int(h[i:i+2], 16) / 255) ** 2.2) for i in (1, 3, 5)] + [1]
cr = nd("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = rgb("#041725"); cr.color_ramp.elements[1].color = rgb("#0a3a55"); lk(rp.outputs[0], cr.inputs[0]); mx = nd("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[7].default_value = rgb("#3f8790"); lk(sep.outputs[1], mx.inputs[0]); lk(cr.outputs[0], mx.inputs[6]); m2 = nd("ShaderNodeMix"); m2.data_type = "RGBA"; m2.inputs[7].default_value = (.72, .77, .79, 1); lk(sep.outputs[0], m2.inputs[0]); lk(mx.outputs[2], m2.inputs[6]); lk(m2.outputs[2], P.inputs["Base Color"])
r2 = nd("ShaderNodeMapRange"); r2.inputs[3].default_value = .13; r2.inputs[4].default_value = .8; lk(sep.outputs[0], r2.inputs[0]); lk(r2.outputs[0], P.inputs["Roughness"]); P.inputs["IOR"].default_value = 1.33
ns = nd("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = .30; ns.inputs["Detail"].default_value = 9; lk(geo.outputs["Position"], ns.inputs["Vector"]); b1 = nd("ShaderNodeBump"); b1.inputs["Strength"].default_value = .6; b1.inputs["Distance"].default_value = 1.0; lk(ns.outputs[0], b1.inputs["Height"]); b2 = nd("ShaderNodeBump"); b2.inputs["Strength"].default_value = .8; b2.inputs["Distance"].default_value = 3; lk(sep.outputs[2], b2.inputs["Height"]); lk(b1.outputs[0], b2.inputs["Normal"]); lk(b2.outputs[0], P.inputs["Normal"])
# light
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = rgb("#a9c3d6") if not NIGHT else rgb("#31507d"); bg.inputs[1].default_value = .85 if not NIGHT else .13
su = bpy.data.lights.new("sun", "SUN"); su.energy = 4.2 if not NIGHT else .75; su.angle = math.radians(.8); su.color = (1, .91, .80) if not NIGHT else (.66, .8, 1); so = bpy.data.objects.new("sun", su); sc.collection.objects.link(so); so.rotation_euler = (math.radians(52), 0, math.radians(150 if not NIGHT else 215))
def lamp(x, y, z, e, c, r=.35):
    l = bpy.data.lights.new("l", "POINT"); l.energy = e; l.color = c; l.shadow_soft_size = r; o = bpy.data.objects.new("l", l); sc.collection.objects.link(o); o.parent = root; o.location = (x, y, z)
if NIGHT:
    warm = (1, .70, .38); bulbs = []
    for x in bays[1:]:
        for y in (-1, 1): h_ = min(half(x, 1), 20) - .6; lamp(x - 1.3, y * h_, DK + 21, 5200 * rnd.uniform(.5, 1.3), warm, .2)
    for y in (-15, -5, 5, 15): lamp(H0 + 13.6, y, DK + 21, 1800, warm); lamp(H0 - .8, y, DK + 15, 1500, warm)
    lamp(4, 0, DK + 7, 2500, warm); lamp(282, 0, DK + 12, 2600, warm); lamp(H0 + 8, 18, DK + 12, 1200, warm); lamp(H0 + 8, -18, DK + 12, 1200, warm)
    boxes("nr", [(H0 + 8, B / 2 + .5, DK + 28, H0 + 9.6, B / 2 + 1.6, DK + 29)], mat("nr", "#ff1a10", emit=70)); boxes("ng", [(H0 + 8, -B / 2 - 1.6, DK + 28, H0 + 9.6, -B / 2 - .5, DK + 29)], mat("ng", "#10ff50", emit=45)); lamp(H0 + 9, B / 2 + 3, DK + 28, 700, (1, .05, .03)); lamp(H0 + 9, -B / 2 - 3, DK + 28, 220, (.03, 1, .25)); boxes("mastl", [(H0 + 8, -.6, DK + 41, H0 + 9.2, .6, DK + 42), (293, -.6, DK + 18, 294.2, .6, DK + 19)], mat("ml", "#fff4dd", emit=90))
    ms_ = bpy.data.materials["gl"].node_tree.nodes["Principled BSDF"]; ms_.inputs["Emission Color"].default_value = (.3, .8, .7, 1); ms_.inputs["Emission Strength"].default_value = .6
if mode in ("dawn", "dusk"):
    su.energy = 2.7 if mode == "dawn" else 3.0; su.color = (1, .66, .52) if mode == "dawn" else (1, .50, .24); so.rotation_euler = (math.radians(68), 0, math.radians(118 if mode == "dawn" else 212)); bg.inputs[0].default_value = rgb("#8f8fc0") if mode == "dawn" else rgb("#a07a92"); bg.inputs[1].default_value = .52
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co; cam.lens = 85; cam.clip_end = 5000; cam.sensor_width = 36; D = 930; tilt = math.radians(20); aim = Vector((-2, -80, 0)); co.location = aim + Vector((0, -math.sin(tilt) * D, math.cos(tilt) * D)); co.rotation_euler = (tilt, 0, 0)
sea.hide_render = ALONE; sc.render.film_transparent = ALONE; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.cycles.adaptive_threshold = .03; sc.render.resolution_x = sc.render.resolution_y = res; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"; sc.view_settings.exposure = .35 if not NIGHT else .9; sc.render.filepath = out; sc.render.image_settings.file_format = "PNG"; sc.render.threads_mode = "AUTO"; t = time.time(); bpy.ops.render.render(write_still=True); print("render s", round(time.time() - t))
