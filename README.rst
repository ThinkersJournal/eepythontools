eepythontools
=============

A collection of small Python tools. Work in progress: it is not published to PyPI and its
interfaces can change. (The ``eetools`` project on PyPI is not this package.)

Modules
-------

- ``collection_tools``: ``contains_all_from`` checks that one value contains another,
  through nested mappings and iterables.
- ``date_time_tools``: ``TimeOut``, a countdown that does not run in the background.
- ``finance_tools``: ``is_valid_cusip``.
- ``function_tools``: dispatch a call on the type of an argument.
- ``graph_tools``: ``Graph`` and ``GraphNode``.
- ``hypothesis_tools``: Hypothesis strategies for arbitrary values.
- ``inheritable_object``: an ``object`` whose ``__init__`` accepts any arguments.
- ``iterable_tools``: ``remove_from_iterable``.
- ``process_tools``: ``RunRepeatedly``, call a function on a timer.
- ``unicode_tools``: caseless Unicode comparisons.
- ``network_tools.generic_pubsub``: an in-process ``Publisher``.

Install
-------

Python 3.13 or newer. From a clone of https://github.com/ThinkersJournal/eepythontools:

.. code:: console

   $ pip install .

Usage
-----

Import each name from its module. This block is run by the tests.

.. code:: python

   import threading
   from collections import OrderedDict
   from datetime import timedelta

   from hypothesis import strategies

   from eepythontools.collection_tools import contains_all_from
   from eepythontools.date_time_tools import TimeOut
   from eepythontools.finance_tools import is_valid_cusip
   from eepythontools.function_tools import call_based_on_type
   from eepythontools.graph_tools import Graph, GraphNode, GraphNodeDuplicationError
   from eepythontools.hypothesis_tools import anything
   from eepythontools.inheritable_object import InheritableObject
   from eepythontools.iterable_tools import remove_from_iterable
   from eepythontools.network_tools.generic_pubsub import Publisher
   from eepythontools.process_tools import RunRepeatedly
   from eepythontools.unicode_tools import compare_caseless, less_than_caseless

   # Does the first value contain the second?
   assert contains_all_from({"a": [1, 2], "b": 3}, {"a": [2]})
   assert not contains_all_from([1], [1, 2])
   assert not contains_all_from("abc", "ab")  # strings are compared whole
   assert not contains_all_from([{"a": 1, "b": 2}], [{"a": 1}])  # list items must be equal

   # start, end, duration: give an end or a duration (the end wins if both). None as start means now.
   timer = TimeOut(None, None, timedelta(minutes=5))
   assert not timer.isexpired()
   assert timer.time_elapsed() < timer.time_remaining()
   assert TimeOut("2000-01-01T00:00:00+00:00", "2000-01-02T00:00:00+00:00", None).isexpired()

   assert is_valid_cusip("037833100")  # 9 characters, check digit verified
   assert not is_valid_cusip("037833101")

   # The first key the value is an instance of wins; no match returns None.
   handlers = OrderedDict([(bool, lambda v: "flag"), (int, lambda v: "number")])
   assert call_based_on_type(handlers, True) == "flag"
   assert call_based_on_type(handlers, "x") is None

   # Edges are directed and belong to the node you add them to.
   graph = Graph()
   first, second = GraphNode(graph), GraphNode(graph)
   first.add_graph_neighbor(second)
   assert first.has_graph_neighbor(second) and not second.has_graph_neighbor(first)
   try:
       first.add_graph_neighbor(second)
   except GraphNodeDuplicationError:
       pass
   first.remove_graph_neighbor(second)

   # Also anytuple, anylist, anyiterable and anydict.
   assert isinstance(anything(), strategies.SearchStrategy)

   class Named(InheritableObject):
       def __init__(self, *args, **kwargs):
           super().__init__(*args, **kwargs)

   Named(1, colour="red")

   # A new list without any of the second argument's items, or None if nothing is left.
   assert remove_from_iterable([1, 2, 1, 3], [1]) == [2, 3]
   assert remove_from_iterable([1], [1]) is None

   assert compare_caseless("Straße", "STRASSE")
   assert less_than_caseless("apple", "Banana")

   # Starts at once; the first call comes after `interval` seconds, on another thread.
   called = threading.Event()
   repeater = RunRepeatedly(0.01, called.set)
   assert called.wait(5)
   repeater.stop()  # start() begins again

   # The subscriber function runs once, on its own thread, and gets a deque that the
   # publisher appends to. It must do its own loop; here it only records the deque.
   inbox, started = [], threading.Event()

   def subscriber(buffer):
       inbox.append(buffer)
       started.set()

   publisher = Publisher()
   publisher.add_subscriber("news", "me", subscriber, buffer_size=32)
   assert started.wait(5)
   publisher.publish("news", "hello")
   publisher.remove_subscriber("news", "me")  # appends {"control": "shutdown"}
   assert list(inbox[0]) == [{"data": "hello"}, {"control": "shutdown"}]

Also worth knowing:

