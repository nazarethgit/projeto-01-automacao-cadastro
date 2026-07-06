"""
Painel de controle da automação — NiceGUI.

Roda como app nativo (janela própria, sem navegador). Permite:
- escolher/pré-visualizar o CSV de clientes
- iniciar a automação em background (thread separada, para não travar a UI)
- acompanhar log e progresso em tempo real
- parar a automação no meio

Rode: python painel/painel.py
"""
import csv
import queue
import sys
import threading
from pathlib import Path

from nicegui import ui, app

sys.path.append(str(Path(__file__).parent.parent))
from automacao.preencher_cadastro import main as rodar_automacao, CSV_PATH  # noqa: E402

# --------------------------------------------------------------------
# Estado compartilhado entre a thread da automação e a UI
# --------------------------------------------------------------------
fila_mensagens: "queue.Queue[str]" = queue.Queue()
estado = {"rodando": False, "total": 0, "feito": 0}


def avisar(msg: str):
    """Chamado de dentro da thread da automação — só empilha, não mexe na UI."""
    fila_mensagens.put(msg)
    if msg.startswith("cadastrado:"):
        estado["feito"] += 1


def deve_continuar() -> bool:
    return estado["rodando"]


def carregar_preview():
    if not CSV_PATH.exists():
        return []
    with open(CSV_PATH, encoding="utf-8") as f:
        linhas = list(csv.DictReader(f))
    estado["total"] = len(linhas)
    return linhas


# --------------------------------------------------------------------
# Interface
# --------------------------------------------------------------------
@ui.page("/")
def pagina_principal():
    ui.query("body").style(f"background-color: #12151A")

    with ui.column().classes("w-full max-w-4xl mx-auto p-6 gap-4"):
        ui.label("Painel de Automação — Cadastro de Clientes").classes(
            "text-2xl font-bold text-white"
        )
        ui.label(f"Fonte de dados: {CSV_PATH.name}").classes("text-gray-400")

        linhas = carregar_preview()
        tabela = ui.table(
            columns=[
                {"name": k, "label": k, "field": k} for k in (linhas[0].keys() if linhas else [])
            ],
            rows=linhas,
            row_key="cpf",
            pagination=5,
        ).classes("w-full")

        with ui.row().classes("items-center gap-4 w-full"):
            barra_progresso = ui.linear_progress(value=0).classes("flex-grow")
            label_status = ui.label("Pronto.").classes("text-gray-300")

        with ui.row().classes("gap-3"):
            btn_iniciar = ui.button("Iniciar automação", icon="play_arrow")
            btn_parar = ui.button("Parar", icon="stop", color="red")
            btn_parar.disable()

        log = ui.log(max_lines=200).classes("w-full h-64 bg-black text-green-400 font-mono text-xs")

        def iniciar():
            if estado["rodando"]:
                return
            estado["rodando"] = True
            estado["feito"] = 0
            btn_iniciar.disable()
            btn_parar.enable()
            log.clear()
            thread = threading.Thread(
                target=rodar_automacao,
                kwargs={"avisar": avisar, "deve_continuar": deve_continuar},
                daemon=True,
            )
            thread.start()

        def parar():
            estado["rodando"] = False
            label_status.set_text("Parando...")

        btn_iniciar.on_click(iniciar)
        btn_parar.on_click(parar)

        def atualizar_ui():
            # roda no thread principal — único lugar seguro para mexer na UI
            while not fila_mensagens.empty():
                msg = fila_mensagens.get()
                log.push(msg)
                label_status.set_text(msg)

                if estado["total"]:
                    barra_progresso.set_value(estado["feito"] / estado["total"])

                if msg == "Automação finalizada." or "interrompida" in msg:
                    estado["rodando"] = False
                    btn_iniciar.enable()
                    btn_parar.disable()

        ui.timer(0.2, atualizar_ui)


ui.run(
    native=True,
    title="Painel de Automação",
    window_size=(760, 720),
    reload=False,
)
