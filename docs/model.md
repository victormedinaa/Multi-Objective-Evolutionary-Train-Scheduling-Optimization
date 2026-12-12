# Model

One direction of one Cercanías corridor during a disruption. The dispatcher at the origin terminal decides in which order the trains leave and which trains are cancelled. Times then follow from the constraints. The code lives in `src/rail_resched/problem/` (decoder and objectives) and `src/rail_resched/exact/milp.py` (MILP).

## Data

Stations $s = 0, \dots, S$ from the origin terminal to the destination terminal. Section $k \in \{1, \dots, S\}$ runs from station $k-1$ to station $k$. Trains $i \in I = \{0, \dots, n-1\}$ are numbered in planned order, that is by scheduled departure from the origin.

| Symbol | Meaning | Source |
| --- | --- | --- |
| $a_{is}$, $d_{is}$ | scheduled arrival and departure of train $i$ at station $s$ (integer minutes) | GTFS `stop_times.txt` |
| $r_{ik} = a_{ik} - d_{i,k-1}$ | minimum running time on section $k$ | GTFS, scheduled value |
| $w_{is} = d_{is} - a_{is}$ | minimum dwell at station $s$ | GTFS, scheduled value |
| $\delta_i$ | primary delay of train $i$ at the origin (0 for most trains) | scenario |
| $e_{is} = d_{is} + \delta_i [s = 0]$ | earliest departure | derived |
| $h$ | minimum headway between consecutive trains at every departure and arrival | assumed |
| $c$, $\tau$ | terminal platforms and turnaround minutes per platform | assumed |
| $(k_b, \underline{t}_b, \overline{t}_b)$ | section $k_b$ unavailable during $[\underline{t}_b, \overline{t}_b)$ | scenario |
| $\omega_{is}$ | passenger weight of train $i$ at station $s \geq 1$ (non-negative integer) | uniform 1 by default |
| $p_i$ | minutes a passenger of cancelled train $i$ waits for the next scheduled service | GTFS, see below |

Trains never run faster than scheduled and never leave a station early, so a delayed train can recover only where its schedule has slack. Running and dwell times from the GTFS are whole minutes, which keeps every objective an integer.

The cancellation penalty $p_i$ is the gap between the scheduled origin departure of train $i$ and that of the next train of the same line in the full-day timetable. Passengers of a cancelled train are assumed to board that next train with no capacity limit and no further delay.

## Decisions

- A dispatch order $\pi$, a permutation of $I$. Trains leave the origin in this order and keep it on every section; there is no overtaking between stations. The origin terminal is assumed to have the platforms to hold trains and change their order.
- A cancellation flag $z_i \in \{0, 1\}$. A cancelled train does not run.
- Retiming is implicit: given $\pi$ and $z$, each running train takes the earliest times allowed by the constraints.

Short-turning is not modelled. On a one-direction model it only frees capacity at the far end, which the terminal constraint already captures through cancellation; see `docs/decisions.md`.

## Constraints

For running trains taken in dispatch order (position $q$, train $\pi_q$, previous running train $\pi_{q-1}$), with departure times $D$ and arrival times $A$:

$$
\begin{aligned}
D_{\pi_q s} &\geq e_{\pi_q s} && \text{no early departure, primary delay at } s = 0 \\
A_{\pi_q k} &\geq D_{\pi_q,k-1} + r_{\pi_q k} && \text{running time} \\
D_{\pi_q s} &\geq A_{\pi_q s} + w_{\pi_q s} && \text{dwell}, 1 \leq s < S \\
D_{\pi_q s} &\geq D_{\pi_{q-1} s} + h, \quad A_{\pi_q s} \geq A_{\pi_{q-1} s} + h && \text{headway, no overtaking} \\
A_{\pi_q S} &\geq A_{\pi_{q-c} S} + \tau && \text{terminal platforms}, q \geq c \\
A_{\pi_q k_b} &\leq \underline{t}_b \ \lor\ D_{\pi_q,k_b-1} \geq \overline{t}_b && \text{blockage } b
\end{aligned}
$$

The platform constraint follows from first-in first-out platform release: when train $q$ arrives, every platform must be free except those of the $c-1$ trains before it, and because arrivals keep the dispatch order the binding one is the train $c$ positions earlier.

## Objectives

All three are minimised.

$$
\begin{aligned}
f_1 &= \sum_{i : z_i = 0} \sum_{s=1}^{S} \omega_{is} \max(0, A_{is} - a_{is}) + \sum_{i : z_i = 1} p_i \sum_{s=1}^{S} \omega_{is} && \text{passenger-weighted delay (passenger-minutes)} \\
f_2 &= \sum_i z_i && \text{cancelled trains} \\
f_3 &= \left|\{(i, j) : i < j,\ z_i = z_j = 0,\ \pi^{-1}(j) < \pi^{-1}(i)\}\right| && \text{pairs run out of planned order}
\end{aligned}
$$

$f_3$ is the Kendall tau distance between the running trains and the published order: it counts how many pairs of services passengers and crews see in the opposite order to the timetable. It replaces "sum of retiming", which would equal the delay term because trains never run early.