- ``contains_all_from`` raises ``ExceededMaxNestingDepth`` for nine or more nested containers (lists or
  mappings, in any mix) at the default ``max_nesting_depth`` of 10, and compares eight: comparing the value at the
  bottom takes a level too. It raises ``ExceededMaxProcessingTime`` after 30 seconds
  (``CONTAINS_ALL_FROM_TIMEOUT``, a ``timedelta`` rather than seconds, looked up at every check, so assigning
  a new value to it in ``collection_tools`` takes effect on the next call); both
  exceptions are in ``collection_tools``.
- ``TimeOut`` raises ``SyntaxError`` with neither an end nor a duration. Give ``TimeOut`` date strings and
  ``datetime`` values a time zone; naive ones raise ``TypeError`` when compared (in ``isexpired()``, ``time_elapsed()`` and
  ``time_remaining()``).
- ``time_elapsed()`` and ``time_remaining()`` return a ``timedelta``; ``time_elapsed()`` keeps
  growing after expiry and is not capped at the duration.
- ``TimeOut``'s three arguments are required and named ``start_time``, ``end_time`` and
  ``time_out``, and ``isexpired()`` looks only at the end. A ``start_time`` of ``None`` is read once, in
  ``__init__``, as the current time in the local time zone (an aware ``datetime``) and is never re-read;
  ``time_elapsed()`` and ``time_remaining()`` measure against the real clock at each call.
- A subscriber's deque never blocks: poll it, and take items with ``popleft()``, which raises
  ``IndexError`` when it is empty. Neither ``add_subscriber`` nor ``remove_subscriber`` waits
  for the subscriber's thread. That thread is not a daemon: the subscriber function must return when it
  sees ``{"control": "shutdown"}`` (the only control value), or the program will not exit.
- A full subscriber buffer drops its oldest item. With ``Publisher(exception_on_buffer_full=True)``
  the ``publish`` that fills a buffer raises ``BufferError``, after delivering to every
  subscriber; that is the publish that brings it to ``buffer_size`` items, before anything is
  dropped, and every later publish raises again while the buffer stays full.
- ``add_subscriber``'s ``buffer_size`` defaults to 32 and the subscriber function's return value is
  ignored; ``publish(name, data, expiration=None, public_subscription=True)`` appends ``name`` to the publisher's
  ``public_subscriptions`` list unless ``public_subscription=False``, and delivers nothing once a naive ``datetime``
  ``expiration`` has passed by the local clock (``datetime.now()``), and returns without raising ``BufferError``. An aware ``expiration`` raises
  ``TypeError``, but only if the topic has at least one subscriber.
- ``first_item_must_match`` is accepted and has no effect: list items match only by equality, so
  the first matching item and any matching item give the same answer.
- ``contains_all_from`` matches mappings by containment, but a list item only by equality: a mapping
  or list inside a list must be equal, so ``[{"a": [1, 2]}]`` does not contain ``[{"a": [2]}]``.
  It ignores the order of list items. It checks only that the first list is at least as long as the
  second and that each item of the second equals some item of the first, without using an item up:
  ``[1, 2, 3]`` contains ``[3, 1]`` and ``[1, 2]`` contains ``[1, 1]``, and ``[1]`` does not
  contain ``[1, 1]`` (too short).
- A duration alone sets the end to ``start_time + time_out``, so with a ``start_time`` in the future the
  timer ends that long after the start, not after now.
- If ``TimeOut`` gets an end and a duration, the end wins and the duration is ignored, even if it is not a ``timedelta``. After expiry ``time_remaining()`` is
  negative, and a start in the future does not change it (it is the time to the end). Naive
  date strings and datetimes are accepted by the constructor and fail with ``TypeError`` when first compared (``isexpired()``, ``time_elapsed()``, ``time_remaining()``);
  ``Z`` counts as UTC.
- ``is_valid_cusip`` accepts lower case and returns ``False`` for a string of the wrong length or with an
  invalid character. It expects a ``str``: an ``int``, ``float``, ``None`` or ``bytes`` raises ``TypeError``.
- ``remove_from_iterable(items, unwanted)`` drops every item that equals (``==``) one of
  ``unwanted`` (any iterable), keeps the order, and returns a new list for any iterable ``items``, or ``None``
  if nothing is left (also for empty ``items``).
- ``compare_caseless`` and its relatives (``less_than_caseless``, ``greater_than_caseless``
  and the ``_or_equal`` pair) return a ``bool``, casefold and normalise to NFD, so ``"e\u0301"`` equals ``"\u00e9"``
  but ``"e"`` does not equal ``"\u00e9"``.
- ``call_based_on_type`` takes any mapping and passes extra arguments on to the function.
  The function is called as ``function(variable, *args, **kwargs)``, and keys are tried in the
  mapping's own order (insertion order for a plain ``dict``).
- A node may be its own neighbour, and ``remove_graph_neighbor`` on a non-neighbour raises
  ``GraphNeighborDoesNotExistError``.
