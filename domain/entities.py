"""Fachliche Entity-Klassen des Studien-Dashboards.

Die Klassen bilden die objektorientierte Modellierung aus der Konzeptionsphase
ab. Sie enthalten keine UI- oder Datenbanklogik, sondern beschreiben die
fachlichen Objekte des Studiums und deren Beziehungen.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional

from domain.enums import LeistungsStatus, ModulStatus


@dataclass(frozen=True)
class Note:
    """Value-Object für eine Note.

    Durch ein eigenes Objekt bleibt die Bedeutung des Notenwerts klarer als bei
    einer losen Zahl. Die Skala ist standardmäßig die deutsche Notenskala.
    """

    wert: float
    skala: str = "DE"


@dataclass
class Versuch:
    """Ein konkreter Prüfungsversuch zu einer Prüfungsleistung."""

    versuch_nr: int
    datum: Optional[str] = None
    punkte: Optional[float] = None
    bestanden: Optional[bool] = None
    note: Optional[Note] = None


class Pruefungsleistung(ABC):
    """Abstrakte Basisklasse für konkrete Prüfungsarten.

    Gemeinsame Attribute wie ID, Titel, Status und Versuche werden hier
    gebündelt. Konkrete Unterklassen wie Klausur oder Projekt liefern den
    jeweiligen Typ und können später um prüfungsspezifische Regeln erweitert
    werden.
    """

    def __init__(self, leistung_id: str, titel: str, status: LeistungsStatus):
        self.leistung_id = leistung_id
        self.titel = titel
        self.status = status
        self.versuche: list[Versuch] = []

    def add_versuch(self, versuch: Versuch) -> None:
        """Fügt der Prüfungsleistung einen Versuch hinzu."""
        self.versuche.append(versuch)

    @abstractmethod
    def typ(self) -> str:
        """Gibt den konkreten Typ der Prüfungsleistung zurück."""


class Klausur(Pruefungsleistung):
    """Konkrete Prüfungsleistung für eine Klausur."""

    def typ(self) -> str:
        return "Klausur"


class Projekt(Pruefungsleistung):
    """Konkrete Prüfungsleistung für ein Projekt."""

    def typ(self) -> str:
        return "Projekt"


class Hausarbeit(Pruefungsleistung):
    """Konkrete Prüfungsleistung für eine Hausarbeit."""

    def typ(self) -> str:
        return "Hausarbeit"


class Praesentation(Pruefungsleistung):
    """Konkrete Prüfungsleistung für eine Präsentation."""

    def typ(self) -> str:
        return "Praesentation"


@dataclass
class Modul:
    """Studienmodul mit ECTS, Status und zugehörigen Prüfungsleistungen."""

    modul_id: str
    titel: str
    ects: int
    status: ModulStatus
    pruefungsleistungen: list[Pruefungsleistung] = field(default_factory=list)

    def add_pruefungsleistung(self, pruefungsleistung: Pruefungsleistung) -> None:
        """Ordnet dem Modul eine Prüfungsleistung zu."""
        self.pruefungsleistungen.append(pruefungsleistung)


@dataclass
class Semester:
    """Semester eines Studiengangs mit geplanten ECTS und Modulen."""

    semester_nr: int
    start_datum: Optional[str] = None
    end_datum: Optional[str] = None
    geplante_ects: int = 30
    module: list[Modul] = field(default_factory=list)

    def add_modul(self, modul: Modul) -> None:
        """Ordnet dem Semester ein Modul zu."""
        self.module.append(modul)


@dataclass
class Studiengang:
    """Wurzelobjekt der fachlichen Struktur des Dashboards."""

    studiengang_id: str
    name: str
    start_datum: str
    gesamt_ects: int
    semester: list[Semester] = field(default_factory=list)

    def add_semester(self, semester: Semester) -> None:
        """Ordnet dem Studiengang ein Semester zu."""
        self.semester.append(semester)


class Ziel(ABC):
    """Abstrakte Basisklasse für fachliche Studienziele."""

    def __init__(self, ziel_id: str, name: str, beschreibung: str):
        self.ziel_id = ziel_id
        self.name = name
        self.beschreibung = beschreibung


class ZeitZiel(Ziel):
    """Ziel zur Überwachung eines angestrebten Abschlussdatums."""

    def __init__(self, ziel_id: str, name: str, beschreibung: str, ziel_datum: str):
        super().__init__(ziel_id, name, beschreibung)
        self.ziel_datum = ziel_datum


class NotenZiel(Ziel):
    """Ziel zur Überwachung eines angestrebten Notendurchschnitts."""

    def __init__(self, ziel_id: str, name: str, beschreibung: str, ziel_durchschnitt: float):
        super().__init__(ziel_id, name, beschreibung)
        self.ziel_durchschnitt = ziel_durchschnitt