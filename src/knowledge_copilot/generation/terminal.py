import argparse
import sys

from openai import OpenAIError

from knowledge_copilot.generation.rendering import render_answer
from knowledge_copilot.utils.validations import validate_nonempty_string


def _parse_args(argv) -> argparse.Namespace:
    """Parse command-line arguments for the terminal entry point.

    Args:
        argv: List of command-line arguments, or ``None`` to use ``sys.argv``.

    Returns:
        An ``argparse.Namespace`` with the parsed arguments: ``question``,
        ``language``, ``strategy``, ``corpus_version``, ``retrieval_path``, ``doc_id``,
        ``source_language``, ``publisher``, ``max_output_tokens`` and
        ``width``.

    Raises:
        SystemExit: If an argument is missing, invalid, or ``--help`` is
            requested (standard ``argparse`` behavior).
    """

    def nonempty_question(value):
        validate_nonempty_string(value, "question must be a non-empty string")
        return value

    def positive_int(value):
        try:
            parsed = int(value)
        except ValueError as exc:
            raise argparse.ArgumentTypeError("must be an integer") from exc
        if parsed < 1:
            raise argparse.ArgumentTypeError("must be positive")
        return parsed

    def output_token_limit(value):
        parsed = positive_int(value)
        if parsed > 128000:
            raise argparse.ArgumentTypeError("must be at most 128000")
        return parsed

    parser = argparse.ArgumentParser()
    parser.add_argument("--question", required=True, type=nonempty_question)
    parser.add_argument("--language", required=True, choices=("en", "fr"))
    parser.add_argument("--strategy", required=True, choices=("a", "b"))
    parser.add_argument(
        "--corpus-version",
        choices=("v1", "v2"),
        default="v2",
        help="Corpus representation to query; v2 is the repaired reading order.",
    )
    parser.add_argument(
        "--retrieval-path",
        required=True,
        choices=("bm25", "vector", "rrf", "reranked"),
    )
    parser.add_argument("--doc-id")
    parser.add_argument("--source-language", choices=("en", "fr"))
    parser.add_argument("--publisher")
    parser.add_argument(
        "--max-output-tokens",
        type=output_token_limit,
        default=2048,
    )
    parser.add_argument("--width", type=positive_int, default=100)
    return parser.parse_args(argv)


def terminal_main(argv=None, *, answer_question) -> int:
    """Run the terminal question-answering flow.

    Parses the command-line arguments, delegates the question to the
    provided callable, renders the answer, and prints it to stdout.

    Args:
        argv: List of command-line arguments, or ``None`` to use
            ``sys.argv``.
        answer_question: Callable that accepts the question as first
            positional argument and returns the answer result to render.
            It must accept the ``language``, ``strategy``, ``corpus_version``,
            ``retrieval_path``, ``doc_id``, ``source_language``,
            ``publisher`` and ``max_output_tokens`` keyword arguments;
            ``doc_id``, ``source_language`` and ``publisher`` may be
            ``None`` when the corresponding options are omitted.

    Returns:
        0 on success, or 1 if answering or rendering fails with an
        operational error (``ValueError``, ``RuntimeError``,
        ``OSError`` or ``OpenAIError``), in which case the error
        message is printed to stderr and no answer is written to
        stdout.

    Raises:
        SystemExit: If an argument is missing, invalid, or ``--help``
            is requested (standard ``argparse`` behavior from
            ``_parse_args``).
        KeyboardInterrupt: If interrupted while running, since it is
            not caught by the operational error handling.
    """

    args = _parse_args(argv)

    try:
        result = answer_question(
            args.question,
            language=args.language,
            strategy=args.strategy,
            corpus_version=args.corpus_version,
            retrieval_path=args.retrieval_path,
            doc_id=args.doc_id,
            source_language=args.source_language,
            publisher=args.publisher,
            max_output_tokens=args.max_output_tokens,
        )
        rendered_result = render_answer(result, width=args.width)

    except (ValueError, RuntimeError, OSError, OpenAIError) as error:
        # Operational failure: message to stderr, exit code 1,
        # and no answer written to stdout. KeyboardInterrupt is not
        # an Exception subclass of these types, so it still propagates.
        print(f"Failed to answer: {error}", file=sys.stderr)
        return 1

    # render_answer already ends with a newline: write the string
    # exactly as received, without adding another line break.
    print(rendered_result, end="")

    return 0
