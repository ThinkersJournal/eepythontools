""" TCP/IP Pub/Sub Implementation """
from typing import Dict, Deque, Any, List
from eepythontools.network_tools.generic_pubsub import Publisher
from socketserver import TCPServer, UDPServer


class TCP_Publisher(Publisher, TCPServer):
    def __init__(
        self,
        *args: Any,
        subscribers: Dict[str, Dict[str, Deque[Dict[str, Any]]]],
        public_subscriptions: List[str],
        exception_on_buffer_full: bool,
        **kwargs: Any
    ) -> None:
        super(TCP_Publisher, self).__init__(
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
        subscribers: Dict[str, Dict[str, Deque[Dict[str, Any]]]],
        public_subscriptions: List[str],
        exception_on_buffer_full: bool,
        **kwargs: Any
    ) -> None:
        super(UDP_Publisher, self).__init__(
            *args,
            subscribers=subscribers,
            public_subscriptions=public_subscriptions,
            exception_on_buffer_full=exception_on_buffer_full,
            **kwargs
        )
