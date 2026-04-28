"""Streamlit-Oberfläche für den Studien-Dashboard-Prototypen.

Die Datei bildet die UI-Schicht der in Phase 2 beschriebenen Gesamtarchitektur.
Die eigentliche Anwendungslogik liegt im DashboardController; Datenzugriff und
KPI-Berechnung werden über Repository- und Service-Klassen gekapselt.
"""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from application.dashboard_controller import DashboardController
from application.view_models import DashboardViewModel
from persistence.sqlite_repository import SQLiteStudienRepository
from services.kpi_service import DefaultKPIService


class DashboardApp:
    """Rendert das Studien-Dashboard mit Streamlit.

    Die Klasse hält bewusst nur die UI-Verantwortung. Sie fordert das fertige
    DashboardViewModel beim Controller an und stellt dessen Werte als KPI-
    Kacheln, Fortschrittsanzeige, Diagramm und Tabellen dar.
    """

    def __init__(self, controller: DashboardController, studiengang_id: str = "AI-BSC"):
        self.controller = controller
        self.studiengang_id = studiengang_id

    def run(self) -> None:
        """Startet die Streamlit-Anwendung und rendert das Dashboard."""
        st.set_page_config(
            page_title="Studien-Dashboard",
            page_icon="📚",
            layout="wide",
        )

        view_model = self.controller.get_dashboard(self.studiengang_id)
        self.render_dashboard(view_model)

    def render_dashboard(self, view_model: DashboardViewModel) -> None:
        """Rendert alle sichtbaren Bereiche des Dashboards."""
        st.title("Studien-Dashboard")

        self._render_kpis(view_model)

        left, right = st.columns([1, 1], gap="large")

        with left:
            self._render_progress(view_model)
            self._render_open_exams(view_model)

        with right:
            self._render_grade_trend(view_model)

        self._render_module_table(view_model)

    def _render_kpis(self, view_model: DashboardViewModel) -> None:
        """Zeigt die vier zentralen KPI-Kacheln im oberen Dashboardbereich."""
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("ECTS", view_model.ects_text)
        col2.metric("Tempo", view_model.tempo_text)
        col3.metric("Notenschnitt", view_model.notenschnitt_text)
        col4.metric("Offene Prüfungen", str(len(view_model.offene_pruefungen)))

    def _render_progress(self, view_model: DashboardViewModel) -> None:
        """Zeigt den ECTS-Gesamtfortschritt als Fortschrittsbalken."""
        with st.container(border=True):
            st.subheader("Studienfortschritt")
            st.progress(min(max(view_model.fortschritt_prozent, 0.0), 1.0))
            st.caption(f"{view_model.fortschritt_prozent:.1%} des Studiums abgeschlossen")

    def _render_open_exams(self, view_model: DashboardViewModel) -> None:
        """Zeigt offene Prüfungsleistungen als kompakte Planungsliste."""
        with st.container(border=True):
            st.subheader("Offene Prüfungsleistungen")
            if not view_model.offene_pruefungen:
                st.success("Aktuell sind keine offenen Prüfungsleistungen vorhanden.")
            else:
                st.dataframe(
                    view_model.offene_pruefungen,
                    use_container_width=True,
                    hide_index=True,
                    height=160,
                )

    def _render_grade_trend(self, view_model: DashboardViewModel) -> None:
        """Visualisiert die Entwicklung des gewichteten Gesamtschnitts."""
        with st.container(border=True):
            st.subheader("Notentrend")

            if view_model.notentrend_daten.empty:
                st.info("Für den Notentrend liegen noch keine Noten vor.")
                return

            st.markdown(
                """
                <div style="
                    font-weight: 600;
                    font-size: 16px;
                    margin-top: 4px;
                    margin-bottom: 14px;
                ">
                    Entwicklung des gewichteten Gesamtschnitts
                </div>
                """,
                unsafe_allow_html=True,
            )

            fig = go.Figure()
            fig.add_trace(
                go.Scatter(
                    x=view_model.notentrend_daten["Semester"],
                    y=view_model.notentrend_daten["Gesamtschnitt bis Semester"],
                    mode="lines+markers",
                    name="Gesamtschnitt bis Semester",
                    showlegend=False,
                    line=dict(width=3),
                    marker=dict(size=8),
                )
            )

            semester_values = view_model.notentrend_daten["Semester"].tolist()

            fig.update_xaxes(
                tickmode="array",
                tickvals=semester_values,
                ticktext=[f"Semester {int(s)}" for s in semester_values],
                title_text="Semester",
            )
            fig.update_yaxes(autorange="reversed", title_text="Notenschnitt")
            fig.update_layout(
                title_text="",
                height=280,
                margin=dict(l=20, r=20, t=10, b=20),
                showlegend=False,
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False},
            )

    def _render_module_table(self, view_model: DashboardViewModel) -> None:
        """Zeigt die Detailtabelle aller Module und Prüfungsleistungen."""
        st.subheader("Module und Prüfungsleistungen")
        st.dataframe(
            view_model.modul_tabelle,
            use_container_width=True,
            hide_index=True,
        )


def build_app() -> DashboardApp:
    """Erzeugt die App inklusive Repository, KPI-Service und Controller."""
    repository = SQLiteStudienRepository()
    kpi_service = DefaultKPIService()
    controller = DashboardController(repository, kpi_service)
    return DashboardApp(controller)


def main() -> None:
    """Einstiegspunkt für `streamlit run app.py`."""
    build_app().run()


if __name__ == "__main__":
    main()