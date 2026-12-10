from collections.abc import Callable
from contextlib import contextmanager
from contextvars import ContextVar
from time import perf_counter

StageEmitter = Callable[[str, str, float], None]
_stage_emitter: ContextVar[StageEmitter | None] = ContextVar(
    "rag_stage_emitter", default=None
)


@contextmanager
def capture_rag_trace(emit: StageEmitter):
    """Bind an emitter function to the current request.

    The emitter is stored in a :class:`~contextvars.ContextVar`, so it stays
    isolated to the current request/task and does not leak to other concurrent
    flows. The previous emitter is restored when the context manager exits,
    making nested usages safe.
    """
    token = _stage_emitter.set(emit)
    try:
        yield
    finally:
        _stage_emitter.reset(token)


@contextmanager
def trace_stage(stage: str):
    """Measure a block of code and report it through the bound emitter.

    The emitter is called with exactly three values: the stage name, the
    outcome (``"ok"`` when the block finished, ``"error"`` when it raised)
    and the elapsed duration in milliseconds.

    If no emitter is bound to the current context, the block runs normally
    and nothing is reported.
    """
    emit = _stage_emitter.get()
    if emit is None:
        yield
        return

    started = perf_counter()
    completed = False
    try:
        yield
        completed = True
    finally:
        outcome = "ok" if completed else "error"
        duration_ms = round((perf_counter() - started) * 1_000, 3)
        emit(stage, outcome, duration_ms)
