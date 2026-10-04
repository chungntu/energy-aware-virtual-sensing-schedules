# Tables

*Tạo ngày 03/10/2026. Số liệu tính bởi `feasibility/code/make_tables.py` (Bảng 1 phần số bản ghi, Bảng 3, Bảng 4); Bảng 2 và B1 lấy từ `FEASIBILITY_TEST.md` mục 15. Bảng 3–4 đã cập nhật sau khi sửa cách tính năng lượng (nút ghi trọn chu kỳ không tốn lần đánh thức nào) và chạy lại ngày 03/10/2026; số cũ lưu ở `feasibility/un_use/results_v1_accounting_bug/`.*

---

**Table 1.** Structures, data and test scenarios.

| | Hardanger Bridge | Hell Bridge Test Arena (HBTA) |
|---|---|---|
| Structure | Suspension bridge, 1310 m main span (Norway) | Steel railway truss, 35 m (Norway; damage test bed) |
| Excitation | Ambient wind | Shaker: broadband noise (NM) and sine sweep (SM) |
| Sensors used | 20 accelerometer nodes on the deck and pylon tops; lateral and vertical axes analysed separately | 58 vertical channels (deck and walls) |
| Sampling rate | 2 Hz | 100 Hz (band-pass 0.5–40 Hz) |
| Training records (healthy) | 307 records of 30 min (2015–2016 and a 2014 campaign): low wind, storms Tor and Roar | 10 undamaged records, NM and SM at two shaker positions |
| Blind test records | 26 records of 30 min from storms Ole and Urd | P2: 8 damage states (DS1–DS8) × {NM, SM}, 8192 samples each; P1: 5 damaged sweep records × 3 segments (Section 5.1 only) |
| Failure patterns | Storm Nina outage (8 of 20); one deck side (8); random (8; three draws in Section 5.1, one in Sections 5.3–5.4) | Random (18); cluster (18); one wall (9); one deck row (10) |
| Surviving sensors | 12 | 40–49 |
| Recording fraction q | 0.5, 0.25, 0.1 (Section 5.1); 0.25, 0.1 (Sections 5.3–5.4) | 0.5, 0.25 (Section 5.1); 0.25, 0.1 (Sections 5.3–5.4) |
| Wake-up cost c | 0, 2, 8, 32 | 0, 2, 8, 32 |
| Schedule period P (samples) | 64, 128, 256, 512 (32 s to 4.3 min) | 64, 128, 256 (0.64 s to 2.56 s) |
| Estimation window W | 64 samples | 64 samples |
| Nugget ν (grouped CV on healthy data) | SNR-aware, ν_t = ν0 · s / e_w | Fixed 3 × 10⁻⁴ |

*Đã đối chiếu với VS3 (`manuscript/tables/table1_structures.md` của VS3) ngày 03/10: nhịp chính 1310 m, 20 nút trên mặt cầu và đỉnh tháp (H10, H11), dữ liệu 2015–2016; HBTA giàn thép 35 m. Bão Nina làm mất cả hai bên của bốn trạm H1, H3, H9, H11.*

---

**Table 2.** Wake-up cost c ≈ t_wake · f_s for common sleep modes, taking the power during wake-up equal to the power during recording.

| Wake-up scenario | t_wake | c at 2 Hz (Hardanger) | c at 100 Hz (HBTA) |
|---|---|---|---|
| Sensor only, standby → measurement (node stays on) | ≈ 10–20 ms | 0.02–0.04 | 1–2 |
| Light sleep: node keeps its clock synchronised, sensor wakes from sleep | ≈ 16 ms (+ ≈ 1 ms radio) | ≈ 0.03 | ≈ 2 |
| Deep sleep: full node restart | ≈ 0.9 s | ≈ 2 | ≈ 90 |
| Deep sleep + improved pre-sensing synchronisation (< 1 s reported) | ≈ 1–2 s | ≈ 2–4 | ≈ 100–200 |
| Deep sleep + legacy pre-sensing synchronisation (≈ 30 s in field deployments) | ≈ 30 s | ≈ 60 | ≈ 3000 |

*Note.* Sensor-only duty cycling saves almost nothing: the accelerometer draws about 0.2 mA, the node 170–180 mA. The tested grid c ∈ {0, 2, 8, 32} covers light sleep at both rates and deep sleep at 2 Hz. Component times and sources are in Table B1.

---

