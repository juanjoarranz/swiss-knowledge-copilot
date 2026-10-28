"""Assemble the annotated Golden Set without changing historical seed records."""

from copy import deepcopy

from knowledge_copilot.corpus.schema import SourceUnit
from knowledge_copilot.evaluation.golden_annotations import validate_question_annotation
from knowledge_copilot.evaluation.golden_composition import validate_golden_composition
from knowledge_copilot.utils.validations import validate_nonempty_string

# The version of the assembled Golden Set envelope.
GOLDEN_SET_VERSION = 1

# The fields a seed annotation must preserve from its historical seed question.
SEED_IDENTITY_FIELDS = (
    "id",
    "question",
    "language",
    "category",
    "expected_behavior",
)


def _validate_seed_annotations_container(seed_annotations: list[dict]) -> None:
    """Validate that the seed annotations are a list of mappings.

    Args:
        seed_annotations: The supplemental annotations of the seed questions.

    Raises:
        ValueError: If the annotations are not a list, or if one of them is
            not a mapping.
    """
    if not isinstance(seed_annotations, list):
        raise ValueError(  # noqa: TRY004
            f"Invalid 'seed_annotations' value: expected a list of annotation "
            f"dictionaries, got {seed_annotations!r}."
        )
    for index, annotation in enumerate(seed_annotations):
        if not isinstance(annotation, dict):
            raise ValueError(  # noqa: TRY004
                f"Invalid seed annotation at position {index}: expected a mapping, "
                f"got {annotation!r}."
            )


def _index_seed_annotations(seed_annotations: list[dict]) -> dict[str, dict]:
    """Index the seed annotations by their question identifier.

    Args:
        seed_annotations: The supplemental annotations of the seed questions.

    Returns:
        A mapping of question identifier to annotation.

    Raises:
        ValueError: If an annotation misses its identifier, or if the same
            identifier is annotated twice.
    """
    annotations_by_id: dict[str, dict] = {}
    for index, annotation in enumerate(seed_annotations):
        annotation_id = annotation.get("id")
        validate_nonempty_string(
            annotation_id,
            f"Invalid 'id' value for the seed annotation at position {index}: "
            f"expected a non-empty string, got {annotation_id!r}.",
        )
        if annotation_id in annotations_by_id:
            raise ValueError(
                f"Duplicate seed annotation id {annotation_id!r}: the seed annotations "
                f"must hold exactly one annotation per seed question."
            )
        annotations_by_id[annotation_id] = annotation
    return annotations_by_id


def _seed_fact_texts(seed_question: dict) -> list[str]:
    """Return the ordered fact texts of a historical seed question.

    The historical seed stores the facts as plain strings. A mapping with a
    ``text`` field is accepted too, so a seed row that already carries
    structured facts is read the same way.

    Args:
        seed_question: The historical seed question.

    Returns:
        The fact texts, in the order of the seed question.

    Raises:
        ValueError: If the facts are not a list of texts.
    """
    facts = seed_question.get("required_facts", [])
    if not isinstance(facts, list):
        raise ValueError(  # noqa: TRY004
            f"Invalid 'required_facts' value for {seed_question.get('id')!r}: expected a "
            f"list of fact texts, got {facts!r}."
        )
    texts = []
    for index, fact in enumerate(facts):
        if isinstance(fact, str):
            texts.append(fact)
        elif isinstance(fact, dict) and isinstance(fact.get("text"), str):
            texts.append(fact["text"])
        else:
            raise ValueError(  # noqa: TRY004
                f"Invalid 'required_facts' value for {seed_question.get('id')!r}: expected "
                f"fact texts, got {fact!r} at position {index}."
            )
    return texts


def _annotation_fact_texts(annotation: dict) -> list[str]:
    """Return the ordered fact texts of a seed annotation.

    Args:
        annotation: The seed annotation.

    Returns:
        The fact texts, in the order of the annotation.

    Raises:
        ValueError: If the annotation does not hold a list of facts with a
            text.
    """
    facts = annotation.get("required_facts")
    if not isinstance(facts, list):
        raise ValueError(  # noqa: TRY004
            f"Invalid 'required_facts' value for the seed annotation "
            f"{annotation.get('id')!r}: expected a list of facts, got {facts!r}."
        )
    texts = []
    for index, fact in enumerate(facts):
        if not isinstance(fact, dict) or not isinstance(fact.get("text"), str):
            raise ValueError(  # noqa: TRY004
                f"Invalid 'required_facts' value for the seed annotation "
                f"{annotation.get('id')!r}: expected a text for every fact, got "
                f"{fact!r} at position {index}."
            )
        texts.append(fact["text"])
    return texts


def _annotation_locators(annotation: dict) -> set[str]:
    """Collect the Locators of the evidence spans of an annotation.

    Args:
        annotation: The seed annotation.

    Returns:
        The set of Locators backing the annotated facts.
    """
    locators: set[str] = set()
    for fact in annotation.get("required_facts") or []:
        if not isinstance(fact, dict):
            continue
        for span in fact.get("evidence") or []:
            if isinstance(span, dict) and isinstance(span.get("locator"), str):
                locators.add(span["locator"])
    return locators


