"""Gemeinsames: Importpfad und die Mini-Instanz „Gabel“, an der von Hand nachgerechnet wird."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fbr_netz import netz_aus  # noqa: E402

GABEL = [(0, 1), (1, 2), (2, 3), (1, 4)]


@pytest.fixture
def gabel():
    """Baum mit 5 Stationen: 0-1, 1-2, 2-3, 1-4. Von Hand: weiteste Station je Start 3, 2, 2, 3, 3; bester Start 1 oder 2 (2 Runden)."""
    return netz_aus(5, GABEL)
