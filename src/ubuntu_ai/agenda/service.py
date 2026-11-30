from __future__ import annotations

import re
import unicodedata
from collections.abc import Callable
from datetime import UTC, date, datetime, time, timedelta

from ubuntu_ai.agenda.repository import AgendaRepository, Appointment
from ubuntu_ai.utils.request_text import strip_request_courtesy

STATUSES = {"pending": "Pendente", "completed": "Concluído", "cancelled": "Cancelado"}
USAGE = (
    "Agenda pessoal local: use “minha agenda hoje”, “minha agenda amanhã” ou "
    "“minha agenda 25/12/2026”. Para criar, diga “agende Consulta amanhã às 14:30” "
    "ou “lembre-me de Telefonar hoje às 18:00”. Informe data e hora; "
    "o horário segue o fuso do Ubuntu. Para alterar ou concluir, abra Agenda diária no menu."
)


class AgendaService:
    def __init__(
        self, repository: AgendaRepository | None = None,
        now: Callable[[], datetime] | None = None,
    ) -> None:
        self._repository = repository
        self._now = now or (lambda: datetime.now().astimezone())

    @property
    def repository(self) -> AgendaRepository:
        if self._repository is None:
            self._repository = AgendaRepository()
        return self._repository

    def today(self) -> date:
        return self._now().astimezone().date()

    def parse_day(self, value: str) -> date:
        value = self.normalize(value)
        if value == "hoje":
            return self.today()
        if value == "amanha":
            return self.today() + timedelta(days=1)
        try:
            return datetime.strptime(value, "%d/%m/%Y").date()
        except ValueError as exc:
            raise ValueError("Informe hoje, amanhã ou uma data no formato DD/MM/AAAA.") from exc

    def parse_start(self, day: str, hour: str) -> datetime:
        if not re.fullmatch(r"\d{1,2}:\d{2}", hour.strip()):
            raise ValueError("Informe a hora no formato HH:MM, entre 00:00 e 23:59.")
        try:
            clock = datetime.strptime(hour.strip(), "%H:%M").time()
        except ValueError as exc:
            raise ValueError("Horário inválido; use HH:MM entre 00:00 e 23:59.") from exc
        naive = datetime.combine(self.parse_day(day), clock)
        local = naive.astimezone()
        if local.astimezone(UTC).astimezone().replace(tzinfo=None) != naive:
            raise ValueError("Este horário não existe no fuso do Ubuntu; escolha outro horário.")
        return local

    def save(self, title: str, day: str, hour: str, identifier: int | None = None) -> Appointment:
        title = title.strip()
        if (not title or len(title) > 200
                or any(unicodedata.category(c).startswith("C") for c in title)):
            raise ValueError("Use um título de 1 a 200 caracteres, sem quebras de linha.")
        starts_at = self.parse_start(day, hour)
        if starts_at <= self._now():
            raise ValueError("Escolha uma data e um horário futuros para o lembrete.")
        if identifier is None:
            return self.repository.add(title, starts_at)
        if not self.repository.update(identifier, title, starts_at):
            raise ValueError("Compromisso indisponível para edição; reabra-o se estiver encerrado.")
        return Appointment(identifier, title, starts_at, "pending", False)

    def entries(self, day: str) -> tuple[Appointment, ...]:
        selected = self.parse_day(day)
        start = datetime.combine(selected, time.min).astimezone()
        end = datetime.combine(selected + timedelta(days=1), time.min).astimezone()
        return self.repository.list(start, end)

    def set_status(self, identifier: int, status: str) -> None:
        if not self.repository.set_status(identifier, status):
            raise ValueError("Compromisso não encontrado. Atualize a agenda.")

    def due(self) -> tuple[Appointment, ...]:
        return self.repository.due(self._now())

    def acknowledge(self, entries: tuple[Appointment, ...]) -> None:
        self.repository.acknowledge(entries)

    @staticmethod
    def row(item: Appointment) -> str:
        return (
            f"#{item.id} · {item.starts_at.astimezone():%H:%M} · "
            f"{item.title} · {STATUSES[item.status]}"
        )

    def respond(self, request: str) -> str | None:
        request = strip_request_courtesy(request)
        normalized = self.normalize(request).rstrip("?.!")
        query = re.fullmatch(
            r"(?:(?:mostre|mostrar|abra|abrir|consulte|consultar|ver|veja|liste|listar) (?:a )?)?"
            r"(?:minha agenda|agenda(?: diaria)?|meus compromissos|compromissos)"
            r"(?: (?:de )?(hoje|amanha|\d{2}/\d{2}/\d{4}))?", normalized,
        )
        if query:
            try:
                day = query[1] or "hoje"
                entries = self.entries(day)
                heading = f"Agenda pessoal local — {self.parse_day(day):%d/%m/%Y}\n"
                content = "\n".join(self.row(item) for item in entries)
                return heading + (content or "Nenhum compromisso registrado para este dia.")
            except ValueError as exc:
                return str(exc)
        if re.match(r"^(?:(?:mostre|abra|abrir) (?:a )?)?(?:minha agenda|agenda)\b", normalized):
            return USAGE
        agenda_request = re.match(
            r"^(?:agende|agendar|lembre-me de|lembre me de|lembrar de)\b", normalized,
        )
        dated_request = re.match(r"^(?:marque|marcar) .+ \d{1,2}:\d{2}[.!?]?$", normalized)
        if not (agenda_request or dated_request):
            return None
        # Não enviamos pedidos ambíguos de agenda à IA nem executamos seus títulos.
        match = re.fullmatch(
            r"(?:agende|agendar|marque|marcar|lembre-me de|lembre me de|lembrar de)\s+(.+?)\s+"
            r"(?:para\s+)?(hoje|amanhã|amanha|\d{2}/\d{2}/\d{4})\s+"
            r"(?:às|as)\s+(\d{1,2}:\d{2})[.!?]?", request.strip(), re.IGNORECASE,
        )
        if match is None:
            return USAGE
        try:
            item = self.save(match[1], match[2], match[3])
        except ValueError as exc:
            return str(exc) + "\n" + USAGE
        return (
            f"Compromisso #{item.id} salvo na agenda pessoal local: {item.title}, "
            f"{item.starts_at:%d/%m/%Y às %H:%M %Z}.\n"
            "O aviso aparece no assistente aberto, em até 30 segundos após o horário. "
            "Se estiver fechado, o lembrete vencido aparece ao reabrir."
        )

    @staticmethod
    def normalize(value: str) -> str:
        return " ".join(
            "".join(c for c in unicodedata.normalize("NFKD", value.lower())
                    if not unicodedata.combining(c)).split()
        )
