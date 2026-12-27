# ParametricTorus

A small FreeCAD workbench addon that adds a **parametric hypotrochoid torus** as
a scripted object. A hypotrochoid cross-section is swept and twisted along a
circle or torus-knot path. All parameters stay live in the Property editor and
the shape recomputes on every edit — like a built-in primitive.

## Parameters

| Property | Meaning |
|----------|---------|
| `r` | Cross-section size |
| `Cusps` (c) | Number of cusps / lobes (≥ 2) |
| `Roundness` | 1 = sharp cusps, 0 = circle, 0<Roundness<1 = rounded (default 0.8) |
| `Twists` (n) | Number of twists along the torus |
| `R` | Radius of the circular path when `Q=0` (outer radius of the knot path otherwise) |
| `KnotRadius` | Minor radius of the torus supporting the knot path; set to 0 for a circular path |
| `AspectRatio` | Z scale of the knot path relative to x/y (default 1); the cross-section is not scaled. No effect when `Q=0` |
| `P`, `Q` | Torus-knot integers; `P` must be at least 1, `Q` may be 0 or negative |
| `USamples`, `VSamples` | Mesh resolution |
| `Make` | `Mesh` or `Surface` (B-spline) |

The path uses the parameterization
`((R + a(cos(Q*t)-1))cos(P*t), (R + a(cos(Q*t)-1))sin(P*t), h a sin(Q*t))`,
where `a=KnotRadius`, `h=AspectRatio` and `t` runs from 0 to 2π. Thus `P=1, Q=0` reproduces the
original circular path exactly; for `Q≠0`, the equivalent supporting torus has
major radius `R-a` and minor radius `a`, stretched by `h` along z. A single torus knot normally uses
coprime `P,Q`; non-coprime values trace the same path multiple times. For a
standard ring torus, keep `KnotRadius < R/2`.

Classic example: `P=1, Q=0, Cusps=3, Twists=1` is the Helaman Ferguson umbilic
torus. `Roundness=1` gives the sharp-cusped form; lower values round the edges.

For a watertight mesh keep `USamples` a multiple of `Cusps` (the addon prints a
warning in the Report view if the twisted seam would not weld).

## Installation

### Via the Addon Manager (recommended)
1. In FreeCAD: **Edit → Preferences → Addon Manager → Custom repositories**, add
   `https://github.com/wernerkistler-sys/UmbilicTorus` with branch `main`.
2. **Tools → Addon manager**, find *ParametricTorus*, install, restart FreeCAD.

### Manual
Copy the contents of this repository into a folder named `ParametricTorus` in
your user `Mod` directory:
```python
# FreeCAD Python console — prints where to put it
import os; print(os.path.join(App.getUserAppDataDir(), "Mod"))
```
so you end up with `<UserAppData>/Mod/ParametricTorus/package.xml` etc. Restart
FreeCAD.

## Usage
Switch to the **Parametric Torus** workbench and click the **Hypotrochoid Torus**
toolbar button (or use the *Parametric Torus* menu). Edit the new object's
properties to reshape it. Convert a `Mesh` result further with the Mesh
workbench, or a `Surface` result with Part/Mesh as needed.

Because the addon lives under `Mod`, FreeCAD trusts its module during secure
document restore, so saved documents reopen with the object fully live, and
copy/paste produces independent, editable copies.

## License
LGPL-2.1-or-later (see `LICENSE`).
