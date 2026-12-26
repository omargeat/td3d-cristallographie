import sys, json, numpy as np
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # tools/pdf3d
import fit_vues as FV
from build_td import figures, T
F=figures()
def proj(fid):
    M,o,n,up=FV.ajuste(fid); return M,o
