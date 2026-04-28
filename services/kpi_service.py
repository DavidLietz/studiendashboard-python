"""KPI-Berechnung für das Studien-Dashboard.

Das Modul definiert eine abstrakte KPI-Service-Schnittstelle und eine konkrete
Implementierung für ECTS-Fortschritt, Studientempo, gewichteten Notenschnitt,
Notentrend und offene Prüfungsleistungen.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional

from domain.entities import Modul, Studiengang
from domain.enums import LeistungsStatus, ModulStatus


class IKPIService(ABC):
    """Schnittstelle für alle KPI-Berechnungen des Dashboards."""

    @abstractmethod
    def ects_fortschritt(self, studiengang: Studiengang) -> float:
        pass

    @abstractmethod
    def studientempo(self, studiengang: Studiengang) -> tuple[int, int]:
        pass

    @abstractmethod
    def gewichteter_schnitt(self, studiengang: Studiengang) -> Optional[float]:
        pass

    @abstractmethod
    def notentrend(self, studiengang: Studiengang) -> dict[int, float]:
        pass

    @abstractmethod
    def offene_pruefungen(self, studiengang: Studiengang) -> list[dict]:
        pass


class DefaultKPIService(IKPIService):
    """Konkrete KPI-Berechnung für den Studien-Dashboard-Prototypen."""

    def ects_fortschritt(self, studiengang: Studiengang) -> float:
        """Berechnet den Anteil der abgeschlossenen ECTS am Gesamtstudium."""
        abgeschlossene_ects = 0

        for semester in studiengang.semester:
            for modul in semester.module:
                if modul.status == ModulStatus.ABGESCHLOSSEN:
                    abgeschlossene_ects += modul.ects

        if studiengang.gesamt_ects == 0:
            return 0.0

        return abgeschlossene_ects / studiengang.gesamt_ects

    def studientempo(self, studiengang: Studiengang) -> tuple[int, int]:
        """Berechnet Ist/Soll-ECTS für das zuletzt vorhandene Semester."""
        if not studiengang.semester:
            return 0, 0

        aktuelles_semester = max(studiengang.semester, key=lambda s: s.semester_nr)

        ist_ects = 0
        for modul in aktuelles_semester.module:
            if modul.status == ModulStatus.ABGESCHLOSSEN:
                ist_ects += modul.ects

        return ist_ects, aktuelles_semester.geplante_ects

    def gewichteter_schnitt(self, studiengang: Studiengang) -> Optional[float]:
        """Berechnet den aktuellen gewichteten Gesamtnotenschnitt nach ECTS."""
        gewichtete_summe = 0.0
        ects_summe = 0

        for semester in studiengang.semester:
            for modul in semester.module:
                note = self._erste_note_des_moduls(modul)
                if note is not None:
                    gewichtete_summe += modul.ects * note
                    ects_summe += modul.ects

        if ects_summe == 0:
            return None

        return gewichtete_summe / ects_summe

    def notentrend(self, studiengang: Studiengang) -> dict[int, float]:
        """Berechnet den kumulierten gewichteten Gesamtschnitt bis zu jedem Semester.

        Beispiel:
        Semester 1 -> Schnitt aller benoteten Module bis Semester 1
        Semester 2 -> Schnitt aller benoteten Module bis Semester 2
        """

        gewichtete_summe = 0.0
        ects_summe = 0
        trend: dict[int, float] = {}

        semester_sortiert = sorted(studiengang.semester, key=lambda s: s.semester_nr)

        for semester in semester_sortiert:
            for modul in semester.module:
                note = self._erste_note_des_moduls(modul)
                if note is not None:
                    gewichtete_summe += modul.ects * note
                    ects_summe += modul.ects

            if ects_summe > 0:
                trend[semester.semester_nr] = gewichtete_summe / ects_summe

        return trend

    def offene_pruefungen(self, studiengang: Studiengang) -> list[dict]:
        """Ermittelt alle noch nicht bestandenen Prüfungsleistungen."""
        offene = []

        for semester in studiengang.semester:
            for modul in semester.module:
                for pruefung in modul.pruefungsleistungen:
                    if pruefung.status != LeistungsStatus.BESTANDEN:
                        offene.append(
                            {
                                "Semester": semester.semester_nr,
                                "Modul": modul.titel,
                                "Prüfungsart": pruefung.typ(),
                                "Status": pruefung.status.value,
                                "ECTS": modul.ects,
                            }
                        )

        return offene

    def _erste_note_des_moduls(self, modul: Modul) -> Optional[float]:
        """Gibt die erste vorhandene Note eines Moduls zurück."""
        for pruefung in modul.pruefungsleistungen:
            for versuch in pruefung.versuche:
                if versuch.note is not None:
                    return versuch.note.wert
        return None