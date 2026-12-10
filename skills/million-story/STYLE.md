# MILLION — Storyworld / illustrated 2D cinema

Only a hand-drawn 2D and multiplane 2.5D look. Skia draws expressive acting and Three.js optionally composes flat illustrated planes, parallax and keyframed cut-out motion. No Blender, external 3D models, GLB, realistic meshes, ray tracing or generated video. All visible elements remain original flat artwork.

## Distinctive style: living illustrated cinema
- Strong graphic silhouettes, expressive eyes and brows, asymmetrical mouth shapes, purposeful hands, slightly exaggerated proportions. Draw each historical cast separately. Never recycle the same generic face.
- Drawn linework: warm dark plum, tapering, 2–5 px at 1080 wide. Keep broad flat color fields and selectively drawn detail. No heavy noise, plastic gradients, identical outlines, glowing text or AI-look textures.
- Daylight: ink #24243D, cream #F4E3BD, cobalt #425C9C, teal #477E78, coral #D96B53. Evening: ink #2B203D, apricot #F3BD8C, plum #67527C, deep blue #303D70. Tension: midnight #252D52, muted blue #526A99, amber #E4A74B. Adapt skin tones, costumes and actual locations to the story; do not make all scenes one hue.
- Each shot has a visual hierarchy: hero/action first, clue or object second, environment third. Use broad pools of light, painted shadow shapes and atmospheric perspective, not simulated 3D lighting.
- Signature transition: a hand, paper, door or foreground silhouette briefly fills the picture; reveal a new illustrated setting with a matching silhouette or color. Alternate with motivated hard cuts. Limit to meaningful transitions.
- For explanations draw cutaways, moving arrows, paper maps, visual comparisons and exploded **flat** diagrams. No unrelated charts or decorative technology UI.

## 2.5D camera and staging
Use Frame.camera and Set.layer with multiplane.py, or the optional Three.js flat stage in three/. Do not call camera3, plane or floor_shadow in new MILLION Skia shots. Three.js is restricted to textured flat planes, not modeled objects. Paint perspective directly into 2D artwork. Four or five illustrated layers: foreground 0.65–0.85, character/prop 1.0, midground 1.4–2.2, distant buildings 3–5, sky 6–10. Smaller depth moves faster. Build oversized backgrounds, ideally 20–30% bleed on every edge; test the actual extrema. Ground characters with a flat painted contact shadow moving at their depth. Never make them slide unintentionally.
- Camera movement is smooth at 30 fps; character drawings may be on twos. Use restrained drift, slow push, short motivated reveal or rack focus via layer blur. One primary movement per shot. Default zoom 1–1.08; small pan, dolly 0–0.10. No orbit, fisheye or arbitrary rolling.
- Mix approximately 55–70% clear 2D acting/details and 30–45% multilayer establishing/reveal/action shots; this is a starting point, not a quota. A simple close-up beats an elaborate camera move when it tells the story better.
- Captions: shared white bold 2–5 word groups, dark plum outline, max two lines. Keep clear of the face, hands, focal object and phone UI. No bouncing every word. One occasional colored date/number as part of the drawing when meaningful.

## Sound and delivery
One natural narrator, original or licensed music and SFX. Keep dialog clear; use purposeful accents and short quiet moments before a revelation. Mix target -14 LUFS and <= -1 dBTP; measure rather than assume. English default for global reach, other languages on request. 1080x1920, 30 fps, 61–90 seconds; target 65–78. No intro, watermark, stock CTA or fake suspense. Read STORY.md for editorial requirements and run story QA before production. Human review before posting. No promise of viral views.
