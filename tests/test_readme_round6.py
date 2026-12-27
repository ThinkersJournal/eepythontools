"""Facts the README states in round 6, each pinned by one test."""

import threading
import time
from collections import deque
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest

from eepythontools.collection_tools import contains_all_from
from eepythontools.date_time_tools import TimeOut
from eepythontools.finance_tools import is_valid_cusip
from eepythontools.iterable_tools import remove_from_iterable
from eepythontools.network_tools.generic_pubsub import Publisher
from eepythontools.process_tools import RunRepeatedly
from eepythontools.unicode_tools import (
    compare_caseless,
    greater_than_caseless,
    greater_than_or_equal_caseless,
    less_than_caseless,
    less_than_or_equal_caseless,
)


def test_r6_timeout_duration_ignored_when_end_given() -> None:
    end = datetime.now(UTC) + timedelta(days=1)
    timer = TimeOut(None, end, "not a timedelta")  # type: ignore[arg-type]
    assert timer.end_time == end
    with pytest.raises(TypeError):
        TimeOut(None, None, 5)  # type: ignore[arg-type]


def test_r6_contains_all_from_uses_up_generators() -> None:
    wanted = iter([1, 2])
    assert contains_all_from([1, 2, 3], wanted)
    assert list(wanted) == []
    whole = iter([1, 2, 3])
    assert contains_all_from(whole, [1])
    assert list(whole) == []


def test_r6_contains_all_from_empty_and_non_iterables() -> None:
    assert contains_all_from([1], [])
    assert contains_all_from({1}, ())
    assert contains_all_from([], [])
    assert not contains_all_from([], [1])
    assert contains_all_from(1, 1)
    assert not contains_all_from(1, 2)


def test_r6_cusip_false_for_bad_strings_and_type_error_for_others() -> None:
    assert is_valid_cusip("037833100")
    assert is_valid_cusip("037833100".lower())
    assert is_valid_cusip("03783310") is False
    assert is_valid_cusip("03783310!") is False
    for bad in (123, 1.5, None, b"037833100"):
        with pytest.raises(TypeError):
            is_valid_cusip(bad)  # type: ignore[arg-type]


def test_r6_subscriber_thread_is_not_a_daemon() -> None:
    publisher = Publisher()
    started = threading.Event()
    seen: list[Any] = []

    def subscriber(inbox: deque[Any]) -> None:
        started.set()
        while True:
            if inbox:
                item = inbox.popleft()
                seen.append(item)
                if item == {"control": "shutdown"}:
                    return
            else:
                time.sleep(0.005)

    before = set(threading.enumerate())
    publisher.add_subscriber("t", "s", subscriber)
    try:
        assert started.wait(5)
        new = [t for t in threading.enumerate() if t not in before]
        assert len(new) == 1
        assert new[0].daemon is False
    finally:
        publisher.remove_subscriber("t", "s")
        new[0].join(5)
    assert seen == [{"control": "shutdown"}]


def test_r6_expiration_is_compared_with_local_now() -> None:
    publisher = Publisher()
    buffer: deque[Any] = deque(maxlen=4)
    publisher.subscribers["t"] = {"s": buffer}
    publisher.publish("t", "past", expiration=datetime.now() - timedelta(minutes=1))
    assert not buffer
    publisher.publish("t", "future", expiration=datetime.now() + timedelta(minutes=1))
    assert list(buffer) == [{"data": "future"}]


def test_r6_run_repeatedly_interval_is_start_to_start() -> None:
    starts: list[float] = []
    done = threading.Event()
    finished = threading.Event()

    def slow() -> None:
        if finished.is_set():
            raise RuntimeError("called after stop")  # ends a leaked timer chain
        starts.append(time.monotonic())
        if len(starts) >= 3:
            done.set()
        time.sleep(0.3)

    repeater = RunRepeatedly(0.1, slow)
    try:
        assert done.wait(5)
    finally:
        repeater.stop()
        finished.set()
    gaps = [b - a for a, b in zip(starts, starts[1:], strict=False)]
    assert all(gap < 0.25 for gap in gaps)  # a 0.3 s call does not delay the next


def test_r6_run_repeatedly_start_and_stop_semantics() -> None:
    repeater = RunRepeatedly(60, lambda: None)
    try:
        with pytest.raises(TypeError):
            repeater.start(1)  # type: ignore[call-arg]
        repeater.stop()
        repeater.stop()  # a stopped timer: nothing happens
        assert repeater.is_running is False
    finally:
        repeater.stop()


def test_r6_remove_from_iterable_unwanted_may_be_any_iterable() -> None:
    assert remove_from_iterable([1, 2, 3, 4], (x for x in [2, 3])) == [1, 4]
    assert remove_from_iterable([1, 2, 3], {1}) == [2, 3]


def test_r6_caseless_functions_return_bool() -> None:
    functions = (
        compare_caseless,
        less_than_caseless,
        less_than_or_equal_caseless,
        greater_than_caseless,
        greater_than_or_equal_caseless,
    )
    for function in functions:
        for first, second in (("a", "A"), ("a", "b"), ("b", "a")):
            assert type(function(first, second)) is bool


def test_r7_contains_all_from_iterable_against_non_iterable_is_false() -> None:
    assert contains_all_from(5, [1]) is False
    assert contains_all_from([1], 5) is False


def test_r7_timeout_duration_is_measured_from_start_time() -> None:
    start = datetime(2100, 1, 1, tzinfo=UTC)
    timer = TimeOut(start, None, timedelta(days=1))
    assert timer.end_time == datetime(2100, 1, 2, tzinfo=UTC)


def test_r7_publish_registers_public_subscription_unless_disabled() -> None:
    publisher = Publisher()
    publisher.publish("shown", 1)
    publisher.publish("hidden", 1, public_subscription=False)
    assert "shown" in publisher.public_subscriptions
    assert "hidden" not in publisher.public_subscriptions


def test_r7_run_repeatedly_start_on_running_timer_does_nothing() -> None:
    repeater = RunRepeatedly(60, lambda: None)
    try:
        first_timer = repeater._timer
        repeater.start()
        assert repeater._timer is first_timer
        assert repeater.is_running is True
    finally:
        repeater.stop()
