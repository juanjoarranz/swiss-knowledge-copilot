"""Load corpus files and extract their full text."""

import re
from html.parser import HTMLParser
from itertools import pairwise
from pathlib import Path
from typing import ClassVar

from pypdf import PdfReader


def read_pdf_text(path: Path) -> str:
    """Extract the full text of a PDF, joining all page texts with newlines."""
    reader = PdfReader(path)
    page_texts = []

    for page in reader.pages:
        text = page.extract_text()
        page_texts.append(text or "")

    return "\n".join(page_texts)


def fedlex_main_text(text: str) -> str:
    """Return the main text of a fedlex act, before its first annex heading.

    Annex sections list article references from other acts, which would
    otherwise be mistaken for article headings. Positions in the returned
    text are identical to positions in the original, because it is a prefix.
    """
    pattern = r"^[ \t]*(?:Annex|Annexe)(?:[ \t]+\d+)?[ \t]*$"
    match = re.search(pattern, text, re.MULTILINE)

    if match:
        return text[: match.start()]

    return text


def find_fedlex_article_starts(text: str) -> list[tuple[int, int]]:
    """Locate every article heading in the main text of a fedlex act.

    Search is bounded to the main text (annexes excluded), so article
    references inside annexes are never matched. Returns
    ``(article_number, start_position)`` tuples in the order the headings
    appear, where ``start_position`` is the character offset at which the
    heading line begins.
    """
    text = fedlex_main_text(text)
    pattern = r"^[ \t]*Art\.[ \t]+(?P<number>\d+)\b"
    starts = []

    for match in re.finditer(pattern, text, re.MULTILINE):
        number = int(match.group("number"))
        starts.append((number, match.start()))

    return starts


_EXPECTED_ARTICLE_COUNTS = {"fadp": 74, "dpo": 47}


def split_fedlex_articles(
    text: str,
    doc_id: str,
    language: str,
) -> dict[str, str]:
    """Split the main text of a fedlex act into one retrieval unit per article.

    Returns a mapping from identifiers like ``"fadp.en#art-19"`` to the
    article text (stripped, header included). Raises ``ValueError`` for an
    unknown ``doc_id`` or ``language``, and when the detected article
    sequence does not run exactly from 1 to the expected count, so a
    future extraction regression fails loudly before evaluation runs.
    """
    if doc_id not in _EXPECTED_ARTICLE_COUNTS:
        raise ValueError(f"Unknown doc_id: {doc_id!r}")

    if language not in ("en", "fr"):
        raise ValueError(f"Unknown language: {language!r}")

    body = fedlex_main_text(text)
    starts = find_fedlex_article_starts(text)
    numbers = [number for number, _position in starts]
    expected = _EXPECTED_ARTICLE_COUNTS[doc_id]

    if numbers != list(range(1, expected + 1)):
        raise ValueError(
            f"Unexpected article sequence in {doc_id}.{language}: {numbers}"
        )

    articles = {}

    for index, (number, start) in enumerate(starts):
        end = starts[index + 1][1] if index + 1 < len(starts) else len(body)
        articles[f"{doc_id}.{language}#art-{number}"] = body[start:end].strip()

    return articles


_AI_ACT_ARTICLE_PATTERN = re.compile(
    r"^[ \t]*Article[ \t]+(?P<number>\d+|premier)[ \t]*$",
    re.MULTILINE,
)
_AI_ACT_ANNEX_PATTERN = re.compile(
    r"^[ \t]*ANNEX(?:E)?[ \t]+(?P<number>[IVXLCDM]+)[ \t]*$",
    re.MULTILINE,
)
_AI_ACT_ANNEX_NUMERALS = [
    "I",
    "II",
    "III",
    "IV",
    "V",
    "VI",
    "VII",
    "VIII",
    "IX",
    "X",
    "XI",
    "XII",
    "XIII",
]
_AI_ACT_ARTICLE_COUNT = 113


