# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["skia-python", "numpy"]
# ///
"""Render two fresh baseline stills using the unchanged original Eiffel artwork.

From repository root: uv run skills/million-story/original_test.py
No Blender, image generators, or alternate art code.
"""
from pathlib import Path
import sys
import importlib.util
import skia

ROOT=Path(__file__).resolve().parents[2]
EXAMPLE=ROOT/"skills/cel-short/examples/eiffel"
sys.path.insert(0,str(EXAMPLE))
spec=importlib.util.spec_from_file_location("eiffel_original",EXAMPLE/"build.py")
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
film=module.film
out=ROOT/"shorts"/"original-style-test"
out.mkdir(parents=True,exist_ok=True)
for name,phase in (("sale",.35),("victor",.60)):
    index=next(i for i,s in enumerate(film.shots) if s.name==name)
    n=film.nframes(index)
    # Avoid transition frames, where possible.
    frame=min(n-1,max(0,int(n*phase)))
    if n>2*film.whip:
        frame=max(film.whip,min(n-film.whip-1,frame))
    image,stage,_,_=film.frame(index,frame,scale=1.0,finish=True,captions=True)
    file=out/f"{name}.png"
    image.save(str(file),skia.kPNG)
    print(file)
    for warning in stage.warnings: print("QA:",warning)
