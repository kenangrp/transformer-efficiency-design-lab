"""
Distribution Transformer Efficiency Simulator
EEE 3003 Electromechanical Energy Conversion - Design Experiment
Runs on Python 3.13 with the standard library only (tkinter). No pip install needed.
"""
import math
import tkinter as tk
from tkinter import ttk

# ------------------------------------------------------------------ calculation
def efficiency(x, pf, S, Pcore, PcuFL):
    """Efficiency (%) at per-unit load x and power factor pf."""
    Pout = x * S * pf                       # output power (W)
    losses = Pcore + x * x * PcuFL          # core loss + copper loss (W)
    return 100 * Pout / (Pout + losses) if Pout > 0 else 0.0


def solve(S, Pcore, PcuT, xT, pfA, pfB, cycle):
    """Solves parts (a), (b), (c). cycle = list of (hours, load_pu, pf)."""
    PcuFL = PcuT / (xT * xT)                # copper loss ~ (load)^2
    etaA = efficiency(1.0, pfA, S, Pcore, PcuFL)                 # (a) full load
    xMax = math.sqrt(Pcore / PcuFL)                              # (b) Pcu = Pcore
    etaMax = efficiency(xMax, pfB, S, Pcore, PcuFL)
    rows, Eout, Ecore, Ecu, hours = [], 0.0, 0.0, 0.0, 0.0       # (c) all-day
    for h, x, pf in cycle:
        out = x * S * pf * h                # Wh
        core = Pcore * h                    # Wh (core energized all day)
        cu = x * x * PcuFL * h              # Wh
        rows.append((h, x, pf, out, core, cu))
        Eout += out; Ecore += core; Ecu += cu; hours += h
    etaDay = 100 * Eout / (Eout + Ecore + Ecu)
    return dict(PcuFL=PcuFL, etaA=etaA, xMax=xMax, etaMax=etaMax, rows=rows,
                Eout=Eout, Ecore=Ecore, Ecu=Ecu, hours=hours, etaDay=etaDay)

