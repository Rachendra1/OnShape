"""Printable build sheet for Bethany's drawer: a scaled top view with every piece labelled,
plus a parts checklist. Page 1 = full-height layout, page 2 = layout_lowered.
Same orientation as Trevor's paper sketch: the 252B/168B wall on the left, the 35B-28B wall at
the bottom. Data comes from bethany_layout.py (the same data that built the Onshape assemblies).

Usage: python make_build_sheet.py out.pdf      (needs matplotlib)
"""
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


def pieces(lowered):
    """Every divider as (a, b, label, kind, length, horizontal)."""
    out = []
    for a, b, border, note in lay.E:
        (x1, y1, _), (x2, y2, _) = lay.N[a], lay.N[b]
        L = lay.length(a, b)
        if note.startswith("bent"):
            L = abs(y2 - y1) - lay.NODE
            out.append((a, b, f"{L} bent" + (" low" if lowered else ""), "bent", L, False))
            continue
        if L < lay.MIN_DIVIDER:
            continue
        horizontal = y1 == y2
        if border:
            out.append((a, b, f"{L}B", "border", L, horizontal))
        elif lowered and not horizontal and L >= LOWERED_MIN:
            out.append((a, b, f"{L} low", "low", L, horizontal))
        else:
            out.append((a, b, f"{L}", "inner", L, horizontal))
    return out


def draw_page(pdf, lowered):
    fig = plt.figure(figsize=(11, 8.5))
    title = "Bethany's drawer: lowered version" if lowered else "Bethany's drawer: full-height version"
    fig.text(0.04, 0.955, title, fontsize=17, weight="bold", color=INK)
    fig.text(0.04, 0.925, "Top view, to scale. Numbers are divider lengths in mm (B = border piece). "
             "Dividers 50 mm tall. Frame outside: 474.4 x 453.4 mm.", fontsize=9.5, color="#555555")

    ax = fig.add_axes([0.04, 0.05, 0.62, 0.85])
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-30, 499); ax.set_ylim(-30, 478)
    # drawer wall outline
    ax.add_patch(Rectangle((-WALL, -WALL), 469 + 2 * WALL, 448 + 2 * WALL, fill=False, lw=0.8,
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
        ax.text(mx, my, label, rotation=0 if horizontal else 90, ha="center", va="center",
                fontsize=7.6 if L >= 35 else 6.6, color=c, weight="bold", zorder=5,
                bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.95))

    # connectors
    sym = {"BL": ("BL", BORDER), "BT": ("BT", BORDER), "T": ("T", INNER)}
    for name, (x, y, kind) in lay.N.items():
        if kind in sym:
            t, c = sym[kind]
            ax.add_patch(Rectangle((x - 5, y - 5), 10, 10, fc=c, ec="white", lw=0.6, zorder=4))
    for (x, y, w, h), label in [((410, 205, 24, 10), "double T"), ((282, 261, 31, 24), "step")]:
        ax.add_patch(FancyBboxPatch((x - 2, y - 2), w, h, boxstyle="round,pad=1", fc=SPECIAL,
                                    ec="white", lw=0.6, zorder=4))
    ax.annotate("double T", xy=(421, 215), xytext=(436, 248), fontsize=7.5, color=SPECIAL, weight="bold",
                arrowprops=dict(arrowstyle="-", color=SPECIAL, lw=0.8), zorder=6,
                bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none"))
    ax.annotate("step", xy=(297, 284), xytext=(318, 318), fontsize=7.5, color=SPECIAL, weight="bold",
                arrowprops=dict(arrowstyle="-", color=SPECIAL, lw=0.8), zorder=6,
                bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none"))
    # wall names, matching the paper sketch
    ax.text(234, -24, "35B / 28B wall", ha="center", fontsize=8, color="#777777")
    ax.text(-24, 224, "252B / 168B wall", ha="center", va="center", rotation=90, fontsize=8, color="#777777")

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
    rows = [("Border", f"{L}B", n) for L, n in sorted(border.items())]
    rows += [("Interior", f"{L}", n) for L, n in sorted(inner.items())]
    rows += [("Lowered", f"{L} low", n) for L, n in sorted(low.items())]
    rows += [("Bent", "196 bent" + (" low" if lowered else ""), 1)]
    kinds = Counter(k for *_, k in lay.N.values())
    rows += [("Connector", "BL corner", kinds["BL"]), ("Connector", "BT border T", kinds["BT"]),
             ("Connector", "T", kinds["T"]), ("Custom", "double T", 1), ("Custom", "step", 1)]
    step = 0.0182
    for i, (group, label, n) in enumerate(rows):
        yy = y - i * step
        if i == 0 or rows[i - 1][0] != group:
            fig.text(lx, yy, group, fontsize=7.5, color="#777777", va="center")
        fig.text(lx + 0.058, yy, label, fontsize=8, color=INK, va="center")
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


if __name__ == "__main__":
    with PdfPages(sys.argv[1]) as pdf:
        draw_page(pdf, lowered=False)
        draw_page(pdf, lowered=True)
    print("wrote", sys.argv[1])
