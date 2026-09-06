# Self Study Kit

Distill local course materials into beginner notes and a concise review page from one source-grounded JSON bank. v1 covers notes only: no spaced repetition, calendar, or study-plan state.

Python 3.9+ runs validation and builds with the standard library. An agent inspects sources and authors notes; the CLI does not extract PDFs or generate teaching content. Markdown is the default; HTML includes offline KaTeX formulas and responsive reading layout.

## Install from this checkout

For a repository-local Codex installation, copy `skills/self-study` into the course repository's `.agents/skills/self-study`. For Claude Code, link the skill from this repository:

```bash
mkdir -p ~/.claude/skills
ln -s "$(pwd)/skills/self-study" ~/.claude/skills/self-study
```

Open a course directory and invoke `$self-study distill these resources into beginner notes and a review page` in Codex, or `/self-study` in Claude Code. This pack is standalone; the quiz pack is optional. Remote installation instructions will be added after publication.

## Course layout

```text
course/
├── resources/                         # supplied course materials
└── output/
    ├── quiz-test-prep/weakness-log.json # optional input for the agent
    └── self-studying/
        ├── notes-bank.json
        ├── config.json
        ├── beginner-notes.md           # or .html
        ├── review-page.md              # or .html
        └── self-study-assets/          # HTML only; include when sharing
```

## CLI

Run from the course folder, replacing `<skill-dir>` with the installed skill path:

```bash
python3 <skill-dir>/scripts/self_study_cli.py init output/self-studying --course "EE-6203"
# An agent fills the bank; init preserves an existing bank.
python3 <skill-dir>/scripts/self_study_cli.py configure
python3 <skill-dir>/scripts/self_study_cli.py validate-bank output/self-studying/notes-bank.json
python3 <skill-dir>/scripts/self_study_cli.py build output/self-studying/notes-bank.json --mode both
# Explicitly replace generated files after preserving any hand annotations:
python3 <skill-dir>/scripts/self_study_cli.py build output/self-studying/notes-bank.json --force
```

`configure [output-dir]` asks only for `md` or `html`. Non-interactive initialization uses Markdown; unattended users can write `{"format":"html"}` to `config.json`. Missing config defaults to Markdown; damaged config is an error. `build` supports `beginner`, `review`, and `both` (default). Output and configuration stay beside the bank.

Rebuilds refuse existing target files before writing any output. `--force` authorizes replacement; identical shared assets are reused. Hand annotations in generated files are not merged into the bank. Changing format leaves the old format's files in place.

Markdown preserves authored prose. HTML supports paragraphs, headings, flat lists, fenced/inline code, and `$…$`, `$$…$$`, `\(...\)`, `\[…\]` math. This is a basic subset, not a complete Markdown implementation; see the [schema](skills/self-study/references/schema.md). Raw HTML displays as text. Invalid formulas remain visible. Share HTML together with its sibling `self-study-assets/` folder; no server or internet is needed.

## Development

See [AGENTS.md](AGENTS.md) for contribution checks and [the skill](skills/self-study/SKILL.md) for the authoring workflow and source rules.

```bash
python3 -m unittest discover -s tests -v
python3 skills/self-study/scripts/self_study_cli.py validate-bank examples/sample-bank.json
```

Copy the example bank into a temporary output directory before building to avoid adding generated files here. Its source locators point to the bundled [demo source](examples/demo-source.md), which is synthetic material, not an official NTU source.

## License

MIT. Vendored KaTeX and fonts retain their bundled license; see [third-party details](skills/self-study/assets/THIRD_PARTY.md).
