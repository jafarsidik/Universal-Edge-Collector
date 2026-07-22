"""In-memory telemetry buffer with batching support."""

import logging
from collections import deque
from typing import Any

logger = logging.getLogger(__name__)

DEFAULT_MAX_SIZE = 10000
DEFAULT_FLUSH_SIZE = 100


class TelemetryBuffer:
    """Buffer for queuing telemetry events before sending to cloud."""

    def __init__(
        self,
        max_size: int = DEFAULT_MAX_SIZE,
        flush_size: int = DEFAULT_FLUSH_SIZE,
    ) -> None:
        self._max_size = max_size
        self._flush_size = flush_size
        self._queue: deque[dict[str, Any]] = deque(maxlen=max_size)
        self._total_enqueued = 0
        self._total_flushed = 0

    def enqueue(self, events: list[dict[str, Any]]) -> None:
        """Add telemetry events to the buffer."""
        for event in events:
            if len(self._queue) >= self._max_size:
                logger.warning(
                    "Buffer full, dropping oldest events"
                )
            self._queue.append(event)
            self._total_enqueued += 1

    def flush(self) -> list[dict[str, Any]]:
        """Flush up to flush_size events from the buffer.

        Returns:
            List of events to send.
        """
        batch_size = min(self._flush_size, len(self._queue))
        if batch_size == 0:
            return []

        batch = []
        for _ in range(batch_size):
            batch.append(self._queue.popleft())

        self._total_flushed += len(batch)
        logger.debug(
            "Flushed %d events (buffer: %d remaining)",
            len(batch),
            len(self._queue),
        )
        return batch

    def requeue(self, events: list[dict[str, Any]]) -> None:
        """Re-add failed events to the front of the buffer."""
        for event in reversed(events):
            self._queue.appendleft(event)

    @property
    def size(self) -> int:
        """Current buffer size."""
        return len(self._queue)

    @property
    def stats(self) -> dict[str, int]:
        """Buffer statistics."""
        return {
            "size": len(self._queue),
            "max_size": self._max_size,
            "total_enqueued": self._total_enqueued,
            "total_flushed": self._total_flushed,
        }

    def clear(self) -> None:
        """Clear all events from the buffer."""
        self._queue.clear()
