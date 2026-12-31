"""Kafka/NATS event-bus adapter interfaces with idempotency deduplication and Dead-Letter Queue (DLQ) routing."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Callable

from .schemas import BusEnvelope, DlqRecord


@dataclass(frozen=True)
class KafkaAdapterSpec:
    bootstrap_servers: str
    consumer_group: str
    security_protocol: str = "SASL_SSL"
    dlq_suffix: str = ".dlq"


@dataclass(frozen=True)
class NatsAdapterSpec:
    servers: tuple[str, ...]
    stream_name: str
    max_deliver: int = 3
    dlq_subject_prefix: str = "dlq."


class EventBusAdapter(ABC):
    @abstractmethod
    def publish(self, envelope: BusEnvelope) -> bool:
        """Publishes a message; returns False if dropped as a duplicate idempotency key."""

    @abstractmethod
    def dispatch(self, topic: str, handler: Callable[[BusEnvelope], None]) -> int:
        """Processes queued messages, retrying up to max_retries before routing poison messages to DLQ."""


class InMemoryEventBus(EventBusAdapter):
    def __init__(self, max_retries: int = 2, dlq_suffix: str = ".dlq") -> None:
        self.max_retries = max_retries
        self.dlq_suffix = dlq_suffix
        self._seen_keys: set[str] = set()
        self._queues: dict[str, list[BusEnvelope]] = {}
        self._dlq: list[DlqRecord] = []
        self._delivered: list[BusEnvelope] = []

    @property
    def dlq_records(self) -> list[DlqRecord]:
        return list(self._dlq)

    @property
    def delivered_messages(self) -> list[BusEnvelope]:
        return list(self._delivered)

    def publish(self, envelope: BusEnvelope) -> bool:
        if envelope.idempotency_key in self._seen_keys:
            return False
        self._seen_keys.add(envelope.idempotency_key)
        self._queues.setdefault(envelope.topic, []).append(envelope)
        return True

    def dispatch(self, topic: str, handler: Callable[[BusEnvelope], None]) -> int:
        pending = self._queues.pop(topic, [])
        succeeded = 0
        for env in pending:
            last_error = ""
            ok = False
            for attempt in range(1, self.max_retries + 2):
                try:
                    handler(env)
                    self._delivered.append(env)
                    succeeded += 1
                    ok = True
                    break
                except Exception as exc:  # noqa: BLE001
                    last_error = f"attempt {attempt}: {exc}"
            if not ok:
                self._dlq.append(
                    DlqRecord(
                        envelope=env,
                        error_reason=last_error,
                        dead_letter_topic=f"{topic}{self.dlq_suffix}",
                    )
                )
        return succeeded