- A ``GraphNode`` has a ``node_id`` (1, 2, ... in the order its ``Graph`` creates them), an ``edge`` list of
  ``GraphConnection`` objects whose ``graph_neighbor`` is the node and whose other fields (``direction``,
  ``distance``, ``capacity``, ``latency``, ``weight``, ``cost``) are ``None``; ``get_neighbors_with_attribute(name)``
  returns the neighbours whose own node has an attribute called ``name`` (the connection's fields are not
  searched, and the attribute's value is ignored);
  ``Graph(nodes_need_permission_to_add=True)`` and ``nodes_need_permission_to_remove`` let a neighbour's
  ``request_to_add_graph_neighbor`` or ``request_to_remove_graph_neighbor`` refuse with
  ``GraphNodePermissionDeniedError``. There is no traversal.
- The permission hook is a method, ``request_to_add_graph_neighbor(self, neighbor) -> bool``, that returns
  ``True`` unless a subclass of ``GraphNode`` overrides it (``GraphNode(graph)`` takes only the graph).
  ``first.add_graph_neighbor(second)`` appends the edge to ``first`` and, only when
  ``nodes_need_permission_to_add`` is set, first calls ``second.request_to_add_graph_neighbor(first)``; ``False``
  raises ``GraphNodePermissionDeniedError`` and adds nothing, and the duplicate check runs before the permission check.
  ``remove_graph_neighbor(neighbor, remove_all=True)`` removes every duplicate edge to that neighbour, or only the
  first with ``remove_all=False``; it asks permission once, after checking that an edge exists.
- ``has_graph_neighbor`` compares by identity (``is``), not ``==``, and ``Graph(graph_duplication_allowed=True)``
  makes ``add_graph_neighbor`` append duplicates instead of raising.
- The graph exceptions (``GraphError`` and its subclasses ``GraphNodeDuplicationError``,
  ``GraphNeighborDoesNotExistError`` and ``GraphNodePermissionDeniedError``) are in ``graph_tools``.
- ``publish`` to a topic nobody subscribed to does nothing. ``remove_subscriber`` raises
  ``KeyError`` for an unknown topic or name. Adding a name twice replaces its buffer: the
  first subscriber's thread keeps running but receives nothing more.
- ``anytuple()`` always makes a one-item tuple, none of the strategies takes arguments, and
  ``anything()`` itself never produces a tuple.
- ``InheritableObject`` discards the arguments it is given and stores nothing.
- ``RunRepeatedly(interval, function, *args, **kwargs)`` passes the extra arguments to the
  function. ``interval`` is in seconds, measured from the start of one call to the start of the next;
  ``start()`` takes no arguments and does nothing on a timer that is already running (as does ``stop()`` on a
  stopped one).
- ``contains_all_from`` treats sets by subset and ``bytes`` whole, like ``str``; other values
  are compared with ``==``, and a missing key or a different value gives ``False``. Mappings
  and lists count together toward the nesting limit.
- Any two iterables other than ``str`` and ``bytes`` are compared by their items whatever their types, so
  ``{1, 2, 3}`` contains ``[1, 2]`` and a mapping against a list compares the mapping's keys.
  Both operands are turned into lists first, so a generator passed in is used up. Any such iterable
  contains an empty one, an empty first operand contains only an empty second, and two values that
  are not iterables are compared with ``==``. An iterable against a non-iterable (``5`` against
  ``[1]``, either way round) gives ``False``, never an error.
- The signature is ``contains_all_from(x_operand, y_operand, first_item_must_match=False,
  max_nesting_depth=10)``; the two further parameters that start with an underscore are internal.
- ``max_nesting_depth`` is an ordinary argument, positional or keyword, set per call.
- ``TimeOut`` dates must be ISO 8601 strings (``ValueError`` otherwise) or ``datetime`` values,
  and a duration must be a ``timedelta`` (``TypeError`` otherwise, unless an end is given too: then it is not checked). ``time_elapsed()`` is
  negative before the start. A date-only string such as ``"2000-01-01"`` is accepted but naive, so it
  raises ``TypeError`` when compared.
- A key of ``call_based_on_type``'s mapping may be a tuple of types.
- ``RunRepeatedly``'s timer thread is not a daemon: call ``stop()`` or the program will not exit.
- A ``GraphNode`` is not hashable, and a ``Graph`` keeps no list of its nodes.
- ``RunRepeatedly`` keeps going if the function raises. Calls can overlap if one outlasts the
  interval, and ``stop()`` does not wait for a call in progress.

.. github-only

Development
-----------

Python 3.13 or newer and `uv <https://docs.astral.sh/uv/>`_:

.. code:: console

   $ uv sync
   $ uv run ruff check
   $ uv run mypy
   $ uv run pytest

See the `Contributor Guide <CONTRIBUTING.rst>`_.

License
-------

MIT, see `LICENSE.rst <LICENSE.rst>`_.

Credits
-------

This project was generated from
`@cjolowicz <https://github.com/cjolowicz>`_'s
`Hypermodern Python Cookiecutter <https://github.com/cjolowicz/cookiecutter-hypermodern-python>`_
template.
