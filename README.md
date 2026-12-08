# Design Lab – Analysis of Transformer Efficiency

**EEE 3003 Electromechanical Energy Conversion** · Muğla Sıtkı Koçman University · 08.12.2026

**Group members:** İrem Temiz, Cemile Özden Doğan, Sude Kurt, Serra Su Softaoğlu

**Instructors:** Asst. Prof. Rıdvan Keskin, Res. Asst. Dr. Ali Can Erüst

## Problem

A 10 kVA, 2400/240 V, 60 Hz distribution transformer has a core (iron) loss of 100 W at full voltage and a copper loss of 60 W at half load.

- **a)** Efficiency at full load, PF = 0.8
- **b)** Per-unit load at maximum efficiency, and the maximum efficiency at PF = 0.9
- **c)** All-day efficiency for the load cycle: 6 h no load, 10 h at 70 % load (PF 0.8), 8 h at 90 % load (PF 0.9)

## Method

- Core loss is constant while the transformer is energized: P_core = 100 W
- Copper loss changes with the square of the load: P_cu(x) = x² · P_cu,FL, so P_cu,FL = 60 / 0.5² = 240 W
- Efficiency: η = x·S·PF / (x·S·PF + P_core + x²·P_cu,FL) × 100
- Maximum efficiency occurs when copper loss = core loss
- All-day efficiency = total output energy / total input energy over 24 h

## Results

| Quantity | Hand calculation | Simulator |
| --- | --- | --- |
| (a) Full-load efficiency, PF 0.8 | 95.92 % | 95.92 % |
| (b) Maximum efficiency, PF 0.9 | 96.67 % at 0.645 p.u. | 96.67 % at 0.645 p.u. |
| (c) All-day efficiency | 95.93 % | 95.93 % |

Over the day the transformer delivers 120.8 kWh with a total loss of 5.13 kWh (2.4 kWh core loss, 2.73 kWh copper loss).

## Python Simulator

Runs on Python 3.13 with the standard library only (no `pip install`). Save the code as `transformer_sim.py`, open it in **IDLE** and press **F5** (or run `py transformer_sim.py`). The window shows the three results, the efficiency-vs-load chart and the energy table.

```python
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
```

## MATLAB Comparison Table

Save the code as `verim_tablosu.m` and press **Run** in MATLAB. The table appears in the Command Window and in a separate window.

```matlab
%% Transformer Efficiency - Comparison Table
clc; clear;

% ---------------- Given data
S       = 10000;              % rated power (VA)
Pcore   = 100;                % core loss (W)
PcuHalf = 60;                 % copper loss at half load (W)
PcuFL   = PcuHalf / 0.5^2;    % full-load copper loss = 240 W

% Efficiency (%) at per-unit load x and power factor pf
eff = @(x, pf) 100 .* x.*S.*pf ./ (x.*S.*pf + Pcore + x.^2 .* PcuFL);

% ---------------- (a) Full load, PF = 0.8
etaA = eff(1, 0.8);

% ---------------- (b) Maximum efficiency, PF = 0.9 (Pcu = Pcore)
xMax   = sqrt(Pcore / PcuFL);
etaMax = eff(xMax, 0.9);

% ---------------- (c) All-day efficiency
cyc = [ 6  0    1  ;          % [hours, load (p.u.), PF]
       10  0.7  0.8;
        8  0.9  0.9];
h  = cyc(:,1);  x = cyc(:,2);  pf = cyc(:,3);
Eout   = sum(x .* S .* pf .* h);                    % Wh
Eloss  = sum(Pcore .* h + x.^2 .* PcuFL .* h);      % Wh
etaDay = 100 * Eout / (Eout + Eloss);

% ---------------- Comparison table
quantity = {'(a) Full-load efficiency, PF 0.8';
            '(b) Maximum efficiency, PF 0.9';
            sprintf('(c) All-day efficiency (output %.1f kWh, loss %.3f kWh)', ...
                    Eout/1000, Eloss/1000)};

hand = {'95.92 %';                       % results of the hand calculation
        '96.67 % at 0.645 p.u.';
        '95.93 %'};

simulated = {sprintf('%.2f %%', etaA);
             sprintf('%.2f %% at %.3f p.u.', etaMax, xMax);
             sprintf('%.2f %%', etaDay)};

T = table(quantity, hand, simulated, ...
          'VariableNames', {'Quantity', 'Hand_calculation', 'Simulator'});

disp(T)                                   % table in the Command Window

% Table in a separate window (for a screenshot in the report)
fig = uifigure('Name', 'Results Comparison', 'Position', [100 100 780 160]);
uitable(fig, 'Data', [quantity, hand, simulated], ...
        'ColumnName', {'Quantity', 'Hand calculation', 'Simulator'}, ...
        'Position', [10 10 760 140], ...
        'ColumnWidth', {400, 170, 170});
```
