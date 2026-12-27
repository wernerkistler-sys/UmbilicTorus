# -*- coding: utf-8 -*-
"""
Init.py -- ParametricTorus addon, non-GUI startup.

Runs at FreeCAD startup in both console and GUI mode. The scripted-object
class in UmbilicTorus.py is imported on demand (on document restore or when
a torus is created), so nothing needs to happen here. The file's presence,
together with package.xml, is part of what identifies this folder as an
installed addon whose modules are trusted by secure document restore.
"""
