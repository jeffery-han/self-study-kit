# Notes bank v1

UTF-8 JSON object with required `course` (non-empty string) and `sections` (array). Empty sections are allowed for a newly initialized bank.

Every section requires:

| Field | Contract |
| --- | --- |
| `topic` | Non-empty stable topic name |
| `order` | Integer, excluding booleans; ties retain original array order |
| `content` | Non-empty full teaching prose |
| `summary` | Non-empty review reminders, key formulas, and conditions |
| `examples`, `exercises` | Arrays, possibly empty, of item objects |

Every item requires non-empty `text` and `provenance` equal to `historical`, `adapted`, or `generated`. `source_locator` is required and non-empty for historical/adapted items; when supplied on generated items it must also be a non-empty string. Include document identity and page/slide/problem/section. See [provenance.md](provenance.md) for authenticity rules.

Top-level course identity is explicit; no folder-name inference. Additional fields are ignored by v1. The CLI validates these types but cannot verify cited sources or answers.

## Config and output

`config.json` beside the bank is `{"format": "md"}` or `{"format": "html"}`. Missing config means Markdown; invalid JSON or unsupported/missing format is an error. `configure [output-dir]` defaults to `output/self-studying` relative to the current course working directory, prompts only for format, and retains the current/default format in non-interactive use. For unattended HTML, write `{"format":"html"}` explicitly.

`build <bank> --mode beginner|review|both [--force]` defaults to `both`. Beginner mode writes `beginner-notes.md`/`.html` with content, examples, and exercises, all items visibly labeled by provenance and any locator. Review mode writes `review-page.md`/`.html` with topic and summary only (plus the course title). All sections sort by `order`, stably.

Existing target notes or differing target assets cause an error before any target is written unless `--force` is supplied. Identical shared assets are reused without being written, so building the second mode separately works. Existing directories/symlinks at output file paths are rejected even with `--force`. Preflight prevents collision-related partial writes; filesystem failures during writing are not a transactional guarantee. `init` leaves an existing bank unchanged and creates missing config only.

## Text subset

Markdown keeps supplied prose verbatim. HTML supports paragraphs, ATX headings (`#` through `######`), flat ordered/unordered lists, triple-backtick fenced code blocks, and single-backtick inline code. Indented/nested lists, tables, links/images, emphasis, and full CommonMark are outside this subset; unsupported syntax remains text. Fences start at column one; unclosed fences consume the remainder as code.

HTML also supports `$…$`, `$$…$$`, `\(...\)`, and `\[…\]`, including multiline display formulas. Reserve dollar delimiters for math. HTML escapes all bank text before inserting it into the document; raw HTML stays visible text, code is excluded from formula rendering, and KaTeX trusted commands are disabled. Unsupported/malformed formulas remain visibly marked by KaTeX rather than disappearing; unmatched delimiters remain source text. Markdown math rendering depends on the viewer.
