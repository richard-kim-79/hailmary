"""
hailmary — MitoAge Clock Prototype

Mitochondrial aging clock from Olink plasma proteomics (143 MitoCarta × Olink proteins).
Implements mAge methodology: ElasticNet, Cox PHM, subsystem clocks, switch-on drug analysis.

Reference: Abudayyeh, Gootenberg, Gladyshev et al. (2026) mAge medRxiv.
MitoCarta 3.0: Rath et al. (2021) Nucleic Acids Res.
"""

__version__ = "0.1.0"

from hailmary import models
from hailmary import data
from hailmary import utils
