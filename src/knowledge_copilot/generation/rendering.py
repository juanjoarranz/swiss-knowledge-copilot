from io import StringIO

from rich.console import Console
from rich.table import Table
from rich.text import Text


# takes the dictionary from `answer_from_candidates` and **returns a string**
def render_answer(result, *, width=100) -> str:
    """Render an auditable answer result as a plain-text string.

    Take the dictionary produced by `answer_from_candidates` and return a
    single formatted string: question, status, claims with their evidence,
    unsupported parts, abstention reason, caveats, cited sources, and the
    informational, legal, and temporal notices. Labels are localized to
    the result's language.
    """
    answer = result["answer"]
    answer_status = answer["status"]
    language = result["language"]

    label = {
        "question": {"en": "Question", "fr": "Question"},
        "status": {"en": "Status", "fr": "Statut"},
        "complete": {"en": "Complete answer", "fr": "Réponse complète"},
        "partial": {"en": "Partial answer", "fr": "Réponse partielle"},
        "abstention": {"en": "Abstention", "fr": "Abstention"},
        "corpus_fetched": {"en": "Corpus fetched", "fr": "Corpus collecté le"},
        "answer": {"en": "Answer", "fr": "Réponse"},
        "evidence": {"en": "Evidence", "fr": "Extrait justificatif"},
        "unsupported_parts": {"en": "Unsupported parts", "fr": "Parties non étayées"},
        "abstention_reason": {"en": "Abstention reason", "fr": "Motif d'abstention"},
        "caveats": {"en": "Caveats", "fr": "Réserves"},
        "sources": {"en": "Sources", "fr": "Sources"},
        "field": {"en": "Field", "fr": "Champ"},
        "value": {"en": "Value", "fr": "Valeur"},
        "publisher": {"en": "Publisher", "fr": "Éditeur"},
        "doc_id": {"en": "Document ID", "fr": "Identifiant du document"},
        "locator": {"en": "Locator", "fr": "Repère"},
        "language": {"en": "Language", "fr": "Langue"},
        "url": {"en": "URL", "fr": "URL"},
        "authority": {"en": "Authority", "fr": "Autorité"},
        "unofficial_translation": {
            "en": "Unofficial translation",
            "fr": "Traduction non officielle",
        },
        "source_version": {"en": "Source version", "fr": "Version de la source"},
        "published": {"en": "Published", "fr": "Publié le"},
        "in_force": {"en": "In force", "fr": "En vigueur le"},
        "amended": {"en": "Amended", "fr": "Modifié le"},
        "statement": {"en": "Statement", "fr": "Déclaration du"},
        "versioned": {"en": "Version", "fr": "Version du"},
        "unspecified": {"en": "Source date", "fr": "Date de la source"},
        "year_precision": {"en": "year precision", "fr": "précision à l'année"},
        "month_precision": {"en": "month precision", "fr": "précision au mois"},
        "day_precision": {"en": "day precision", "fr": "précision au jour"},
        "precision": {"en": "precision", "fr": "précision"},
        "pdf_pages": {
            "en": "Source Unit PDF pages",
            "fr": "Pages PDF de la Source Unit",
        },
        "fetched": {"en": "Fetched", "fr": "Collecté le"},
        "informational_notice": {
            "en": "Informational only; not legal advice.",
            "fr": "À titre informatif uniquement ; ne constitue pas un conseil juridique.",
        },
        "legal_notice": {
            "en": "For advice on your situation, consult a qualified legal professional.",
            "fr": "Pour un avis adapté à votre situation, consultez un professionnel du droit qualifié.",
        },
        "temporal_notice": {
            "en": "This frozen corpus cannot verify legal changes after its fetch date.",
            "fr": "Ce corpus figé ne permet pas de vérifier les changements juridiques postérieurs à sa date de collecte.",
        },
    }

    buffer = StringIO()
    console = Console(
        file=buffer,
        width=width,
        force_terminal=False,
        force_jupyter=False,
        markup=False,
        emoji=False,
        highlight=False,
    )

    def write(text=""):
        console.print(Text(text, overflow="fold", no_wrap=False))

    # Question
    write(f"{label['question'][language]}: {result['question']}")

    # Status
    write(f"{label['status'][language]}: {label[answer_status][language]}")

    # Corpus fetched: date of frozen Corpus: 2026-09-04
    write(f"{label['corpus_fetched'][language]}: 2026-09-04")

    # Answers
    if answer["claims"]:
        write(f"\n{label['answer'][language]}")
        for index, claim in enumerate(answer["claims"], start=1):
            citations = " ".join(
                f"[{citation_id}]"
                for citation_id in dict.fromkeys(
                    evidence["citation_id"] for evidence in claim["evidence"]
                )
            )
            write(f"\n{index}. {claim['text']} {citations}")
            for evidence in claim["evidence"]:
                write(
                    f"\n    {label['evidence'][language]} [{evidence['citation_id']}]"
                )
                write(f'    "{evidence["quote"]}"')

    # Answer with Unsupported parts
    if answer["unsupported_parts"]:
        write(f"\n{label['unsupported_parts'][language]}")
        for unsupported_part in answer["unsupported_parts"]:
            write(f'    "{unsupported_part}"')

    # Abstention (no answer)
    if answer_status == "abstention":
        write(f"\n{label['abstention_reason'][language]}")
        write(f'    "{answer["abstention_reason"]}"')

    # Caveats
    if answer["caveats"]:
        write(f"\n{label['caveats'][language]}")
        for caveat in answer["caveats"]:
            write(f'    "{caveat}"')

    # Sources
    passages_by_id = {passage["citation_id"]: passage for passage in result["passages"]}
    cited_ids = dict.fromkeys(
        evidence["citation_id"]
        for claim in answer["claims"]
        for evidence in claim["evidence"]
    )
    if cited_ids:
        write(f"\n{label['sources'][language]}")

    for citation_id in cited_ids:
        passage = passages_by_id[citation_id]
        write(f"\n[{citation_id}] {passage['title']}")
        table = Table()
        table.add_column(
            label["field"][language], justify="left", overflow="fold", no_wrap=False
        )
        table.add_column(
            label["value"][language], justify="left", overflow="fold", no_wrap=False
        )

        authority = passage["authority"]
        if authority == "unofficial_translation":
            authority = label["unofficial_translation"][language]
        rows = [
            ("publisher", passage["publisher"]),
            ("doc_id", passage["doc_id"]),
            ("locator", passage["locator"]),
            ("language", passage["language"]),
            ("url", passage["canonical_url"]),
            ("authority", authority),
            ("source_version", passage["source_version"]),
        ]
        precision = passage["source_date_precision"]
        precision_key = f"{precision}_precision"
        precision_label = (
            label[precision_key][language]
            if precision_key in label
            else f"{precision} {label['precision'][language]}"
        )
        rows.append(
            (
                passage["source_date_kind"],
                f"{passage['source_date_value']} ({precision_label})",
            )
        )

        if passage["source_format"] == "pdf":
            page_start = passage["pdf_page_start"]
            page_end = passage["pdf_page_end"]
            pdf_pages = (
                str(page_start)
                if page_start == page_end
                else f"{page_start}-{page_end}"
            )
            rows.append(("pdf_pages", pdf_pages))
        rows.append(("fetched", passage["fetch_date"]))

        for field, value in rows:
            table.add_row(
                Text(label[field][language], overflow="fold", no_wrap=False),
                Text(value, overflow="fold", no_wrap=False),
            )
        write()
        console.print(table)

    write(f"\n{label['informational_notice'][language]}")
    if answer["needs_legal_disclaimer"]:
        write(f"\n{label['legal_notice'][language]}")
    write(f"\n{label['temporal_notice'][language]}")

    return buffer.getvalue()
