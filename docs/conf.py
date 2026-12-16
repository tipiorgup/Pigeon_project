import os
import sys

sys.path.insert(0, os.path.abspath("../src"))

project = "Pigeon"
author = "Team Pigeon"
extensions = [
    "myst_parser",
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
]
# heavy / optional deps are mocked so RTD does not need to install them
autodoc_mock_imports = ["cv2", "skimage", "sklearn", "tifffile"]
myst_heading_anchors = 3
source_suffix = {".rst": "restructuredtext", ".md": "markdown"}
exclude_patterns = ["_build"]
html_theme = "furo"
html_static_path = []
html_logo = "../pigeon.png"
suppress_warnings = ["myst.header", "myst.xref_missing"]
