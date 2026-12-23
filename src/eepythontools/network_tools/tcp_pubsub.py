""" TCP/IP Pub/Sub Implementation """
from collections import deque
from socketserver import TCPServer, UDPServer
from typing import Any

from eepythontools.network_tools.generic_pubsub import Publisher


class TCP_Publisher(Publisher, TCPServer):
    def __init__(
        self,
        *args: Any,
        subscribers: dict[str, dict[str, deque[dict[str, Any]]]],
        public_subscriptions: list[str],
        exception_on_buffer_full: bool,
        **kwargs: Any
    ) -> None:
        super().__init__(
            *args,
            subscribers=subscribers,
            public_subscriptions=public_subscriptions,
            exception_on_buffer_full=exception_on_buffer_full,
            **kwargs
        )


class UDP_Publisher(Publisher, UDPServer):
    def __init__(
        self,
        *args: Any,
        subscribers: dict[str, dict[str, deque[dict[str, Any]]]],
        public_subscriptions: list[str],
        exception_on_buffer_full: bool,
        **kwargs: Any
    ) -> None:
        super().__init__(
            *args,
            subscribers=subscribers,
            public_subscriptions=public_subscriptions,
            exception_on_buffer_full=exception_on_buffer_full,
            **kwargs
        )