def find_ai_act_unit_starts(text: str) -> list[tuple[str, int]]:
    """Locate every article and annex heading in the AI Act text.

    Annex headings are found first and checked against the expected
    thirteen Roman numerals before anything else, so a structural
    regression fails loudly instead of reading past a missing annex.
    Article headings are then searched only in the text before the first
    annex, which excludes the article references listed inside annexes;
    positions stay valid because that region is a prefix of the original.

    Returns ``(locator, start_position)`` tuples in document order, with
    locators like ``"art-1"`` and ``"annex-i"``, where ``start_position``
    is the character offset at which the heading line begins. Raises
    ``ValueError`` when the detected annex or article sequence is not
    exactly the expected one.
    """
    annex_matches = list(_AI_ACT_ANNEX_PATTERN.finditer(text))
    numerals = [match.group("number") for match in annex_matches]

    if numerals != _AI_ACT_ANNEX_NUMERALS:
        raise ValueError(f"Unexpected annex sequence in ai-act: {numerals}")

    first_annex_start = annex_matches[0].start()
    article_starts = []

    for match in _AI_ACT_ARTICLE_PATTERN.finditer(text, 0, first_annex_start):
        raw_number = match.group("number")
        number = 1 if raw_number == "premier" else int(raw_number)
        article_starts.append((number, match.start()))

    numbers = [number for number, _position in article_starts]

    if numbers != list(range(1, _AI_ACT_ARTICLE_COUNT + 1)):
        raise ValueError(f"Unexpected article sequence in ai-act: {numbers}")

    unit_starts = [(f"art-{number}", position) for number, position in article_starts]
    unit_starts.extend(
        (f"annex-{match.group('number').lower()}", match.start())
        for match in annex_matches
    )

    return unit_starts


def split_ai_act_units(text: str, language: str) -> dict[str, str]:
    """Split the AI Act text into one retrieval unit per article and annex.

    Returns a mapping from identifiers like ``"ai-act.en#art-4"`` and
    ``"ai-act.fr#annex-iii"`` to the unit text (stripped, header
    included). Article 113 ends where annex I begins, and each annex ends
    where the next one begins, so references such as the ``Article 49``
    mention inside annex VIII remain part of that annex's text. Raises
    ``ValueError`` for an unknown ``language``, and when the detected
    heading sequences are not exactly the expected ones.
    """
    if language not in ("en", "fr"):
        raise ValueError(f"Unknown language: {language!r}")

    starts = find_ai_act_unit_starts(text)
    units = {}

    for index, (locator, start) in enumerate(starts):
        end = starts[index + 1][1] if index + 1 < len(starts) else len(text)
        units[f"ai-act.{language}#{locator}"] = text[start:end].strip()

    return units


_FINMA_HEADINGS = {
    "en": {
        "1 Introduction": "section-1",
        "2 Findings from supervision": "section-2",
        "2.1 Governance": "section-2-1",
        "2.2 Inventory and risk classification": "section-2-2",
        "2.3 Data quality": "section-2-3",
        "2.4 Tests and ongoing monitoring": "section-2-4",
        "2.5 Documentation": "section-2-5",
        "2.6 Explainability": "section-2-6",
        "2.7 Independent review": "section-2-7",
        "3 Outlook": "section-3",
    },
    "fr": {
        "1 Introduction": "section-1",
        "2 Enseignements tirés de la surveillance": "section-2",
        "2.1 Gouvernance": "section-2-1",
        "2.2 Inventaire et classification des risques": "section-2-2",
        "2.3 Qualité des données": "section-2-3",
        "2.4 Tests et surveillance constante": "section-2-4",
        "2.5 Documentation": "section-2-5",
        "2.6 Explicabilité": "section-2-6",
        "2.7 Vérification indépendante": "section-2-7",
        "3 Perspectives": "section-3",
    },
}


def split_finma_units(
    text: str,
    language: str,
) -> dict[str, str]:
    """Split FINMA guidance into ten structural retrieval units.

    Match complete headings after whitespace normalization, excluding
    table-of-contents entries and numbered footnotes. Preserve original
    text and keep the section 2 introduction as its own unit.
    """
    if language not in _FINMA_HEADINGS:
        raise ValueError(f"Unknown language: {language!r}")

    headings = _FINMA_HEADINGS[language]
    starts: list[tuple[str, int]] = []
    position = 0

    for line in text.splitlines(keepends=True):
        normalized = " ".join(line.split())

        if normalized in headings:
            starts.append((headings[normalized], position))

        position += len(line)

    locators = [locator for locator, _position in starts]
    expected_locators = list(headings.values())

    if locators != expected_locators:
        raise ValueError(
            f"Unexpected section sequence in "
            f"finma-guidance-08-2024.{language}: {locators}"
        )

    units: dict[str, str] = {}

    for index, (locator, start) in enumerate(starts):
        end = starts[index + 1][1] if index + 1 < len(starts) else len(text)
        unit_id = f"finma-guidance-08-2024.{language}#{locator}"
        units[unit_id] = text[start:end].strip()

    return units


