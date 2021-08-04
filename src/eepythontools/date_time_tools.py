"""Tools relating to dates and times."""
from datetime import datetime
from datetime import timedelta
from datetime import timezone
from typing import Optional
from typing import Union
from dateutil.parser import isoparse


class TimeOut:
    """TimeOut is a countdown timer that doesn't run in the background."""

    start_time: datetime
    end_time: datetime

    def __init__(
        self,
        start_time: Optional[Union[datetime, str, None]],
        end_time: Optional[Union[datetime, str, None]],
        time_out: Optional[Union[timedelta, None]],
    ):
        """
        __init__ initializes a TimeOut object.

        A TimeOut object starts timing at the start_time and counts until either
        end_time is reached or the time specified in time_out has passed.  One
        of either end_time or time_out must be provided.  If start_time is None
        or unspecified, start_time is now.  Both start_time and end_time can be
        specified either as a datetime object or as a string containing an
        ISO-8601 date/time.

        Note: Support for fractional components other than seconds is part of
        the ISO-8601 standard, but is not currently implemented.

        :param start_time: The datetime or ISO-8601 start time.
        :type start_time: Optional[Union[datetime, str, None]]
        :param end_time: The datetime or ISO-8601 end time.
        :type end_time: Optional[Union[datetime, str, None]]
        :param time_out: The datetime.timedelta that the timer should run.
        :type time_out: Optional[Union[timedelta, None]]
        """
        if start_time is None:
            start_time = datetime.now(datetime.now(timezone.utc).astimezone().tzinfo)
        self.start_time = (
            isoparse(start_time) if isinstance(start_time, str) else start_time
        )

        if end_time is None:
            if time_out is None:
                raise (SyntaxError("Either end_time or time_out must be specified."))
            self.end_time = self.start_time + time_out
        else:
            self.end_time = (
                isoparse(end_time) if isinstance(end_time, str) else end_time
            )

    def isexpired(self) -> bool:
        """Returns whether or not the TimeOut is expired."""
        return self.end_time < datetime.now(
            datetime.now(timezone.utc).astimezone().tzinfo
        )

    def time_elapsed(self) -> timedelta:
        """Returns the elapsed time since TimeOut start time."""
        return (
            datetime.now(datetime.now(timezone.utc).astimezone().tzinfo)
            - self.start_time
        )

    def time_remaining(self) -> timedelta:
        """Returns the remaining time before the TimeOut expires."""
        return self.end_time - datetime.now(
            datetime.now(timezone.utc).astimezone().tzinfo
        )
