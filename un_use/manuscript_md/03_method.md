# 3. Method

*Bản nháp 03/10/2026, viết từ `PAPER_SKELETON_EN.md` mục 3.*

The method has three parts, presented in the order problem, tool, design, and none of them depends on a particular structure. Section 3.1 defines the sampling problem and the energy model. Section 3.2 presents the reconstruction of the failed sensors and the index $r_{cs}$ that predicts its error before deployment. Section 3.3 uses that index to design the schedule. The only inputs are healthy records of the structure and the wake-up cost $c$ of the hardware.

## 3.1. Problem and energy model

Consider a network of $n$ sensors on a structure, of which a set $\mathcal{O}$ has failed and a set $\mathcal{A}$ survives. Time is divided into periods of $P$ samples. A schedule is a binary mask $m_a(t)$, $a \in \mathcal{A}$, $t = 0, \dots, P-1$, that states whether surviving node $a$ records sample $t$ of each period; the same mask repeats in every period. In the main design each surviving node records one contiguous burst per period, taken circularly so that a burst may wrap from the end of one period into the next. Node $a$ then has a burst length $L_a \in \{0, \dots, P\}$ and a phase $\varphi_a$: with $L_a = 0$ it sleeps throughout, and with $L_a = P$ it records continuously.

The energy spent per period is

$$
E(m) = \sum_{a \in \mathcal{A}} \left( L_a + c\, w_a \right), \tag{1}
$$

where $w_a$ is the number of wake-ups of node $a$ per period and $c$ is the cost of one wake-up expressed in recorded-sample equivalents. For a single burst, $w_a = 1$ if $0 < L_a < P$ and $w_a = 0$ otherwise: a sleeping node never wakes, and a node that records continuously never has to wake again. For a general mask, $w_a$ is the number of circular runs of recorded samples. The energy of one recorded sample covers sensing, conversion and the node's share of transmission; the energy of a wake-up covers the start-up of the sensor and the radio and the resynchronisation of the clock.

If the node draws about the same power while starting up as while recording, the wake-up cost is

$$
c \approx t_\text{wake}\, f_s, \tag{2}
$$

the start-up time multiplied by the sampling rate. With the component data of Appendix B, a node waking from deep sleep needs about 0.9 s, which gives $c \approx 2$ at 2 Hz but $c \approx 90$ at 100 Hz, while a node waking from light sleep with its clock kept synchronised needs about 16 ms, which gives $c \approx 2$ at 100 Hz. The same start-up time therefore weighs very differently at different sampling rates, which is why $c$ is treated as a parameter of the problem rather than a constant.

Schedules are compared at equal energy. The reference is the plain staggered duty cycle, in which every survivor records a burst of $m = \operatorname{round}(64\,q)$ samples in every block of 64 samples, $q$ being the recording fraction. Its energy per period of $P$ samples,

$$
E_\text{ref} = \frac{P}{64}\, |\mathcal{A}|\, (m + c), \tag{3}
$$

is the budget given to every schedule. The design question is then: for a given budget, which schedule reconstructs the failed sensors best?

## 3.2. Minimum mean-square-error estimation and a priori error index

The joint behaviour of the sensors is summarised by the lagged covariances $C(\tau) = \mathrm{E}[\mathbf{y}(t)\,\mathbf{y}(t+\tau)^\mathsf{T}]$ of the $n$ sensor signals, estimated once by pooling healthy records, for $|\tau| < W$. The signals of all $n$ sensors over a window of $W = 64$ samples are stacked into a vector $\mathbf{x}$ of dimension $nW$. Its covariance $\Sigma$ is block-Toeplitz in time and is assembled directly from $C(\tau)$, with no structural model.

In each window, let $\mathcal{S}$ be the entries of $\mathbf{x}$ recorded under the schedule and $\mathcal{L}$ the entries of the failed sensors. The failed entries are reconstructed by the Gaussian conditional mean

$$
\hat{\mathbf{x}}_\mathcal{L} = \Sigma_{\mathcal{L}\mathcal{S}} \left( \Sigma_{\mathcal{S}\mathcal{S}} + \nu I \right)^{-1} \mathbf{x}_\mathcal{S}, \tag{4}
$$

which is the minimum mean-square-error estimate for Gaussian signals and the best linear estimate otherwise; in geostatistical terms it is space–time kriging. It uses the recorded samples of all survivors at all lags inside the window at once. The estimator itself is not new: Kullaa (2010) reconstructed a sensor from the others by the same conditional mean learned on healthy data. Its role here is to supply the expected error on which the design rests.

