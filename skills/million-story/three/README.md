# Optional original-art Three.js compositor — no Blender

Three.js is an optional browser renderer for 2D illustrations layered in 2.5D. All artwork is original SVG/PNG/WebP/JPEG, drawn by code or exported from Skia; no GLB, mesh modeling, Blender or external model packs. Three.js uses flat textured planes and an orthographic camera. Characters can be separated into body/head/arms/props for keyframed cut-out acting. For expressive facial animation use Skia renders or separate drawn shots.

Install in this folder: `npm install && npx playwright install chromium`. FFmpeg on PATH. Render: `npm run render -- /path/shot.json /path/shot.mp4`. 1080x1920, 30 fps, silent picture. Chromium needs working WebGL/SwiftShader; test locally. No GPU or Blender is required in principle, but headless browser dependencies vary by machine.

Example shot.json (assets are relative to the JSON; draw them first):
```json
{"frames":90,"background":"#252d52","camera":[{"frame":0,"x":-35,"y":0,"zoom":1},{"frame":89,"x":30,"y":0,"zoom":1.05}],"layers":[{"file":"street.svg","x":0,"y":0,"width":1500,"height":2500,"depth":4},{"file":"hero.png","x":-100,"y":100,"width":550,"height":900,"depth":1,"keys":[{"frame":0,"x":0,"y":0,"scale":1,"rotation":0,"opacity":1},{"frame":89,"x":50,"y":-10,"scale":1,"rotation":2,"opacity":1}]}]}
```
Coordinates centered in the frame, y down, layers back to front in array order. Depth controls parallax; provide art bleed at edges. Use full keyframe fields. This is a shot renderer, not a story or image generator. Put the result in the main manifest with engine "three". Do not bake subtitles into shots. Review every shot at phone size.

**Visual regression:** only use original cel-short rendered artwork matching ../STYLE.md and the Eiffel reference; illustrative placeholder examples below are schema examples, not acceptable final artwork. Original Skia remains the default. Do not change captions or replace character drawings with simple SVG shapes.
