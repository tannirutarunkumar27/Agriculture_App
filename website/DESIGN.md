# Crop Advisor website: design direction

Source: the Trafalgar film look already applied to the app (lovable-app), chosen by the owner.

## Tokens
- Frame `#050608`, surface `#0e1115`, rule `#38352e`
- Type colour (sailcloth) `#efe5d0`, secondary `#b9ae99`
- One accent, brass `#d2a55a`. Use for the single main action and highlights only.
- Tier colours (only where showing results): suits `#a9d08e`, care `#d2a55a`, not suited `#ee9a7e`

## Type
- Headings: Libre Caslon Text 400 (italic brass for one emphasised word per heading)
- Body: Instrument Sans 400/500
- Labels, numbers, step counters: IBM Plex Mono, uppercase, tracked .2em
- Indian scripts fall back to the Baloo family (one design per script)

## Layout and motion
- Full-bleed dark frame, content left-aligned like film subtitles, thin brass rules (1px) as dividers
- Square-ish corners (2-6px), no gradients except a vignette fade at hero edges
- Reveal on scroll only, disabled under prefers-reduced-motion
- Contrast: all text >= 4.5:1 on its background; touch targets >= 48px

## Voice
Plain, short, honest. Always say it is guidance, not validated advice.
