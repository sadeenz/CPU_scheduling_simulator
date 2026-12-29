import tkinter as tk
from tkinter import ttk, messagebox

from process import Process
from algorithms import ALGORITHMS
from metrics import compute_metrics

COLORS = ["#584454","#bdd0c4","#efbac6", "#dfccf1", "#3e2b3e", "#ff9da7", "#c7bbc9", "#e88ca1",
          "#f7e1d3", "#b07aa1", "#684c6b", "#bab0ac"]
SAMPLE = [(0, 7, 2), (2, 4, 1), (4, 1, 3), (5, 4, 2)]


class App(tk.Tk):
    CW, CH, M = 800, 165, 30            # canvas width, height, margin

    def __init__(self):
        super().__init__()
        self.title("CPU Scheduling Simulator - FCFS & SJF")
        self.geometry("1180x780")
        self.procs, self.counter = [], 0
        self.result, self.total, self.t = None, 0, 0
        self.running, self.job, self.shown = False, None, 0
        self._build()
        self.load_sample()

    # ---------- layout
    def _build(self):
        left = ttk.LabelFrame(self, text="1. processes")
        left.pack(side="left", fill="y", padx=8, pady=8)
        self.v_arr, self.v_bur, self.v_pri = (tk.StringVar(value=v) for v in ("0", "1", "0"))
        for i, (lbl, var) in enumerate([("arrival", self.v_arr), ("burst", self.v_bur),
                                        ("priority*", self.v_pri)]):
            ttk.Label(left, text=lbl).grid(row=i, column=0, sticky="e", padx=4, pady=2)
            ttk.Entry(left, textvariable=var, width=8).grid(row=i, column=1, pady=2)
        for i, (txt, cmd) in enumerate([("add", self.add), ("update selected", self.update_sel),
                                        ("remove selected", self.remove), ("clear all", self.clear),
                                        ("load sample", self.load_sample)]):
            ttk.Button(left, text=txt, command=cmd).grid(row=i, column=2, padx=6, pady=1, sticky="ew")
        self.tree = ttk.Treeview(left, columns=("pid", "arr", "bur", "pri"), show="headings",
                                 height=14, selectmode="browse")
        for c, w, h in [("pid", 50, "PID"), ("arr", 60, "Arrival"), ("bur", 60, "Burst"), ("pri", 60, "Prio")]:
            self.tree.heading(c, text=h)
            self.tree.column(c, width=w, anchor="center")
        self.tree.grid(row=5, column=0, columnspan=3, pady=8)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        ttk.Label(left, text="*priority is stored for future\n priority based algorithms.",
                  foreground="gray").grid(row=6, column=0, columnspan=3)

        right = ttk.Frame(self)
        right.pack(side="left", fill="both", expand=True, padx=(0, 8), pady=8)
        bar = ttk.LabelFrame(right, text="2. simulation")
        bar.pack(fill="x")
        self.algo = tk.StringVar(value="FCFS")
        cb = ttk.Combobox(bar, textvariable=self.algo, values=list(ALGORITHMS), state="readonly", width=8)
        cb.grid(row=0, column=0, padx=6, pady=4)
        cb.bind("<<ComboboxSelected>>", lambda e: self._algo_changed())
        for i, (txt, cmd) in enumerate([("start / resume", self.start), ("pause", self.pause),
                                        ("step +1", self.step), ("reset", self.reset),
                                        ("compare all", self.compare)], 1):
            ttk.Button(bar, text=txt, command=cmd).grid(row=0, column=i, padx=3)
        self.speed = tk.IntVar(value=500)
        ttk.Label(bar, text="delay/unit (ms)").grid(row=0, column=6, padx=(12, 2))
        ttk.Scale(bar, from_=80, to=1500, variable=self.speed, length=120).grid(row=0, column=7)
        self.desc = ttk.Label(right, wraplength=800, foreground="#444")
        self.desc.pack(anchor="w", pady=2)

        self.canvas = tk.Canvas(right, width=self.CW, height=self.CH, bg="white", highlightthickness=1)
        self.canvas.pack(pady=4)
        self.status = ttk.Label(right, font=("Arial", 11, "bold"))
        self.status.pack(anchor="w")

        cols = ("pid", "arr", "bur", "ct", "tat", "wt")
        self.mt = ttk.Treeview(right, columns=cols, show="headings", height=6)
        for c, h in zip(cols, ["PID", "Arrival", "Burst", "Completion", "Turnaround", "Waiting"]):
            self.mt.heading(c, text=h)
            self.mt.column(c, width=100, anchor="center")
        self.mt.pack(fill="x", pady=4)
        self.summary = ttk.Label(right, font=("Arial", 10, "bold"))
        self.summary.pack(anchor="w")

        box = ttk.LabelFrame(right, text="3. what is the scheduler doing? (live annotations for each step)")
        box.pack(fill="both", expand=True, pady=4)
        self.log = tk.Text(box, height=8, wrap="word", font=("Consolas", 10))
        self.log.pack(fill="both", expand=True)
        self._algo_changed()

    # ---------- process editing (any edit resets the simulation)
    def _read(self):
        try:
            a, b, p = int(self.v_arr.get()), int(self.v_bur.get()), int(self.v_pri.get() or 0)
        except ValueError:
            messagebox.showerror("invalid input", "arrival, burst and priority must be integers")
            return None
        if a < 0 or b < 1 or p < 0:
            messagebox.showerror("invalid input", "arrival >= 0, burst >= 1, priority >= 0")
            return None
        return a, b, p

    def add(self):
        v = self._read()
        if v:
            self.counter += 1
            self.procs.append(Process(f"P{self.counter}", *v))
            self._changed()

    def update_sel(self):
        sel, v = self.tree.selection(), self._read()
        if sel and v:
            p = next(p for p in self.procs if p.pid == sel[0])
            p.arrival, p.burst, p.priority = v
            self._changed()

    def remove(self):
        sel = self.tree.selection()
        if sel:
            self.procs = [p for p in self.procs if p.pid != sel[0]]
            self._changed()

    def clear(self):
        self.procs, self.counter = [], 0
        self._changed()

    def load_sample(self):
        self.procs = [Process(f"P{i+1}", *s) for i, s in enumerate(SAMPLE)]
        self.counter = len(self.procs)
        self._changed()

    def _on_select(self, _):
        sel = self.tree.selection()
        if sel:
            p = next(p for p in self.procs if p.pid == sel[0])
            self.v_arr.set(p.arrival), self.v_bur.set(p.burst), self.v_pri.set(p.priority)

    def _changed(self):
        self.tree.delete(*self.tree.get_children())
        for p in self.procs:
            self.tree.insert("", "end", iid=p.pid, values=(p.pid, p.arrival, p.burst, p.priority))
        self.reset()

    def _algo_changed(self):
        self.desc.config(text=ALGORITHMS[self.algo.get()][1])
        self.reset()

    def color(self, pid):
        return COLORS[[p.pid for p in self.procs].index(pid) % len(COLORS)]

    # ---------- simulation control
    def _prepare(self):
        if not self.procs:
            messagebox.showinfo("no processes", "add at least one process first")
            return False
        self.result = ALGORITHMS[self.algo.get()][0](list(self.procs))
        self.total = self.result.segments[-1].end
        self.t, self.shown = 0, 0
        self.log.delete("1.0", "end")
        self.draw()
        return True

    def start(self):
        if self.result is None and not self._prepare():
            return
        if self.t >= self.total:                 # finished: restart from zero
            self._prepare()
        self.running = True
        self._tick()

    def _tick(self):
        if not self.running:
            return
        if self.t >= self.total:
            self.running = False
            return
        self.t += 1
        self.draw()
        self.job = self.after(self.speed.get(), self._tick)

    def pause(self):
        self.running = False
        if self.job:
            self.after_cancel(self.job)
            self.job = None

    def step(self):
        self.pause()
        if self.result is None and not self._prepare():
            return
        if self.t < self.total:
            self.t += 1
            self.draw()

    def reset(self):
        if not hasattr(self, "log"):
            return
        self.pause()
        self.result, self.t, self.total, self.shown = None, 0, 0, 0
        self.log.delete("1.0", "end")
        self.mt.delete(*self.mt.get_children())
        self.summary.config(text="")
        self.status.config(text="")
        self.draw()

    def compare(self):
        if not self.procs:
            return
        lines = []
        for name, (fn, _) in ALGORITHMS.items():
            _, s = compute_metrics(self.procs, fn(list(self.procs)))
            lines.append(f"{name}:  avg waiting {s['wt']:.2f} | avg turnaround {s['tat']:.2f} "
                         f"| throughput {s['thr']:.3f}/unit | CPU util {s['util']:.0f}%")
        messagebox.showinfo("algorithm comparison (same workload)", "\n".join(lines))

    # ---------- drawing
    def draw(self):
        c, t, m = self.canvas, self.t, self.M
        c.delete("all")
        if not self.result:
            c.create_text(self.CW / 2, self.CH / 2, fill="gray",
                          text="add processes, pick an algorithm and press start (or step +1)")
            return
        u = (self.CW - 2 * m) / self.total
        X = lambda x: m + x * u
        labels = set()
        for s in self.result.segments:
            if s.start >= t:
                continue
            e = min(s.end, t)
            idle = s.pid is None
            c.create_rectangle(X(s.start), 40, X(e), 90, outline="black",
                               fill="#e0e0e0" if idle else self.color(s.pid))
            if (e - s.start) * u > 18:
                c.create_text(X((s.start + e) / 2), 65, text="idle" if idle else s.pid,
                              font=("Arial", 11, "bold"), fill="black" if idle else "white")
            labels.add(s.start)
            if e == s.end:
                labels.add(e)
        for x in labels:
            c.create_text(X(x), 100, text=str(x), font=("Arial", 9))
        stack = {}
        for p in self.procs:                                   # arrival markers
            if p.arrival <= t:
                k = stack.get(p.arrival, 0)
                stack[p.arrival] = k + 1
                c.create_text(X(p.arrival), 120 + 13 * k, text=f"\u2191{p.pid}",
                              fill=self.color(p.pid), font=("Arial", 9, "bold"))
        c.create_line(X(t), 28, X(t), 92, fill="red", width=2)
        c.create_text(X(t), 16, text=f"t = {t}", fill="red", font=("Arial", 10, "bold"))
        self._update_info()

    def _update_info(self):
        t, res = self.t, self.result
        rows, summ = compute_metrics(self.procs, res)
        run = next((s.pid for s in res.segments if s.start <= t < s.end), None)
        done = {pid for pid, r in rows.items() if r[0] <= t}
        ready = [p.pid for p in sorted(self.procs, key=lambda p: p.arrival)
                 if p.arrival <= t and p.pid not in done and p.pid != run]
        self.status.config(text=f"t = {t}   |   CPU: {run or ('idle' if t < self.total else 'finished')}"
                                f"   |   Ready queue: {', '.join(ready) or '-'}")
        self.mt.delete(*self.mt.get_children())
        for p in self.procs:
            ct, tat, wt = rows[p.pid]
            fin = ct <= t
            self.mt.insert("", "end", values=(p.pid, p.arrival, p.burst, ct if fin else "-",
                                              tat if fin else "-", wt if fin else "-"))
        self.summary.config(
            text=(f"avg waiting = {summ['wt']:.2f}   avg turnaround = {summ['tat']:.2f}   "
                  f"throughput = {summ['thr']:.3f} proc/unit   CPU utilisation = {summ['util']:.0f}%")
            if t >= self.total else "metrics fill in as processes complete...")
        while self.shown < len(res.notes) and res.notes[self.shown][0] <= t:
            self.log.insert("end", res.notes[self.shown][1] + "\n")
            self.log.see("end")
            self.shown += 1
