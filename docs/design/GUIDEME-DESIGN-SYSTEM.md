# GuideMe desktop design system

**Approved and frozen: S012B, December 8, 2026.** This is the reference for new GuideMe screens. Earlier cream, green and grey treatments are historical. Do not redesign the approved direction without owner approval.

- Use the soft-blue wave canvas for Home and related full-screen surfaces, with white rounded cards, subtle shadows, deep-blue text, teal controls and a consistent blue/teal outline icon family. The static gradient microphone orb is the voice focal point, not an indicator of capture by itself. Keep visible, truthful state text.
- Reuse the semantic palette and decorative primitives in [home_art.py](../../guideme/home_art.py). Current anchors: canvas #EAF6FC, card #FFFFFF, primary text #10254B, muted text #486581, brand #124A9C, teal #08777D, action #0B788E and focus #2563EB. Reserve destructive styling for Stop or an equivalent action; preserve text and accessible names, not just color.
- Use Segoe UI Variable where available, with the existing appropriate Latin and Devanagari fallbacks (Nirmala UI and Mangal). Preserve legibility, visible focus, contrast, semantic icons and distinct labels for English, Hindi and Marathi.
- At widescreen sizes use the existing responsive rhythm and balanced card rows. Reflow at narrower windows or increased text size. Keep vertical scrolling available and avoid clipping or horizontal scrolling. Preserve the 100% and 200% app text options. Windows contrast colors take priority over decorative gradients and shadows.
- Use native keyboard and screen-reader behavior. Keep language and Settings easy to reach; retain explicit window consent and Window access status. Keep Pause and Stop distinct and reachable when active. Never imply unavailable voice, typed help or lessons are working.

For new screens, verify actual Windows clients at 100% and 200%, including normal and narrow sizes, compare against S012B, and rerun the relevant accessibility and safety checks.
