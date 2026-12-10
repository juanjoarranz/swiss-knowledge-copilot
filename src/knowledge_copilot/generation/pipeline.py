from knowledge_copilot.generation.context import select_context
from knowledge_copilot.generation.evidence import build_cited_passages
from knowledge_copilot.generation.prompt import answer_text_format, build_answer_input
from knowledge_copilot.generation.provider import MODEL, request_generation_once
from knowledge_copilot.generation.response import prepare_generation_response
from knowledge_copilot.generation.token_counting import make_source_token_counter
from knowledge_copilot.generation.tracing import trace_stage
from knowledge_copilot.utils.validations import validate_nonempty_string


def answer_from_candidates(
    question,
    candidates,  # can be the result from rerank_candidates
    sources_by_id,
    *,
    client,
    usage_path,
    language,
    max_passages=8,
    max_input_tokens=None,
    max_source_tokens=6000,
    max_output_tokens=2048,
    final_evaluation=False,
    cache_generation_prompt: bool = True,
) -> dict:
    """Generate a validated, auditable answer from ranked retrieval candidates.

    Connects context selection, source provenance, prompt construction,
    generation with usage accounting, and response validation. Empty context
    follows the same generation path. Each call starts without conversation
    history and assigns its own local citation identifiers.

    Args:
        question: Non-empty question string, preserved as received.
        candidates: Ranked retrieval-unit records, such as rerank_candidates
            output. Selection preserves their order and uses complete texts.
        sources_by_id: Mapping from Source Unit id to its SourceUnit object.
        client: Provider client configured with max_retries=0.
        usage_path: Path to the shared API usage JSONL ledger.
        language: Requested answer language, either "en" or "fr".
        max_passages: Maximum number of selected passages.
        max_input_tokens: Maximum number of input tokens allowed for the
            generation request. None defers to the provider default.
        max_source_tokens: Maximum conservative source-token count, summed
            from individual passage request counts, not the full request.
        max_output_tokens: Maximum number of generation output tokens.
        final_evaluation: Whether budget checks may use the evaluation reserve.
        cache_generation_prompt: When True (default), preserves default prompt
            caching behavior. When False, disables implicit prompt caching for
            the generation request.

    Returns:
        A dictionary containing the original question and language, validated
        answer, quote alignment audit, cited passages, context selection
        diagnostics, and generation metadata.

    Raises:
        ValueError: If the question, language, limits, configuration, or
            candidate provenance is invalid.

    Errors from token counting, budget checks, generation, ledger access,
    parsing, and answer validation propagate without becoming abstentions.
    """

    # 1. Validate the question and language before any remote token counting.
    # ---------------------------------------------------------------------------------------------
    validate_nonempty_string(question, "question must be a non-empty string")

    if language not in ("en", "fr"):
        raise ValueError(f"language must be 'en' or 'fr', got {language!r}")

    # 2. Create a source-token counter and select context within the given limits.
    # ---------------------------------------------------------------------------------------------
    token_counter = make_source_token_counter(client)
    context = select_context(
        candidates=candidates,
        count_tokens=token_counter,
        max_passages=max_passages,
        max_source_tokens=max_source_tokens,
    )

    # 3. Build cited passages from the selected retrieval units.
    # ---------------------------------------------------------------------------------------------
    passages = build_cited_passages(
        selected=context["selected"], sources_by_id=sources_by_id
    )

    # 4. Prepare the input messages and structured answer format.
    # ---------------------------------------------------------------------------------------------
    input_messages = build_answer_input(question, passages, language=language)
    required_text_format = answer_text_format()

    # 5. Request generation with the output limit and final evaluation flag.
    # ---------------------------------------------------------------------------------------------
    with trace_stage("generation"):
        response = request_generation_once(
            client,
            input_messages,
            text_format=required_text_format,
            usage_path=usage_path,
            max_input_tokens=max_input_tokens,
            max_output_tokens=max_output_tokens,
            final_evaluation=final_evaluation,
            cache_generation_prompt=cache_generation_prompt,
        )

    # 6. Decode the response, align the quotes, and validate the answer
    #    against the same cited passages.
    # ---------------------------------------------------------------------------------------------
    with trace_stage("validation"):
        prepared_response = prepare_generation_response(
            response=response, passages=passages, language=language
        )

    # 7. Return the inspectable result.
    # ---------------------------------------------------------------------------------------------
    return {
        "question": question,
        "language": language,
        "answer": prepared_response["answer"],
        "quote_alignments": prepared_response["quote_alignments"],
        "passages": passages,
        "context": {
            "selected_retrieval_ids": [
                item["retrieval_id"] for item in context["selected"]
            ],
            "excluded": context["excluded"],
            "source_tokens_upper_bound": context["source_tokens"],
            "source_token_count_method": "responses.input_tokens.count",
            "max_passages": max_passages,
            "max_source_tokens": max_source_tokens,
        },
        "generation": {
            "requested_model": MODEL,
            "response_model": response.model,
            "response_id": response.id,
            "reasoning_effort": "none",
            "max_output_tokens": max_output_tokens,
            "answer_format_name": required_text_format["name"],
        },
    }
