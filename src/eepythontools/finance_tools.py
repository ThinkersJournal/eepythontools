"""
Tools related to money, the stock market, etc.
"""
from eepythontools.unicode_tools import less_than_or_equal_caseless
from eepythontools.unicode_tools import greater_than_or_equal_caseless


def is_valid_cusip(cusip: str) -> bool:
    """
    is_valid_cusip checks whether a CUSIP is valid.

    :param cusip: CUSIP to check.
    :type cusip: str
    :return: Whether cusip is a valid CUSIP.
    :rtype: bool
    """
    if len(cusip) is not 9:
        return False
    value_of_character: int = 0
    character_sum = 0
    for character_counter in range(8):
        current_character = cusip[character_counter]
        if greater_than_or_equal_caseless(
            current_character, "0"
        ) and less_than_or_equal_caseless(current_character, "9"):
            value_of_character = ord(current_character) - ord("0")
        elif greater_than_or_equal_caseless(
            current_character, "a"
        ) and less_than_or_equal_caseless(current_character, "z"):
            p = ord(current_character) - ord("a")
            value_of_character = p + 9
        elif current_character == "*":
            value_of_character = 36
        elif current_character == "@":
            value_of_character = 37
        elif current_character == "#":
            value_of_character = 38
        if character_counter % 2 == 0:
            value_of_character *= 2

        character_sum = (
            character_sum + int(value_of_character / 10) + value_of_character % 10
        )

    return (ord(cusip[8]) - ord("0")) == ((10 - (character_sum % 10)) % 10)