class _MainTextParser(HTMLParser):
    """Extract readable text from one main element."""

    _SKIPPED_TAGS: ClassVar[set[str]] = {"script", "style", "nav", "footer", "svg"}
    _BLOCK_TAGS: ClassVar[set[str]] = {
        "h1",
        "h2",
        "h3",
        "p",
        "div",
        "section",
        "li",
        "ul",
        "ol",
        "br",
    }

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.main_count = 0
        self.in_main = False
        self.skip_depth = 0
        self.parts: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag == "main":
            self.main_count += 1
            self.in_main = True
            return

        if not self.in_main:
            return

        if tag in self._SKIPPED_TAGS:
            self.skip_depth += 1

        if self.skip_depth:
            return

        if tag in self._BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag == "main":
            self.in_main = False
            return

        if not self.in_main:
            return

        if tag in self._SKIPPED_TAGS:
            self.skip_depth = max(0, self.skip_depth - 1)
            return

        if self.skip_depth:
            return

        if tag in self._BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data):
        if self.in_main and not self.skip_depth:
            self.parts.append(data)

    def get_text(self) -> str:
        """Normalize whitespace while retaining paragraph boundaries."""
        lines = [" ".join(line.split()) for line in "".join(self.parts).splitlines()]
        return "\n".join(line for line in lines if line)


def load_fdpic_unit(
    path: Path,
    language: str,
) -> dict[str, str]:
    """Load the FDPIC HTML statement as one retrieval unit."""
    if language not in {"en", "fr"}:
        raise ValueError(f"Unknown language: {language!r}")

    parser = _MainTextParser()
    parser.feed(path.read_text(encoding="utf-8"))
    parser.close()

    if parser.main_count != 1 or parser.in_main:
        raise ValueError(f"Expected one complete main element in {path.name}")

    text = parser.get_text()

    if not text:
        raise ValueError(f"No statement text extracted from {path.name}")

    return {f"fdpic-ai-statement.{language}#statement": text}


_BK_HEADINGS = {
    "en": {
        "What are generative AI tools?": "what-are-generative-ai-tools",
        "Responsible experimentation? Yes!": "responsible-experimentation",
        "Infringe existing regulations? No!": "applicable-rules",
        "Be careful when entering information:": "entering-information",
        "Take care when (re-)using the results:": "using-results",
        "Beware of security:": "security",
        "Examples for the use of generative AI tools": "examples",
        "To answer your questions:": "questions",
        "Further information:": "further-information",
    },
    "fr": {
        "Un outil d’IA générative, qu’est-ce que c’est?": (
            "what-are-generative-ai-tools"
        ),
        "Faites votre propre expérience, mais de manière responsable!": (
            "responsible-experimentation"
        ),
        "Ne jamais contrevenir aux directives en vigueur!": "applicable-rules",
        "Attention lors de la saisie!": "entering-information",
        "Attention lors de l’utilisation et de la réutilisation des résultats!": (
            "using-results"
        ),
        "Attention aux questions de sécurité!": "security",
        "Exemples d’utilisation d’outils d’IA générative": "examples",
        "En cas de questions": "questions",
        "Autres recommandations": "further-information",
    },
}


def split_bk_units(
    text: str,
    language: str,
) -> dict[str, str]:
    """Split the Federal Chancellery factsheet into nine retrieval units.

    Recognize complete headings independently of page placement.
    Normalize whitespace and a leading arrow only for heading matching;
    preserve the original text in the returned units.
    """
    if language not in _BK_HEADINGS:
        raise ValueError(f"Unknown language: {language!r}")

    headings = _BK_HEADINGS[language]
    starts: list[tuple[str, int]] = []
    position = 0

    for line in text.splitlines(keepends=True):
        normalized = " ".join(line.split())
        normalized = normalized.removeprefix("➔").strip()

        if normalized in headings:
            starts.append((headings[normalized], position))

        position += len(line)

    locators = [locator for locator, _position in starts]
    expected_locators = list(headings.values())

    if locators != expected_locators:
        raise ValueError(
            f"Unexpected section sequence in "
            f"bk-generative-ai-factsheet.{language}: {locators}"
        )

    units: dict[str, str] = {}

    for index, (locator, start) in enumerate(starts):
        end = starts[index + 1][1] if index + 1 < len(starts) else len(text)
        unit_id = f"bk-generative-ai-factsheet.{language}#{locator}"
        units[unit_id] = text[start:end].strip()

    return units


