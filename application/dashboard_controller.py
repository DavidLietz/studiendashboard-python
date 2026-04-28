"""Application-Schicht des Studien-Dashboard-Prototypen.

Der DashboardController koordiniert den zentralen Anwendungsfall:
Studiendaten laden, Kennzahlen berechnen lassen und die Ergebnisse
als UI-nahes DashboardViewModel bereitstellen.
"""

import pandas as pd

from application.view_models import DashboardViewModel
from persistence.repositories import StudienRepository
from services.kpi_service import IKPIService
from domain.entities import Studiengang


class DashboardController:
    """Koordiniert den Dashboard-Anwendungsfall.

    Der Controller lädt Studiendaten über das Repository, ruft den KPI-Service auf
    und erzeugt daraus ein ViewModel für die Streamlit-Oberfläche.
    """

    def __init__(self, repository: StudienRepository, kpi_service: IKPIService):
        self.repository = repository
        self.kpi_service = kpi_service

    def get_dashboard(self, studiengang_id: str) -> DashboardViewModel:
        """Erzeugt das vollständige ViewModel für einen Studiengang."""
        studiengang = self.repository.get_studiengang(studiengang_id)

        fortschritt = self.kpi_service.ects_fortschritt(studiengang)
        tempo_ist, tempo_soll = self.kpi_service.studientempo(studiengang)
        notenschnitt = self.kpi_service.gewichteter_schnitt(studiengang)
        notentrend = self.kpi_service.notentrend(studiengang)
        offene_pruefungen = self.kpi_service.offene_pruefungen(studiengang)

        abgeschlossene_ects = round(fortschritt * studiengang.gesamt_ects)

        return DashboardViewModel(
            ects_text=f"{abgeschlossene_ects}/{studiengang.gesamt_ects}",
            tempo_text=f"{tempo_ist}/{tempo_soll} ECTS",
            fortschritt_prozent=fortschritt,
            notenschnitt_text="-" if notenschnitt is None else f"{notenschnitt:.2f}",
            notentrend_daten=self._build_notentrend_dataframe(notentrend),
            offene_pruefungen=offene_pruefungen,
            modul_tabelle=self._build_modul_tabelle(studiengang),
        )

    def _build_notentrend_dataframe(self, notentrend: dict[int, float]) -> pd.DataFrame:
        """Wandelt den berechneten Notentrend in eine tabellarische UI-Struktur um."""
        if not notentrend:
            return pd.DataFrame(columns=["Semester", "Gesamtschnitt bis Semester"])

        return pd.DataFrame(
            [
                {
                    "Semester": semester,
                    "Gesamtschnitt bis Semester": wert,
                }
                for semester, wert in sorted(notentrend.items())
            ]
        )

    def _build_modul_tabelle(self, studiengang: Studiengang) -> pd.DataFrame:
        """Erzeugt die Detailtabelle aller Module, Prüfungsleistungen und Versuche."""
        rows = []

        for semester in studiengang.semester:
            for modul in semester.module:
                for pruefung in modul.pruefungsleistungen:
                    note = "-"
                    versuch_nr = "-"
                    datum = "-"

                    for versuch in pruefung.versuche:
                        versuch_nr = versuch.versuch_nr
                        datum = versuch.datum or "-"
                        if versuch.note is not None:
                            note = versuch.note.wert
                        break

                    rows.append(
                        {
                            "Semester": semester.semester_nr,
                            "Modul": modul.titel,
                            "ECTS": modul.ects,
                            "Prüfungsart": pruefung.typ(),
                            "Status": pruefung.status.value,
                            "Note": note,
                            "Versuch": versuch_nr,
                            "Datum": datum,
                        }
                    )

        return pd.DataFrame(rows)