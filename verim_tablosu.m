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
