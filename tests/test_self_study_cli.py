import copy
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("cli", ROOT / "skills/self-study/scripts/self_study_cli.py")
cli = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(cli)


class SelfStudyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.bank = json.loads((ROOT / "examples/sample-bank.json").read_text(encoding="utf-8"))
        self.path = self.directory / "notes-bank.json"
        self.save()

    def save(self):
        self.path.write_text(json.dumps(self.bank, ensure_ascii=False), encoding="utf-8")

    def snapshot(self):
        return {str(p.relative_to(self.directory)): p.read_bytes() for p in self.directory.rglob("*") if p.is_file()}

    def test_init_is_idempotent_and_only_configures_when_missing(self):
        original = self.path.read_bytes()
        with patch.object(cli.sys.stdin, "isatty", return_value=False):
            self.assertEqual(cli.main(["init", str(self.directory), "--course", "Other"]), 0)
        self.assertEqual(self.path.read_bytes(), original)
        with patch.object(cli, "configure") as configure:
            cli.init(self.directory, "Other")
            configure.assert_not_called()
        fresh = self.directory / "fresh"
        with patch.object(cli.sys.stdin, "isatty", return_value=False):
            cli.init(fresh, "中文课程")
        self.assertEqual(cli.load_json(fresh / "notes-bank.json"), {"course": "中文课程", "sections": []})
        self.assertEqual(cli.read_config(fresh), {"format": "md"})

    def test_configure_switch_default_and_invalid(self):
        with patch.object(cli.sys.stdin, "isatty", return_value=True), patch("builtins.input", return_value="html"):
            cli.configure(self.directory)
        self.assertEqual(cli.read_config(self.directory), {"format": "html"})
        with patch.object(cli.sys.stdin, "isatty", return_value=True), patch("builtins.input", return_value="md"):
            cli.configure(self.directory)
        self.assertEqual(cli.read_config(self.directory), {"format": "md"})
        before = self.snapshot()
        with patch.object(cli.sys.stdin, "isatty", return_value=True), patch("builtins.input", return_value="pdf"):
            self.assertEqual(cli.main(["configure", str(self.directory)]), 1)
        self.assertEqual(self.snapshot(), before)
        with patch.object(cli, "configure") as configure:
            cli.main(["configure"])
            configure.assert_called_once_with(Path("output/self-studying"))

    def test_validation_types_and_source_locators(self):
        self.assertEqual(cli.validate_bank(self.bank), [])
        for invalid in (None, [], {}, {"course": " ", "sections": []}, {"course": "x", "sections": {}}):
            self.assertTrue(cli.validate_bank(invalid))
        for field, value in (("topic", ""), ("content", None), ("summary", " "), ("order", True), ("order", 1.5), ("examples", {}), ("exercises", [None])):
            bank = copy.deepcopy(self.bank)
            bank["sections"][0][field] = value
            with self.subTest(field=field, value=value):
                self.assertTrue(cli.validate_bank(bank))
        for field in ("examples", "exercises"):
            for kind in ("historical", "adapted", "generated", [], None):
                bank = copy.deepcopy(self.bank)
                bank["sections"][0][field] = [{"text": "x", "provenance": kind}]
                self.assertEqual(bool(cli.validate_bank(bank)), kind != "generated")
            bank["sections"][0][field] = [{"text": " ", "provenance": "generated"}]
            self.assertTrue(cli.validate_bank(bank))

    def test_invalid_bank_and_config_leave_outputs_untouched(self):
        for content in ("{", "null", '{"sections": []}'):
            self.path.write_text(content)
            before = self.snapshot()
            self.assertEqual(cli.main(["build", str(self.path)]), 1)
            self.assertEqual(self.snapshot(), before)
        self.save()
        for config in ("{", "[]", "{}", '{"format": ["html"]}', '{"format":"pdf"}'):
            (self.directory / "config.json").write_text(config)
            before = self.snapshot()
            self.assertEqual(cli.main(["build", str(self.path)]), 1)
            self.assertEqual(self.snapshot(), before)

    def test_formats_modes_order_and_provenance(self):
        section = self.bank["sections"][0]
        self.bank["sections"] = [dict(section, topic="LAST", order=9), dict(section, topic="FIRST", order=1), dict(section, topic="TIED", order=1)]
        self.save()
        for fmt in ("md", "html"):
            for mode in ("beginner", "review", "both"):
                with self.subTest(fmt=fmt, mode=mode), tempfile.TemporaryDirectory() as temp:
                    out = Path(temp)
                    bank = out / "notes-bank.json"
                    bank.write_text(self.path.read_text())
                    (out / "config.json").write_text(json.dumps({"format": fmt}))
                    self.assertEqual(cli.main(["build", str(bank), "--mode", mode]), 0)
                    for selected, name in (("beginner", "beginner-notes"), ("review", "review-page")):
                        target = out / f"{name}.{fmt}"
                        self.assertEqual(target.exists(), mode in (selected, "both"))
                        if not target.exists():
                            continue
                        text = target.read_text()
                        self.assertLess(text.index("FIRST"), text.index("TIED"))
                        self.assertLess(text.index("TIED"), text.index("LAST"))
                        if selected == "beginner":
                            self.assertIn("[generated]", text)
                            self.assertIn("historical", text)
                            self.assertIn("examples/demo-source.md", text)
                        else:
                            self.assertNotIn("examples/demo-source.md", text)
                            self.assertNotIn("[generated]", text)
                    self.assertEqual((out / cli.ASSET_DIR).exists(), fmt == "html")

    def test_default_modes_markdown_preservation_and_force(self):
        self.assertEqual(cli.main(["build", str(self.path)]), 0)
        target = self.directory / "beginner-notes.md"
        self.assertIn(self.bank["sections"][0]["content"], target.read_text())
        self.assertTrue((self.directory / "review-page.md").exists())
        target.write_text("hand annotation")
        before = self.snapshot()
        self.assertEqual(cli.main(["build", str(self.path)]), 1)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(cli.main(["build", str(self.path), "--force"]), 0)
        self.assertNotEqual(target.read_text(), "hand annotation")

    def test_late_conflict_prevents_all_writes_and_assets_reuse(self):
        review = self.directory / "review-page.md"
        review.write_text("annotation")
        before = self.snapshot()
        self.assertEqual(cli.main(["build", str(self.path)]), 1)
        self.assertEqual(self.snapshot(), before)
        (self.directory / "config.json").write_text('{"format":"html"}')
        asset = self.directory / cli.ASSET_DIR / "render-math.js"
        asset.parent.mkdir()
        asset.write_text("custom asset")
        before = self.snapshot()
        self.assertEqual(cli.main(["build", str(self.path)]), 1)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(cli.main(["build", str(self.path), "--mode", "beginner", "--force"]), 0)
        mtime = asset.stat().st_mtime_ns
        self.assertEqual(cli.main(["build", str(self.path), "--mode", "review"]), 0)
        self.assertEqual(asset.stat().st_mtime_ns, mtime)

    def test_symlinks_and_directories_rejected_even_with_force(self):
        target = self.directory / "review-page.md"
        target.symlink_to(self.path)
        before = self.path.read_bytes()
        self.assertEqual(cli.main(["build", str(self.path), "--force"]), 1)
        self.assertEqual(self.path.read_bytes(), before)
        self.assertFalse((self.directory / "beginner-notes.md").exists())
        target.unlink()
        target.mkdir()
        self.assertEqual(cli.main(["build", str(self.path), "--force"]), 1)

    def test_html_subset_escaping_code_and_multiline_math(self):
        text = '# 标题\n\n<script>alert(1)</script>\n\n- one\n- two\n\n1. first\n2. second\n\n```html\n<img src=x onerror=alert(1)>\n$x$\n```\n\n`$code$`\n\n$$\nx^2\n\n+ y^2\n$$\n\n\\(z\\) and \\[w\\]'
        rendered = cli.prose_html(text)
        self.assertIn("<h1>标题</h1>", rendered)
        self.assertIn("<ul>", rendered)
        self.assertIn("<ol>", rendered)
        self.assertNotIn("<script>", rendered)
        self.assertNotIn("<img", rendered)
        self.assertIn("&lt;script&gt;", rendered)
        self.assertIn("<code>$code$</code>", rendered)
        self.assertIn("$$\nx^2\n\n+ y^2\n$$", rendered)
        self.assertIn("$x$</code></pre>", rendered)
        self.bank["course"] = "{{BODY}} <script>alert(1)</script>"
        self.bank["sections"][0]["content"] = "{{TITLE}} STEMTOKEN0END"
        rendered = cli.render(self.bank, "beginner", "html")
        self.assertIn("<title>{{BODY}} &lt;script&gt;alert(1)&lt;/script&gt;", rendered)
        self.assertIn("{{TITLE}} STEMTOKEN0END", rendered)


if __name__ == "__main__":
    unittest.main()
