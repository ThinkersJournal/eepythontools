from threading import Timer
from typing import Any
from typing import List
from typing import Callable
from typing import Optional
from typing import Union


class RunRepeatedly:
    _timer: Union[Timer, None]
    interval: int
    function: List[Callable[[Optional[Any], Optional[Any]], Optional[Any]]]
    args: Any
    kwargs: Any
    is_running: bool

    def __init__(
        self,
        interval: int,
        function: Callable[[Optional[Any], Optional[Any]], Optional[Any]],
        *args: Any,
        **kwargs: Any
    ):
        self._timer = None
        self.interval = interval
        self.function = [function]
        self.args = args
        self.kwargs = kwargs
        self.is_running = False
        self.start()

    def _run(self) -> None:
        self.is_running = False
        self.start()
        self.function[0](self.args, self.kwargs)

    def start(self) -> None:
        if not self.is_running:
            self._timer = Timer(interval=self.interval, function=self._run)
            if self._timer is None:
                return
            self._timer.start()
            self.is_running = True

    def stop(self) -> None:
        if self._timer is None:
            raise TypeError("Can not stop a timer that has not started.")
        self._timer.cancel()
        self.is_running = False