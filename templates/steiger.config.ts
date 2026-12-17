import { defineConfig } from "steiger";
import fsd from "@feature-sliced/steiger-plugin";

export default defineConfig([
  ...fsd.configs.recommended,
  {
    rules: {
      // _app and _pages start with an underscore to avoid clashing with the Next.js router.
      "fsd/typo-in-layer-name": "off",
      // Design advice, not a boundary: it must not block.
      "fsd/insignificant-slice": "off",
    },
  },
]);
