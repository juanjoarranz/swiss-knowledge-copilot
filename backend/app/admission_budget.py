from collections.abc import Callable
from decimal import ROUND_CEILING, Decimal

from knowledge_copilot.generation.controls import generation_upper_bound_usd
from knowledge_copilot.retrieval.api_usage import embedding_cost_usd
from knowledge_copilot.retrieval.embeddings import EMBEDDING_MAX_INPUT_TOKENS
from knowledge_copilot.utils.validations import validate_int_notboolean_notnegative


def usd_to_micros(amount_usd: Decimal) -> int:
    """Convert a non-negative USD amount to micro-USD, rounding up.

    Args:
        amount_usd: Cost in USD as a finite, non-negative ``Decimal``.

    Returns:
        The amount in micro-USD (1 USD = 1_000_000 micros), rounded up to the
        next whole micro so costs are never underestimated.

    Raises:
        ValueError: If ``amount_usd`` is not a finite, non-negative ``Decimal``.
    """
    if (
        not isinstance(amount_usd, Decimal)
        or not amount_usd.is_finite()
        or amount_usd < 0
    ):
        raise ValueError("amount_usd must be a finite, non-negative Decimal")

    total_micros = amount_usd * Decimal(1_000_000)
    return int(total_micros.to_integral_value(rounding=ROUND_CEILING))


def reservation_cost_micros(*, max_input_tokens, max_output_tokens) -> int:
    """Compute the budget reservation required for a single admission request.

    The reservation covers the worst-case cost of one embedding call (using the
    maximum supported input size) plus one generation attempt bounded by the
    requested token limits.

    Args:
        max_input_tokens: Maximum number of prompt tokens that may be sent.
        max_output_tokens: Maximum number of tokens the model may generate.

    Returns:
        The total cost in micro-USD (1 USD = 1_000_000 micros), rounded up to
        the next whole micro so the reservation never underestimates cost.
    """
    embedding_usd = embedding_cost_usd(EMBEDDING_MAX_INPUT_TOKENS)
    generation_usd = generation_upper_bound_usd(
        max_input_tokens=max_input_tokens,
        max_output_tokens=max_output_tokens,
        attempts=1,
    )

    return usd_to_micros(embedding_usd + generation_usd)


def build_admit_request(
    store, *, monthly_limit_micros, max_input_tokens, max_output_tokens
) -> Callable[[str], int]:
    """Build the admission request callable for the given budget store.

    The returned callable reserves the worst-case cost of a single admission
    request (one embedding call plus one bounded generation attempt) against
    the monthly limit of the provided store.

    Args:
        store: Budget store exposing a ``reserve`` method.
        monthly_limit_micros: Monthly budget expressed in micro-USD
            (1 USD = 1_000_000 micros). Must be a non negative int.
        max_input_tokens: Maximum number of prompt tokens that may be sent.
        max_output_tokens: Maximum number of tokens the model may generate.

    Returns:
        A callable that performs the budget reservation when invoked.

    Raises:
        ValueError: If ``monthly_limit_micros`` is not a non negative int.
    """

    validate_int_notboolean_notnegative(
        monthly_limit_micros,
        "monthly_limit_micros must be a not negative int",
    )

    reservation_micros = reservation_cost_micros(
        max_input_tokens=max_input_tokens, max_output_tokens=max_output_tokens
    )

    # Returns a function that in turn returns the amount after confirming the reservation.
    # If store.reserve raises an exception, the return is never reached.
    def admit(request_id: str) -> int:
        store.reserve(
            request_id,
            reservation_micros=reservation_micros,
            monthly_limit_micros=monthly_limit_micros,
        )
        return reservation_micros

    return admit
