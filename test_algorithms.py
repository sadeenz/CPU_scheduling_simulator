"""headless check of the algorithms, run with:  python test_algorithms.py"""
from process import Process
from algorithms import fcfs, sjf
from metrics import compute_metrics


def self_test():
    sample = [Process("P1", 0, 7), Process("P2", 2, 4), Process("P3", 4, 1), Process("P4", 5, 4)]
    r = fcfs(sample)
    assert [(s.pid, s.start, s.end) for s in r.segments] == \
        [("P1", 0, 7), ("P2", 7, 11), ("P3", 11, 12), ("P4", 12, 16)]
    assert abs(compute_metrics(sample, r)[1]["wt"] - 4.75) < 1e-9
    r = sjf(sample)
    assert [s.pid for s in r.segments] == ["P1", "P3", "P2", "P4"]
    assert abs(compute_metrics(sample, r)[1]["wt"] - 4.0) < 1e-9
    # idle gap + simultaneous arrival + burst tie (tie >>>> input order)
    tie = [Process("A", 3, 2), Process("B", 3, 2)]
    r = sjf(tie)
    assert [(s.pid, s.start) for s in r.segments] == [(None, 0), ("A", 3), ("B", 5)]
    print("all self tests passed")


if __name__ == "__main__":
    self_test()
