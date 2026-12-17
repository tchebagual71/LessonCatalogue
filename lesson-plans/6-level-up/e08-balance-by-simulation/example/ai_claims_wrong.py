"""STAGED for S6E08: confident formulas of the kind an AI gives for this rule.

Each one is a real, well-known formula. Each one is wrong HERE, because it
ignores the pity rule or misuses "at least one". Do not use these numbers.
`python compare_claims.py` puts them next to the simulation and the exact value.
"""
from loot import CHESTS, DROP_RATE, PITY_AT


def claimed_mean_wait(drop_rate=DROP_RATE, pity_at=PITY_AT):
    """Claim: "The expected number of chests is 1 / p. The pity rule only caps
    the unlucky tail, so the average stays at 20."

    Wrong: 1 / p is the average with NO cap. Cutting off every wait longer
    than 20 pulls the average down a lot.
    """
    return 1 / drop_rate


def claimed_pity_share(drop_rate=DROP_RATE, pity_at=PITY_AT):
    """Claim: "Pity triggers only when you miss 20 times in a row, which is
    0.05 ** 20, practically never."

    Wrong: that is the chance of HITTING 20 times in a row. Missing is the
    likely outcome, 0.95 each time, and you only need 19 misses.
    """
    return drop_rate ** pity_at


def claimed_at_least_one(chests=10, drop_rate=DROP_RATE):
    """Claim: "Each chest is 5%, so 10 chests give you 10 x 5% = 50%."

    Wrong: chances do not add up like that (20 chests would be 100%, 30 chests
    150%). The right way is 1 minus the chance of missing every time.
    """
    return chests * drop_rate


def claimed_mean_count(chests=CHESTS, drop_rate=DROP_RATE):
    """Claim: "Legendaries in 50 chests follow a binomial distribution, so the
    average is n x p = 2.5."

    Wrong: binomial needs every chest to have the same chance. With pity the
    chance depends on your dry streak.
    """
    return chests * drop_rate


def claimed_none(chests=CHESTS, drop_rate=DROP_RATE):
    """Claim: "The chance of no legendary in 50 chests is 0.95 ** 50 = 7.7%."

    Wrong: with pity at 20, nobody can open 50 chests and get nothing.
    """
    return (1 - drop_rate) ** chests
