# 4. Data and protocol

*Bản nháp 03/10/2026, viết từ `PAPER_SKELETON_EN.md` mục 4; mô tả cầu đã đối chiếu với VS3.*

The method is evaluated on two bridges whose dynamics, sampling rates and excitation differ. Every evaluation is blind: statistics are learned from healthy records, and errors are measured on records that played no part in learning, including records from damaged states. Partial recording is simulated by masking samples of fully recorded records, so that the true signals at the failed locations are known and the error can be measured exactly.

## 4.1. Structures and data

The Hardanger Bridge in Norway is a suspension bridge with a main span of 1310 m. It carries 20 accelerometer nodes on the deck and the pylon tops, each measuring lateral and vertical acceleration; the two directions are analysed separately, at a sampling rate of 2 Hz. The lagged covariances are learned from 307 healthy records of 30 min (low wind, storms Tor and Roar, and a routine campaign). The 26 records of storms Ole and Urd, during which all twenty sensors were recording, are held out as blind test records.

The Hell Bridge Test Arena (HBTA) in Norway is a 35 m steel railway truss used as a test bed for damage detection. It carries 58 vertical accelerometer channels on the deck and the side walls, recorded at 100 Hz and band-pass filtered to 0.5–40 Hz. The covariances are learned from 10 undamaged records with shaker excitation, both sine sweeps and broadband noise, at two shaker positions. Two sets of damaged records are used for testing. The first contains five sweep records at shaker position P1, each split into three segments, and is used only for the comparison of reconstruction priors. The second contains eight pairs of records at position P2, one pair per damage state DS1–DS8, each pair with broadband-noise excitation (NM) and sine-sweep excitation (SM). Because both members of a pair share the structure, the damage state and the shaker position, this set isolates the effect of the bandwidth of the excitation. Table 1 summarises both structures.

## 4.2. Test scenarios

Failure patterns combine a real outage with structured and random losses. On Hardanger they are the outage of Storm Nina, which removed both sides of four stations (8 of 20 sensors), the loss of 8 sensors on one side of the deck and random losses of 8 sensors (three draws for the comparison of priors, one for the schedule experiments), so that 12 sensors survive in each case. On HBTA they are random and clustered losses of 18 channels, the loss of one side wall (9 channels) and the loss of one deck row (10 channels), leaving 40–49 survivors.

For the comparison of priors, the survivors are sampled at random, in synchronised bursts or in staggered bursts, with recording fraction $q \in \{0.5, 0.25, 0.1\}$ on Hardanger (90 cases over both directions) and $q \in \{0.5, 0.25\}$ on HBTA. The schedule experiments use $q \in \{0.25, 0.1\}$. The wake-up cost is $c \in \{0, 2, 8, 32\}$. By (2) and Appendix B, this range covers a node waking from deep sleep at 2 Hz ($c \approx 2$–4) and a node waking from light sleep at 100 Hz ($c \approx 1$–2), as listed in Table 2. Deep sleep at 100 Hz implies $c \approx 90$–200, outside the tested range; it is returned to in Section 6. Schedule periods range from 64 to 512 samples on Hardanger (32 s to 4.3 min) and from 64 to 256 samples on HBTA (0.64 s to 2.56 s). Robustness to a further failure (Section 5.4) is tested at $q = 0.25$ and $c \in \{0, 8\}$, removing either the survivor to which the design gave the most samples or one of three randomly chosen survivors.

## 4.3. Baselines and error metric

For the choice of reconstruction prior (Section 5.1), the Gaussian estimator is compared with baselines that each get a fair chance:
- per-node sparse recovery in an overcomplete DCT basis by orthogonal matching pursuit, followed by a spatial FIR filter;
- joint-sparse recovery across nodes by simultaneous orthogonal matching pursuit, followed by the same filter;
- linear interpolation followed by an FIR filter re-trained on interpolated healthy data;
- a sequential Gaussian estimator that first completes each survivor in time and then reconstructs the failed sensors in space;
- a Gaussian estimator that uses spatial information only.

For schedule design (Section 5.3), designed schedules are compared at equal energy (3) with:
- a synchronised duty cycle, in which all survivors record the same burst;
- a staggered duty cycle with random phases (median over five draws);
- equal-length bursts with phases optimised for $r_{cs}$;
- a naive concentration rule that gives the whole budget to $k$ randomly chosen survivors in equal bursts, with the best $k$ selected on the test records, which favours this rule;
- the free-slot design as an unconstrained reference.

The error metric is the normalised mean-square error (NMSE) of the reconstructed signals at the failed sensors: the squared error summed over all failed sensors and windows of a record, divided by the energy of their true signals. It is computed on each blind test record and summarised by the median over records. Values above 1 are worse than predicting zero. Each schedule is also characterised by its index $r_{cs}$ and its number of wake-ups per 64 samples.