Why they conflict. Cancelling a late train removes the knock-on delay it imposes on followers, but costs $f_2$ and the stranded passengers' penalty in $f_1$, so cancelling everything is never free. Letting followers overtake a late train also removes knock-on delay, at no cancellation, but raises $f_3$. Keeping the plan costs neither $f_2$ nor $f_3$ but pays the full knock-on delay. `tests/test_problem.py::test_conflict_instance_has_three_mutually_non_dominated_points` checks this on a hand-built instance: three trains ten minutes apart, the first 20 minutes late, two 5-minute sections, $h = 3$, $p_i = 15$:

| Decision | $(f_1, f_2, f_3)$ |
| --- | --- |
| keep the planned order | (78, 0, 0) |
| cancel the late train | (30, 1, 0) |
| send the second train first | (46, 0, 1) |

In blockage scenarios with identical trains, reordering gains nothing (every order queues behind the same blockage), so the front there lies in the plane $f_3 = 0$. I report this as observed rather than hide it.

## Decoder

A genome is a permutation of $I$ (the dispatch order) followed by $n$ cancellation bits. The decoder (`problem/simulator.py`) removes cancelled trains from the order, then walks the running trains in order and, for each, the sections in order. It sets each departure and arrival to the largest of its lower bounds above. For a blockage on section $k$: if the tentative arrival at station $k$ is after $\underline{t}_b$ and the departure from $k-1$ is before $\overline{t}_b$, the departure moves to $\overline{t}_b$ and the arrival is recomputed. Several blockages on one section are handled in order of start time. The decoder is vectorised over the population: one NumPy operation per (position, section) pair.

Every lower bound, including the blockage rule, is a non-decreasing function of earlier times. By induction over (position, section), the decoded times are therefore componentwise minimal among all feasible timetables with the same order and cancellations. Since $f_1$ is non-decreasing in arrival times and $f_2$, $f_3$ depend only on $(\pi, z)$, the decoder gives the best timetable for every genome. Every genome decodes to a feasible timetable. `problem/feasibility.py` checks this independently with Hypothesis (`test_decoded_timetables_satisfy_every_constraint`).

## Exact formulation

The MILP uses position variables. $x_{iq} = 1$ if train $i$ is the $q$-th running train. Positions $q = 1, \dots, n$ are filled from the front and positions after the last running train stay empty. Times $D_{qs}$ and $A_{qs}$ belong to positions.

$$
\begin{aligned}
\textstyle\sum_q x_{iq} + z_i &= 1, \qquad \textstyle\sum_i x_{iq} \leq 1, \qquad \textstyle\sum_i x_{i,q+1} \leq \sum_i x_{iq} \\
D_{q0} &\geq \textstyle\sum_i x_{iq} e_{i0}, \quad D_{qs} \geq \textstyle\sum_i x_{iq} e_{is}, \quad A_{qk} \geq D_{q,k-1} + \textstyle\sum_i x_{iq} r_{ik}, \quad D_{qs} \geq A_{qs} + \textstyle\sum_i x_{iq} w_{is} \\
D_{qs} &\geq D_{q-1,s} + h, \quad A_{qs} \geq A_{q-1,s} + h, \quad A_{qS} \geq A_{q-c,S} + \tau \\
A_{q k_b} &\leq \underline{t}_b + M \beta_{qb}, \quad D_{q,k_b-1} \geq \overline{t}_b - M (1 - \beta_{qb}) \\
L_{is} &\geq A_{qs} - a_{is} - M (1 - x_{iq}) \quad \forall q, \qquad L_{is} \geq 0 \\
u_{ij} &\geq \frac{1}{n}\Big(\textstyle\sum_q q x_{iq} - \sum_q q x_{jq}\Big) - z_j \quad \forall i < j
\end{aligned}
$$

with $f_1 = \sum_{i,s} \omega_{is} L_{is} + \sum_i z_i p_i \sum_s \omega_{is}$, $f_2 = \sum_i z_i$ and $f_3 = \sum_{i<j} u_{ij}$. $M$ is a horizon bound computed from the instance. Empty positions carry no train, have zero running times and sit after every running train, so they constrain nothing.

The exact front comes from the epsilon-constraint method (Haimes et al. 1971): minimise $f_1 + (f_2 + f_3)/(K + 1)$ subject to $f_2 \leq \varepsilon_2$ and $f_3 \leq \varepsilon_3$, where $K = n + n(n-1)/2$ bounds $f_2 + f_3$. Because $f_1$ is an integer, the augmentation breaks ties lexicographically without changing the $f_1$ optimum, so each solve returns a non-dominated point. For each $\varepsilon_2 \in \{0, \dots, n\}$ the loop starts from $\varepsilon_3 = n(n-1)/2$; after a solve returning $f_3^*$ it continues with $\varepsilon_3 = f_3^* - 1$ and stops below zero. Every non-dominated point $(f_1, f_2, f_3)$ is the optimum for $(\varepsilon_2, \varepsilon_3) = (f_2, f_3)$, so the loop finds all of them; a final filter removes the points that are dominated across different $\varepsilon_2$. Any solve that ends without proven optimality marks the front "not proven".
