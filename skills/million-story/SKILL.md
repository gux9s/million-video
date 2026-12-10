---
name: million-story
description: Produce mass-audience animated true stories, historical curiosities, labeled legends and what-ifs using the ORIGINAL Kylo hand-inked cel style, original Skia renderer, stronger editorial structure and optional Three.js flat-art compositing. No Blender.
---

# MILLION — original cel style + improved stories

The existing cel-short skill is the production authority, not a legacy fallback. Read its SKILL.md, references/style.md, cast.md, acting.md, sets.md, build.md, sound.md and publish.md as relevant. Read this skill's STYLE.md, STORY.md, TIKTOK.md and HYBRID.md. TikTok profile is mandatory for final delivery. The new editorial layer must never replace the original art pipeline.

1. Choose or retain the user's story; research facts and log claim IDs, sources and uncertainties in FACTS.md. Draft story.json and use story_check.py to lint editorial structure. Choose the most understandable truthful hook, develop consequences and pay off the opening. Write script.txt with one clause per line and follow original story timing. No invented dialogue or facts.
2. Follow the original cel-short voice and timing workflow. Use actual words.json; English default unless requested otherwise. No paid calls without approval.
3. Build the production using the original cel-short examples (Eiffel for style, Telegram for a short test), existing art.py and build.py patterns, original pen, features, rig, Set/Frame, Finish and captions. Copy examples only as technical scaffolding and draw new cast and sets for the actual story. Do not invent a separate art style. Set CEL_SCRIPTS to the original scripts folder if needed.
4. Use original cast/stills/contact/animatic/render commands. Original camera3 and plane operations are permitted for flat drawings. Run the 10-second test and compare with the baseline using STYLE.md before making a full episode. Keep original yellow captions, not the experimental assembly captions.
5. Optional: use Three.js only for compositing the same detailed original Skia artwork into specific 2.5D shots. Follow three/README.md; no Blender, external models, placeholder characters, or style substitution. Use original Skia if the result does not match the baseline. The original Film pipeline is preferred; if the optional shared assembly is necessary, use captions=false and preserve captions already rendered with original Film, or render them separately in the original style. Do not double-caption.
5a. Plan five high-impact hybrid shots per full episode using HYBRID.md (APIMart Wan 2.6 Flash, silent 1080p, default 2 seconds). Draw all plates and fallbacks in the original engine. Only submit paid API tasks after budget approval; reject style drift, keep original code fallback, and report actual accepted count/cost. No new AI-generated artwork. If no approved API budget, animate every shot in code.
6. Research current sound options for the actual target market using TIKTOK.md, prepare sound_candidates.json and run sound_select.py. Use licensed local music or export voice+SFX with native TikTok sound instructions; no unauthorized downloads. Mix via original mix.py and run check_tiktok.py final.mp4 --strict --audio-qc. Fix failures, provide cover, caption, relevant hashtags and sound cue notes. Never assert a trend without evidence. Review the entire film, provide source/uncertainty notes, three truthful titles, and actual render limitations. No auto-publication or guarantee of views.

Autopilot may skip redundant approval gates for creative choices but not essential inputs, paid calls or publication.
