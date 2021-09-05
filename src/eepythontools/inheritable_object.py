"""InheritableObject is a thin wrapper around Object.

To enable the full potential of multiple inheritance, object has to accept arguments.
InheritableObject is just Object wrapped so that it discards arguments."""


from typing import Any


class InheritableObject:
    """ InheritableObject is just Object with an __init__() that drops parameters. """

    def __init__(self, *args: Any, **kwargs: Any):
        """ __init__ just eats all arguments and calls the super().__init__() without them. """
        super(InheritableObject, self).__init__()
