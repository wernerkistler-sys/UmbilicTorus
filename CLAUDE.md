# UmbilicTorus

FreeCAD workbench addon (`ParametricTorus`). The repo root is the addon root:
FreeCAD needs `package.xml` and `InitGui.py` at the top level.

- `UmbilicTorus.py`: scripted object, geometry (`_grid`) and view provider
- `InitGui.py`: workbench and command; its docstring explains why everything
  is inside `_register()`
- `README.md`: parameter table and path formula; update it with the code

## Things to know

- FreeCAD loads a separate installed copy from `<UserAppData>/Mod/ParametricTorus`,
  not this repo. Changes show up only after copying the files there and
  restarting FreeCAD.
- The Property editor sorts groups, and properties within a group,
  alphabetically. The order of `addProperty` calls has no effect; use group
  names to control the order.
- Objects in saved documents do not gain newly added properties. Read new ones
  with `getattr(obj, "Name", default)`, with a default that keeps the old shape.
- Do not rename the `UmbilicTorus` module or its classes: saved documents
  re-import them by name.

## Testing

There is no test suite. Check changes headless with a script run by
`FreeCADCmd script.py`:

```python
import os, sys
sys.path.insert(0, "/path/to/this/repo")  # else the installed copy is used
import FreeCAD as App
import UmbilicTorus
print(UmbilicTorus.__file__)              # confirm it is the repo version
obj = UmbilicTorus.make_umbilic_torus(App.newDocument("T"))
obj.P, obj.Q, obj.r = 2, 3, 0.8
App.ActiveDocument.recompute()
print(obj.State, obj.Mesh.isSolid(), flush=True)
os._exit(0)                               # else FreeCADCmd stays interactive
```

Also check that objects survive save and reopen when changing properties.
