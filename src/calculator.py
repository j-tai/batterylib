import collections
import dataclasses
from collections.abc import Iterable
from fractions import Fraction
from typing import NewType

import math

Time = NewType('Time', int)

BATT_POWER = 15
BATT_DURATION = Time(1)


@dataclasses.dataclass
class Line:
    produces: int  # number of batteries
    period: Time  # seconds


def _get_production(lines: list[Line]) -> Iterable[tuple[Time, Time, int]]:
    """
    Yields a (start_time, end_time, power) tuple for each time that the power
    production rate changes, assuming no power consumption.

    For example, the tuple (0, 2, 10) indicates that, from time t=0 to t=2,
    10 watts of power are being produced.
    """
    end_time = max(line.period for line in lines)
    deltas: dict[Time, int] = collections.defaultdict(int)
    for line in lines:
        line_power = line.produces * BATT_POWER
        for cycle in range(0, end_time, line.period):
            deltas[Time(cycle + line.period - BATT_DURATION)] += line_power
            deltas[Time(cycle + line.period)] -= line_power

    production = 0
    last_time = Time(0)
    for time, delta in sorted(deltas.items()):
        if time > last_time:
            yield last_time, time, production
        if time > end_time:
            break
        last_time = time
        production += delta
        assert production >= 0


def get_mean_production(lines: list[Line]) -> Fraction:
    """
    Calculates the mean production rate as t -> infty.
    """
    total = Fraction()
    for line in lines:
        total += Fraction(line.produces * BATT_POWER, line.period)
    return total


def get_min_reserve(lines: list[Line], consumption: int) -> int:
    """
    Calculates the minimum reserve needed to keep up with the consumption amount.
    """
    reserve = 0
    min_reserve = 0
    for start_time, end_time, production in _get_production(lines):
        reserve -= (end_time - start_time) * consumption
        reserve += (end_time - start_time) * production
        min_reserve = min(min_reserve, reserve)

    assert min_reserve <= 0
    return -min_reserve


def get_max_consumption(lines: list[Line], total_reserve: int) -> Fraction:
    """
    Calculates the maximum energy that can be consumed with the given reserve.
    """
    reserve = total_reserve
    max_consumption = Fraction(999999999)
    for start_time, end_time, production in _get_production(lines):
        if start_time > 0:
            consumption = Fraction(reserve, start_time)
            if consumption < max_consumption:
                max_consumption = consumption
        reserve += (end_time - start_time) * production
    return max_consumption


def _main():
    lines = [
        Line(produces=1, period=Time(5)),
        Line(produces=1, period=Time(3)),
    ]
    print(*lines, sep='\n')
    print()
    mean_production = get_mean_production(lines)
    print('Average production for t -> infty:', mean_production)
    mean_production = math.ceil(mean_production)
    print('    ... rounded up:', mean_production)
    print('Min reserve for max consumption:',
          get_min_reserve(lines, mean_production))
    print('Max consumption for given reserve:', get_max_consumption(lines, 10))


if __name__ == '__main__':
    _main()
