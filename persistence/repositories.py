"""Abstrakte Repository-Schnittstelle für den Zugriff auf Studiendaten.

Das Modul definiert die Persistenz-Schnittstelle des Studien-Dashboards.
Konkrete Implementierungen, zum Beispiel SQLiteStudienRepository, können diese
Schnittstelle nutzen, ohne dass Controller oder Services die konkrete
Speichertechnik kennen müssen.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from domain.entities import Pruefungsleistung, Semester, Studiengang, Modul


class StudienRepository(ABC):
    """Abstrakte Repository-Schnittstelle für den Zugriff auf Studiendaten."""

    @abstractmethod
    def get_studiengang(self, studiengang_id: str) -> Studiengang:
        """Lädt einen Studiengang anhand seiner ID."""
        pass

    @abstractmethod
    def list_semester(self, studiengang_id: str) -> list[Semester]:
        """Lädt alle Semester eines Studiengangs."""
        pass

    @abstractmethod
    def list_module(self, studiengang_id: str) -> list[Modul]:
        """Lädt alle Module eines Studiengangs."""
        pass

    @abstractmethod
    def list_pruefungsleistungen(self, modul_id: str) -> list[Pruefungsleistung]:
        """Lädt alle Prüfungsleistungen eines Moduls."""
        pass

    @abstractmethod
    def save_studiengang(self, studiengang: Studiengang) -> None:
        """Speichert einen Studiengang inklusive untergeordneter Objekte."""
        pass