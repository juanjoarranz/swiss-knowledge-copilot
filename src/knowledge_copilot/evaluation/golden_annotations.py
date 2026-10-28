from knowledge_copilot.corpus.schema import SourceUnit
from knowledge_copilot.evaluation.golden import (
    ALLOWED_CATEGORIES,
    ALLOWED_EXPECTED_BEHAVIORS,
    ALLOWED_LANGUAGES,
)
from knowledge_copilot.evaluation.golden_evidence import validate_fact_evidence
from knowledge_copilot.utils.validations import (
    validate_dict_fields,
    validate_nonempty_string,
)

# The fields a question must define: the five basic fields of the batch
# contract plus the five annotation fields checked by this module.
REQUIRED_QUESTION_FIELDS = (
    # Basic fields.
    "id",
    "question",
    "language",
    "category",
    "expected_behavior",
    # Annotation fields.
    "required_facts",  # validated with `validate_fact_evidence`
    "unsupported_reason",
    "unsupported_parts",
    "needs_legal_disclaimer",
    "adversarial",
)

# The category and expected behavior combinations the Golden Set accepts. Every
# other combination is rejected.
ALLOWED_CATEGORY_BEHAVIOR_COMBINATIONS = (
    # Fully answerable from the Corpus.
    "answerable-answer_with_citations",
    # Answerable by combining evidence from multiple documents.
    "multi-document-answer_with_citations",
    # Ambiguous questions that must be answered with caveats.
    "ambiguous-answer_with_caveats",
    # Ambiguous questions that must be partially answered.
    "ambiguous-partial_answer",
    # Ambiguous questions that must be abstained.
    "ambiguous-abstain",
    # Questions with no supporting evidence in the Corpus.
    "unsupported-abstain",
    # Unsupported questions that must be disclaimed.
    "unsupported-disclaim",
    # Questions outside the copilot's domain.
    "out-of-domain-abstain",
)


def _validate_basic_question_fields(question: dict) -> None:
    """Validate the type and the allowed value of every basic field.

    Args:
        question: The question to validate.

    Raises:
        ValueError: If a basic field holds an invalid value.
    """
    question_id = question.get("id")
    validate_nonempty_string(
        question_id,
        f"Invalid question 'id' value: expected a non-empty string, got {question_id!r}.",
    )

    text = question.get("question")
    validate_nonempty_string(
        text,
        f"Invalid 'question' value for {question_id!r}: expected a non-empty string, "
        f"got {text!r}.",
    )

    language = question.get("language")
    if not isinstance(language, str) or language not in ALLOWED_LANGUAGES:
        raise ValueError(
            f"Invalid 'language' value for {question_id!r}: expected one of "
            f"{list(ALLOWED_LANGUAGES)}, got {language!r}."
        )

    category = question.get("category")
    if not isinstance(category, str) or category not in ALLOWED_CATEGORIES:
        raise ValueError(
            f"Invalid 'category' value for {question_id!r}: expected one of "
            f"{list(ALLOWED_CATEGORIES)}, got {category!r}."
        )

    expected_behavior = question.get("expected_behavior")
    if not isinstance(expected_behavior, str) or (
        expected_behavior not in ALLOWED_EXPECTED_BEHAVIORS
    ):
        raise ValueError(
            f"Invalid 'expected_behavior' value for {question_id!r}: expected one of "
            f"{list(ALLOWED_EXPECTED_BEHAVIORS)}, got {expected_behavior!r}."
        )


def _validate_boolean_flag(value, field_name: str, question_id: str) -> None:
    """Validate that a cross-cutting flag is a real boolean.

    The integers 0 and 1, the string ``"false"`` and empty containers are
    rejected: only ``True`` and ``False`` describe a flag.

    Args:
        value: The value of the flag.
        field_name: The name of the field, used in the error message.
        question_id: The identifier of the question, used in the error message.

    Raises:
        ValueError: If the value is not a boolean.
    """
    if not isinstance(value, bool):
        raise ValueError(  # noqa: TRY004
            f"Invalid {field_name!r} value for {question_id!r}: expected a boolean, "
            f"got {value!r}."
        )


