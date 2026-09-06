#!/usr/bin/env python3
"""Validate and render course notes. Python standard library only."""

import argparse
import html
import json
import re
import sys
from pathlib import Path


ASSETS = Path(__file__).resolve().parents[1] / "assets"
ASSET_DIR = "self-study-assets"


def load_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, UnicodeError) as exc:
        raise ValueError(f"Invalid JSON in {path}: {exc}") from exc


def validate_bank(bank):
    errors = []

    def string(value, location):
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{location} must be a non-empty string")

    if not isinstance(bank, dict):
        return ["bank must be an object"]
    string(bank.get("course"), "course")
    sections = bank.get("sections")
    if not isinstance(sections, list):
        return errors + ["sections must be an array"]
    for i, section in enumerate(sections):
        loc = f"sections[{i}]"
        if not isinstance(section, dict):
            errors.append(f"{loc} must be an object")
            continue
        for field in ("topic", "content", "summary"):
            string(section.get(field), f"{loc}.{field}")
        if type(section.get("order")) is not int:
            errors.append(f"{loc}.order must be an integer")
        for field in ("examples", "exercises"):
            items = section.get(field)
            if not isinstance(items, list):
                errors.append(f"{loc}.{field} must be an array")
                continue
            for j, item in enumerate(items):
                item_loc = f"{loc}.{field}[{j}]"
                if not isinstance(item, dict):
                    errors.append(f"{item_loc} must be an object")
                    continue
                string(item.get("text"), f"{item_loc}.text")
                kind = item.get("provenance")
                if kind not in ("historical", "adapted", "generated"):
                    errors.append(f"{item_loc}.provenance must be historical, adapted or generated")
                if kind in ("historical", "adapted") or "source_locator" in item:
                    string(item.get("source_locator"), f"{item_loc}.source_locator")
    return errors


def read_config(directory):
    path = directory / "config.json"
    if not path.exists() and not path.is_symlink():
        return {"format": "md"}
    config = load_json(path)
    if not isinstance(config, dict) or config.get("format") not in ("md", "html"):
        raise ValueError(f"{path}: format must be md or html")
    return config


def configure(directory):
    config = read_config(directory)
    if sys.stdin.isatty():
        choice = input(f"Output format (md/html) [{config['format']}]: ").strip()
        if choice:
            config = {"format": choice}
    if config["format"] not in ("md", "html"):
        raise ValueError("format must be md or html")
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "config.json"
    if path.is_symlink():
        raise ValueError(f"Refusing symlink: {path}")
    path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")


