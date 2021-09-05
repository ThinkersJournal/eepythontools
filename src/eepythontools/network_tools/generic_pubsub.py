"""Generic Pub/Sub implementation."""

from collections import deque
from typing import Any, Callable, Deque, Dict, List, Optional, Union
from datetime import datetime
from threading import Thread
from pydantic import PositiveInt
from eepythontools.inheritable_object import InheritableObject


class Publisher(InheritableObject):
    subscribers: Dict[str, Dict[str, Deque[Any]]]
    public_subscriptions: List[str]
    exception_on_buffer_full: bool

    def __init__(
        self,
        *args: Any,
        subscribers: Dict[str, Dict[str, Deque[Dict[str, Any]]]] = {},
        public_subscriptions: List[str] = ["__public_subscriptions__"],
        exception_on_buffer_full: bool = False,
        **kwargs: Any
    ) -> None:
        super(Publisher, self).__init__(
            self,
            *args,
            subscribers=subscribers,
            public_subscriptions=public_subscriptions,
            exception_on_buffer_full=exception_on_buffer_full,
            **kwargs
        )
        self.subscribers = subscribers
        self.public_subscriptions = public_subscriptions
        self.exception_on_buffer_full = exception_on_buffer_full

    def publish(
        self,
        subscription_name: str,
        data: Any,
        expiration: Optional[Union[datetime, None]] = None,
        public_subscription: bool = True,
    ) -> None:
        full_buffers: List[str] = []
        if public_subscription and subscription_name not in self.public_subscriptions:
            self.public_subscriptions.append(subscription_name)
        for subscriber_name, send_deque in self.subscribers[subscription_name].items():
            if expiration is not None and datetime.now() > expiration:
                return
            send_deque.append({"data": data})
            if (
                self.exception_on_buffer_full
                and send_deque.maxlen is not None
                and send_deque.maxlen <= len(send_deque) + 1
            ):
                full_buffers.append(subscriber_name)
        if full_buffers:
            raise BufferError("Full Buffer(s): {}".format(full_buffers))

    async def add_subscriber(
        self,
        subscription_name: str,
        subscriber_name: str,
        sender_function: Callable[[Deque[Any]], bool],
        buffer_size: PositiveInt = 32,
    ) -> None:
        buffer: Deque[Any] = deque(maxlen=buffer_size)
        new_thread = Thread(target=sender_function, args=(buffer))
        new_thread.start()
        self.subscribers[subscription_name][subscriber_name] = buffer

    def remove_subscriber(self, subscription_name: str, subscriber_name: str) -> None:
        if subscription_name not in self.subscribers:
            raise KeyError(
                "{} is not a subscription within this publisher.".format(
                    subscription_name
                )
            )
        if subscriber_name not in self.subscribers[subscription_name]:
            raise KeyError(
                "{} is not a subscriber in subscription {} in this publisher.".format(
                    subscriber_name,
                    subscription_name,
                )
            )
        self.subscribers[subscription_name][subscriber_name].append(
            {"control": "shutdown"}
        )
        del self.subscribers[subscription_name][subscriber_name]

    def remove_subscription(self, subscription_name: str) -> None:
        if subscription_name not in self.subscribers:
            raise KeyError(
                "{} is not a subscription within this publisher.".format(
                    subscription_name
                )
            )
        for subscriber in self.subscribers[subscription_name]:
            self.remove_subscriber(subscription_name, subscriber)
        del self.subscribers[subscription_name]
