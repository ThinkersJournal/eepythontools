T = TypeVar("T")

class ExceededMaxNestingDepth(Exception):
    """Error returned when a recursive function has recursed too deep."""
    
    pass

class ExceededMaxProcessingTime(Exception):
    """Error returned when a recursive function takes too long."""

    pass

def _Internal_ContainsAllValuesFrom(x: T, y: T, first_item_must_match: bool = False, time_out: int = 30, max_nesting_depth: int = 10, time_elapsed: int = 0, recursion_depth: int = 0) -> bool:
    """
    _Internal_ContainsAllValuesFrom recursively ensures all values in x are in y.

    :param x: The prospective subset.
    :type x: T
    :param y: The variable x is a subset of.
    :type y: T
    :param first_item_must_match: If first key must match value, defaults to False.
    :type first_item_must_match: bool, optional
    :param time_out: Max seconds to compare, defaults to 30.
    :type time_out: int, optional
    :param max_nesting_depth: Max depth of nesting, defaults to 10.
    :type max_nesting_depth: int, optional
    :param time_elapsed: Time already elapsed, defaults to 0.
    :type time_elapsed: int, optional
    :param recursion_depth: Nesting depth already compared, defaults to 0.
    :type recursion_depth: int, optional
    :raises ExceededMaxProcessingTime: Reached time_out before failing a match.
    :raises ExceededMaxNestingDepth: Reached max_nesting_depth before failing a match.
    :return: Whether or not x contains all of y.
    :rtype: bool
    """
    recursion_depth = recursion_depth + 1

    if(time_elapsed >= time_out):
        raise ExceededMaxProcessingTime("ContainsAllValuesFrom has exceeded its time out limit without finding any discrepancies.")

    if(recursion_depth >= max_nesting_depth):
        raise ExceededMaxNestingDepth("ContainsAllValuesFrom has exceeded its maximum nesting depth without finding any discrepancies.")

    # If outer layer is a mapping we need to check the keys & values
    if(keys in dir(x)):
        if(keys not in dir(y)):
            return False
        xkeys = x.keys()
        if(set(xkeys) <= y.keys()):
            for(currentkey in xkeys):
                if(ContainsAllValuesFrom(x[currentkey], y[currentkey]) == False):
                    return False
            return True
    
    # If outer layer is iterable we need to check each item
    if(__iter__ in dir(x)):
        if(not set(x) <= y):
            return False
        for(current_item in x):
            last_match_index = y.index(current_item)
            current_item_is_match = ContainsAllValuesFrom(current_item, y[last_match_index)])
            if(current_item_is_match == False):
                if(first_item_must_match == True):
                    return False
                number_of_remaining_occurances = y.count(current_item) - 1
                while(number_of_remaining_occurances > 0):
                    last_match_index = y.index(current_item, last_match_index + 1)
                    current_item_is_match = ContainsAllValuesFrom(current_item, y[last_match_index)])
                    if(current_item_is_match == True):
                        return True
                    number_of_remaining_occurances = number_of_remaining_occurances - 1
                return False            

    # If outer layer is not a container (str, int, etc.) we directly compare it
    if(x == y):
        return True
    return False

class OrWrappedOperator:
    def __init__(self, function):
        self.function = function
    def __ror__(self, other):
        return Infix(lambda x, self=self, other=other: self.function(other, x))
    def __or__(self, other):
        return self.function(other)
    def __call__(self, value1, value2):
        return self.function(value1, value2)

ContainsAllValuesFrom = OrWrappedOperator(_Internal_ContainsAllValuesFrom)