# ------------------------------------------------------------------ interface
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Transformer Efficiency Simulator")
        self.geometry("1100x700")
        left = ttk.Frame(self, padding=12); left.pack(side="left", fill="y")
        right = ttk.Frame(self, padding=12); right.pack(side="left", fill="both", expand=True)

        ttk.Label(left, text="Transformer Parameters", font=("Arial", 12, "bold")).pack(anchor="w")
        self.inputs = {}
        for key, text, value in [("S", "Rated power S (VA)", 10000), ("Pcore", "Core loss (W)", 100),
                                 ("PcuT", "Copper loss at test load (W)", 60),
                                 ("xT", "Test load (p.u.)", 0.5), ("pfA", "PF for part (a)", 0.8),
                                 ("pfB", "PF for part (b)", 0.9)]:
            ttk.Label(left, text=text).pack(anchor="w", pady=(6, 0))
            e = ttk.Entry(left, width=22); e.insert(0, str(value)); e.pack(anchor="w")
            self.inputs[key] = e

        ttk.Label(left, text="Daily Load Cycle (hours, load p.u., PF)",
                  font=("Arial", 12, "bold")).pack(anchor="w", pady=(14, 4))
        self.cycle_frame = ttk.Frame(left); self.cycle_frame.pack(anchor="w")
        self.cycle = []
        for row in [(6, 0, 1), (10, 0.7, 0.8), (8, 0.9, 0.9)]:
            self.add_row(row)
        ttk.Button(left, text="+ Add period", command=self.add_row).pack(fill="x", pady=(8, 0))
        ttk.Button(left, text="RUN SIMULATION", command=self.run).pack(fill="x", pady=8)
        self.warn = ttk.Label(left, text="", foreground="red"); self.warn.pack(anchor="w")

        self.result = ttk.Label(right, text="", font=("Arial", 12, "bold"), foreground="#2563eb")
        self.result.pack(anchor="w")
        self.canvas = tk.Canvas(right, width=700, height=360, bg="white")
        self.canvas.pack(fill="x", pady=8)
        self.table = tk.Text(right, height=9, font=("Consolas", 10)); self.table.pack(fill="both")
        self.run()

    def add_row(self, values=(0, 0, 1)):
        r = len(self.cycle)
        entries = []
        for c, v in enumerate(values):
            e = ttk.Entry(self.cycle_frame, width=7); e.insert(0, str(v))
            e.grid(row=r, column=c, padx=2, pady=2); entries.append(e)
        self.cycle.append(entries)

    def value(self, entry):
        try:
            return float(entry.get().replace(",", "."))
        except ValueError:
            return 0.0

    def run(self):
        v = {k: self.value(e) for k, e in self.inputs.items()}
        cycle = [tuple(self.value(e) for e in row) for row in self.cycle]
        r = solve(v["S"], v["Pcore"], v["PcuT"], v["xT"], v["pfA"], v["pfB"], cycle)

        self.result.config(text=(
            f"(a) Full-load efficiency: {r['etaA']:.2f} %\n"
            f"(b) Max efficiency: {r['etaMax']:.2f} % at {r['xMax']:.3f} p.u.\n"
            f"(c) All-day efficiency: {r['etaDay']:.2f} %"))
        self.warn.config(text="" if r["hours"] == 24 else
                         f"Warning: cycle covers {r['hours']:g} h, not 24 h.")

        t = f"{'Period':<7}{'Hours':>6}{'Load':>6}{'PF':>6}{'Output(Wh)':>13}{'Core(Wh)':>11}{'Copper(Wh)':>12}\n"
        for i, (h, x, pf, out, core, cu) in enumerate(r["rows"], 1):
            t += f"{i:<7}{h:>6g}{x:>6g}{pf:>6g}{out:>13.1f}{core:>11.1f}{cu:>12.1f}\n"
        t += f"{'Total':<7}{r['hours']:>6g}{'':>12}{r['Eout']:>13.1f}{r['Ecore']:>11.1f}{r['Ecu']:>12.1f}\n"
        self.table.delete("1.0", "end"); self.table.insert("1.0", t)
        self.draw_chart(v, r)

    def draw_chart(self, v, r):
        c = self.canvas; c.delete("all")
        L, R, T, B = 60, 640, 30, 320               # plot area (pixels)
        ymin, ymax = 85, 100
        sx = lambda x: L + x / 1.2 * (R - L)
        sy = lambda e: B - (max(e, ymin) - ymin) / (ymax - ymin) * (B - T)
        c.create_text(350, 12, text="Efficiency vs. Load", font=("Arial", 11, "bold"))
        for e in range(ymin, ymax + 1, 5):                       # y grid
            c.create_line(L, sy(e), R, sy(e), fill="#e2e8f0")
            c.create_text(L - 8, sy(e), text=f"{e} %", anchor="e")
        for i in range(7):                                       # x axis
            x = i * 0.2
            c.create_text(sx(x), B + 14, text=f"{x:.1f}")
        c.create_line(L, B, R, B)
        c.create_text((L + R) / 2, B + 32, text="Load (per-unit)")
        for pf, color, dy in [(v["pfA"], "#94a3b8", 8), (v["pfB"], "#2563eb", -8)]:
            pts = []
            for k in range(1, 25):
                x = k * 0.05
                pts += [sx(x), sy(efficiency(x, pf, v["S"], v["Pcore"], r["PcuFL"]))]
            c.create_line(*pts, fill=color, width=2)
            c.create_text(R + 6, pts[-1] + dy, text=f"PF {pf:g}", anchor="w", fill=color)
        px, py = sx(r["xMax"]), sy(r["etaMax"])                  # maximum point
        c.create_oval(px - 5, py - 5, px + 5, py + 5, fill="#dc2626", outline="")
        c.create_text(px + 8, py - 14, text=f"max {r['etaMax']:.2f} % at {r['xMax']:.3f} p.u.",
                      anchor="w")


if __name__ == "__main__":
    r = solve(10000, 100, 60, 0.5, 0.8, 0.9, [(6, 0, 1), (10, 0.7, 0.8), (8, 0.9, 0.9)])
    print(f"(a) Full-load efficiency : {r['etaA']:.2f} %")
    print(f"(b) Maximum efficiency   : {r['etaMax']:.2f} % at {r['xMax']:.3f} p.u.")
    print(f"(c) All-day efficiency   : {r['etaDay']:.2f} %")
    App().mainloop()