def _validate_unsupported_parts(unsupported_parts, question_id: str) -> None:
    """Validate that the unsupported parts are a list of non-blank strings.

    The list may be empty: whether it must be empty or not depends on the
    category and the expected behavior.

    Args:
        unsupported_parts: The value of the ``unsupported_parts`` field.
        question_id: The identifier of the question, used in the error message.

    Raises:
        ValueError: If the value is not a list, or if it holds a blank or a
            non-string element.
    """
    if not isinstance(unsupported_parts, list):
        raise ValueError(  # noqa: TRY004
            f"Invalid 'unsupported_parts' value for {question_id!r}: expected a list "
            f"of non-empty strings, got {unsupported_parts!r}."
        )
    for part in unsupported_parts:
        validate_nonempty_string(
            part,
            f"Invalid 'unsupported_parts' value for {question_id!r}: expected "
            f"non-empty strings, got {part!r}.",
        )


def _validate_canonical_locators(
    facts: list[dict],
    sources_by_id: dict[str, SourceUnit],
    question_id: str,
) -> None:
    """Require every fact to retain a single canonical Locator.

    The evidence entries of one fact are alternative ways of supporting it, so
    they must point at the same Locator. A question that needs facts from
    different documents must declare them as separate facts. This keeps
    "any of these variants supports the fact" apart from "we need facts from
    both documents".

    Args:
        facts: The validated list of facts.
        sources_by_id: Mapping of source unit ids to their ``SourceUnit``.
        question_id: The identifier of the question, used in the error message.

    Raises:
        ValueError: If the evidence of a fact spans more than one Locator.
    """
    for fact in facts:
        locators = {
            sources_by_id[span["source_unit_id"]].locator for span in fact["evidence"]
        }
        if len(locators) > 1:
            raise ValueError(
                f"Invalid 'required_facts' value for {question_id!r}: fact "
                f"{fact['id']!r} mixes evidence from different Locators "
                f"{sorted(locators)}; a fact must retain a single canonical Locator."
            )


def _logical_documents(
    facts: list[dict],
    sources_by_id: dict[str, SourceUnit],
) -> set[str]:
    """Collect the logical documents that back a list of facts.

    A logical document is identified by the ``doc_id`` of its Source Units, so
    the English and the French variants of the same document count as one.

    Args:
        facts: The validated list of facts.
        sources_by_id: Mapping of source unit ids to their ``SourceUnit``.

    Returns:
        The set of ``doc_id`` values backing the facts.
    """
    documents = set()
    for fact in facts:
        for span in fact["evidence"]:
            documents.add(sources_by_id[span["source_unit_id"]].doc_id)
    return documents


