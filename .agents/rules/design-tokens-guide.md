---
trigger: model_decision
description: when working with design tokens, colors, or theming.
---

# Design Tokens

- **Source of truth**: `packages/design-tokens/src/tokens.ts` (OKLCH). Never edit `apps/web/src/app/[locale]/tokens.css` or `apps/mobile/lib/core/theme/generated_theme.dart` directly.
- **Rebuild & verify**: run `mise //packages/design-tokens:build` and `mise //packages/design-tokens:test` after edits.
- **Color conventions**: pair every theme color in both `tokens.color.light` and `tokens.color.dark` using `oklch(l, c, h, a?)`; put mode-independent status colors in `tokens.semantic`. Brand primary hue is lime green (`h = 130`).
- **Consumption**: camelCase token keys emit `--<kebab-case>` CSS variables on web and display-P3 `Color.from` values in Flutter (`ForUI` `FThemeData`).
