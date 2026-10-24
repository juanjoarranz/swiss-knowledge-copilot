from knowledge_copilot.generation.prompt import answer_text_format


class AnswerValidationError(ValueError):
    pass


def _validade_field_type(field_name, field_value, schema_properties) -> None:
    """Validate a field against the JSON types declared in its schema.

    Args:
        field_name: Name of the field to validate.
        field_value: Value to check against the declared type or list of types.
        schema_properties: Mapping of field names to JSON Schema definitions.

    Raises:
        AnswerValidationError: If the field schema is missing or is not a dict,
            or the value matches none of the declared types.

    Schema definitions must declare supported JSON types. Booleans are not
    accepted as integers or numbers. Nested values are not validated.
    """
    field_schema = schema_properties.get(field_name)
    if not isinstance(field_schema, dict):
        raise AnswerValidationError(
            f"{field_name}: missing or invalid schema definition"
        )

    type_checks = {
        "object": lambda v: isinstance(v, dict),
        "array": lambda v: isinstance(v, list),
        "string": lambda v: isinstance(v, str),
        "boolean": lambda v: isinstance(v, bool),
        "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
        "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
        "null": lambda v: v is None,
    }

    field_type = field_schema["type"]
    allowed_types = field_type if isinstance(field_type, list) else [field_type]
    if not any(type_checks[type_name](field_value) for type_name in allowed_types):
        raise AnswerValidationError(
            f"{field_name}: expected type {field_type!r}, "
            f"got {type(field_value).__name__}"
        )