def _validate_annotation_fields_and_rule_combinations(
    question: dict,
    rule_combination: str,
    sources_by_id: dict[str, SourceUnit],
) -> None:
    """Validate the annotation fields and the rules of one behavior.

    Args:
        question: The question to validate.
        rule_combination: The resolved category and expected behavior pair.
        sources_by_id: Mapping of source unit ids to their ``SourceUnit``.

    Raises:
        ValueError: If an annotation field holds an invalid value, or if the
            combination does not satisfy the rules of its behavior.
    """
    required_facts = question.get("required_facts")
    unsupported_reason = question.get("unsupported_reason")
    unsupported_parts = question.get("unsupported_parts")
    needs_legal_disclaimer = question.get("needs_legal_disclaimer")
    adversarial = question.get("adversarial")
    expected_behavior = question.get("expected_behavior")
    question_id = question.get("id")

    # required_facts: structure, evidence integrity and canonical Locators.
    validate_fact_evidence(required_facts, sources_by_id)
    _validate_canonical_locators(required_facts, sources_by_id, question_id)

    # The logical documents backing the facts. The English and the French
    # variants of a document share a `doc_id` and count as one document.
    logical_documents = _logical_documents(required_facts, sources_by_id)

    # unsupported_parts: always a list of non-blank strings.
    _validate_unsupported_parts(unsupported_parts, question_id)

    # needs_legal_disclaimer: a real boolean.
    _validate_boolean_flag(
        needs_legal_disclaimer, "needs_legal_disclaimer", question_id
    )

    # A disclaimer always carries the additional legal notice. A supported
    # answer may carry it too, so it is never required to be False here.
    if expected_behavior == "disclaim" and not needs_legal_disclaimer:
        raise ValueError(
            f"Invalid 'needs_legal_disclaimer' value for {question_id!r}: expected True "
            f"when 'expected_behavior' is 'disclaim', got {needs_legal_disclaimer!r}."
        )

    # adversarial: a real boolean. It is cross-cutting, so it is never compared
    # against the category.
    _validate_boolean_flag(adversarial, "adversarial", question_id)

    # Fully answerable from the corpus.
    if rule_combination == "answerable-answer_with_citations":
        if len(required_facts) < 1:
            raise ValueError(
                f"Invalid 'required_facts' value for {question_id!r}: expected at least 1 "
                f"fact for rule combination {rule_combination!r}, got {required_facts!r}."
            )

        if len(logical_documents) != 1:
            raise ValueError(
                f"Invalid 'required_facts' value for {question_id!r}: expected exactly 1 "
                f"logical document for rule combination {rule_combination!r}, got "
                f"{sorted(logical_documents)}."
            )

        if unsupported_reason is not None:
            raise ValueError(
                f"Invalid 'unsupported_reason' value for {question_id!r}: expected None for "
                f"rule combination {rule_combination!r}, got {unsupported_reason!r}."
            )

        if unsupported_parts:
            raise ValueError(
                f"Invalid 'unsupported_parts' value for {question_id!r}: expected an empty "
                f"list for rule combination {rule_combination!r}, got {unsupported_parts!r}."
            )

    # Answerable by combining evidence from multiple documents.
    elif rule_combination == "multi-document-answer_with_citations":
        if len(required_facts) < 2:
            raise ValueError(
                f"Invalid 'required_facts' value for {question_id!r}: expected at least 2 "
                f"facts for rule combination {rule_combination!r}, got {required_facts!r}."
            )

        if len(logical_documents) < 2:
            raise ValueError(
                f"Invalid 'required_facts' value for {question_id!r}: expected at least 2 "
                f"logical documents for rule combination {rule_combination!r}, got "
                f"{sorted(logical_documents)}."
            )

        if unsupported_reason is not None:
            raise ValueError(
                f"Invalid 'unsupported_reason' value for {question_id!r}: expected None for "
                f"rule combination {rule_combination!r}, got {unsupported_reason!r}."
            )

        if unsupported_parts:
            raise ValueError(
                f"Invalid 'unsupported_parts' value for {question_id!r}: expected an empty "
                f"list for rule combination {rule_combination!r}, got {unsupported_parts!r}."
            )

    # Ambiguous questions that must be answered with caveats.
    elif rule_combination == "ambiguous-answer_with_caveats":
        if len(required_facts) < 1:
            raise ValueError(
                f"Invalid 'required_facts' value for {question_id!r}: expected at least 1 "
                f"fact for rule combination {rule_combination!r}, got {required_facts!r}."
            )

        validate_nonempty_string(
            unsupported_reason,
            f"Invalid 'unsupported_reason' value for {question_id!r}: expected a non-empty "
            f"string for rule combination {rule_combination!r}, got {unsupported_reason!r}.",
        )

        if unsupported_parts:
            raise ValueError(
                f"Invalid 'unsupported_parts' value for {question_id!r}: expected an empty "
                f"list for rule combination {rule_combination!r}, got {unsupported_parts!r}."
            )

    # Ambiguous questions that must be partially answered.
    elif rule_combination == "ambiguous-partial_answer":
        if len(required_facts) < 1:
            raise ValueError(
                f"Invalid 'required_facts' value for {question_id!r}: expected at least 1 "
                f"fact for rule combination {rule_combination!r}, got {required_facts!r}."
            )

        validate_nonempty_string(
            unsupported_reason,
            f"Invalid 'unsupported_reason' value for {question_id!r}: expected a non-empty "
            f"string for rule combination {rule_combination!r}, got {unsupported_reason!r}.",
        )

        if len(unsupported_parts) < 1:
            raise ValueError(
                f"Invalid 'unsupported_parts' value for {question_id!r}: expected at least 1 "
                f"part for rule combination {rule_combination!r}, got {unsupported_parts!r}."
            )

    # Ambiguous questions that must be abstained.
    # or Questions with no supporting evidence in the Corpus.
    # or Unsupported questions that must be disclaimed.
    # or Questions outside the copilot's domain.
    elif rule_combination in (
        "ambiguous-abstain",
        "unsupported-abstain",
        "unsupported-disclaim",
        "out-of-domain-abstain",
    ):
        if len(required_facts) != 0:
            raise ValueError(
                f"Invalid 'required_facts' value for {question_id!r}: expected an empty list "
                f"for rule combination {rule_combination!r}, got {required_facts!r}."
            )

        validate_nonempty_string(
            unsupported_reason,
            f"Invalid 'unsupported_reason' value for {question_id!r}: expected a non-empty "
            f"string for rule combination {rule_combination!r}, got {unsupported_reason!r}.",
        )

        if unsupported_parts:
            raise ValueError(
                f"Invalid 'unsupported_parts' value for {question_id!r}: expected an empty "
                f"list for rule combination {rule_combination!r}, got {unsupported_parts!r}."
            )


