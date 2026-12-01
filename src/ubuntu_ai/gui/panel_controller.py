from __future__ import annotations

import threading
import tkinter as tk
from collections.abc import Callable

from ubuntu_ai.gui.backend import GUIBackend
from ubuntu_ai.gui.care_panel import build_care_panel
from ubuntu_ai.gui.theme import TEXT


class PanelControllerMixin:
    """Coordena o painel de cuidados e o fechamento de painéis flutuantes."""

    def _show_care_panel(self) -> None:
        self._hide_capabilities_panel()
        self._hide_automation_panel()
        panel = getattr(self, "_care_panel", None)
        if panel is not None and panel.winfo_ismapped():
            self._hide_care_panel()
            return
        if panel is None or not panel.winfo_exists():
            widgets = build_care_panel(
                self.root,
                on_close=self._hide_care_panel,
                on_action=self._start_care_action,
            )
            panel = widgets.panel
            self._care_panel = panel
        self._place_navigation_panel(panel, self.care_button, width=480)
        self._watch_navigation_panel(panel, self._hide_care_panel)
        panel.lift()
        self.care_button.configure(text="Cuidados")

    def _hide_care_panel(self, _event: tk.Event | None = None) -> None:
        panel = getattr(self, "_care_panel", None)
        if panel is not None and panel.winfo_exists():
            panel.place_forget()
        button = getattr(self, "care_button", None)
        if button is not None and button.winfo_exists():
            button.configure(text="Cuidados")

    def _start_care_action(self, request: str) -> None:
        self._hide_care_panel()
        if self._busy:
            return
        self.request_entry.delete(0, tk.END)
        self.request_entry.insert(0, request)
        self.submit()

    def _start_update_check_if_requested(self, request: str) -> bool:
        """Compartilha a consulta do painel Cuidados sem bloquear a interface."""
        if not self._backend.is_update_query(request):
            return False
        operation = self._begin_operation("Verificando atualizações")
        threading.Thread(
            target=self._start_update_query,
            args=(operation,),
            daemon=True,
        ).start()
        return True

    def _start_update_query(self, operation: int) -> None:
        self._collect_care_report(operation, self._backend.available_updates)

    def _start_daily_summary_if_requested(self, request: str) -> bool:
        if not GUIBackend.is_daily_summary_request(request):
            return False
        operation = self._begin_operation("Consultando resumo de hoje")
        threading.Thread(
            target=self._collect_care_report,
            args=(operation, self._backend.daily_summary),
            daemon=True,
        ).start()
        return True

    def _start_network_check_if_requested(self, request: str) -> bool:
        if not GUIBackend.is_network_check_request(request):
            return False
        operation = self._begin_operation("Consultando a rede")
        threading.Thread(
            target=self._collect_care_report,
            args=(operation, lambda: self._backend.network_check(request)),
            daemon=True,
        ).start()
        return True

    def _collect_care_report(self, operation: int, collect: Callable[[], str]) -> None:
        try:
            response = collect()
        except Exception as exc:
            self._post_to_ui(self._deliver_error, operation, str(exc))
            return
        self._post_to_ui(self._deliver_update_query, operation, response)

    def _deliver_update_query(self, operation: int, response: str) -> None:
        if operation != self._operation_generation:
            return
        self._set_busy(False)
        self._add_system_message(f"{response}\n\nRota local · Cuidados", color=TEXT)
        self.request_entry.focus_set()

    def _close_capabilities_on_outside_click(self, event: tk.Event) -> None:
        panel = getattr(self, "_resources_panel", None)
        automation_panel = getattr(self, "_automation_panel", None)
        automation_button = getattr(self, "automation_button", None)
        care_panel = getattr(self, "_care_panel", None)
        care_button = getattr(self, "care_button", None)
        remote_controls = getattr(self, "remote_controls", None)
        remote_button = getattr(self, "remote_controls_button", None)
        navigation_menu = getattr(self, "navigation_menu", None)
        navigation_button = getattr(self, "navigation_button", None)

        inside_resources = False
        inside_remote_controls = False
        inside_automation = False
        inside_care = False
        inside_navigation = False

        widget = event.widget
        while widget is not None:
            if widget is panel or widget is self.resources_button:
                inside_resources = True
            if widget is remote_controls or widget is remote_button:
                inside_remote_controls = True
            if widget is automation_panel or widget is automation_button:
                inside_automation = True
            if widget is care_panel or widget is care_button:
                inside_care = True
            if widget is navigation_menu or widget is navigation_button:
                inside_navigation = True
            if widget in (panel, automation_panel, care_panel, remote_controls):
                inside_navigation = True
            widget = getattr(widget, "master", None)

        if panel is not None and panel.winfo_ismapped() and not inside_resources:
            self._hide_capabilities_panel()
        if self._remote_controls_visible and not inside_remote_controls:
            self._hide_remote_controls()
        if (
            automation_panel is not None
            and automation_panel.winfo_ismapped()
            and not inside_automation
        ):
            self._hide_automation_panel()
        if care_panel is not None and care_panel.winfo_ismapped() and not inside_care:
            self._hide_care_panel()
        if (
            navigation_menu is not None
            and navigation_menu.winfo_ismapped()
            and not inside_navigation
        ):
            self._hide_navigation_menu()
