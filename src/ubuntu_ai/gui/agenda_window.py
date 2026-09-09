from __future__ import annotations

import sqlite3
import tkinter as tk
from collections.abc import Callable
from datetime import timedelta

from ubuntu_ai.agenda import AgendaService
from ubuntu_ai.gui.theme import ACCENT, FONT_SMALL, SURFACE, SURFACE_ALT, TEXT


class AgendaWindow:
    """Editor da agenda pessoal; títulos nunca são enviados a executores."""

    def __init__(self, parent: tk.Misc, service: AgendaService, on_manual: Callable[[], None]):
        self.service = service
        self.window = tk.Toplevel(parent)
        self.window.title("Agenda diária — pessoal e local")
        self.window.geometry("820x620")
        self.window.minsize(700, 560)
        self.window.configure(bg=SURFACE_ALT)
        self.window.bind("<Escape>", lambda _event: self.window.destroy())
        self.items = ()
        self.editing = None
        self.day = tk.StringVar(value=service.today().strftime("%d/%m/%Y"))
        self.title = tk.StringVar()
        self.event_day = tk.StringVar(value=self.day.get())
        self.hour = tk.StringVar(value="09:00")
        self.message = tk.StringVar()
        self.mode = tk.StringVar(value="Novo compromisso")

        navigation = self.frame()
        self.button(navigation, "‹ Dia anterior", lambda: self.move_day(-1)).pack(side=tk.LEFT)
        tk.Entry(navigation, textvariable=self.day, width=12, font=FONT_SMALL).pack(side=tk.LEFT)
        self.button(navigation, "Mostrar", self.refresh).pack(side=tk.LEFT)
        self.button(navigation, "Próximo dia ›", lambda: self.move_day(1)).pack(side=tk.LEFT)
        self.button(navigation, "Hoje", self.today).pack(side=tk.LEFT)
        self.button(navigation, "Manual", on_manual).pack(side=tk.RIGHT)
        self.label(self.window, "Horários no fuso do Ubuntu • Agenda salva neste computador").pack()

        listing = self.frame(expand=True)
        scrollbar = tk.Scrollbar(listing)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.listbox = tk.Listbox(
            listing, bg=SURFACE, fg=TEXT, selectbackground=ACCENT,
            selectforeground=SURFACE, font=FONT_SMALL, exportselection=False,
            yscrollcommand=scrollbar.set, height=8,
        )
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.configure(command=self.listbox.yview)
        self.listbox.bind("<Double-Button-1>", lambda _event: self.edit())
        self.listbox.bind("<Return>", lambda _event: self.edit())
        actions = self.frame()
        for title, callback in (
            ("Novo", self.new), ("Editar", self.edit),
            ("Concluir", lambda: self.status("completed")),
            ("Cancelar compromisso", lambda: self.status("cancelled")),
            ("Reabrir", lambda: self.status("pending")),
        ):
            self.button(actions, title, callback).pack(side=tk.LEFT, padx=(0, 5))

        form = self.frame()
        self.label(form, "", textvariable=self.mode).grid(row=0, column=0, columnspan=2, sticky="w")
        for row, (label, variable) in enumerate(
            (("Título", self.title), ("Data (DD/MM/AAAA)", self.event_day),
             ("Hora (HH:MM)", self.hour)), start=1,
        ):
            self.label(form, label).grid(row=row, column=0, sticky="w", pady=4)
            tk.Entry(form, textvariable=variable, font=FONT_SMALL).grid(
                row=row, column=1, sticky="ew", padx=8,
            )
        form.columnconfigure(1, weight=1)
        self.button(form, "Salvar compromisso", self.save).grid(row=4, column=1, sticky="e", pady=8)
        self.label(self.window, "", textvariable=self.message, wraplength=670).pack(
            fill=tk.X, padx=16,
        )
        self.label(
            self.window,
            "Avisos a cada 30 segundos com o assistente aberto.\n"
            "Ao reabrir, lembretes vencidos ainda não avisados serão exibidos.\n"
            "Cancelar mantém o registro; Reabrir permite recuperá-lo. Sem repetição automática.",
        ).pack(fill=tk.X, padx=16, pady=10)
        self.refresh()

    def frame(self, *, expand=False):
        frame = tk.Frame(self.window, bg=SURFACE_ALT)
        frame.pack(fill=tk.BOTH if expand else tk.X, expand=expand, padx=16, pady=8)
        return frame

    @staticmethod
    def label(parent, text, **options):
        return tk.Label(parent, text=text, bg=SURFACE_ALT, fg=TEXT, font=FONT_SMALL, **options)

    @staticmethod
    def button(parent, title, callback):
        return tk.Button(parent, text=title, command=callback, font=FONT_SMALL,
                         bg=SURFACE, fg=TEXT, activebackground=ACCENT, relief=tk.FLAT)

    def attempt(self, callback):
        try:
            callback()
        except ValueError as exc:
            self.message.set(str(exc))
        except (OSError, sqlite3.Error):
            self.message.set("Não foi possível acessar a agenda local. Tente novamente.")

    def refresh(self):
        def apply():
            items = self.service.entries(self.day.get())
            self.items = items
            self.listbox.delete(0, tk.END)
            for item in self.items:
                self.listbox.insert(tk.END, self.service.row(item))
            self.message.set(f"{len(items)} compromisso(s) neste dia.")
        self.attempt(apply)

    def move_day(self, offset):
        def apply():
            day = self.service.parse_day(self.day.get()) + timedelta(days=offset)
            self.day.set(day.strftime("%d/%m/%Y"))
            self.refresh()
        self.attempt(apply)

    def today(self):
        self.day.set(self.service.today().strftime("%d/%m/%Y"))
        self.refresh()

    def selected(self):
        selection = self.listbox.curselection()
        if not selection:
            raise ValueError("Selecione um compromisso na lista.")
        return self.items[selection[0]]

    def new(self):
        self.editing = None
        self.mode.set("Novo compromisso")
        self.title.set("")
        self.event_day.set(self.day.get())

    def edit(self):
        def apply():
            item = self.selected()
            if item.status != "pending":
                raise ValueError("Use Reabrir antes de editar um compromisso encerrado.")
            self.editing = item.id
            self.mode.set(f"Editar compromisso #{item.id}")
            self.title.set(item.title)
            self.event_day.set(item.starts_at.astimezone().strftime("%d/%m/%Y"))
            self.hour.set(item.starts_at.astimezone().strftime("%H:%M"))
        self.attempt(apply)

    def save(self):
        def apply():
            item = self.service.save(
                self.title.get(), self.event_day.get(), self.hour.get(), self.editing,
            )
            self.day.set(item.starts_at.astimezone().strftime("%d/%m/%Y"))
            self.new()
            self.refresh()
            self.message.set(f"Compromisso #{item.id} salvo.")
        self.attempt(apply)

    def status(self, status):
        def apply():
            self.service.set_status(self.selected().id, status)
            self.new()
            self.refresh()
        self.attempt(apply)
