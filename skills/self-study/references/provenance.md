# Source rules

Classify evidence by inspected content and metadata. A folder name is an organizing hint, never proof of authority.

| Evidence class | Meaning and use |
| --- | --- |
| `official-current` | Current syllabus, announcements, instructor scope, or supplied current-term material. Use explicit scope statements to establish coverage. |
| `historical-official` | Authentic earlier papers or official solutions. Useful for historical examples and patterns; does not establish current scope. |
| `unofficial` | Recalled questions, student solutions, public walkthroughs, uncertain OCR, third-party notes. Label and independently verify. |
| `generated` | Agent-authored content. Never present as authentic course material or predicted assessment content. |

These evidence classes describe the source. Bank item provenance describes how an example/exercise was authored:

- `historical`: faithful reproduction of an inspected source, with a useful source locator.
- `adapted`: recognizable source structure with changed values, conditions, or framing; cite the original locator and explain changes in the item text.
- `generated`: newly authored; visibly labeled in the output. Check its reasoning and answer independently, and state the check or any remaining uncertainty in the text.

Prefer official exercises, textbook problems, and official worked examples when available. An unofficial historical/adapted item remains unofficial: state the evidence class in its text or locator. Historical item provenance alone does not imply official authority.

Locators include the document's relative path or clear title plus page, slide, problem, or section. Never invent a locator. If a source cannot be located, report the gap and omit the historical/adapted item until resolved, or author a genuinely new verified item labeled generated. Do not relabel copied material to bypass validation.

Prefer official solutions. Label student solutions unofficial and check independently. Mark unsupported answers agent-derived and record the verification method. Cite teaching claims in `content` and concise source reminders in `summary` where needed; the CLI validates structure, not authenticity or mathematical truth.