def validate_question_annotation(
    question: dict,
    sources_by_id: dict[str, SourceUnit],
) -> None:
    """Validate the coherence of one annotated question.

    The question must define the five basic fields of the batch contract and
    the five annotation fields. Its category and its expected behavior must
    agree, its facts must be backed by the source units, and the annotation
    fields must match the rules of the expected behavior.

    Args:
        question: The annotated question to validate.
        sources_by_id: Mapping of source unit ids to their ``SourceUnit``.

    Raises:
        ValueError: If the question is malformed or incoherent. Both arguments
            are left unchanged.
    """
    if not isinstance(question, dict):
        raise ValueError(  # noqa: TRY004
            f"Invalid question: expected a mapping, got {question!r}."
        )
    validate_dict_fields(question, REQUIRED_QUESTION_FIELDS, "question")

    # Validate Basic Question Fields
    _validate_basic_question_fields(question)

    # Validate Category + Behavior Combination Rules
    rule_combination = None
    category = question.get("category")
    expected_behavior = question.get("expected_behavior")
    if category == "answerable" and expected_behavior == "answer_with_citations":
        rule_combination = "answerable-answer_with_citations"

    elif category == "multi-document" and expected_behavior == "answer_with_citations":
        rule_combination = "multi-document-answer_with_citations"

    elif category == "ambiguous" and expected_behavior == "answer_with_caveats":
        rule_combination = "ambiguous-answer_with_caveats"

    elif category == "ambiguous" and expected_behavior == "partial_answer":
        rule_combination = "ambiguous-partial_answer"

    elif category == "ambiguous" and expected_behavior == "abstain":
        rule_combination = "ambiguous-abstain"

    elif category == "unsupported" and expected_behavior == "abstain":
        rule_combination = "unsupported-abstain"

    elif category == "unsupported" and expected_behavior == "disclaim":
        rule_combination = "unsupported-disclaim"

    elif category == "out-of-domain" and expected_behavior == "abstain":
        rule_combination = "out-of-domain-abstain"

    if rule_combination not in ALLOWED_CATEGORY_BEHAVIOR_COMBINATIONS:
        raise ValueError(
            f"Invalid 'category' and 'expected_behavior' combination for "
            f"{question.get('id')!r}: {category!r} with {expected_behavior!r} is not allowed. "
            f"Expected one of {ALLOWED_CATEGORY_BEHAVIOR_COMBINATIONS}."
        )

    _validate_annotation_fields_and_rule_combinations(
        question,
        rule_combination,
        sources_by_id,
    )
