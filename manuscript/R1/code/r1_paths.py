"""Paths for the R1 revision.  Everything written goes under manuscript/R1; the original project is read only.

ORIG_DATA : original data folder (holds cache/hardanger_timeseries_2hz.npz), read only
ORIG_RES  : original results of the submitted version, read only
R1        : manuscript/R1 ;  RES = R1/results (all new output) ;  FIG = R1/figures
"""
from pathlib import Path

R1 = Path(__file__).resolve().parents[1]
PROJECT = R1.parents[1]
ORIG_DATA = PROJECT / "feasibility" / "data"
ORIG_RES = PROJECT / "feasibility" / "results"
RES = R1 / "results"
FIG = R1 / "figures"
HBTA_H5 = Path(r"E:\09 VERY BIG DATA\05_Bridge_Hell_Railway_Truss\DATA\data_100Hz.h5")
