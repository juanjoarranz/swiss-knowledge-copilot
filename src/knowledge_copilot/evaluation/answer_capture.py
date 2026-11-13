import json
from functools import wraps
from pathlib import Path
from unittest.mock import patch

from knowledge_copilot.generation import pipeline


def wrap_answer_with_capture(answer, output_dir: Path):
    """Wrap an answer callable to retain its exact input and raw response.

    Args:
            answer: Synchronous answer callable whose arguments are forwarded unchanged.
            output_dir: Existing directory in which to write the capture files.

    Returns:
            A callable that runs answer once per invocation, temporarily capturing
            the pipeline's input messages and provider response without retries.

    Raises:
            FileExistsError: If a capture file already exists.
            OSError: If a capture file cannot be written.

    Errors from answer or response preparation propagate unchanged. The raw
    response remains available when preparation rejects a citation. Temporary
    patches affect module globals, so calls must not run concurrently.
    """

    def save(name, value):
        # Exclusive creation protects earlier evidence from being overwritten.
        with (output_dir / name).open("x", encoding="utf-8") as stream:
            json.dump(value, stream, ensure_ascii=False, indent=2)
            stream.write("\n")

    @wraps(answer)
    def captured_answer(*args, **kwargs):
        original_input = pipeline.build_answer_input
        original_prepare = pipeline.prepare_generation_response

        def capture_input(*input_args, **input_kwargs):
            messages = original_input(*input_args, **input_kwargs)
            save("input.json", messages)

            return messages

        def capture_response(response, passages, *, language):
            # Persist provider evidence before validation can reject the response.
            save(
                "response.json",
                {
                    "response": response.model_dump(mode="json", by_alias=True),
                    "passages": passages,
                    "language": language,
                },
            )

            return original_prepare(response, passages, language=language)

        # Context managers restore both functions even when answer raises.
        with (
            patch.object(pipeline, "build_answer_input", new=capture_input),
            patch.object(pipeline, "prepare_generation_response", new=capture_response),
        ):
            return answer(*args, **kwargs)

    return captured_answer