The diagonal term $\nu$, the nugget, represents measurement noise and model mismatch. It is chosen by cross-validation on healthy data in which whole operating conditions are held out: one source of records at a time on Hardanger (low wind, each storm, the routine campaign), and one excitation configuration with its repetitions on HBTA. Holding out single records is optimistic, because repetitions of the same configuration then remain in the training data. On HBTA the selected nugget is a fixed fraction, $3 \times 10^{-4}$, of the mean variance. On Hardanger, whose response amplitude varies by orders of magnitude between low wind and storms, the best rule scales the nugget with the signal level of each window, $\nu_t = \nu_0\, s / e_w$, which corresponds to a fixed absolute noise level. This rule is used for the comparison of reconstruction priors (Section 5.1). For the schedule experiments on Hardanger, a fixed small nugget of $10^{-6}$ of the mean variance is used, so that all schedules share one gain matrix per window phase and the designs remain comparable with earlier runs; Section 5.2 shows that the resulting index is accurate on that structure.

The posterior covariance of the failed entries does not depend on the measured values. The expected error of a schedule can therefore be computed before deployment:

$$
r_{cs} = \frac{\operatorname{tr}\!\left( \Sigma_{\mathcal{L}\mathcal{L}} - \Sigma_{\mathcal{L}\mathcal{S}} \left( \Sigma_{\mathcal{S}\mathcal{S}} + \nu I \right)^{-1} \Sigma_{\mathcal{S}\mathcal{L}} \right)}{\operatorname{tr}\, \Sigma_{\mathcal{L}\mathcal{L}}}. \tag{5}
$$

It is the normalised mean-square error that the model expects, between 0 (perfect reconstruction) and 1 (no information about the failed sensors). For a schedule whose period is a multiple of the window, each window phase has a fixed mask, so $r_{cs}$ is the mean of (5) over the $P/W$ window phases, and the reconstruction needs one gain matrix per phase, computed once. Whether this model-based prediction can be trusted on real records is the subject of Section 5.2.

## 3.3. Schedule design

The design problem is to find the mask with the smallest $r_{cs}$ subject to $E(m) \le E_\text{ref}$. It is combinatorial, and it is solved greedily. Let $\tilde{\Sigma}$ be the current posterior covariance given the samples already chosen. Adding sample $j$ reduces the posterior trace of the failed entries by

$$
\Delta_j = \frac{\left\| \tilde{\Sigma}_{\mathcal{L} j} \right\|^2}{\tilde{\Sigma}_{jj} + \nu}, \tag{6}
$$

after which $\tilde{\Sigma}$ is updated by the rank-one correction $\tilde{\Sigma} \leftarrow \tilde{\Sigma} - \tilde{\Sigma}_{:j}\tilde{\Sigma}_{j:} / (\tilde{\Sigma}_{jj} + \nu)$. The unconstrained greedy rule, which repeatedly adds the sample with the largest $\Delta_j$, serves as a reference and is called "free slots" below.

Free slots wake nodes many times per period, which is impractical, so the main design keeps one burst per node. At each step it either opens a burst on a sleeping node or extends an existing burst by one sample at either end. An opening is evaluated both for a single sample and for blocks of $b \in \{2, 4, 8\}$ consecutive samples, whose joint gain $\operatorname{tr}\!\left(\tilde{\Sigma}_{\mathcal{L}B} (\tilde{\Sigma}_{BB} + \nu I)^{-1} \tilde{\Sigma}_{B\mathcal{L}}\right)$ is computed exactly. Without this look-ahead, a large $c$ would make every single-sample opening look unattractive and the design would stall.

When wake-ups cost energy, moves are ranked by gain per unit of energy. Extending a burst costs 1; opening a burst of $b$ samples costs $b + c$; closing the last gap of a burst, so that the node records continuously, costs $1 - c$, because the node no longer has to wake. Block openings are evaluated lazily: their ratios are kept in a priority queue and recomputed only when a stale value could still be the best (Leskovec et al., 2007). The greedy pass stops when no move fits in the remaining budget. For $P = 64$, a final coordinate-descent sweep then shifts the phase of each burst to reduce $r_{cs}$ further at unchanged energy.

The period $P$ is also a design variable. Schedules are designed for $P = 64k$ with $k \in \{1, 2, 4, 8\}$ at the same energy rate (3) and compared by their $r_{cs}$; a longer period lets a node record one longer burst and wake less often. Section 5.3 shows that, for the designed schedules, this freedom turns out to be unnecessary. When a further node fails after deployment, the existing schedule can either be kept with that node removed or be redesigned for the enlarged set of failed sensors; Section 5.4 shows when the second option is worth it.

The trace criterion is not submodular, but it is approximately supermodular, which bounds the loss of greedy selection for unconstrained choices of samples (Chamon and Ribeiro, 2017). The burst constraint and the wake-up cost fall outside the known guarantees, so the design is a principled heuristic whose quality is measured in Section 5.3 against simpler rules. With incremental updates of the gains (Appendix C), one design takes about a second for Hardanger (12 survivors × 64 samples) and a few minutes for HBTA (40–49 survivors × 64 samples).
