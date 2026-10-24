from functools import partial
from pathlib import Path

from knowledge_copilot.generation.rerank_backend import load_rerank_operation
from knowledge_copilot.generation.runtime import answer_question
from knowledge_copilot.generation.terminal import terminal_main
from knowledge_copilot.retrieval.embeddings import create_embedding_client

ROOT = Path(__file__).resolve().parents[1]


def main(argv=None) -> int:
    """Run the command-line entry point that answers a question.

    Builds the answer operation with the project root and the embedding and
    rerank factories already set, then delegates to ``terminal_main`` to
    parse the arguments, run the flow, and render the answer.

    Args:
        argv: List of command-line arguments, or ``None`` to use
            ``sys.argv``.

    Returns:
        0 on success, or 1 if answering or rendering fails with an
        operational error (``ValueError``, ``RuntimeError``, ``OSError`` or
        ``OpenAIError``), in which case ``terminal_main`` prints the error
        message to stderr and writes no answer to stdout.

    Raises:
        SystemExit: If an argument is missing, invalid, or ``--help`` is
            requested (standard ``argparse`` behavior).
    """

    # Prepare the answer operation with the root and the factories already set.
    answer_question_operation = partial(
        answer_question,
        root=ROOT,
        client_factory=create_embedding_client,
        rerank_factory=load_rerank_operation,
    )

    # Call `terminal_main` with `argv` and the prepared operation, then return
    # the exit code it gives back.
    terminal_output = terminal_main(
        argv=argv, answer_question=answer_question_operation
    )

    return terminal_output


# Keep the `if __name__ == "__main__":` guard and end the process with
# `raise SystemExit(main())`. That way a failure keeps the exit code `1`, while
# importing the script still gives access to `main` without starting the app.

if __name__ == "__main__":
    raise SystemExit(main())
