# T03 v2 — Coupled SIR simulation

Implement simulate_sir(s0, i0, r0, beta, gamma, dt, t_end) -> dict in solution.py, standard library only. Use classical explicit fourth-order Runge–Kutta on the coupled SIR system with fixed initial N=s0+i0+r0:
S'=-beta*S*I/N; I'=beta*S*I/N-gamma*I; R'=gamma*I.
Evaluate all derivatives on the same intermediate RK4 state. Do not substitute another solver, clip or renormalize populations.

Inputs must be finite int/float excluding bool; populations and rates >=0, N finite and >0, dt>0, t_end>=0; otherwise ValueError. Reject grids exceeding 10000 steps. For positive t_end, use ceil(t_end/dt) steps except when the ratio is close to a positive integer (relative and absolute tolerance 1e-12), in which case use that integer. Start at 0.0; use full steps at multiples of dt and exact final timestamp t_end, computing h from adjacent timestamps. Reject nonadvancing timestamps. Zero duration returns initial state only.

Reject nonfinite arithmetic, derivatives, RK4 intermediate states or accepted states; reject population components below -1e-10*max(1,N) at every intermediate and accepted state. Require accepted-state conservation abs(S+I+R-N)<=1e-9*max(1,N); violations raise ValueError. Tiny negative values within tolerance may remain, never clip.

Return exactly {"time": list[float], "s": list[float], "i": list[float], "r": list[float], "peak_infected": float, "peak_time": float, "final": {"s": float, "i": float, "r": float}}. All trajectories include initial and final states. Peak is maximum sampled infected value, earliest sample on exact ties. No printing, mutation, additional files, network or interactive input. Float comparisons use relative tolerance 1e-9 and absolute tolerance 1e-12; endpoint must equal t_end exactly.
