# Contributor guidance

Keep the Python CLI standard-library-only. Preserve the bank contract, explicit provenance labels, offline math, stable ordering, and default overwrite protection.

After CLI or asset changes, run `python3 -m unittest discover -s tests -v`, validate `examples/sample-bank.json`, and build both formats in a temporary directory. After renderer changes, inspect HTML in a browser with network blocked, including narrow screens, formulas, code, and escaped HTML.

The skill is the workflow authority; its references define the schema and source rules. Keep README focused on installation, capabilities, and CLI usage. Vendor updates must pin a version, include licenses, and update `skills/self-study/assets/THIRD_PARTY.md`.
