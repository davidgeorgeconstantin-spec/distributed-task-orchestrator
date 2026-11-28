# Distributed Task Orchestrator

Senior-level task orchestration engine implementing production-grade reliability patterns.

## Architecture Highlights

- **Exponential Backoff** — Intelligent retry with increasing delays
- **Dead-Letter Queue** — Failed tasks after max retries are isolated for inspection
- **Observability** — Structured logging at every state transition
- **Circuit Breaker Ready** — Designed for extension with circuit breaker pattern
- **Idempotency Support** — Task identity tracking for safe retries

## Skills Demonstrated

- Distributed systems reliability patterns
- Failure isolation and recovery
- Observability and operational awareness
- Concurrency-safe state management
- Production-minded error handling

## Run
```bash
python orchestrator.py
```
