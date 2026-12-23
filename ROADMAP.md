# Roadmap

1. Write `network_tools.tcp_pubsub`, or remove it.
2. Define what `first_item_must_match` in `contains_all_from` should do; today list items
   must be equal, so it has no effect.
3. Test `function_tools`, `hypothesis_tools` and `inheritable_object` directly.
4. Drop the `fastapi` dependency if nothing comes to use it.
5. Restore strict mypy.
6. Publish to PyPI.
