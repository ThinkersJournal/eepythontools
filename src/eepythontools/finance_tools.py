"""
Tools related to money, the stock market, etc.
"""
from string import ascii_uppercase, digits

# A character's CUSIP value is its position here.
_CUSIP_CHARACTERS = digits + ascii_uppercase + "*@#"


def is_valid_cusip(cusip: str) -> bool:
    """
    is_valid_cusip checks whether a CUSIP is valid.

    Letters may be lower case.

    :param cusip: CUSIP to check.
    :type cusip: str
    :raises TypeError: If cusip is an int, float, None or bytes (other types may
        raise other errors).
    :return: Whether cusip is a valid CUSIP.
    :rtype: bool
    """
    if len(cusip) != 9 or cusip[8] not in digits:
        return False
    character_sum = 0
    for position, character in enumerate(cusip[:8].upper()):
        if character in _CUSIP_CHARACTERS:
            value = _CUSIP_CHARACTERS.index(character)
        else:
            return False
        if position % 2 == 1:
            value *= 2
        character_sum += value // 10 + value % 10

    return int(cusip[8]) == (10 - character_sum % 10) % 10
