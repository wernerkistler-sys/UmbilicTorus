# ParametricTorus

A small FreeCAD workbench addon that adds a **parametric umbilic torus** as a
scripted object. The torus is defined by a hypotrochoid cross-section swept
around the z-axis while twisting in its own plane. All parameters stay live in
the Property editor and the shape recomputes on every edit — like a built-in
primitive.

## Parameters

| Property | Meaning |
|----------|---------|
| `R` | Large (torus) radius |
| `r` | Cross-section size |
| `Cusps` (c) | Number of cusps / lobes (≥ 2) |
| `Twists` (n) | Number of twists along the torus |
| `Roundness` (q) | 1 = sharp cusps, 0 = circle, 0<q<1 = rounded (default 0.8) |
| `USamples`, `VSamples` | Mesh resolution |
| `Make` | `Mesh` or `Surface` (B-spline) |

Classic examples: `Cusps=3, Twists=1` is the Helaman Ferguson umbilic torus;
`Roundness=1` gives the sharp-cusped form, lower values round the edges.

For a watertight mesh keep `USamples` a multiple of `Cusps` (the addon prints a
warning in the Report view if the twisted seam would not weld).

## Installation

### Via the Addon Manager (recommended)
1. Push this folder to a Git repository.
2. In FreeCAD: **Edit → Preferences → Addon Manager → Custom repositories**, add
   the repo URL.
3. **Tools → Addon manager**, find *ParametricTorus*, install, restart FreeCAD.

### Manual
Copy the whole `ParametricTorus` folder into your user `Mod` directory:
```python
# FreeCAD Python console — prints where to put it
import os; print(os.path.join(App.getUserAppDataDir(), "Mod"))
```
so you end up with `<UserAppData>/Mod/ParametricTorus/package.xml` etc. Restart
FreeCAD.

## Usage
Switch to the **Parametric Torus** workbench and click the **Umbilic Torus**
toolbar button (or use the *Parametric Torus* menu). Edit the new object's
properties to reshape it. Convert a `Mesh` result further with the Mesh
workbench, or a `Surface` result with Part/Mesh as needed.

Because the addon lives under `Mod`, FreeCAD trusts its module during secure
document restore, so saved documents reopen with the object fully live, and
copy/paste produces independent, editable copies.

## License
LGPL-2.1-or-later (see `LICENSE`).
