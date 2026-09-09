from __future__ import annotations

import tkinter as tk
from tkinter.scrolledtext import ScrolledText

from ubuntu_ai.fast_path.manual import MANUAL
from ubuntu_ai.gui.theme import ACCENT, FONT_SMALL, SURFACE, SURFACE_ALT, TEXT


def manual_sections() -> tuple[tuple[str, str], ...]:
    return tuple(tuple(part.split("\n", 1)) for part in MANUAL.strip().split("\n\n")[1:])


def open_manual(parent: tk.Misc) -> tk.Toplevel:
    window = tk.Toplevel(parent)
    window.title("Manual do Ubuntu AI Assistant")
    window.geometry("850x600")
    window.minsize(650, 450)
    window.configure(bg=SURFACE_ALT)
    window.bind("<Escape>", lambda _event: window.destroy())
    tk.Label(window, text="Manual offline — selecione um assunto", font=FONT_SMALL,
             bg=SURFACE_ALT, fg=TEXT).pack(pady=12)
    body = tk.Frame(window, bg=SURFACE_ALT)
    body.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)
    topics = tk.Listbox(body, width=24, bg=SURFACE, fg=TEXT, font=FONT_SMALL,
                        selectbackground=ACCENT, selectforeground=SURFACE, exportselection=False)
    topics.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 12))
    content = ScrolledText(body, wrap=tk.WORD, bg=SURFACE, fg=TEXT,
                           font=FONT_SMALL, padx=16, pady=16, width=48)
    content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    sections = manual_sections()
    for title, _text in sections:
        topics.insert(tk.END, title)

    def show(_event=None):
        selected = topics.curselection()
        if selected:
            title, text = sections[selected[0]]
            content.configure(state=tk.NORMAL)
            content.delete("1.0", tk.END)
            content.insert("1.0", title + "\n\n" + text)
            content.configure(state=tk.DISABLED)
            content.yview_moveto(0)

    topics.bind("<<ListboxSelect>>", show)
    topics.selection_set(0)
    show()
    topics.focus_set()
    return window
