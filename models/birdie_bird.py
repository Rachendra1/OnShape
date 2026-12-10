"""Standing 'Let's Go Birdie' bird, code-CAD (build123d). Units: mm.
Run: python3 models/birdie_bird.py <outdir>  -> STEP + STL per colour and combined."""
import sys, math
from build123d import *

out = sys.argv[1] if len(sys.argv) > 1 else "."
V = lambda *a: Vector(*a)

def spheroid(rxy, rz, c, rot=(0, 0, 0)):
    with BuildPart() as p:
        with BuildSketch(Plane.XZ):
            Ellipse(rxy, rz)
            Rectangle(2 * rxy, 2 * rz, align=(Align.MAX, Align.CENTER), mode=Mode.SUBTRACT)
        revolve(axis=Axis.Z)
    s = p.part
    return Pos(*c) * Rot(*rot) * s

def limb(p0, p1, r0, r1):
    p0, p1 = V(*p0), V(*p1)
    d = p1 - p0
    return Plane(origin=p0, z_dir=d) * Cone(r0, r1, d.length, align=(Align.CENTER, Align.CENTER, Align.MIN))

# ---- base plate + raised text (bird faces -Y, towards the viewer)
base = Cylinder(48, 5, align=(Align.CENTER, Align.CENTER, Align.MIN))
txt = Pos(0, -34, 5) * Text("BIRDIE", font_size=17, font_style=FontStyle.BOLD,
                            align=(Align.CENTER, Align.CENTER), mode=Mode.ADD) if False else None
text = extrude(Pos(0, -33, 5) * Text("BIRDIE", font_size=16, font_style=FontStyle.BOLD,
                                      align=(Align.CENTER, Align.CENTER)), amount=3)
text_back = extrude(Pos(0, 34, 5) * Rot(0, 0, 180) * Text("LET'S GO", font_size=10, font_style=FontStyle.BOLD,
                                      align=(Align.CENTER, Align.CENTER)), amount=3)

# ---- black body parts
body  = spheroid(21, 28, (0, 0, 58))
head  = Pos(0, -8, 98) * Sphere(17)
neck  = limb((0, -2, 78), (0, -6, 92), 13, 12)
beak  = limb((0, -22, 97), (0, -52, 93), 7, 0.6)
beak  = beak + (Pos(0, -30, 97) * Sphere(5.5))
wings = [spheroid(9, 24, (sx * 21, 4, 60), (0, sx * -12, 0)) for sx in (-1, 1)]
crest = [limb((sx * 4, 2, 108), (sx * 14 * k, 30 + 4 * k, 118 + 6 * k), 5, 0.8)
         for k in (0.2, 0.7, 1.2) for sx in (-1, 1)]
brow  = [limb((sx * 4, -20, 107), (sx * 17, -17, 102), 2.6, 2.0) for sx in (-1, 1)]
tail  = [limb((0, 14, 44), (sx * 6, 46, 26 + 8 * (1 - abs(sx))), 6, 1.5) for sx in (-1, 0, 1)]
legs  = [limb((sx * 8, -2, 34), (sx * 8, -4, 5), 2.8, 2.4) for sx in (-1, 1)]
toes  = [limb((sx * 8, -4, 6), (sx * 8 + dx, -4 - 16, 6), 2.2, 1.2) for sx in (-1, 1) for dx in (-7, 0, 7)]
toes += [limb((sx * 8, -4, 6), (sx * 8, 8, 6), 2.2, 1.2) for sx in (-1, 1)]
black = Compound([body, head, neck, beak, *wings, *crest, *brow, *tail, *legs, *toes, base])

# ---- red: breast patch with golf-ball dimples, cap behind head, eye rings
breast = spheroid(16, 22, (0, -12, 56))
for i in range(5):
    for j in range(4):
        a = math.radians(-40 + i * 20); z = 44 + j * 9
        breast = breast - (Pos(math.sin(a) * 17, -12 - math.cos(a) * 15, z) * Sphere(2.4))
cap = Pos(0, 4, 100) * Rot(90, 0, 0) * Cylinder(22, 2.5)
eyering = [Pos(sx * 10, -20, 101) * Sphere(5.0) for sx in (-1, 1)]
red = Compound([breast, cap, *eyering])

# ---- white: eyes, throat crescent, belly stripe, text
eyes = [Pos(sx * 10.6, -22.5, 101) * Sphere(3.8) for sx in (-1, 1)]
pupils = [Pos(sx * 10.8, -25.5, 101) * Sphere(1.8) for sx in (-1, 1)]
throat = Pos(0, -20, 78) * Sphere(6.5)
white = Compound([*eyes, text, text_back])
black = Compound([black, *pupils])

parts = {"black": black, "red": red, "white": white}
for n, p in parts.items():
    export_step(p, f"{out}/birdie_bird_{n}.step"); export_stl(p, f"{out}/birdie_bird_{n}.stl")
whole = Compound([black, red, white])
export_step(whole, f"{out}/birdie_bird_all.step"); export_stl(whole, f"{out}/birdie_bird_all.stl")
bb = whole.bounding_box(); print("bbox", bb.min, bb.max)
