"""Arousal modulation (OUTLINE §6): quiet -> dozens resident / few active;
music -> max active. v1 manual parameter; BCI input is M6 (dongle absent)."""


def active_budget(arousal, slots):
    a = min(1.0, max(0.0, arousal))
    return max(1, round(slots * (0.25 + 0.75 * a)))