_GENEVA_HEADINGS = {
    "À propos de ce document": "about",
    "Cadre juridique applicable": "cadre-juridique-1",
    "Principes directeurs": "principes-2",
    "Domaines d'application de l'intelligence artificielle": ("domaines-application-3"),
    "Protection des données et cybersécurité": ("protection-donnees-cybersecurite-4"),
    "Gouvernance et supervision de l'intelligence artificielle": (
        "gouvernance-supervision-5"
    ),
    "Formation et accompagnement des collaborateurs et": ("formation-accompagnement-6"),
    "Documents de référence": "documents-reference-7",
    "Glossaire des termes clés": "glossaire-8",
}


def load_geneva_units(path: Path) -> dict[str, str]:
    """Extract the nine French sections of the Geneva AI charter.

    Start at the introduction page, identified by its standalone heading.
    Use layout extraction to restore the vertical order of section blocks.
    Exclude the cover, contents and final imprint.
    """
    reader = PdfReader(path)
    page_texts: list[str] = []
    body_started = False

    for page in reader.pages:
        if not body_started:
            plain_text = page.extract_text() or ""
            lines = [" ".join(line.split()) for line in plain_text.splitlines()]

            if "À propos de ce document" not in lines:
                continue

            body_started = True

        page_texts.append(page.extract_text(extraction_mode="layout") or "")

    if not body_started:
        raise ValueError("Geneva charter introduction heading not found")

    text = "\n".join(page_texts)
    starts: list[tuple[str, int]] = []
    imprint_positions: list[int] = []
    position = 0

    for line in text.splitlines(keepends=True):
        normalized = " ".join(line.split())

        if normalized in _GENEVA_HEADINGS:
            starts.append((_GENEVA_HEADINGS[normalized], position))

        if normalized == "Impressum":
            imprint_positions.append(position)

        position += len(line)

    locators = [locator for locator, _position in starts]

    if locators != list(_GENEVA_HEADINGS.values()):
        raise ValueError(
            f"Unexpected section sequence in geneva-ai-charter.fr: {locators}"
        )

    if len(imprint_positions) != 1:
        raise ValueError("Expected one Geneva charter imprint heading")

    body_end = imprint_positions[0]

    if body_end <= starts[-1][1]:
        raise ValueError("Geneva charter imprint precedes the final section")

    units: dict[str, str] = {}

    for index, (locator, start) in enumerate(starts):
        end = starts[index + 1][1] if index + 1 < len(starts) else body_end
        unit_id = f"geneva-ai-charter.fr#{locator}"
        units[unit_id] = text[start:end].strip()

    return units


_OECD_BODY_MARKERS = {
    "en": ("THE COUNCIL,", "About the OECD"),
    "fr": ("LE CONSEIL,", "À propos de l’OCDE"),
}

_OECD_UNIT_PATTERN = re.compile(
    r"^[ \t]*(?:"
    r"(?P<provision>[IVX]+)\."
    r"|(?P<section>[12])\.(?P<item>[1-5])\."
    r")[ \t]+",
    re.MULTILINE,
)

_OECD_SECTION_PATTERN = re.compile(
    r"^[ \t]*Section[ \t]+(?P<number>[12])[ \t]*:",
    re.MULTILINE,
)

_OECD_EXPECTED_LOCATORS = [
    "definitions",
    "provision-ii",
    "provision-iii",
    "provision-iv",
    "principle-1-1",
    "principle-1-2",
    "principle-1-3",
    "principle-1-4",
    "principle-1-5",
    "provision-v",
    "policy-2-1",
    "policy-2-2",
    "policy-2-3",
    "policy-2-4",
    "policy-2-5",
    "provision-vi",
    "provision-vii",
    "provision-viii",
]


