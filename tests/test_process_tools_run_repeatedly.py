import time
from typing import Any
from eepythontools.process_tools import RunRepeatedly


class just_a_counter_and_time:
    counter: int
    start_time: float

    def __init__(self) -> None:
        self.counter = 0
        self.start_time = time.time()

    def increment_counter(self, *args: Any, **kwargs: Any) -> None:
        self.counter += self.counter

    def elapsed_time(self) -> float:
        return time.time() - self.start_time


def test_run_repeatedly() -> None:
    counter_and_time = just_a_counter_and_time()
    test_thread = RunRepeatedly(1, counter_and_time.increment_counter)
    test_thread.start()
    time.sleep(10)
    test_thread.stop()
    assert counter_and_time.counter > 8
