"""scheduling algorithms (pure logic, no GUI code)

to add an algorithm for future work (e.g. non-preemptive Priority) only write:

    @register("Priority", "Lowest priority number runs first (non-preemptive).")
    def priority(procs):
        return nonpreemptive(procs,
            key=lambda p, order: (p.priority, p.arrival, order[p.pid]),
            rule=lambda c, ready: f"Priority picks {c.pid}: best priority ({c.priority}).")

preemptive algorithms (round robin) just return several segments per
process, the gantt chart and metrics already handle that
"""
from segment import Segment
from result import Result

ALGORITHMS: dict = {}        # for each name -> (function, description)


def register(name: str, description: str):
    def deco(fn):
        ALGORITHMS[name] = (fn, description)
        return fn
    return deco


def nonpreemptive(procs, key, rule) -> Result:
    """generic non preemptive engine
    key(p, order)       -> sort key; the smallest key among READY processes runs
    rule(chosen, ready) -> sentence explaining why 'chosen' was picked
    handles: CPU idle gaps, simultaneous arrivals, ties (via the key)"""
    order = {p.pid: i for i, p in enumerate(procs)}      # input order
    pending = sorted(procs, key=lambda p: (p.arrival, order[p.pid]))
    t, segs, notes = 0, [], []
    while pending:
        ready = [p for p in pending if p.arrival <= t]
        if not ready:                                     # nobody has arrived
            nxt = min(p.arrival for p in pending)
            segs.append(Segment(None, t, nxt))
            notes.append((t, f"t={t}: no process has arrived, so the CPU idles until t={nxt}"))
            t = nxt
            continue
        ready.sort(key=lambda p: key(p, order))
        c = ready[0]
        queue = ", ".join(f"{p.pid}(burst {p.burst})" for p in ready)
        notes.append((t, f"t={t}: ready queue = [{queue}] {rule(c, ready)}"))
        segs.append(Segment(c.pid, t, t + c.burst))
        t += c.burst
        notes.append((t, f"t={t}: {c.pid} finishes (it ran without interruption >>> non preemptive)"))
        pending.remove(c)
    return Result(segs, notes)


@register("FCFS", "First Come First Served: the earliest arrival runs first, and so on to completion")
def fcfs(procs):
    def rule(c, ready):
        s = f"FCFS picks {c.pid}: it arrived first (t={c.arrival})"
        tie = [p.pid for p in ready if p is not c and p.arrival == c.arrival]
        if tie:
            s += f" same arrival as {', '.join(tie)}; tie broken by input order"
        return s
    return nonpreemptive(procs, lambda p, o: (p.arrival, o[p.pid]), rule)


@register("SJF", "Shortest Job First (non preemptive): the shortest burst among ready processes runs")
def sjf(procs):
    def rule(c, ready):
        s = f"SJF picks {c.pid}: shortest burst ({c.burst})"
        tie = [p.pid for p in ready if p is not c and p.burst == c.burst]
        if tie:
            s += f" tied with {', '.join(tie)}; broken by earlier arrival, then input order"
        return s
    return nonpreemptive(procs, lambda p, o: (p.burst, p.arrival, o[p.pid]), rule)
