from collections.abc import Callable
from threading import Timer
from typing import Any


class RunRepeatedly:
    """Runs a Callable repeatedly."""

    _timer: Timer | None
    interval: float
    function: list[Callable[..., Any]]
    args: Any
    kwargs: Any
    is_running: bool

    def __init__(
        self,
        interval: float,
        function: Callable[..., Any],
        *args: Any,
        **kwargs: Any
    ):
        """
        __init__ initializes a RunRepeatedly object and starts it.

        :param interval: Time in seconds to wait between runs.
        :type interval: float
        :param function: Callable to run.
        :type function: Callable[[Optional[Any], Optional[Any]], Optional[Any]]
        :param args: Positional arguments passed to function on each run.
        :param kwargs: Keyword arguments passed to function on each run.
        """
        self._timer = None
        self.interval = interval
        self.function = [function]
        self.args = args
        self.kwargs = kwargs
        self.is_running = False
        self.start()

    def _run(self) -> None:
        """
        _run restarts the timer and then executes the callable.
        """
        if not self.is_running:
            return
        self.is_running = False
        self.start()
        self.function[0](*self.args, **self.kwargs)

    def start(self) -> None:
        """
        start starts the timer for the RunRepeatedly instance.
        """
        if not self.is_running:
            self._timer = Timer(interval=self.interval, function=self._run)
            if self._timer is None:
                return
            self._timer.start()
            self.is_running = True

    def stop(self) -> None:
        """
        stop stops the timer for the RunRepeatedly instance.

        Stopping an already stopped timer does nothing.

        :raises TypeError: Only if the timer was never created, which cannot happen
            after __init__.
        """
        if self._timer is None:
            raise TypeError("Can not stop a timer that has not started.")
        self._timer.cancel()
        self.is_running = False
