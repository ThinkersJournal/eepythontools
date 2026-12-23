import time
from threading import Event

from eepythontools.process_tools import RunRepeatedly


def test_run_repeatedly():
    calls = []
    third_call = Event()

    def record(value, key):
        calls.append((value, key))
        if len(calls) >= 3:
            third_call.set()

    timer = RunRepeatedly(0.01, record, 1, key=2)
    assert third_call.wait(timeout=10)
    timer.stop()
    time.sleep(0.1)
    count = len(calls)
    time.sleep(0.1)
    assert len(calls) == count
    assert calls[0] == (1, 2)
