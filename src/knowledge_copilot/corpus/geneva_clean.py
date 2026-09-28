"""Clean layout artifacts from Geneva charter Source Units."""

import re


def clean_geneva_unit(text: str, unit_id: str, pdf_pages: tuple[int, int]) -> str:
    """Normalize section headings and remove verified printed page numbers."""
    number = unit_id.rsplit("-", 1)[-1]

    if number == "6":
        original = (
            "Formation et accompagnement des collaborateurs et\n"
            "6               collaboratrices"
        )
        if not text.startswith(original):
            raise ValueError(f"Unexpected Geneva heading: {unit_id}")
        text = (
            "6 Formation et accompagnement des collaborateurs et collaboratrices"
            + text[len(original) :]
        )
    elif number.isdigit():
        heading = re.match(
            rf"(?P<title>[^\n]+)\n[ \t]*{number}[ \t]*(?:\n|$)",
            text,
        )
        if heading is None:
            raise ValueError(f"Unexpected Geneva heading: {unit_id}")
        text = f"{number} {heading.group('title').strip()}\n" + text[heading.end() :]

    for physical_page in range(pdf_pages[0], pdf_pages[1] + 1):
        printed_number = physical_page - 2

        # On one page, layout extraction places the footer far to the right
        # of a line of body text.
        text = re.sub(
            rf"(?m)[ \t]{{20,}}{printed_number}[ \t]*(?=\n|$)",
            "",
            text,
        )

        # On the other pages it appears alone after blank lines.
        text = re.sub(
            rf"\n(?:[ \t]*\n){{2,}}[ \t]*{printed_number}[ \t]*(?=\n|$)",
            "\n\n",
            text,
        )

    text = "\n".join(line.strip() for line in text.splitlines())
    return re.sub(r"\n{3,}", "\n\n", text).strip()