def _seed_expected_locators(seed_question: dict) -> set[str]:
    """Collect the Locators a historical seed question expects as evidence.

    Args:
        seed_question: The historical seed question.

    Returns:
        The set of expected Locators.

    Raises:
        ValueError: If the expected evidence is not a list of Locators.
    """
    expected = seed_question.get("expected_evidence", [])
    if not isinstance(expected, list):
        raise ValueError(  # noqa: TRY004
            f"Invalid 'expected_evidence' value for {seed_question.get('id')!r}: expected "
            f"a list of Locators, got {expected!r}."
        )
    for locator in expected:
        if not isinstance(locator, str):
            raise ValueError(  # noqa: TRY004
                f"Invalid 'expected_evidence' value for {seed_question.get('id')!r}: "
                f"expected Locators, got {locator!r}."
            )
    return set(expected)


def _validate_seed_correspondence(
    seed_questions: list[dict],
    annotations_by_id: dict[str, dict],
) -> None:
    """Validate that the seed annotations correspond to the historical seed.

    The annotations must cover the seed questions exactly once: no identifier
    may be missing, repeated or unexpected. Every annotation must preserve the
    identity of its question, the ordered texts of its facts, and the Locators
    of its evidence.

    Args:
        seed_questions: The 20 historical seed questions.
        annotations_by_id: The seed annotations, indexed by question identifier.

    Raises:
        ValueError: If the annotations do not correspond to the seed.
    """
    seed_ids = [question["id"] for question in seed_questions]

    unexpected = sorted(set(annotations_by_id) - set(seed_ids))
    if unexpected:
        raise ValueError(
            f"Unexpected seed annotation id(s) {unexpected}: the seed annotations must "
            f"only cover the {len(seed_ids)} historical seed questions."
        )

    missing = sorted(set(seed_ids) - set(annotations_by_id))
    if missing:
        raise ValueError(
            f"Missing seed annotation(s) for question id(s) {missing}: the seed "
            f"annotations must cover every historical seed question exactly once."
        )

    for question in seed_questions:
        question_id = question["id"]
        annotation = annotations_by_id[question_id]

        for field in SEED_IDENTITY_FIELDS:
            if annotation.get(field) != question.get(field):
                raise ValueError(
                    f"Invalid {field!r} value in the seed annotation for {question_id!r}: "
                    f"expected {question.get(field)!r}, got {annotation.get(field)!r}."
                )

        expected_texts = _seed_fact_texts(question)
        annotation_texts = _annotation_fact_texts(annotation)
        if annotation_texts != expected_texts:
            raise ValueError(
                f"Invalid 'required_facts' texts in the seed annotation for "
                f"{question_id!r}: expected {expected_texts!r}, got {annotation_texts!r}."
            )

        expected_locators = _seed_expected_locators(question)
        annotation_locators = _annotation_locators(annotation)
        if annotation_locators != expected_locators:
            raise ValueError(
                f"Invalid evidence Locators in the seed annotation for {question_id!r}: "
                f"expected {sorted(expected_locators)}, got {sorted(annotation_locators)}."
            )


def assemble_golden_set(
    seed_questions: list[dict],
    seed_annotations: list[dict],
    new_development_questions: list[dict],
    reserved_questions: list[dict],
    sources_by_id: dict[str, SourceUnit],
) -> dict:
    """Return version, annotated development/reserved rows and composition.

    Validate composition and all annotations with the existing validators.
    Seed annotations must match the seed's identities, five basic fields,
    ordered fact texts and expected Locator set. Their input order may vary;
    the returned development rows follow seed order, then new-development order.
    Reserved rows retain their input order. Inputs must remain unchanged and
    the result must not share mutable state with them. Invalid data raises
    ValueError. This function performs no file, network or evaluation operations.

    Args:
        seed_questions: The 20 historical seed questions.
        seed_annotations: The supplemental annotations of the seed questions.
        new_development_questions: The 10 new development questions.
        reserved_questions: The 20 reserved questions.
        sources_by_id: Mapping of source unit ids to their ``SourceUnit``.

    Returns:
        A dictionary with the ``version`` of the Golden Set, the 30 annotated
        ``development`` questions, the 20 annotated ``reserved`` questions
        and the ``composition`` reported by the composition validator.

    Raises:
        ValueError: If the source units are not a mapping, if the composition
            does not match its quotas, if an annotation is malformed or
            incoherent, or if the seed annotations do not correspond to the
            historical seed.
    """
    if not isinstance(sources_by_id, dict):
        raise ValueError(  # noqa: TRY004
            f"Invalid 'sources_by_id' value: expected a mapping of source unit ids to "
            f"their Source Units, got {sources_by_id!r}."
        )

    composition = validate_golden_composition(
        seed_questions,
        new_development_questions,
        reserved_questions,
    )

    _validate_seed_annotations_container(seed_annotations)

    for annotation in seed_annotations:
        validate_question_annotation(annotation, sources_by_id)
    for question in new_development_questions:
        validate_question_annotation(question, sources_by_id)
    for question in reserved_questions:
        validate_question_annotation(question, sources_by_id)

    annotations_by_id = _index_seed_annotations(seed_annotations)
    _validate_seed_correspondence(seed_questions, annotations_by_id)

    development = [
        deepcopy(annotations_by_id[question["id"]]) for question in seed_questions
    ] + [deepcopy(question) for question in new_development_questions]
    reserved = [deepcopy(question) for question in reserved_questions]

    return {
        "version": GOLDEN_SET_VERSION,
        "development": development,
        "reserved": reserved,
        "composition": deepcopy(composition),
    }
