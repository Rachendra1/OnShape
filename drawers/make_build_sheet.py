"""Printable build sheet for Bethany's drawer: a scaled top view with every piece labelled,
plus a parts checklist. Page 1 = full-height layout, page 2 = layout_lowered.
Same orientation as Trevor's paper sketch: the 252B/168B wall on the left, the 35B-28B wall at
the bottom. Data comes from bethany_layout.py (the same data that built the Onshape assemblies).

Usage: python make_build_sheet.py out.pdf [--changes]   (needs matplotlib)
--changes highlights every piece that differs from the original layout and adds a change list.
"""
import re
import sys
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle, FancyBboxPatch

import bethany_layout as lay
from build_assembly_onshape import LOWERED_MIN

INK, BORDER, INNER, LOW, BENT, SPECIAL = "#222222", "#1f5fa8", "#3a3a3a", "#c0392b", "#d68910", "#8e44ad"
WALL = lay.WALL_OFFSET


def num(v):
    return "%g" % round(v, 3)


def lengths(nodes):
    """Divider length for every edge, for a given set of connector positions."""
    out = {}
    for a, b, border, note in lay.E:
        (x1, y1, _), (x2, y2, _) = nodes[a], nodes[b]
        out[(a, b)] = abs(y2 - y1) - lay.NODE if note.startswith("bent") else abs(x2 - x1) + abs(y2 - y1) - lay.NODE
    return out


ORIGINAL = lengths(lay.build_nodes("original"))
CURRENT = lengths(lay.N)
NORTH = lay.N["NW"][1]


SHOW_CHANGES = "--changes" in sys.argv   # highlight what differs from the original layout


def changed(a, b):
    return SHOW_CHANGES and abs(ORIGINAL[(a, b)] - CURRENT[(a, b)]) > 1e-6


def pieces(lowered):
    """Every divider as (a, b, label, kind, length, horizontal)."""
    out = []
    for a, b, border, note in lay.E:
        (x1, y1, _), (x2, y2, _) = lay.N[a], lay.N[b]
        L = round(CURRENT[(a, b)], 3)
        if note.startswith("bent"):
            out.append((a, b, f"{num(L)} bent" + (" low" if lowered else ""), "bent", L, False))
            continue
        if L < lay.MIN_DIVIDER:
            continue
        horizontal = y1 == y2
        if border:
            out.append((a, b, f"{num(L)}B", "border", L, horizontal))
        elif lowered and not horizontal and L >= LOWERED_MIN:
            out.append((a, b, f"{num(L)} low", "low", L, horizontal))
        else:
            out.append((a, b, f"{num(L)}", "inner", L, horizontal))
    return out


