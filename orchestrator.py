import time
import logging
from dataclasses import dataclass, field
from typing import Callable, Any, List
from enum import Enum
from uuid import uuid4

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    DEAD_LETTER = "dead_letter"

@dataclass
class Task:
    name: str
    func: Callable
    args: tuple = field(default_factory=tuple)
    max_retries: int = 3
    retry_count: int = 0
    status: TaskStatus = TaskStatus.PENDING
    id: str = field(default_factory=lambda: str(uuid4())[:8])

class TaskOrchestrator:
    def __init__(self):
        self.dead_letter_queue: List[Task] = []
        self.completed: List[Task] = []

    def submit(self, task: Task) -> Any:
        return self._execute(task)

    def _execute(self, task: Task) -> Any:
        task.status = TaskStatus.RUNNING
        logger.info(f"[{task.id}] Executing '{task.name}' (attempt {task.retry_count + 1})")

        try:
            result = task.func(*task.args)
            task.status = TaskStatus.SUCCESS
            self.completed.append(task)
            logger.info(f"[{task.id}] '{task.name}' succeeded")
            return result
        except Exception as exc:
            task.retry_count += 1
            logger.warning(f"[{task.id}] '{task.name}' failed: {exc}")

            if task.retry_count >= task.max_retries:
                task.status = TaskStatus.DEAD_LETTER
                self.dead_letter_queue.append(task)
                logger.error(f"[{task.id}] '{task.name}' moved to dead-letter queue after {task.retry_count} attempts")
                return None
            else:
                delay = 2 ** task.retry_count
                logger.info(f"[{task.id}] Retrying in {delay}s...")
                time.sleep(delay)
                return self._execute(task)

    def report(self) -> None:
        print(f"\n--- Orchestrator Report ---")
        print(f"Completed: {len(self.completed)}")
        print(f"Dead-letter: {len(self.dead_letter_queue)}")
        for t in self.dead_letter_queue:
            print(f"  DLQ: {t.name} ({t.id})")

def flaky_task(name: str, fail_times: int):
    calls = {"count": 0}
    def _inner():
        calls["count"] += 1
        if calls["count"] <= fail_times:
            raise RuntimeError(f"Simulated failure #{calls['count']}")
        return f"{name} completed successfully"
    return _inner

def main():
    orch = TaskOrchestrator()

    print("=== Distributed Task Orchestrator ===\n")

    task1 = Task(name="process-payment", func=flaky_task("process-payment", 2), max_retries=4)
    result = orch.submit(task1)
    print(f"Result: {result}\n")

    task2 = Task(name="send-notification", func=flaky_task("send-notification", 5), max_retries=3)
    orch.submit(task2)

    orch.report()

if __name__ == "__main__":
    main()
