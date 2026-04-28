# Studien-Dashboard

Prototypisches Studien-Dashboard im Rahmen des Portfolios  
„Objektorientierte und funktionale Programmierung mit Python“.

## Ziel des Prototypen

Das Dashboard gibt einen schnellen Überblick über den Studienfortschritt und zeigt beispielhaft zentrale Kennzahlen sowie Detailinformationen zu Modulen und Prüfungsleistungen.

Dargestellt werden:

- erreichte ECTS im Verhältnis zu den Gesamt-ECTS
- ein Fortschrittsbalken für den Gesamtfortschritt im Studium
- Studientempo im aktuellen Semester
- aktueller gewichteter Notenschnitt
- Entwicklung des gewichteten Gesamtschnitts über die Semester
- offene Prüfungsleistungen
- Modul- und Prüfungstabelle

## Architektur

Der Prototyp ist in mehrere Schichten aufgeteilt:

- `domain`: fachliche Entity-Klassen, z. B. Studiengang, Semester, Modul, Prüfungsleistung, Versuch und Note
- `application`: Controller und ViewModel für den Dashboard-Anwendungsfall
- `services`: Schnittstelle und Implementierung zur Berechnung der KPIs
- `persistence`: Repository-Schnittstelle und SQLite-Implementierung
- `app.py`: Streamlit-Oberfläche mit der UI-Klasse `DashboardApp`

Die Streamlit-Oberfläche greift nicht direkt auf die Datenbank oder die KPI-Berechnung zu. Stattdessen ruft sie den `DashboardController` auf. Dieser lädt die Daten über das Repository, nutzt den KPI-Service und erzeugt ein ViewModel für die Anzeige.

## Projektstruktur

```text
studiendashboard/
  app.py
  requirements.txt
  README.md
  .gitignore

  application/
    __init__.py
    dashboard_controller.py
    view_models.py

  domain/
    __init__.py
    entities.py
    enums.py

  persistence/
    __init__.py
    repositories.py
    sqlite_repository.py

  services/
    __init__.py
    kpi_service.py
```

## Voraussetzungen

- Python 3.12 oder neuer
- Internetverbindung zur Installation der Python-Abhängigkeiten
- aktuelles Windows-Betriebssystem für den getesteten Installationsweg

## Installation und Start

Im Projektordner `studiendashboard` werden die folgenden Befehle ausgeführt:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Nach dem Start öffnet sich das Dashboard im Browser. Falls dies nicht automatisch geschieht, kann die im Terminal angezeigte lokale Streamlit-Adresse manuell im Browser geöffnet werden.

## Beispieldaten

Beim ersten Start erzeugt die Anwendung automatisch eine SQLite-Datenbank mit Beispieldaten unter:

```text
data/studium.db
```

Die Beispieldaten dienen der Demonstration des Prototypen und ermöglichen das Testen der Kennzahlen, Visualisierungen und Tabellen ohne manuelle Dateneingabe.

## Erneuter Start

Wenn die virtuelle Umgebung bereits erstellt und die Abhängigkeiten installiert wurden, genügt folgender Befehl:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```