def draw_page(pdf, lowered):
    fig = plt.figure(figsize=(11, 8.5))
    title = "Bethany's drawer: lowered version" if lowered else "Bethany's drawer: full-height version"
    fig.text(0.04, 0.955, title, fontsize=17, weight="bold", color=INK)
    fig.text(0.04, 0.925, "Top view, to scale. Numbers are divider lengths in mm (B = border piece). "
             f"Dividers 50 mm tall. Frame outside: {num(469 + 2 * WALL)} x {num(NORTH + 2 * WALL)} mm.",
             fontsize=9.5, color="#555555")
    if any(changed(a, b) for a, b, *_ in lay.E):
        fig.text(0.04, 0.905, "Yellow = changed for the deeper drawer (old length in grey beside it).",
                 fontsize=9.5, color="#9a7d0a", weight="bold")

    ax = fig.add_axes([0.04, 0.05, 0.62, 0.85])
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-30, 499); ax.set_ylim(-34, NORTH + 30)
    # drawer wall outline
    ax.add_patch(Rectangle((-WALL, -WALL), 469 + 2 * WALL, NORTH + 2 * WALL, fill=False, lw=0.8,
                           ec="#999999", ls=(0, (4, 3))))

    colors = {"border": BORDER, "inner": INNER, "low": LOW, "bent": BENT}
    for a, b, label, kind, L, horizontal in pieces(lowered):
        (x1, y1, _), (x2, y2, _) = lay.N[a], lay.N[b]
        c = colors[kind]
        if kind == "bent":
            # S-jog in the middle: straight, curve, straight
            ym = (y1 + y2) / 2
            xs = [x1, x1, x2, x2]; ys = [y1, ym - 24.5, ym + 24.5, y2]
            ax.plot(xs, ys, color=c, lw=4.2, solid_capstyle="butt", zorder=2)
        else:
            ax.plot([x1, x2], [y1, y2], color=c, lw=4.2 if kind != "border" else 3.4,
                    solid_capstyle="butt", zorder=2)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        if kind == "bent":
            mx += 3.5
        hot = changed(a, b)
        ax.text(mx, my, label, rotation=0 if horizontal else 90, ha="center", va="center",
                fontsize=7.6 if L >= 35 else 6.6, color=c, weight="bold", zorder=5,
                bbox=dict(boxstyle="round,pad=0.18", fc="#fff176" if hot else "white", ec="none", alpha=0.95))
        if hot:
            old = ORIGINAL[(a, b)]
            ax.text(mx + (0 if horizontal else 9.5), my + (8 if horizontal else 0), f"was {num(old)}",
                    rotation=0 if horizontal else 90, ha="center", va="center", fontsize=6, color="#888888",
                    zorder=5, bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.9))

    # connectors
    sym = {"BL": ("BL", BORDER), "BT": ("BT", BORDER), "T": ("T", INNER)}
    for name, (x, y, kind) in lay.N.items():
        if kind in sym:
            t, c = sym[kind]
            ax.add_patch(Rectangle((x - 5, y - 5), 10, 10, fc=c, ec="white", lw=0.6, zorder=4))
    tx, ty, _ = lay.N["TT_a"]; sx, sy, _ = lay.N["STEP_T1"]
    for (x, y, w, h), label in [((tx - 3, ty - 5, 24, 10), "double T"), ((sx - 5, sy - 5, 31, 24), "step")]:
        ax.add_patch(FancyBboxPatch((x - 2, y - 2), w, h, boxstyle="round,pad=1", fc=SPECIAL,
                                    ec="white", lw=0.6, zorder=4))
    ax.annotate("double T", xy=(tx + 8, ty + 5), xytext=(tx + 23, ty + 38), fontsize=7.5, color=SPECIAL, weight="bold",
                arrowprops=dict(arrowstyle="-", color=SPECIAL, lw=0.8), zorder=6,
                bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none"))
    ax.annotate("step", xy=(sx + 10, sy + 18), xytext=(sx + 31, sy + 52), fontsize=7.5, color=SPECIAL, weight="bold",
                arrowprops=dict(arrowstyle="-", color=SPECIAL, lw=0.8), zorder=6,
                bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none"))
    # wall names, matching the paper sketch
    ax.text(234, -24, "FRONT: 35B / 28B wall", ha="center", fontsize=8, color="#555555", weight="bold")
    ax.text(234, NORTH + 16, "BACK", ha="center", fontsize=8, color="#555555", weight="bold")
    ax.text(-24, NORTH / 2, "252B / 168B wall", ha="center", va="center", rotation=90, fontsize=8, color="#777777")

    # legend
    lx = 0.68
    fig.text(lx, 0.86, "Key", fontsize=11, weight="bold", color=INK)
    items = [(BORDER, "Border divider (flat side to the wall)"), (INNER, "Interior divider")]
    if lowered:
        items.append((LOW, "Lowered interior divider (dips to 14 mm)"))
    items += [(BENT, "Bent divider (7 mm S-jog, spoons)"),
              (BORDER, "BL / BT  border corner / border T"), (INNER, "T connector"),
              (SPECIAL, "Custom: double T, step")]
    for i, (c, t) in enumerate(items):
        y = 0.83 - i * 0.024
        fig.patches.append(Rectangle((lx, y - 0.004), 0.018, 0.012, transform=fig.transFigure, fc=c))
        fig.text(lx + 0.025, y, t, fontsize=8.5, va="center", color=INK)

    # parts checklist
    border, inner, low, bent = Counter(), Counter(), Counter(), []
    for *_, label, kind, L, _h in pieces(lowered):
        {"border": border, "inner": inner, "low": low}.get(kind, Counter())[L] += 1
    y = 0.83 - len(items) * 0.024 - 0.03
    fig.text(lx, y, "Parts checklist (tick as you go)", fontsize=11, weight="bold", color=INK)
    y -= 0.03
    rows = [("Border", f"{num(L)}B", n) for L, n in sorted(border.items())]
    rows += [("Interior", f"{num(L)}", n) for L, n in sorted(inner.items())]
    rows += [("Lowered", f"{num(L)} low", n) for L, n in sorted(low.items())]
    bent_len = [L for a, b, label, kind, L, h in pieces(lowered) if kind == "bent"][0]
    rows += [("Bent", f"{num(bent_len)} bent" + (" low" if lowered else ""), 1)]
    kinds = Counter(k for *_, k in lay.N.values())
    rows += [("Connector", "BL corner", kinds["BL"]), ("Connector", "BT border T", kinds["BT"]),
             ("Connector", "T", kinds["T"]), ("Custom", "double T", 1), ("Custom", "step", 1)]
    step = 0.0182
    for i, (group, label, n) in enumerate(rows):
        yy = y - i * step
        if i == 0 or rows[i - 1][0] != group:
            fig.text(lx, yy, group, fontsize=7.5, color="#777777", va="center")
        new_len = re.match(r"([0-9.]+)", label)
        hot = SHOW_CHANGES and new_len and all(abs(float(new_len.group(1)) - o) > 1e-6 for o in ORIGINAL.values())
        fig.text(lx + 0.058, yy, label, fontsize=8, color=INK, va="center",
                 bbox=dict(boxstyle="square,pad=0.15", fc="#fff176", ec="none") if hot else None)
        fig.text(lx + 0.133, yy, f"x {n}", fontsize=8, color=INK, va="center")
        for k in range(n):
            fig.patches.append(Rectangle((lx + 0.158 + k * 0.0092, yy - 0.0045), 0.0068, 0.009,
                                         transform=fig.transFigure, fill=False, ec="#888888", lw=0.6))
    total = sum(n for *_, n in rows)
    fig.text(lx, y - len(rows) * step - 0.008, f"Total: {total} pieces", fontsize=9.5, weight="bold",
             color=INK, va="center")
    fig.text(0.04, 0.025, "Tip: build the outer frame first (corners, border Ts, border pieces), "
             "then the long runs from the 35B/28B wall, then the cross-pieces.",
             fontsize=7.8, color="#555555")
    pdf.savefig(fig)
    plt.close(fig)


def draw_changes(pdf):
    """A plain list of every length that changed, grouped by the rule that changed it."""
    groups = {}
    for a, b, border, note in lay.E:
        if not changed(a, b):
            continue
        d = CURRENT[(a, b)] - ORIGINAL[(a, b)]
        kind = "bent" if note.startswith("bent") else ("border" if border else "interior")
        groups.setdefault(round(d, 3), []).append((kind, ORIGINAL[(a, b)], CURRENT[(a, b)], a, b))
    names = {7: 'Front rows, left and middle (about 1/4")', 28: 'Front rows, right side (about 1")',
             35: 'Back rows, left and middle (about 1 3/8")', 14: 'Back rows, right side (about 5/8")',
             -21: 'Knock-on: short piece between the right-front row and the step row'}
    fig = plt.figure(figsize=(11, 8.5))
    fig.text(0.05, 0.94, "What changed for the deeper drawer", fontsize=17, weight="bold", color=INK)
    fig.text(0.05, 0.92, f"Drawer about 1 5/8\" deeper; changes kept on the 7 mm grid (+42 mm in total). Frame outside was {num(469 + 2 * WALL)} x 453.44 mm, "
             f"now {num(469 + 2 * WALL)} x {num(NORTH + 2 * WALL)} mm.\nFront = 35B / 28B wall. "
             "Widths (left to right) do not change.", fontsize=9.5, color="#555555", va="top", linespacing=1.5)
    y = 0.83
    order = [7, 28, 35, 14, -21]
    for d in sorted(groups, key=lambda d: order.index(d) if d in order else 99):
        items = groups[d]
        fig.text(0.05, y, f"{names.get(d, '%+g mm' % d)}   ({d:+g} mm)", fontsize=11, weight="bold", color=INK)
        y -= 0.032
        tally = Counter((k, round(o, 3), round(n, 3)) for k, o, n, *_ in items)
        for (k, o, n), cnt in sorted(tally.items()):
            suffix = "B" if k == "border" else (" bent" if k == "bent" else "")
            fig.text(0.08, y, f"{k:9}", fontsize=10, color="#777777", family="monospace")
            fig.text(0.20, y, f"{num(o)}{suffix}  ->  {num(n)}{suffix}", fontsize=10.5, color=INK, family="monospace")
            fig.text(0.47, y, f"x {cnt}", fontsize=10.5, color=INK, family="monospace")
            if n > 256:
                fig.text(0.53, y, "over 256 mm: see the note below", fontsize=9.5,
                         color="#c0392b", weight="bold")
            y -= 0.027
        y -= 0.018
    n_changed = sum(len(v) for v in groups.values())
    n_total = sum(1 for a, b, *_ in lay.E if CURRENT[(a, b)] >= lay.MIN_DIVIDER - 1e-6 or changed(a, b))
    fig.text(0.05, y - 0.01, f"{n_changed} pieces change length. Every other piece (all connectors, the cross-pieces, "
             "the front and back wall pieces, the 42s) stays exactly the same.", fontsize=10, color=INK)
    fig.text(0.05, y - 0.04, "In the lowered version the same pieces change; the dip stays at 14 mm, in the middle 40% "
             "of each new length.", fontsize=10, color=INK)
    long = [CURRENT[k] for k in CURRENT if CURRENT[k] > 256]
    if long:
        L = max(long)
        fig.text(0.05, y - 0.09, f"Note: {num(L)}B is longer than the 256 mm limit on BorderDivider (your print bed). Either print it "
                 "diagonally on the bed, or split it with a", fontsize=10, color="#c0392b")
        fig.text(0.05, y - 0.115, f"BorderStraightConnector into two pieces on the 7 mm grid, e.g. 119B + 126B (the connector takes up 14 mm). "
                 "Nothing is decided yet: tell me which you prefer.", fontsize=10, color="#c0392b")
    pdf.savefig(fig)
    plt.close(fig)


if __name__ == "__main__":
    with PdfPages(sys.argv[1]) as pdf:
        draw_page(pdf, lowered=False)
        draw_page(pdf, lowered=True)
        if any(changed(a, b) for a, b, *_ in lay.E):
            draw_changes(pdf)
    print("wrote", sys.argv[1])
