"""SQLite-Persistenz für den Studien-Dashboard-Prototypen.

Dieses Modul enthält die konkrete Repository-Implementierung. Es kapselt
Schemaerstellung, Beispieldaten, Ladeoperationen und Speicherung der
fachlichen Domain-Objekte in einer lokalen SQLite-Datenbank.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Optional

from domain.entities import (
    Hausarbeit,
    Klausur,
    Modul,
    Note,
    Praesentation,
    Projekt,
    Pruefungsleistung,
    Semester,
    Studiengang,
    Versuch,
)
from domain.enums import LeistungsStatus, ModulStatus
from persistence.repositories import StudienRepository


class SQLiteStudienRepository(StudienRepository):
    """SQLite-Implementierung des StudienRepository.

    Die Klasse kapselt alle Datenbankzugriffe und erzeugt beim ersten Start
    eine kleine, realistische Beispiel-Datenbank für den Dashboard-Prototypen.
    """

    def __init__(self, db_path: str = "data/studium.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._ensure_schema()
        self._seed_if_empty()

    def _connect(self) -> sqlite3.Connection:
        """Öffnet eine SQLite-Verbindung und aktiviert zeilenbasierten Zugriff."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _ensure_schema(self) -> None:
        """Legt die benötigten Datenbanktabellen an, falls sie noch nicht existieren."""
        with self._connect() as conn:
            cur = conn.cursor()

            cur.execute("""
                CREATE TABLE IF NOT EXISTS studiengang (
                    studiengang_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    start_datum TEXT NOT NULL,
                    gesamt_ects INTEGER NOT NULL
                )
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS semester (
                    semester_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    studiengang_id TEXT NOT NULL,
                    semester_nr INTEGER NOT NULL,
                    start_datum TEXT,
                    end_datum TEXT,
                    geplante_ects INTEGER NOT NULL,
                    FOREIGN KEY (studiengang_id) REFERENCES studiengang(studiengang_id)
                )
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS modul (
                    modul_id TEXT PRIMARY KEY,
                    semester_id INTEGER NOT NULL,
                    titel TEXT NOT NULL,
                    ects INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    FOREIGN KEY (semester_id) REFERENCES semester(semester_id)
                )
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS pruefungsleistung (
                    leistung_id TEXT PRIMARY KEY,
                    modul_id TEXT NOT NULL,
                    titel TEXT NOT NULL,
                    typ TEXT NOT NULL,
                    status TEXT NOT NULL,
                    FOREIGN KEY (modul_id) REFERENCES modul(modul_id)
                )
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS versuch (
                    versuch_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    leistung_id TEXT NOT NULL,
                    versuch_nr INTEGER NOT NULL,
                    datum TEXT,
                    punkte REAL,
                    bestanden INTEGER,
                    note_wert REAL,
                    note_skala TEXT,
                    FOREIGN KEY (leistung_id) REFERENCES pruefungsleistung(leistung_id)
                )
            """)

            conn.commit()

    def _seed_if_empty(self) -> None:
        """Erzeugt beim ersten Start realistische Beispieldaten.

        Die Beispieldaten sind bewusst klein gehalten:
        - zwei Semester
        - drei abgeschlossene Module
        - zwei offene Prüfungsleistungen
        - Notentrend über zwei Semester
        """

        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) AS count FROM studiengang")
            count = cur.fetchone()["count"]

        if count > 0:
            return

        stg = Studiengang(
            studiengang_id="AI-BSC",
            name="Angewandte Künstliche Intelligenz",
            start_datum="2024-10-01",
            gesamt_ects=180,
        )

        semester_1 = Semester(
            semester_nr=1,
            start_datum="2024-10-01",
            end_datum="2025-03-31",
            geplante_ects=30,
        )

        semester_2 = Semester(
            semester_nr=2,
            start_datum="2025-04-01",
            end_datum="2025-09-30",
            geplante_ects=30,
        )

        # Semester 1: zwei abgeschlossene Module, Notenschnitt ca. 2.0
        modul_1 = Modul(
            modul_id="M101",
            titel="Einführung in die Programmierung",
            ects=5,
            status=ModulStatus.ABGESCHLOSSEN,
        )
        pruefung_1 = Projekt(
            leistung_id="PL101",
            titel="Programmierprojekt",
            status=LeistungsStatus.BESTANDEN,
        )
        pruefung_1.add_versuch(
            Versuch(
                versuch_nr=1,
                datum="2025-02-10",
                punkte=86.0,
                bestanden=True,
                note=Note(1.7),
            )
        )
        modul_1.add_pruefungsleistung(pruefung_1)

        modul_2 = Modul(
            modul_id="M102",
            titel="Mathematische Grundlagen",
            ects=5,
            status=ModulStatus.ABGESCHLOSSEN,
        )
        pruefung_2 = Klausur(
            leistung_id="PL102",
            titel="Mathematik-Klausur",
            status=LeistungsStatus.BESTANDEN,
        )
        pruefung_2.add_versuch(
            Versuch(
                versuch_nr=1,
                datum="2025-03-15",
                punkte=74.0,
                bestanden=True,
                note=Note(2.3),
            )
        )
        modul_2.add_pruefungsleistung(pruefung_2)

        # Semester 2: ein abgeschlossenes Modul + zwei offene Module
        modul_3 = Modul(
            modul_id="M201",
            titel="Datenbanken",
            ects=5,
            status=ModulStatus.AKTIV,
        )
        pruefung_3 = Klausur(
            leistung_id="PL201",
            titel="Datenbanken-Klausur",
            status=LeistungsStatus.OFFEN,
        )
        modul_3.add_pruefungsleistung(pruefung_3)

        modul_4 = Modul(
            modul_id="M202",
            titel="Machine Learning Grundlagen",
            ects=5,
            status=ModulStatus.GEPLANT,
        )
        pruefung_4 = Hausarbeit(
            leistung_id="PL202",
            titel="ML-Hausarbeit",
            status=LeistungsStatus.OFFEN,
        )
        modul_4.add_pruefungsleistung(pruefung_4)

        modul_5 = Modul(
            modul_id="M203",
            titel="Objektorientierte Programmierung",
            ects=5,
            status=ModulStatus.ABGESCHLOSSEN,
        )
        pruefung_5 = Projekt(
            leistung_id="PL203",
            titel="OOP-Projekt",
            status=LeistungsStatus.BESTANDEN,
        )
        pruefung_5.add_versuch(
            Versuch(
                versuch_nr=1,
                datum="2025-07-20",
                punkte=92.0,
                bestanden=True,
                note=Note(1.3),
            )
        )
        modul_5.add_pruefungsleistung(pruefung_5)

        semester_1.add_modul(modul_1)
        semester_1.add_modul(modul_2)

        semester_2.add_modul(modul_3)
        semester_2.add_modul(modul_4)
        semester_2.add_modul(modul_5)

        stg.add_semester(semester_1)
        stg.add_semester(semester_2)

        self.save_studiengang(stg)

    def get_studiengang(self, studiengang_id: str) -> Studiengang:
        """Lädt einen Studiengang inklusive Semestern, Modulen und Prüfungsleistungen."""
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT studiengang_id, name, start_datum, gesamt_ects
                FROM studiengang
                WHERE studiengang_id = ?
            """, (studiengang_id,))
            row = cur.fetchone()

        if row is None:
            raise ValueError(f"Studiengang mit ID '{studiengang_id}' wurde nicht gefunden.")

        studiengang = Studiengang(
            studiengang_id=row["studiengang_id"],
            name=row["name"],
            start_datum=row["start_datum"],
            gesamt_ects=row["gesamt_ects"],
        )

        for semester in self.list_semester(studiengang_id):
            with self._connect() as conn:
                cur = conn.cursor()
                cur.execute("""
                    SELECT m.modul_id
                    FROM modul m
                    JOIN semester s ON s.semester_id = m.semester_id
                    WHERE s.studiengang_id = ? AND s.semester_nr = ?
                    ORDER BY m.modul_id
                """, (studiengang_id, semester.semester_nr))
                modul_ids = [r["modul_id"] for r in cur.fetchall()]

            for modul_id in modul_ids:
                modul = self._get_modul_by_id(modul_id)
                semester.add_modul(modul)

            studiengang.add_semester(semester)

        return studiengang

    def list_semester(self, studiengang_id: str) -> list[Semester]:
        """Lädt alle Semester eines Studiengangs sortiert nach Semesterzahl."""
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT semester_nr, start_datum, end_datum, geplante_ects
                FROM semester
                WHERE studiengang_id = ?
                ORDER BY semester_nr
            """, (studiengang_id,))
            rows = cur.fetchall()

        return [
            Semester(
                semester_nr=row["semester_nr"],
                start_datum=row["start_datum"],
                end_datum=row["end_datum"],
                geplante_ects=row["geplante_ects"],
            )
            for row in rows
        ]

    def list_module(self, studiengang_id: str) -> list[Modul]:
        """Lädt alle Module eines Studiengangs inklusive Prüfungsleistungen."""
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT m.modul_id
                FROM modul m
                JOIN semester s ON s.semester_id = m.semester_id
                WHERE s.studiengang_id = ?
                ORDER BY s.semester_nr, m.modul_id
            """, (studiengang_id,))
            rows = cur.fetchall()

        return [self._get_modul_by_id(row["modul_id"]) for row in rows]

    def list_pruefungsleistungen(self, modul_id: str) -> list[Pruefungsleistung]:
        """Lädt alle Prüfungsleistungen eines Moduls inklusive vorhandener Versuche."""
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT leistung_id, titel, typ, status
                FROM pruefungsleistung
                WHERE modul_id = ?
                ORDER BY leistung_id
            """, (modul_id,))
            rows = cur.fetchall()

        pruefungen = []
        for row in rows:
            pruefung = self._create_pruefungsleistung(
                leistung_id=row["leistung_id"],
                titel=row["titel"],
                typ=row["typ"],
                status=LeistungsStatus(row["status"]),
            )

            for versuch in self._list_versuche(row["leistung_id"]):
                pruefung.add_versuch(versuch)

            pruefungen.append(pruefung)

        return pruefungen

    def save_studiengang(self, studiengang: Studiengang) -> None:
        """Speichert einen Studiengang vollständig und ersetzt vorhandene Daten zur gleichen ID."""
        with self._connect() as conn:
            cur = conn.cursor()

            self._delete_studiengang(cur, studiengang.studiengang_id)

            cur.execute("""
                INSERT INTO studiengang(studiengang_id, name, start_datum, gesamt_ects)
                VALUES (?, ?, ?, ?)
            """, (
                studiengang.studiengang_id,
                studiengang.name,
                studiengang.start_datum,
                studiengang.gesamt_ects,
            ))

            for semester in studiengang.semester:
                cur.execute("""
                    INSERT INTO semester(studiengang_id, semester_nr, start_datum, end_datum, geplante_ects)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    studiengang.studiengang_id,
                    semester.semester_nr,
                    semester.start_datum,
                    semester.end_datum,
                    semester.geplante_ects,
                ))
                semester_id = cur.lastrowid

                for modul in semester.module:
                    cur.execute("""
                        INSERT INTO modul(modul_id, semester_id, titel, ects, status)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        modul.modul_id,
                        semester_id,
                        modul.titel,
                        modul.ects,
                        modul.status.value,
                    ))

                    for pruefung in modul.pruefungsleistungen:
                        cur.execute("""
                            INSERT INTO pruefungsleistung(leistung_id, modul_id, titel, typ, status)
                            VALUES (?, ?, ?, ?, ?)
                        """, (
                            pruefung.leistung_id,
                            modul.modul_id,
                            pruefung.titel,
                            pruefung.typ(),
                            pruefung.status.value,
                        ))

                        for versuch in pruefung.versuche:
                            cur.execute("""
                                INSERT INTO versuch(
                                    leistung_id, versuch_nr, datum, punkte, bestanden, note_wert, note_skala
                                )
                                VALUES (?, ?, ?, ?, ?, ?, ?)
                            """, (
                                pruefung.leistung_id,
                                versuch.versuch_nr,
                                versuch.datum,
                                versuch.punkte,
                                None if versuch.bestanden is None else int(versuch.bestanden),
                                None if versuch.note is None else versuch.note.wert,
                                None if versuch.note is None else versuch.note.skala,
                            ))

            conn.commit()

    def _get_modul_by_id(self, modul_id: str) -> Modul:
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT modul_id, titel, ects, status
                FROM modul
                WHERE modul_id = ?
            """, (modul_id,))
            row = cur.fetchone()

        if row is None:
            raise ValueError(f"Modul mit ID '{modul_id}' wurde nicht gefunden.")

        modul = Modul(
            modul_id=row["modul_id"],
            titel=row["titel"],
            ects=row["ects"],
            status=ModulStatus(row["status"]),
        )

        for pruefung in self.list_pruefungsleistungen(modul_id):
            modul.add_pruefungsleistung(pruefung)

        return modul

    def _list_versuche(self, leistung_id: str) -> list[Versuch]:
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT versuch_nr, datum, punkte, bestanden, note_wert, note_skala
                FROM versuch
                WHERE leistung_id = ?
                ORDER BY versuch_nr
            """, (leistung_id,))
            rows = cur.fetchall()

        versuche = []
        for row in rows:
            note = None
            if row["note_wert"] is not None:
                note = Note(wert=row["note_wert"], skala=row["note_skala"] or "DE")

            bestanden: Optional[bool]
            if row["bestanden"] is None:
                bestanden = None
            else:
                bestanden = bool(row["bestanden"])

            versuche.append(
                Versuch(
                    versuch_nr=row["versuch_nr"],
                    datum=row["datum"],
                    punkte=row["punkte"],
                    bestanden=bestanden,
                    note=note,
                )
            )

        return versuche

    def _create_pruefungsleistung(
        self,
        leistung_id: str,
        titel: str,
        typ: str,
        status: LeistungsStatus,
    ) -> Pruefungsleistung:
        mapping = {
            "Klausur": Klausur,
            "Projekt": Projekt,
            "Hausarbeit": Hausarbeit,
            "Praesentation": Praesentation,
        }

        cls = mapping.get(typ)
        if cls is None:
            raise ValueError(f"Unbekannter Prüfungstyp: {typ}")

        return cls(leistung_id, titel, status)

    def _delete_studiengang(self, cur: sqlite3.Cursor, studiengang_id: str) -> None:
        cur.execute("""
            DELETE FROM versuch
            WHERE leistung_id IN (
                SELECT p.leistung_id
                FROM pruefungsleistung p
                JOIN modul m ON m.modul_id = p.modul_id
                JOIN semester s ON s.semester_id = m.semester_id
                WHERE s.studiengang_id = ?
            )
        """, (studiengang_id,))

        cur.execute("""
            DELETE FROM pruefungsleistung
            WHERE modul_id IN (
                SELECT m.modul_id
                FROM modul m
                JOIN semester s ON s.semester_id = m.semester_id
                WHERE s.studiengang_id = ?
            )
        """, (studiengang_id,))

        cur.execute("""
            DELETE FROM modul
            WHERE semester_id IN (
                SELECT semester_id
                FROM semester
                WHERE studiengang_id = ?
            )
        """, (studiengang_id,))

        cur.execute("DELETE FROM semester WHERE studiengang_id = ?", (studiengang_id,))
        cur.execute("DELETE FROM studiengang WHERE studiengang_id = ?", (studiengang_id,))