**Table 3.** Gain of designed schedules at equal energy E = Σ(samples + c · wake-ups). Ratios are NMSE of the rule divided by NMSE of the design (> 1 means the design is better); median (range) over cells. Cells: Hardanger 2 axes × 3 failure patterns × 2 values of q; HBTA 4 failure patterns × 2 values of q. Period P = 64.

(a) Wake-up cost.

| Data | c | Cells | Staggered / designed | Design better | Synchronised / designed | Naive concentration (oracle k) / designed | Wake-ups, designed / staggered |
|---|---|---|---|---|---|---|---|
| Hardanger | 0 | 12 | 1.40× (1.23–2.36) | 12/12 | 4.34× (2.31–13.75) | – | 0.83 |
| Hardanger | 2 | 12 | 1.67× (1.36–2.91) | 12/12 | 5.25× (2.97–16.97) | 1.41× (1.25–1.94) | 0.42 |
| Hardanger | 8 | 12 | 2.92× (1.97–5.65) | 12/12 | 8.43× (5.15–32.91) | 1.57× (1.48–2.53) | 0.17 |
| Hardanger | 32 | 12 | 17.35× (3.54–139.56) | 12/12 | 39.31× (13.08–418.21) | 2.22× (1.12–5.58) | 0.08 |
| HBTA NM | 0 | 8 | 1.35× (1.15–1.65) | 8/8 | 17.06× (8.27–78.00) | – | 1.00 |
| HBTA NM | 2 | 8 | 1.63× (1.16–2.13) | 8/8 | 19.59× (10.94–79.00) | 1.47× (1.15–1.95) | 0.52 |
| HBTA NM | 8 | 8 | 2.13× (1.22–2.75) | 8/8 | 28.39× (12.04–98.93) | 1.57× (1.11–1.86) | 0.17 |
| HBTA NM | 32 | 8 | 2.37× (1.41–8.32) | 8/8 | 33.29× (13.26–177.70) | 1.12× (1.04–1.27) | 0.02 |
| HBTA SM | 0 | 8 | 1.51× (1.08–1.68) | 8/8 | 16.25× (7.92–70.95) | – | 1.00 |
| HBTA SM | 2 | 8 | 1.80× (1.13–2.10) | 8/8 | 18.85× (12.11–77.82) | 1.77× (1.15–1.94) | 0.52 |
| HBTA SM | 8 | 8 | 2.54× (1.15–3.36) | 8/8 | 31.04× (16.42–85.92) | 1.86× (1.08–2.35) | 0.17 |
| HBTA SM | 32 | 8 | 3.66× (1.42–10.71) | 8/8 | 67.45× (20.40–155.56) | 1.19× (1.10–1.60) | 0.02 |

(b) Schedule period. Median NMSE of the staggered schedule with P = 64 divided by NMSE of the design with period P, at equal energy per 64 samples.

| Data | c | P = 64 | 128 | 256 | 512 |
|---|---|---|---|---|---|
| Hardanger | 0 | **1.28×** | 1.17× | 1.03× | 0.74× |
| Hardanger | 8 | **2.87×** | 2.72× | 2.51× | 2.30× |
| Hardanger | 32 | 18.34× | **18.35×** | 13.50× | 15.70× |
| HBTA NM | 0 | **1.30×** | 1.17× | 1.10× | – |
| HBTA NM | 8 | **2.25×** | 1.79× | 1.71× | – |
| HBTA NM | 32 | 2.58× | 2.57× | **2.61×** | – |
| HBTA SM | 0 | **1.40×** | 1.19× | 1.00× | – |
| HBTA SM | 8 | **2.56×** | 2.19× | 2.01× | – |
| HBTA SM | 32 | 3.95× | 3.93× | **4.01×** | – |

*Note.* The design is better than the staggered, synchronised and naive-concentration rules in all 84 cells of panel (a). In panel (b), the best period (bold) is P = 64 for c ≤ 8; at c = 32 the differences between periods are within 3 % except on Hardanger at P ≥ 256. A period longer than the estimation window therefore brings no gain once whole-period recording is charged no wake-up: at high c the design already lets the selected nodes record continuously. (Before the accounting fix, longer periods appeared to help at c = 32; that was an artefact.) A naive staggered schedule with a longer period does improve on P = 64 when c ≥ 8 (Hardanger c = 32: 3.1–6.0×), but it stays well below the design.

---

**Table 4.** Robustness to one additional sensor failure (P = 64, q = 0.25). "Old" = the design for the original failure pattern with the new failed node's samples removed and nothing re-allocated; "redesigned" = a new design for the enlarged failure pattern at the same energy per survivor. "Heaviest" = the node to which the design gave the most samples; "random" = 3 random survivors. Ratios of median NMSE, median (range).