def validate_answer(answer, passages, *, language) -> None:
    """Validate answer structure, cited quotations, and status consistency.

    Args:
        answer: Deserialized model response with the fields defined by
            answer_text_format().
        passages: Reiterable collection of passage mappings with unique
            citation_id values and source text in the text field.
        language: Requested answer language, either "en" or "fr".

    Raises:
        ValueError: If the requested language is unsupported or passage
            citation IDs are duplicated.
        AnswerValidationError: If the answer has invalid fields or types,
            mismatches the requested language, contains invalid evidence,
            or has an inconsistent status.

    Evidence quotes must occur literally in their cited passages. This check
    does not establish that a quote semantically supports a claim. Complete
    and partial answers require claims and no abstention reason; abstentions
    require no claims and a non-empty reason. Unsupported parts distinguish
    partial answers from complete answers. Returns None on success.
    """

    # Reject requested configuration languages other than EN/FR.
    if language not in ("en", "fr"):
        raise ValueError(f"language must be 'en' or 'fr', got {language!r}")

    # Reject duplicate citation IDs in passages.
    citations_ids = set()
    for passage in passages:
        if passage["citation_id"] not in citations_ids:
            citations_ids.add(passage["citation_id"])
        else:
            raise ValueError(
                f"duplicate citation_id in passages: {passage['citation_id']!r}"
            )

    passage_by_citation_id = {passage["citation_id"]: passage for passage in passages}

    # 1) Validate answer
    # -----------------------------------------------------------------------
    if not isinstance(answer, dict):
        raise AnswerValidationError(
            "answer must be a non-empty dict deserialized from the model response"
        )

    answer_schema_properties = answer_text_format()["schema"]["properties"]

    # The root object must contain exactly the seven defined fields.
    if not sorted(answer.keys()) == sorted(answer_schema_properties.keys()):
        raise AnswerValidationError(
            "answer must contain exactly these fields; "
            f"expected {sorted(answer_schema_properties)}, "
            f"got {sorted(answer.keys())}"
        )

    for key, value in answer.items():

        # Check types before accessing fields or using their values as keys.
        _validade_field_type(key, value, answer_schema_properties)

        # Status must be one of the three allowed values.
        allowed_statuses = answer_schema_properties["status"]["enum"]
        if key == "status" and value not in allowed_statuses:
            raise AnswerValidationError(
                f"status must be one of {allowed_statuses}, got {value!r}"
            )

        # The answer language must match the requested language.
        if key == "language" and value != language:
            raise AnswerValidationError(
                f"language must match requested language {language!r}, got {value!r}"
            )

        # needs_legal_disclaimer must be a boolean, not the numbers 0 or 1.
        if key == "needs_legal_disclaimer" and not isinstance(value, bool):
            raise AnswerValidationError("needs_legal_disclaimer must be a boolean")

        # claims, unsupported_parts, and caveats must be lists.
        if key in ("claims", "unsupported_parts", "caveats") and not isinstance(
            value, list
        ):
            raise AnswerValidationError(f"{key} must be a list")

        # Each unsupported_parts and caveats item must be a non-empty string.
        if key in ("unsupported_parts", "caveats"):
            for index, item in enumerate(value):
                if not isinstance(item, str) or not item.strip():
                    raise AnswerValidationError(
                        f"{key}[{index}] must be a non-empty string"
                    )

        # Each claim must contain exactly text and evidence.
        if key == "claims":
            for index, item in enumerate(
                value
            ):  # value is a list of {"text", "evidence"}

                if not isinstance(item, dict):
                    raise AnswerValidationError(f"The claim{index}must be an object")

                if sorted(item) != ["evidence", "text"]:
                    raise AnswerValidationError(
                        f"The claim{index} must contain exactly the fields 'text' and 'evidence'"
                    )
                # Claim text must be a non-empty string.
                if not isinstance(item["text"], str) or not item["text"].strip():
                    raise AnswerValidationError(
                        f"claims[{index}].text must be a non-empty string"
                    )

                # Evidence must be a non-empty list.
                evidence = item.get("evidence")
                if not isinstance(evidence, list) or evidence == []:
                    raise AnswerValidationError(
                        f"claims[{index}].evidence must be a non-empty list"
                    )

                # Each reference must contain exactly citation_id and quote.
                for reference_index, reference in enumerate(evidence):
                    if not isinstance(reference, dict):
                        raise AnswerValidationError(
                            f"claims[{index}].evidence[{reference_index}] must be an object"
                        )

                    if not sorted(reference.keys()) == ["citation_id", "quote"]:
                        raise AnswerValidationError(
                            f"claims[{index}].evidence[{reference_index}] must contain exactly the fields "
                            "'citation_id' and 'quote'"
                        )

                    # Both fields must be non-empty strings.
                    for field_name, field_value in reference.items():
                        if not isinstance(field_value, str) or not field_value.strip():
                            raise AnswerValidationError(
                                f"claims[{index}].evidence[{reference_index}].{field_name} "
                                "must be a non-empty string"
                            )

                    # 2) Validate answers with passages
                    # ---------------------------------------------------------------------
                    # The citation ID must exist in the passage lookup.
                    citation_id = reference.get("citation_id")
                    if citation_id not in passage_by_citation_id:
                        raise AnswerValidationError(
                            f"claims[{index}].evidence[{reference_index}].citation_id "
                            f"{citation_id!r} does not exist in passages"
                        )

                    # The quote must occur literally in the cited passage text.
                    passage_text = passage_by_citation_id[citation_id].get("text")
                    quote = reference["quote"]
                    if not isinstance(passage_text, str) or quote not in passage_text:
                        raise AnswerValidationError(
                            f"claims[{index}].evidence[{reference_index}].quote "
                            "must appear literally in the cited passage"
                        )

    # 3) Validate status coherence
    # -----------------------------------------------------------------------
    expected_status = ""
    status = answer.get("status")
    claims = answer.get("claims")
    unsupported_parts = answer.get("unsupported_parts")
    abstention_reason = answer.get("abstention_reason")
    if len(claims) > 0:
        if abstention_reason is None:
            expected_status = "complete" if len(unsupported_parts) == 0 else "partial"

    else:
        if not abstention_reason is None and abstention_reason.strip() != "":
            expected_status = "abstention"

    if status != expected_status:
        raise AnswerValidationError(
            f"status is inconsistent with the answer fields: "
            f"expected {expected_status!r}, got {status!r}"
        )
