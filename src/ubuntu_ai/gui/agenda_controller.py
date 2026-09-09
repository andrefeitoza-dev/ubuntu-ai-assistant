from __future__ import annotations

import sqlite3
import threading
import tkinter as tk

from ubuntu_ai.gui.agenda_window import AgendaWindow
from ubuntu_ai.gui.manual_window import open_manual
from ubuntu_ai.gui.theme import TEXT, WARNING


class AgendaControllerMixin:
    """Abre agenda/manual e entrega avisos na thread da interface."""

    def _open_agenda(self) -> None:
        self._hide_navigation_menu()
        existing = getattr(self, "_agenda_window", None)
        if existing is not None and existing.window.winfo_exists():
            existing.window.deiconify()
            existing.window.lift()
            existing.refresh()
            return
        self._agenda_window = AgendaWindow(self.root, self._backend.agenda, self._open_manual)

    def _open_manual(self) -> None:
        self._hide_navigation_menu()
        existing = getattr(self, "_manual_window", None)
        if existing is not None and existing.winfo_exists():
            existing.deiconify()
            existing.lift()
            return
        self._manual_window = open_manual(self.root)

    def _poll_agenda(self) -> None:
        def collect():
            try:
                entries = self._backend.agenda.due()
            except (OSError, sqlite3.Error):
                self._post_to_ui(self._deliver_agenda, None)
                return
            self._post_to_ui(self._deliver_agenda, entries)
        threading.Thread(target=collect, daemon=True).start()

    def _deliver_agenda(self, entries) -> None:
        try:
            if entries is None:
                if not getattr(self, "_agenda_error_shown", False):
                    self._add_system_message(
                        "Não foi possível consultar os lembretes da agenda local. "
                        "Uma nova tentativa será feita em 30 segundos.", color=WARNING,
                    )
                    self._agenda_error_shown = True
                return
            self._agenda_error_shown = False
            if not entries:
                return
            lines = ["Lembretes da agenda pessoal:"]
            lines.extend(
                f"• #{item.id} · {item.starts_at.astimezone():%d/%m/%Y %H:%M} · {item.title}"
                for item in entries
            )
            lines.append("Abra Agenda diária para concluir, editar ou cancelar.")
            self._add_system_message("\n".join(lines), color=TEXT)
            self._backend.agenda.acknowledge(entries)
        except (OSError, sqlite3.Error):
            # Sem confirmação persistida, o lembrete será reapresentado na próxima consulta.
            pass
        finally:
            try:
                self.root.after(30_000, self._poll_agenda)
            except tk.TclError:
                pass