def split_oecd_units(
    text: str,
    language: str,
) -> dict[str, str]:
    """Extract the eighteen structural units of the OECD recommendation.

    Exclude supplementary background and publisher information.
    Map provision I to definitions. Attach section titles to their
    introductory provisions II and V, preserving their context.
    """
    if language not in _OECD_BODY_MARKERS:
        raise ValueError(f"Unknown language: {language!r}")

    start_title, end_title = _OECD_BODY_MARKERS[language]
    boundaries = []

    for title in (start_title, end_title):
        pattern = rf"^[ \t]*{re.escape(title)}[ \t]*$"
        matches = list(re.finditer(pattern, text, re.MULTILINE))

        if len(matches) != 1:
            raise ValueError(f"Expected one OECD boundary heading: {title!r}")

        boundaries.append(matches[0].start())

    body_start, body_end = boundaries

    if body_start >= body_end:
        raise ValueError("Unexpected OECD document boundary order")

    body = text[body_start:body_end]
    starts: list[tuple[str, int]] = []

    for match in _OECD_UNIT_PATTERN.finditer(body):
        provision = match.group("provision")

        if provision:
            locator = (
                "definitions" if provision == "I" else f"provision-{provision.lower()}"
            )
        else:
            section = match.group("section")
            item = match.group("item")
            prefix = "principle" if section == "1" else "policy"
            locator = f"{prefix}-{section}-{item}"

        starts.append((locator, match.start()))

    locators = [locator for locator, _position in starts]

    if locators != _OECD_EXPECTED_LOCATORS:
        raise ValueError(
            f"Unexpected unit sequence in oecd-ai-principles.{language}: {locators}"
        )

    section_matches = list(_OECD_SECTION_PATTERN.finditer(body))

    if [match.group("number") for match in section_matches] != ["1", "2"]:
        raise ValueError("Expected OECD section titles 1 and 2")

    section_positions = {
        "provision-ii": section_matches[0].start(),
        "provision-v": section_matches[1].start(),
    }

    starts = [
        (locator, section_positions.get(locator, position))
        for locator, position in starts
    ]

    positions = [position for _locator, position in starts]

    if any(current >= following for current, following in pairwise(positions)):
        raise ValueError("Unexpected OECD unit boundary order")

    units: dict[str, str] = {}

    for index, (locator, start) in enumerate(starts):
        end = starts[index + 1][1] if index + 1 < len(starts) else len(body)
        unit_id = f"oecd-ai-principles.{language}#{locator}"
        units[unit_id] = body[start:end].strip()

    return units


_CORPUS_UNIT_COUNTS = {
    "fadp": 74,
    "dpo": 47,
    "ai-act": 126,
    "oecd-ai-principles": 18,
    "finma-guidance-08-2024": 10,
    "bk-generative-ai-factsheet": 9,
    "fdpic-ai-statement": 1,
    "geneva-ai-charter": 9,
}

_PDF_SPLITTERS = {
    "ai-act": split_ai_act_units,
    "oecd-ai-principles": split_oecd_units,
    "finma-guidance-08-2024": split_finma_units,
    "bk-generative-ai-factsheet": split_bk_units,
}


def load_corpus_units(raw_dir: Path) -> dict[str, str]:
    """Load all fifteen frozen corpus files into structural retrieval units.

    Use only the explicitly registered documents and language variants.
    Fail on missing files, unexpected unit counts, empty text or duplicate IDs.
    """
    all_units: dict[str, str] = {}

    for doc_id, expected_count in _CORPUS_UNIT_COUNTS.items():
        languages = ("fr",) if doc_id == "geneva-ai-charter" else ("en", "fr")

        for language in languages:
            extension = "html" if doc_id == "fdpic-ai-statement" else "pdf"
            path = raw_dir / f"{doc_id}.{language}.{extension}"

            if not path.is_file():
                raise FileNotFoundError(f"Missing corpus file: {path}")

            if doc_id == "fdpic-ai-statement":
                units = load_fdpic_unit(path, language)
            elif doc_id == "geneva-ai-charter":
                units = load_geneva_units(path)
            else:
                text = read_pdf_text(path)

                if doc_id in {"fadp", "dpo"}:
                    units = split_fedlex_articles(text, doc_id, language)
                else:
                    units = _PDF_SPLITTERS[doc_id](text, language)

            if len(units) != expected_count:
                raise ValueError(
                    f"Unexpected unit count in {path.name}: "
                    f"expected {expected_count}, got {len(units)}"
                )

            prefix = f"{doc_id}.{language}#"

            for unit_id, unit_text in units.items():
                if not unit_id.startswith(prefix):
                    raise ValueError(f"Unexpected unit ID in {path.name}: {unit_id}")

                if not unit_text.strip():
                    raise ValueError(f"Empty retrieval unit: {unit_id}")

            duplicates = set(all_units).intersection(units)

            if duplicates:
                raise ValueError(f"Duplicate retrieval unit IDs: {sorted(duplicates)}")

            all_units.update(units)

    return all_units