| Data | c | Extra failed node | Cells | Staggered / old | Old better than staggered | Old / redesigned | Staggered / redesigned |
|---|---|---|---|---|---|---|---|
| Hardanger | 0 | heaviest | 6 | 1.13× (0.79–1.89) | 3/6 | 1.47× (1.23–2.09) | 1.67× |
| Hardanger | 0 | random | 18 | 1.69× (1.07–2.31) | 18/18 | 0.94× (0.85–1.48) | 1.62× |
| Hardanger | 8 | heaviest | 6 | 1.58× (1.44–3.16) | 6/6 | 1.28× (1.16–2.54) | 2.46× |
| Hardanger | 8 | random | 18 | 2.77× (1.35–4.00) | 18/18 | 0.90× (0.80–3.00) | 2.58× |
| HBTA NM | 0 | heaviest | 4 | 1.20× (1.11–1.45) | 4/4 | 1.10× (1.05–1.17) | 1.29× |
| HBTA NM | 0 | random | 12 | 1.28× (1.15–1.79) | 12/12 | 1.01× (0.97–1.10) | 1.30× |
| HBTA NM | 8 | heaviest | 4 | 1.45× (1.26–2.05) | 4/4 | 1.05× (1.02–1.26) | 1.51× |
| HBTA NM | 8 | random | 12 | 1.53× (1.23–2.16) | 12/12 | 1.02× (0.96–1.17) | 1.54× |
| HBTA SM | 0 | heaviest | 4 | 1.28× (1.06–1.40) | 4/4 | 1.20× (1.15–1.24) | 1.56× |
| HBTA SM | 0 | random | 12 | 1.43× (1.18–1.81) | 12/12 | 1.05× (0.95–1.23) | 1.61× |
| HBTA SM | 8 | heaviest | 4 | 1.80× (1.06–2.15) | 4/4 | 1.28× (1.12–1.44) | 2.03× |
| HBTA SM | 8 | random | 12 | 1.91× (1.15–2.35) | 12/12 | 1.06× (0.82–1.35) | 2.10× |

*Note.* The old design beats the staggered schedule in 109 of 112 cells. The three losses are on Hardanger at c = 0 when the heaviest node fails. Ratios old/redesigned below 1 partly reflect unequal energy: a random failed node is often one the design kept asleep, so the old design keeps nearly the full budget, while the redesign is held to the smaller budget of the remaining survivors.

---

**Table B1** (Appendix B). Wake-up times of sensor-node components.

| Component | Time | Current | Source |
|---|---|---|---|
| ADXL355 MEMS accelerometer: standby → measurement | < 10 ms (2 g range, within 1 mg) | 200 µA measuring / 21 µA standby | ADXL354/ADXL355 datasheet Rev. 0, Table 2 "Turn On Time" |
| ADXL355: power-off → standby | < 10 ms | – | same |
| Epson M-A352 accelerometer (with Xnode): start-up from power-off / from sleep | 900 ms / 16 ms (max.) | sleep 1.3 mA typ. (2.0 mA max; datasheet); mean 13.2 mA; Xnode + M-A352 ≈ 180 mA | Epson M-A352AD datasheet; Veluthedath Shajihan et al. (2020), *Sensors* 20(15):4169 |
| Xnode: initialisation after wake-up | 0.92 s (sampling starts ≈ 0.9 s after trigger) | ≈ 170 mA sensing; 365 µA waiting | Fu et al. (2018), *Sensors* 18(12):4480 |
| Pre-sensing time synchronisation, Imote2/ISHMP | ≈ 30 s in field deployments (re-synchronisation on the Jindo Bridge); 6 s in the original laboratory implementation; clock drift ≈ 50 µs/s | – | Li et al. (2016), *SCHM* 23(3):470–486; Jang et al. (2010); Nagayama & Spencer (2007), Sec. 8.6 (6 s) |
| Improved synchronisation, Xnode | < 1 s (against 30 s for conventional pre-sensing synchronisation); sync error < 20 µs | – | Fu (2019), PhD dissertation, UIUC (duration); Fu et al. (2021), *SCHM* 28(1):e2643 (error) |
| CC2420 IEEE 802.15.4 radio: oscillator start-up | ≈ 1.0 ms typ. (16 pF load) | – | TI CC2420 datasheet SWRS041c, p. 12 |
