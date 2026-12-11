# Prompt structure for generative media (image, video, audio/music/speech)

Research caveat: only cloud.google.com was fetchable in this session. docs.bfl.ai, docs.midjourney.com, elevenlabs.io, cookbook.openai.com, ai.google.dev, docs.byteplus.com, help.runwayml.com and docs.cloud.google.com all failed DNS (outside the allowed network). Everything except the Veo 3.1 blog post therefore comes from search-result snippets, not full-page reads. Claims are marked accordingly. Date context: December 2026; model versions move quickly and several sources disagree on what is "current".

## What is the consensus ordering/formula for image prompts and video prompts?

### Takeaway
Every vendor converges on the same skeleton: subject, action, context/setting, then style/lighting/mood, with camera/composition either leading (video) or folded into style (image). Google's Veo 3.1 formula is the only fully verified official ordering: Cinematography + Subject + Action + Context + Style & Ambiance. Audio is a sixth layer for video with its own syntax.

### Cited Findings
- Veo 3.1 official formula is "[Cinematography] + [Subject] + [Action] + [Context] + [Style & Ambiance]", where style & ambiance covers aesthetic, mood and lighting. Example opens "Medium shot, a tired corporate worker, rubbing his temples..., in front of a bulky 1980s computer in a cluttered office late at night. Lit by harsh fluorescent overhead lights... Retro aesthetic, shot as if on 1980s color film, slightly grainy." — [Google Cloud Veo 3.1 guide](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1)
- Veo cinematography vocabulary: camera movement (dolly, tracking, crane, aerial, slow pan, POV), composition (wide, close-up, extreme close-up, low angle, two-shot), lens/focus (shallow depth of field, wide-angle, soft focus, macro, deep focus). — [Google Cloud](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1)
- Veo 3.1 constraints stated in the guide: 720p or 1080p, 16:9 or 9:16, clip lengths of 4, 6 or 8 seconds. (A search snippet of the Gemini API docs mentions 8-second clips at 720p/1080p/4K; not verified by full read.) — [Google Cloud](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1)
- Imagen guides (Google) start with subject, context and style; photo-style results can begin "A photo of...", illustrations "A painting of..."; photography modifiers include camera proximity (close-up/long-distance), lens types (35mm, 50mm, fisheye, wide angle, macro) and film types (black-and-white, Polaroid). Snippet-level only. — [Imagen prompt guide](https://ai.google.dev/gemini-api/docs/imagen-prompt-guide); [Vertex AI image prompt guide](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/image/img-gen-prompt-guide)
- Imagen: for sharper faces, name face/portrait as the focus; Vertex guide recommends the larger Imagen model over "Fast" for detail. Snippet-level. — [Imagen prompt guide](https://ai.google.dev/gemini-api/docs/imagen-prompt-guide); [Vertex guide](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/image/img-gen-prompt-guide)
- Imagen text rendering: put desired text in quotes; placement is not guaranteed and multiple attempts often help. Snippet-level. — [Imagen prompt guide](https://ai.google.dev/gemini-api/docs/imagen-prompt-guide)
- FLUX (BFL official docs): the summary guide is now written for FLUX 3 Image; the fundamentals page lays out subject, action, style, context and says structured descriptions beat keyword lists; the prompt carries everything you want to control. Snippet-level. — [BFL prompting summary](https://docs.bfl.ai/guides/prompting_summary); [BFL fundamentals](https://docs.bfl.ai/guides/prompting_guide_t2i_fundamentals)
- FLUX.2 reads structured JSON prompts (e.g., a "subject" key first) for complex scenes; Together notes the JSON can be flattened to plain language and both work. — [BFL JSON prompting](https://docs.bfl.ai/guides/usecases_t2i_json_prompting); [Together FLUX.2 quickstart](https://docs.together.ai/docs/quickstart-flux-2)
- FLUX.2 hex colors: tie each code to a specific object ("the mug in color #FF0000"); Together suggests prefixing with "color" or "hex". — [BFL hex color guide](https://docs.bfl.ai/guides/usecases_t2i_hex_color_prompting); [Together](https://docs.together.ai/docs/quickstart-flux-2)
- "Lead with the subject" for FLUX is fal.ai community advice; I found no official BFL statement that word order matters. — [fal.ai FLUX.2 guide](https://fal.ai/learn/devs/flux-2-prompt-guide)
- FLUX.2 [klein]: terms like "cinematic", "documentary photography", "studio lighting" shape aesthetics efficiently. Snippet-level. — [BFL klein guide](https://docs.us.bfl.ai/guides/prompting_guide_flux2_klein)
- Seedance 2.0 (BytePlus official, snippet-level): advanced formula lists subject, action, scene, lighting and color, camera movement, visual style, image quality, constraints. Shorter community version: subject/action, environment, camera/audio. — [BytePlus Seedance 2.0 guide](https://docs.byteplus.com/docs/en/modelark/seedance-2-0-prompt-guide.md); [seedance2.so](https://seedance2.so/pl/blog/seedance-2-prompts-guide)
- Sora 2 (OpenAI cookbook, via secondary summaries): model, duration and resolution are set as API parameters, not in the prompt text; prompt works like a storyboard sketch: camera framing, depth of field, action beats, lighting, 3-5 color anchors. The cookbook page is flagged archived. — [OpenAI Sora 2 prompting guide](https://developers.openai.com/cookbook/examples/sora/sora2_prompting_guide.md); secondary: [soratoai summary](https://soratoai.com/en/blog/sora-2-prompting-guide/)
- Runway image-to-video (Gen-4.5 guide): prompt should focus almost entirely on motion rather than restating what is in the image; core components are subject action and environmental motion. Snippet-level. — [Runway I2V guide](https://help.runwayml.com/hc/en-us/articles/48324313115155-Image-to-Video-Prompting-Guide)
- Runway Gen-4 advice: start with one basic motion instruction, then add subject motion and camera motion separately so the model does not confuse which element moves. Snippet-level. — [Runway help center](https://help.runwayml.com/hc/en-us/articles/35694045317139-Frames-Prompting-Guide); [Runway Academy prompt guide](https://academy.runwayml.com/prompt-guide)

### Inferences
- Universal image template: [medium/photo-vs-illustration] + subject (with attributes) + action/pose + setting + lighting + lens/composition + color palette + mood/style, with the subject leading; for FLUX/Imagen, put the most important element early (community convention, not documented).
- Universal video template: camera/shot + subject + one action + setting + lighting/style + audio line. Image-to-video drops the subject description and keeps only motion + camera + audio.
- Technical parameters (aspect ratio, duration, resolution) belong in API fields/flags, not prose (Sora, Midjourney flags, Veo settings).

### Gaps
- Official BFL, Midjourney, Runway, OpenAI full-page content could not be read; exact current wording and any FLUX 3 specifics are unverified.
- Midjourney V8.x official prompt guidance not retrieved (see question 2).

## How do natural-language-sentence models differ from keyword/tag models?

### Takeaway
Current frontier image/video models (FLUX, Imagen, Veo, Sora, Seedance, Midjourney V7+) respond best to coherent descriptive prose; tag-style syntax survives mainly in Suno's style field and Midjourney's `--` parameters. Audio models use inline bracket tags (ElevenLabs v3, Suno) layered on prose.

### Cited Findings
- BFL: structured descriptions beat keyword lists for FLUX. Snippet-level. — [BFL fundamentals](https://docs.bfl.ai/guides/prompting_guide_t2i_fundamentals)
- Midjourney: official Prompt Basics says a prompt can be a single word or a full phrase; third-party guides say V7 handles natural-language prompts well and rewards detail, but I could not confirm official wording. — [Midjourney Prompt Basics](https://docs.midjourney.com/docs/prompts); [imagine.art V7](https://docs.imagine.art/ai-models/image/midjourney-v7)
- Midjourney V7: third-party sources say `::` multi-prompt syntax and character reference (`--cref`) are discontinued in V7; only `--no` excludes elements (secondhand; verify). — [evolink V7 guide](https://docs.evolink.ai/en/api-manual/image-series/midjourney/midjourney-v7-prompt-guide); [hackmd summary](https://hackmd.io/%40bok-ai-lab/HJNhIvIAlg)
- Midjourney Omni Reference (`--oref`, strength `--ow` 0-1000, default 100) brings characters/objects from a reference image; costs 2x GPU time; combinable with Personalization, Moodboards, stylize and Style References. — [Midjourney Omni Reference docs](https://docs.midjourney.com/hc/en-us/articles/36285124473997)
- Version status is contested: one guide says V8.1 became default June 11, 2026 and another lists V8.2 as default from July 24, 2026; a source claims Omni Reference is unsupported on V8.1 so V7 is still needed for it. Unverified, conflicting. — [Blake Crosley guide](https://blakecrosley.com/en/guides/midjourney)
- Veo/Gemini: negative prompts should be phrased positively ("a desolate landscape with no buildings or roads" rather than "no man-made structures"); Gemini can expand a sparse prompt into cinematic language before sending to Veo. — [Google Cloud Veo 3.1 guide](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1)
- Suno: Custom Mode has separate Style, Lyrics and Title fields; style field takes genre/production descriptors, lyrics field takes text with structure metatags ([Intro], [Verse], [Chorus], [Bridge], [Outro]); bracket tags are suggestions not commands; piling on conflicting tags across Style/Lyrics/Exclude adds confusion. Community sources only, version-dependent (v5.5/v6). — [Blake Crosley Suno guide](https://www.blakecrosley.com/guides/suno); [niller2005 meta-tags reference](https://niller2005.github.io/suno/guide/meta-tags.html); [suno field guide](https://github.com/mttkllr/suno-field-guide)
- ElevenLabs Eleven v3: inline square-bracket audio tags for delivery; punctuation and capitalization shape pacing; voice choice is the biggest factor and tags that conflict with the voice's style work poorly; Creative or Natural stability gives tag responsiveness, Robust reduces it; too many break tags cause instability; no SSML break tags; IPA pronunciation in slashes is only ~80-90% consistent; generate several takes. Docs now also mention v4 with the same tags. Snippet-level. — [ElevenLabs v3 prompting](https://elevenlabs.io/docs/best-practices/prompting/eleven-v3); [audio tags help](https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/how-do-audio-tags-work-with-eleven-v3-and-v4)
- Eleven Music: be specific on genre, mood, instrument, tempo, period ("energetic 1980s synth-pop with a driving drum machine beat and male vocals" beats "rock music"); add "instrumental only" to suppress vocals since prompts include lyrics by default; omitted lyrics are auto-written to match length; for complex arrangements use composition plans (sections, global/local styles) instead of plain prompts; audio reference upload matches feel/groove without copying notes; iterate rather than restart. — [ElevenLabs music best practices](https://elevenlabs.io/docs/overview/capabilities/music/best-practices); [help center](https://elevenlabs.io/docs/help-center/product/core-capabilities/music/are-there-any-best-practices-for-prompting-eleven-music)
- Veo audio syntax: dialogue in quotes (`A woman says, "We have to leave now."`), `SFX:` prefix, `Ambient noise:` prefix, `Emotion:` tag in timestamp example; music in plain language. — [Google Cloud](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1)

### Inferences
- Rule of thumb: prose for image/video generators; short comma-separated descriptor lists for music style fields; bracketed control tokens only where the model documents them (Suno, ElevenLabs v3/v4); `--flags` for Midjourney.
- Because Midjourney/Suno versions change tags and parameters rapidly, any guide should pin the model version.

### Gaps
- Official Midjourney statement on sentence vs keyword prompting and `--no` behavior by version not retrieved.
- No primary Suno documentation reviewed; all Suno claims are community guides.

## How should multi-scene video prompts and consistent characters be handled?

### Takeaway
Two sanctioned patterns: (1) one generation with timestamped segments, and (2) separate shots each driven by shared reference images ("ingredients") with the character named by role. Keep one action per shot, reuse an identical identity description, and rely on images, not text alone, for identity.

### Cited Findings
- Veo 3.1 timestamp prompting: assign each 2-second segment its own shot, e.g. "[00:00-00:02] Medium shot from behind a young female explorer...", "[00:02-00:04] Reverse shot...", with SFX/Emotion lines per segment, totaling the 8-second clip. — [Google Cloud](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1)
- Veo 3.1 consistent dialogue scenes: generate reference images for each character and the setting, then per shot use Ingredients to Video, "Using the provided images for the detective, the woman, and the office setting, create a medium shot of the detective behind his desk... says in a weary voice, '...'"; refer to references by role. — [Google Cloud](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1)
- Veo first-and-last-frame workflow: generate start and end frames with an image model, then prompt the transition ("smooth 180-degree arc shot...") plus the audio line. — [Google Cloud](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1)
- Seedance 2.0 references: uploads are labeled @Image1/@Video1/@Audio1 and cited in the prompt, assigning roles (e.g., @image1 as camera reference); re-ordering uploads silently breaks pointers; reference caps vary by source (9 images/3 videos/3 audio vs up to 12 inputs). Runway suggests "Shot 1, Shot 2, Shot 3" labels with primary action first; Luma suggests timecodes for 10-15 s generations. — [BytePlus](https://docs.byteplus.com/docs/en/modelark/seedance-2-0-prompt-guide.md); [Magnific](https://www.magnific.com/blog/how-to-write-prompts-for-seedance-2-0/); [seedance2.so](https://seedance2.so/pl/blog/seedance-2-prompts-guide); [Runway](https://runway.com/resources/seedance-2-0-prompt-guide); [Luma](https://lumalabs.ai/learning-center/articles/advanced-seedance-2.0-workflows); [Kapwing](https://www.kapwing.com/resources/how-to-use-seedance-2-0-a-guide-for-ai-video-creators/); [Picsart](https://picsart.com/blog/seedance-2-0-prompts/)
- Runway Gen-4 Image references: 1-3 reference images for consistent characters/locations; name the reference in the prompt; label inputs image_1, image_2 (Scenario). Reference holds look; prompt handles action and atmosphere. — [Runway help](https://help.runwayml.com/hc/en-us/articles/35694045317139-Frames-Prompting-Guide); [Scenario](https://help.scenario.com/articles/6803483730-runway-gen-4-references); [imagine.art](https://www.imagine.art/blogs/prompt-guide-runway-gen-4-references)
- Sora 2: split movement into beats/steps for timing; keep camera movement simple (secondary summaries). — [Sora 2 guide](https://developers.openai.com/cookbook/examples/sora/sora2_prompting_guide.md); [soratoai](https://soratoai.com/en/blog/sora-2-prompting-guide/)
- Consistency (vendor blogs, treat cautiously): reuse one fixed identity block verbatim in every prompt; use image/subject references for identity; motion (turn-away-and-back) is where drift starts, so shorten moves or cut over-the-shoulder; multi-character physical contact is the hardest case; keep lighting consistent; long-form multi-minute continuity is not solved. — [Renderforest](https://www.renderforest.com/blog/maintain-character-consistency-ai-videos); [Kittl](https://www.kittl.com/blogs/?p=22347); [invideo FAQ](https://invideo.io/faq/which-ai-video-shot-types-fail-most-often-and-how-do-you/); [CapCut](https://www.capcut.com/create/ai-character-consistency-long-form-video-early-2026)
- Midjourney Omni Reference is the image-side equivalent (`--oref`, `--ow`). — [Midjourney docs](https://docs.midjourney.com/hc/en-us/articles/36285124473997)

### Inferences
- A robust per-shot template: shot number + duration | camera/framing + movement | subject (reference tag or identity block) + single action | setting/lighting (held constant) | audio (dialogue in quotes, SFX:, Ambient:) | transition note.
- Workflow: build character/setting reference stills first, then generate each shot from references; use first/last frames when a specific transition matters.

### Gaps
- No primary-source Sora 2 multi-shot or character ("cameo"/reference) syntax verified.
- Kling, Luma Ray, MiniMax/Hailuo guidance not researched.

## What common mistakes degrade outputs?

### Takeaway
The best-supported mistakes: negative phrasing, omitting audio direction, overloading a clip with multiple subjects/actions/camera moves, restating image content in image-to-video, relying on text alone for identity, over-tagging audio, ignoring voice/model fit, and using stale guides for fast-moving versions.

### Cited Findings
- Negative phrasing ("no buildings") underperforms positive description of the desired scene in Veo; omitting quoted dialogue/SFX/Ambient labels loses soundtrack control. (The Google post has no explicit mistakes section; these are implied by its text.) — [Google Cloud](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1)
- Veo Add/remove object feature uses Veo 2 and generates no audio. — [Google Cloud](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1)
- Complex prompts with multiple subjects, detailed text or multi-action sequences overwhelm current video generators. — [PCWorld](https://www.pcworld.com/article/3057497/why-your-ai-videos-look-distorted-and-5-fixes-that-actually-work.html)
- Restating the image in image-to-video; adding subject and camera motion all at once. — [Runway](https://help.runwayml.com/hc/en-us/articles/48324313115155-Image-to-Video-Prompting-Guide)
- Rewriting the character description differently each shot; relying on text alone for identity. — [Renderforest](https://www.renderforest.com/blog/maintain-character-consistency-ai-videos)
- Eleven v3: too many break tags, tags that fight the chosen voice, Robust stability when you want expression, expecting perfect IPA pronunciation, not regenerating. — [ElevenLabs v3](https://elevenlabs.io/docs/best-practices/prompting/eleven-v3)
- Eleven Music: vague genre ("rock music") and forgetting "instrumental only". — [ElevenLabs music](https://elevenlabs.io/docs/overview/capabilities/music/best-practices)
- Suno: conflicting tags across Style/Lyrics/Exclude; treating bracket tags as commands. — [niller2005](https://niller2005.github.io/suno/guide/meta-tags.html)
- Imagen: expecting exact text placement; using the Fast model for fine detail. — [Imagen guide](https://ai.google.dev/gemini-api/docs/imagen-prompt-guide); [Vertex guide](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/image/img-gen-prompt-guide)
- Applying old-version habits (V5/V6 Midjourney patterns, deprecated `--cref`/`::` in V7, outdated cookbook pages flagged archived) to new models. — [DEV Community V7](https://dev.to/techsifted/midjourney-v7-not-working-bugs-errors-and-fixes-2026-3163); [Sora cookbook](https://developers.openai.com/cookbook/examples/sora/sora2_prompting_guide.md)
- Re-ordering Seedance reference uploads breaks @ pointers. — [seedance2.so](https://seedance2.so/pl/blog/seedance-2-prompts-guide)

### Inferences
- Contradictory instructions (e.g., "static camera" plus "dolly in", or bright noon plus moody night) are a plausible degrader; no source specifically addressed this, so treat as inference.
- Putting API settings (duration, resolution, aspect ratio) in prose likely wastes tokens and can conflict with actual parameters (supported by Sora guidance).
- Pricing/credit-aware habit: iterate on short/low-res drafts before finals (inference; not sourced).

### Gaps
- No quantitative studies on prompt length vs quality or ordering effects were found; ordering claims are vendor convention.
- Sora availability appears uncertain (secondary sources claim Sora app/models discontinued or removed from some providers); not verified.
