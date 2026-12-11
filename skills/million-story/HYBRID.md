# Five-shot hybrid profile — MILLION VIDEO

Default production plan: five high-impact Image-to-Video shots in an otherwise code-animated 61–90s story. All other shots remain animated through original Skia and optional Three.js 2.5D. Never substitute still slides or camera-only movement for acting. No Blender, no AI-generated replacement character artwork. Paid execution requires the user's approval and available API credentials; without them use the fully animated code fallback.

## Provider and budget (verified 2026-12-11)
Preferred provider for the first quality trial: APIMart, model `wan2.6-i2v-flash`. [Live pricing](https://apimart.ai/model/wan-2-6-i2v-flash), [API reference](https://docs.apimart.ai/en/api-reference/videos/wan2.6/i2v-flash-generation). Resolution 1080p, portrait input 1080×1920, integer duration 2–15s. Start with 2 seconds per shot, extend only if the action needs it. Explicitly disable generated audio because the original audio pipeline supplies narration, music and SFX. Confirm the live account price, tier eligibility, billing and output dimensions before purchase.

| Tier | Silent 1080p per second | Five 2s takes | 100 episodes |
|---|---:|---:|---:|
| Gold | $0.028 | $0.280 | $28.00 |
| Platinum | $0.0266 | $0.266 | $26.60 |
| Diamond | $0.0252 | $0.252 | $25.20 |

At Gold, reserve 20% for possible extra takes: $0.336/episode, $33.60/100 episodes, excluding voice, storage, tax and other fees. This reserve is a planning choice, not authorized spending. Request explicit episode budget before submissions; track every attempted task and its cost, including failed/ambiguous charges. Default to at most one extra 2s take across the episode if approved within budget. No silent retries or duplicate POSTs after uncertain network results. Recheck account prices each production run; discounts and tier requirements can change.

## Shot selection
After voice timing and code-drawn storyboard, choose five distinct shots where the model adds real character motion that the rig would struggle to reproduce. Prefer (1) immediate visual hook, (2) complex body action or camera approach, (3) expressive character reaction, (4) decisive action or reveal, (5) payoff. Distribute across narrative, not fixed indices. For a 38-shot example this is 5 hybrid plus 33 code shots, not a fixed episode length. Don't waste paid shots on text, static props or simple pans. If fewer than five qualify, report why and keep the original animation rather than forcing five bad takes.

Create hybrid_plan.json with selected shot names, narrative reasons, exact timeline duration, requested duration, source plate path, action prompt, estimated charge, approval budget, eventual task IDs and QA outcomes. Render the original fallback first. Produce clean portrait plates with `uv run build.py plate <shot> --at <seconds>`; no captions, no finish. Preserve original character likeness, costume, ink, cel shadows, drawn textures and palette. Do not generate alternative art or include copyrighted third-party images as plates.

## API instructions (documented workflow, not an installed API client)
Use APIMART_API_KEY from the local environment or secret store; never commit credentials, log bearer tokens or ask for the key in chat. Use the provider's documented image input (a permitted HTTPS image URL or base64 data URI, subject to API size limits). Check provider data handling before sending source artwork.

POST https://api.apimart.ai/v1/videos/generations with Authorization: Bearer token and Content-Type: application/json. Example request body (replace image and shot-specific prompt):
```json
{
  "model": "wan2.6-i2v-flash",
  "image_urls": ["https://example.com/owned-portrait-plate.png"],
  "prompt": "One continuous hand-inked cel shot. The character takes one measured step forward, then turns his eyes toward the object. Preserve the exact face, costume, fine black ink, flat warm peach light and cool cobalt shadows, drawn texture and composition of the first frame. Crisp contours and natural anticipation and follow-through. No cuts.",
  "negative_prompt": "blur, soft focus, warped face, extra fingers, changing clothes, new objects, photorealism, CGI, 3D plastic, gradient shading, text, subtitles, camera jitter, scene cuts",
  "resolution": "1080p",
  "duration": 2,
  "audio": false,
  "prompt_extend": false
}
```
Keep prompt rewriting disabled initially to protect the style. Do not set shot_type when prompt_extend is false (provider documents dependency); request one continuous shot in the prompt. No templates or audio_url. Preserve any mandatory provenance labels; comply with current TikTok AI disclosure requirements.

Read task ID from data[0].task_id and persist it immediately. Poll GET https://api.apimart.ai/v1/tasks/{task_id} using current task-status documentation; honor rate limits and stop on terminal status. Save successful output from documented result URL to hybrid/<shot>.mp4. On uncertain submission, reconcile existing task/account logs instead of blindly resubmitting. Do not download arbitrary untrusted URLs or forward credentials to a media URL.

## Integration and QA
Before accepting a take, inspect first, middle, last and motion frames against the original plate. Reject mushy fine lines, anatomy defects, wrong props, changing face or lighting, inconsistent colors, unwanted cuts, temporal flicker, or fake upscaled low-res. Verify actual portrait resolution and duration via ffprobe; do not claim native 1080p based only on the request. Normalize timing to 30fps without artificial frame synthesis. Use the existing fr.clip path with correct start and speed, match the exact shot duration, retain code fallback and render through original Film so finish/captions and audio are applied once. Check whole film and TikTok export per TIKTOK.md. If model quality is worse, discard take. Report accepted hybrid shot count, actual charges and fallback shots. Never claim this provider's quality is tested until a real take has been generated and reviewed.
