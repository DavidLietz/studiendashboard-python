"""Statuswerte für Module und Prüfungsleistungen."""

from enum import Enum


class ModulStatus(str, Enum):
    """Mögliche Bearbeitungsstände eines Moduls."""

    GEPLANT = "geplant"
    AKTIV = "aktiv"
    ABGESCHLOSSEN = "abgeschlossen"


class LeistungsStatus(str, Enum):
    """Mögliche Zustände einer Prüfungsleistung."""

    OFFEN = "offen"
    BESTANDEN = "bestanden"
    NICHT_BESTANDEN = "nicht_bestanden"