# Vendored browser assets

KaTeX **0.18.6**, pinned from `https://registry.npmjs.org/katex/-/katex-0.18.6.tgz`.
Archive SHA-256: `48ba98ba39605046f7b13385e49de7d32c6d187f822f433a1a0d199184bf1272`.

Included unchanged: `dist/katex.min.js`, `dist/katex.min.css`, `dist/contrib/auto-render.min.js`, all `dist/fonts/*`, and upstream `LICENSE` (MIT as distributed in the release). These live under `self-study-assets/katex/` and are copied with the renderer script into HTML output directories. No runtime downloads or Python dependencies.

References: [official local deployment](https://katex.org/docs/browser.html), [auto-render configuration](https://katex.org/docs/autorender). To update, download a specific release archive, verify and record its hash, replace the listed files and license together, then run unit and offline browser checks.
