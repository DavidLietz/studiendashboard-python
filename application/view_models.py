"""ViewModels für die Übergabe von Anwendungsdaten an die UI."""

from dataclasses import dataclass

import pandas as pd


@dataclass
class DashboardViewModel:
    """UI-nahe Datenstruktur für das Studien-Dashboard.

    Das ViewModel enthält bereits aufbereitete Texte, Tabellen und Diagrammdaten,
    damit die Streamlit-Oberfläche keine fachliche Berechnungslogik enthalten muss.
    """

    ects_text: str
    tempo_text: str
    fortschritt_prozent: float
    notenschnitt_text: str
    notentrend_daten: pd.DataFrame
    offene_pruefungen: list[dict]
    modul_tabelle: pd.DataFrame