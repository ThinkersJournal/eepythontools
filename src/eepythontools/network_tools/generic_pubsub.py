"""Generic Pub/Sub implementation."""

from collections import deque
from collections.abc import Callable
from datetime import datetime
from threading import Thread
from typing import Any

from pydantic import PositiveInt

from eepythontools.inheritable_object import InheritableObject


class Publisher(InheritableObject):
    """
    Publishes data to named subscriptions; each subscriber has its own buffer.

    subscribers maps subscription name to subscriber name to a bounded deque.
    """

    subscribers: dict[str, dict[str, deque[Any]]]
    public_subscriptions: list[str]
    exception_on_buffer_full: bool

    def __init__(
        self,
        *args: Any,
        subscribers: dict[str, dict[str, deque[Any]]] | None = None,
        public_subscriptions: list[str] | None = None,
        exception_on_buffer_full: bool = False,
        **kwargs: Any
    ) -> None:
        """
        Create a Publisher.

        :param subscribers: Existing subscription map, default a new empty dict.
        :param public_subscriptions: Names of public subscriptions, default
            ["__public_subscriptions__"].
        :param exception_on_buffer_full: If True, publish raises BufferError
            when a subscriber's buffer is full.  Defaults to False.
        """
        super().__init__(
            self,
            *args,
            subscribers=subscribers,
            public_subscriptions=public_subscriptions,
            exception_on_buffer_full=exception_on_buffer_full,
            **kwargs
        )
        self.subscribers = {} if subscribers is None else subscribers
        self.public_subscriptions = (
            ["__public_subscriptions__"]
            if public_subscriptions is None
            else public_subscriptions
        )
        self.exception_on_buffer_full = exception_on_buffer_full

    def publish(
        self,
        subscription_name: str,
        data: Any,
        expiration: datetime | None | None = None,
        public_subscription: bool = True,
    ) -> None:
        """
        Append {"data": data} to every subscriber buffer of subscription_name.

        Stops silently once the current time is past expiration, if given.  If
        public_subscription, the name is added to public_subscriptions.

        :raises BufferError: If exception_on_buffer_full and any buffer is full.
        """
        full_buffers: list[str] = []
        if public_subscription and subscription_name not in self.public_subscriptions:
            self.public_subscriptions.append(subscription_name)
        for subscriber_name, send_deque in self.subscribers.get(subscription_name, {}).items():
            if expiration is not None and datetime.now() > expiration:
                return
            send_deque.append({"data": data})
            if (
                self.exception_on_buffer_full
                and send_deque.maxlen is not None
                and send_deque.maxlen <= len(send_deque)
            ):
                full_buffers.append(subscriber_name)
        if full_buffers:
            raise BufferError(f"Full Buffer(s): {full_buffers}")

    def add_subscriber(
        self,
        subscription_name: str,
        subscriber_name: str,
        sender_function: Callable[[deque[Any]], bool],
        buffer_size: PositiveInt = 32,
    ) -> None:
        """
        Start a thread running sender_function(buffer) for a new subscriber.

        The buffer is a deque holding at most buffer_size (default 32) items.
        """
        buffer: deque[Any] = deque(maxlen=buffer_size)
        new_thread = Thread(target=sender_function, args=(buffer,))
        self.subscribers.setdefault(subscription_name, {})[subscriber_name] = buffer
        new_thread.start()

    def remove_subscriber(self, subscription_name: str, subscriber_name: str) -> None:
        """
        Send {"control": "shutdown"} to the subscriber's buffer and remove it.

        :raises KeyError: If the subscription or subscriber does not exist.
        """
        if subscription_name not in self.subscribers:
            raise KeyError(
                f"{subscription_name} is not a subscription within this publisher."
            )
        if subscriber_name not in self.subscribers[subscription_name]:
            raise KeyError(
                f"{subscriber_name} is not a subscriber in subscription "
                f"{subscription_name} in this publisher."
            )
        self.subscribers[subscription_name][subscriber_name].append(
            {"control": "shutdown"}
        )
        del self.subscribers[subscription_name][subscriber_name]

    def remove_subscription(self, subscription_name: str) -> None:
        """
        Remove every subscriber of subscription_name, then the subscription.

        :raises KeyError: If the subscription does not exist.
        """
        if subscription_name not in self.subscribers:
            raise KeyError(
                f"{subscription_name} is not a subscription within this publisher."
            )
        for subscriber in list(self.subscribers[subscription_name]):
            self.remove_subscriber(subscription_name, subscriber)
        del self.subscribers[subscription_name]