def init(directory, course):
    if not course.strip():
        raise ValueError("course must be a non-empty string")
    read_config(directory)  # Reject damaged configuration before creating a bank.
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "notes-bank.json"
    if not path.exists() and not path.is_symlink():
        with path.open("x", encoding="utf-8") as stream:
            json.dump({"course": course, "sections": []}, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
    if not (directory / "config.json").exists():
        configure(directory)


def prose_html(text):
    """A deliberately limited block renderer; preserve math before parsing lines."""
    # ponytail: flat Markdown subset; use a maintained parser if full CommonMark is needed.
    marker = "STEMTOKEN"
    while marker in text:
        marker += "X"
    saved = []

    def protect(match):
        raw = match.group()
        if raw.startswith("```"):
            body = raw.split("\n", 1)[1] if "\n" in raw else ""
            body = re.sub(r"\n?```\s*$", "", body)
            value = "<pre><code>" + html.escape(body) + "</code></pre>"
        elif raw.startswith("`"):
            value = "<code>" + html.escape(raw[1:-1]) + "</code>"
        else:
            value = html.escape(raw)
        saved.append(value)
        return f"{marker}{len(saved)-1}END"

    text = re.sub(
        r"(?m)^```[^\n]*\n[\s\S]*?(?:^```[ \t]*(?=\n|$)|\Z)"
        r"|`[^`\n]+`|(?<!\\)\$\$[\s\S]*?(?<!\\)\$\$"
        r"|\\\[[\s\S]*?\\\]|\\\([\s\S]*?\\\)"
        r"|(?<![\\$])\$(?!\$)(?:\\.|[^$])*?(?<!\\)\$(?!\$)", protect, text)
    output, paragraph = [], []
    list_kind = None

    def flush():
        if paragraph:
            output.append("<p>" + html.escape("\n".join(paragraph)) + "</p>")
            paragraph.clear()

    for line in text.splitlines() + [""]:
        heading = re.match(r"^(#{1,6})\s+(.+)$", line)
        item = re.match(r"^\s*(?:([-+*])|\d+[.)])\s+(.+)$", line)
        code = re.fullmatch(re.escape(marker) + r"(\d+)END", line)
        is_code = code and saved[int(code[1])].startswith("<pre>")
        if not line.strip() or heading or item or is_code:
            flush()
        next_list = ("ul" if item[1] else "ol") if item else None
        if list_kind and next_list != list_kind:
            output.append(f"</{list_kind}>")
            list_kind = None
        if item:
            if not list_kind:
                list_kind = next_list
                output.append(f"<{list_kind}>")
            output.append("<li>" + html.escape(item[2]) + "</li>")
        elif heading:
            level = len(heading[1])
            output.append(f"<h{level}>" + html.escape(heading[2]) + f"</h{level}>")
        elif is_code:
            output.append(line)
        elif line.strip():
            paragraph.append(line)
    rendered = "\n".join(output)
    return re.sub(re.escape(marker) + r"(\d+)END", lambda m: saved[int(m[1])], rendered)


def render(bank, mode, fmt):
    title = bank["course"] + (" — Beginner notes" if mode == "beginner" else " — Review page")
    parts = [f"# {title}"] if fmt == "md" else ["<h1>" + html.escape(title) + "</h1>"]
    for section in sorted(bank["sections"], key=lambda section: section["order"]):
        topic = section["topic"]
        parts.append(f"## {topic}" if fmt == "md" else "<h2>" + html.escape(topic) + "</h2>")
        body = section["content" if mode == "beginner" else "summary"]
        parts.append(body if fmt == "md" else prose_html(body))
        if mode == "review":
            continue
        for field in ("examples", "exercises"):
            if not section[field]:
                continue
            parts.append(f"### {field.title()}" if fmt == "md" else f"<h3>{field.title()}</h3>")
            for item in section[field]:
                label = item["provenance"]
                if "source_locator" in item:
                    label += " — " + item["source_locator"]
                if fmt == "md":
                    parts.extend([f"[{label}]", item["text"]])
                else:
                    parts.extend(['<p class="provenance">[' + html.escape(label) + ']</p>', prose_html(item["text"])])
    body = "\n\n".join(parts) + "\n"
    if fmt == "md":
        return body
    template = (ASSETS / "notes-template.html").read_text(encoding="utf-8")
    values = {"TITLE": html.escape(title), "BODY": body}
    return re.sub(r"\{\{(TITLE|BODY)\}\}", lambda match: values[match[1]], template)


def build(path, mode, force):
    bank = load_json(path)
    errors = validate_bank(bank)
    if errors:
        raise ValueError("\n".join(errors))
    directory = path.parent
    fmt = read_config(directory)["format"]
    modes = ("beginner", "review") if mode == "both" else (mode,)
    targets = {}
    for selected in modes:
        name = "beginner-notes" if selected == "beginner" else "review-page"
        targets[directory / f"{name}.{fmt}"] = render(bank, selected, fmt).encode("utf-8")
    if fmt == "html":
        for asset in (ASSETS / ASSET_DIR).rglob("*"):
            if asset.is_file():
                target = directory / ASSET_DIR / asset.relative_to(ASSETS / ASSET_DIR)
                targets[target] = asset.read_bytes()
    pending = {}
    for target, data in targets.items():
        for ancestor in (target, *target.parents):
            if ancestor == directory:
                break
            if ancestor.is_symlink() or (ancestor.exists() and ancestor != target and not ancestor.is_dir()):
                raise ValueError(f"Unsafe output path: {ancestor}")
        if target.exists():
            if not target.is_file():
                raise ValueError(f"Not a regular output file: {target}")
            if ASSET_DIR in target.relative_to(directory).parts and target.read_bytes() == data:
                continue  # Reuse identical assets without overwriting them.
            if not force:
                raise ValueError(f"Output exists: {target}; use --force to overwrite")
        pending[target] = data
    # All collisions are checked before the first write.
    for target, data in pending.items():
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("wb" if force else "xb") as stream:
            stream.write(data)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    initialize = commands.add_parser("init", help="create a bank without replacing existing files")
    initialize.add_argument("output_dir", type=Path)
    initialize.add_argument("--course", required=True)
    config = commands.add_parser("configure", help="choose md or html; non-interactive runs keep the current/default format")
    config.add_argument("output_dir", type=Path, nargs="?", default=Path("output/self-studying"))
    validate = commands.add_parser("validate-bank")
    validate.add_argument("bank", type=Path)
    builder = commands.add_parser("build")
    builder.add_argument("bank", type=Path)
    builder.add_argument("--mode", choices=("beginner", "review", "both"), default="both")
    builder.add_argument("--force", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            init(args.output_dir, args.course)
        elif args.command == "configure":
            configure(args.output_dir)
        elif args.command == "validate-bank":
            errors = validate_bank(load_json(args.bank))
            if errors:
                raise ValueError("\n".join(errors))
        else:
            build(args.bank, args.mode, args.force)
    except (OSError, ValueError, EOFError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"{args.command}: done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
