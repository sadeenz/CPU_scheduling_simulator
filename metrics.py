def compute_metrics(procs, result):
    """ calculate completion, turnaround, waiting, throughput, and cpu utilization
    also works for preemptive results: completion = end of a pid's last segment"""

    comp = {}
    for s in result.segments:
        if s.pid:
            comp[s.pid] = s.end
    rows = {}
    for p in procs:
        ct = comp[p.pid]
        tat = ct - p.arrival              # turnaround = completion - arrival
        rows[p.pid] = (ct, tat, tat - p.burst)   # waiting = turnaround - burst
    n, end = len(procs), max(comp.values())
    busy = sum(s.end - s.start for s in result.segments if s.pid)
    summary = dict(wt=sum(r[2] for r in rows.values()) / n,
                   tat=sum(r[1] for r in rows.values()) / n,
                   thr=n / end, util=100 * busy / end)
    return rows, summary
