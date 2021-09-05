"""Tools for dealing with unicode characters and strings"""
from unicodedata import normalize


def NFD(string_to_process: str) -> str:
    """
    NFD performs canonical decomposition on each character.
    See unicodedata.normalize() for further information.

    :param string_to_process: The input string.
    :type string_to_process: str
    :return: Processed string.
    :rtype: str
    """
    return normalize("NFD", string_to_process)


def compare_caseless(s1: str, s2: str) -> bool:
    """
    compare_caseless compares 2 unicode strings for equality.

    :param s1: First string
    :type s1: str
    :param s2: Second string
    :type s2: str
    :return: Whether the strings are equal
    :rtype: bool
    """
    return NFD(NFD(s1).casefold()) == NFD(NFD(s2).casefold())


def less_than_caseless(s1: str, s2: str) -> bool:
    """
    less_than_caseless checks if s1 < s2.

    :param s1: First string.
    :type s1: str
    :param s2: Second string.
    :type s2: str
    :return: Whether s1 < s2.
    :rtype: bool
    """
    return NFD(NFD(s1).casefold()) < NFD(NFD(s2).casefold())


def less_than_or_equal_caseless(s1: str, s2: str) -> bool:
    """
    less_than_or_equal_caseless checks if s1 <= s2.

    :param s1: First string.
    :type s1: str
    :param s2: Second string.
    :type s2: str
    :return: Whether s1 <= s2.
    :rtype: bool
    """
    return NFD(NFD(s1).casefold()) <= NFD(NFD(s2).casefold())


def greater_than_caseless(s1: str, s2: str) -> bool:
    """
    greater_than_caseless checks if s1 > s2.

    :param s1: First string.
    :type s1: str
    :param s2: Second string.
    :type s2: str
    :return: Whether s1 > s2.
    :rtype: bool
    """
    return NFD(NFD(s1).casefold()) > NFD(NFD(s2).casefold())


def greater_than_or_equal_caseless(s1: str, s2: str) -> bool:
    """
    greater_than_or_equal_caseless checks if s1 >= s2.

    :param s1: First string.
    :type s1: str
    :param s2: Second string.
    :type s2: str
    :return: Whether s1 >= s2.
    :rtype: bool
    """
    return NFD(NFD(s1).casefold()) >= NFD(NFD(s2).casefold())
