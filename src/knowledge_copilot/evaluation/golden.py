from pathlib import Path

import yaml

from knowledge_copilot.utils.validations import validate_nonempty_string

# Allowed values for the Golden Set envelope and for every question field.
ALLOWED_SPLITS = ("development", "reserved")
ALLOWED_LANGUAGES = ("en", "fr")
ALLOWED_CATEGORIES = (
    "answerable",
    "multi-document",
    "ambiguous",
    "unsupported",
    "out-of-domain",
)
ALLOWED_EXPECTED_BEHAVIORS = (
    "answer_with_citations",
    "answer_with_caveats",
    "partial_answer",
    "abstain",
    "disclaim",
)

# The envelope of a Golden Set batch. Unknown envelope fields are rejected.
REQUIRED_ENVELOPE_FIELDS = ("version", "split", "questions")

# The basic fields every question must define. Other annotation fields
# (``required_facts``, ``unsupported_reason``, ``adversarial``, ...) are kept
# untouched and are not validated by this module.
REQUIRED_QUESTION_FIELDS = (
    "id",
    "question",
    "language",
    "category",
    "expected_behavior",
)


class _UniqueKeyLoader(yaml.SafeLoader):
    """SafeLoader that rejects repeated mapping keys at any depth.

    ``yaml.safe_load`` silently overwrites a repeated key, so a Golden Set
    batch with a duplicated field would be read as if the last value were the
    only one. This subclass records the construction of every mapping and
    fails loudly when a key is already present.
    """


def _construct_unique_mapping(loader: yaml.SafeLoader, node: yaml.Node) -> dict:
    """Build a mapping and raise when any key appears more than once.

    Args:
        loader: The YAML loader that is constructing the mapping.
        node: The mapping node being constructed.

    Returns:
        The mapping built from the node.

    Raises:
        ValueError: If the same key appears more than once in the mapping.
    """
    loader.flatten_mapping(node)
    mapping: dict = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=False)
        try:
            hash(key)
        except TypeError as error:
            raise ValueError(
                f"Unusable YAML key: {key!r} is not hashable and cannot be used "
                "as a mapping key."
            ) from error
        if key in mapping:
            raise ValueError(f"Duplicate YAML key: {key!r}.")
        mapping[key] = loader.construct_object(value_node, deep=False)
    return mapping


_UniqueKeyLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
    _construct_unique_mapping,
)


def _load_yaml(path: Path) -> dict:
    """Read a UTF-8 YAML file and return its content as a dict.

    Args:
        path: The path of the YAML file to read.

    Returns:
        The parsed content of the file.

    Raises:
        ValueError: If the file is not valid YAML, uses an unsafe tag, or
            repeats a key at any depth.
    """
    text = path.read_text(encoding="utf-8")
    try:
        content = yaml.load(text, Loader=_UniqueKeyLoader)
    except ValueError:
        raise
    except yaml.YAMLError as error:
        raise ValueError(f"Invalid YAML content: {error}") from error
    if content is None:
        raise ValueError("Invalid YAML content: the file is empty.")
    return content


def _validate_envelope(batch: dict) -> None:
    """Validate the root mapping of a Golden Set batch.

    Args:
        batch: The parsed root mapping of the batch.

    Raises:
        ValueError: If a required envelope field is missing, if an unknown
            envelope field is present, or if a field holds an invalid value.
    """
    if not isinstance(batch, dict):
        raise ValueError(  # noqa: TRY004
            f"Invalid root value: expected a mapping, got {batch!r}."
        )

    unknown_fields = sorted(set(batch) - set(REQUIRED_ENVELOPE_FIELDS), key=repr)
    if unknown_fields:
        raise ValueError(
            f"Invalid envelope fields: expected exactly {list(REQUIRED_ENVELOPE_FIELDS)}, "
            f"got unexpected {unknown_fields}."
        )

    version = batch.get("version")
    if isinstance(version, bool) or not isinstance(version, int) or version != 1:
        raise ValueError(
            f"Invalid 'version' value: expected the integer 1, got {version!r}. "
            "Booleans (True) and floats (1.0) are not accepted."
        )

    split = batch.get("split")
    if not isinstance(split, str) or split not in ALLOWED_SPLITS:
        raise ValueError(
            f"Invalid 'split' value: expected one of {list(ALLOWED_SPLITS)}, got {split!r}."
        )

    questions = batch.get("questions")
    if not isinstance(questions, list) or not questions:
        raise ValueError(
            f"Invalid 'questions' value: expected a non-empty list of question "
            f"dictionaries, got {questions!r}."
        )


def _validate_questions(questions: list) -> None:
    """Validate every question of a Golden Set batch.

    Args:
        questions: The list of questions to validate.

    Raises:
        ValueError: If a question is not a mapping, if a basic field is
            missing, if a field holds an invalid value, or if a question
            identifier is repeated inside the batch.
    """
    seen_ids: set[str] = set()

    for index, question in enumerate(questions):
        if not isinstance(question, dict):
            raise ValueError(  # noqa: TRY004
                f"Invalid question at position {index}: expected a mapping, got {question!r}."
            )

        missing_fields = [
            field for field in REQUIRED_QUESTION_FIELDS if field not in question
        ]
        if missing_fields:
            raise ValueError(
                f"Invalid question at position {index}: missing required field(s) "
                f"{missing_fields}."
            )

        question_id = question.get("id")
        validate_nonempty_string(
            question_id,
            f"Invalid 'id' value at position {index}: expected a non-empty string, "
            f"got {question_id!r}.",
        )
        if question_id in seen_ids:
            raise ValueError(f"Duplicate question id: {question_id!r}.")
        seen_ids.add(question_id)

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


def load_golden_batch(path: Path) -> dict:
    """Read a Golden Set batch and validate its structure.

    The file is read with UTF-8 encoding and parsed with a safe loader that
    rejects repeated keys at any depth. The returned dictionary is the
    complete parsed batch, so every annotation field is preserved with its
    original text, order and spacing.

    Args:
        path: The path of the Golden Set YAML file to read.

    Returns:
        The complete parsed batch as a dictionary.

    Raises:
        ValueError: If the YAML is invalid, repeats a key, or does not match
            the Golden Set contract.
        FileNotFoundError: If the file does not exist.
    """
    batch = _load_yaml(path)
    _validate_envelope(batch)
    _validate_questions(batch["questions"])
    return batch
