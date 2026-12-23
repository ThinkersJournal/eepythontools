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

``network_tools.tcp_pubsub`` does not work: its classes cannot be constructed and no network
protocol is written.

.. github-only

Development
-----------

Python 3.12 or newer and `uv <https://docs.astral.sh/uv/>`_:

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
