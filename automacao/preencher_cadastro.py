"""
Automação: lê dados/clientes.csv e preenche o Sistema Legado (legacy_app.py)
usando PyAutoGUI.

Como calibrar:
1. Rode legacy_app/legacy_app.py e deixe a janela aberta na posição
   definida nela (geometry="480x480+100+100").
2. Rode este script com CALIBRAR = True: ele vai printar a posição do
   mouse a cada clique, use pyautogui.displayMousePosition() no terminal
   OU tire um print e ajuste as coordenadas abaixo.
3. Depois de calibrado, chame preencher_cliente(dados, avisar=print) para
   testar uma linha só, e depois main() para rodar tudo.

Este arquivo é chamado pelo painel NiceGUI (painel/painel.py), mas também
roda sozinho: python automacao/preencher_cadastro.py
"""
import csv
import time
from pathlib import Path

import pyautogui

pyautogui.FAILSAFE = True   # jogar o mouse no canto superior esquerdo aborta
pyautogui.PAUSE = 0.15

DELAY_ESTADO = 0.4   # segundos entre cada "down" no combobox — aumente para gravar com mais calma

CSV_PATH = Path(__file__).parent.parent / "dados" / "clientes.csv"

# --------------------------------------------------------------------
# COORDENADAS DOS CAMPOS — AJUSTE PARA A SUA TELA
# Dica: com a janela do sistema legado aberta, rode em um console
# python -c "import pyautogui, time; time.sleep(3); print(pyautogui.position())"
# passando o mouse em cima de cada campo, para pegar (x, y).
# --------------------------------------------------------------------
CAMPOS = {
    "nome":       (270, 150),
    "cpf":        (270, 180),
    "nascimento": (270, 210),
    "telefone":   (270, 240),
    "email":      (270, 270),
    "endereco":   (270, 300),
    "cidade":     (270, 330),
    "estado":     (270, 360),   # combobox — não usa write(), ver preencher_estado()
}
BOTAO_CADASTRAR = (170, 400)

# Precisa ser EXATAMENTE a mesma ordem/valores do Combobox em legacy_app.py
# (parâmetro `values=` do ttk.Combobox). É essa ordem que define quantos
# "down" são necessários para chegar em cada estado.
ESTADOS = ["DF", "SP", "RJ", "MG", "RS", "PR", "BA", "GO", "SC", "PE"]


def preencher_estado(sigla: str, avisar=print):
    """Campo Estado é um Combobox (readonly) — não aceita texto digitado.
    Navega pela lista com 'down' até a posição da sigla e confirma com
    'enter'."""
    if sigla not in ESTADOS:
        avisar(f"  aviso: estado '{sigla}' não está na lista, pulando")
        return

    pyautogui.click(CAMPOS["estado"])

    # Confirmado: 1x "down" já seleciona o 1º item da lista (DF, índice 0).
    # Por isso o índice na lista corresponde a (qtd_down - 1).
    qtd_down = ESTADOS.index(sigla) + 1
    for _ in range(qtd_down):
        pyautogui.press("down")
        time.sleep(DELAY_ESTADO)   # pausa entre cada "down" só para dar pra ver na tela

    time.sleep(DELAY_ESTADO)
    pyautogui.press("enter")
    avisar(f"  preenchido: estado ({sigla}, {qtd_down}x down)")


def preencher_cliente(dados: dict, avisar=print):
    """Preenche um registro no sistema legado. `avisar` recebe mensagens
    de progresso — o painel NiceGUI passa uma função que empilha isso
    numa fila para mostrar em tempo real na tela."""

    for campo, coordenada in CAMPOS.items():
        if campo == "estado":
            continue   # tratado à parte, combobox não usa write()

        valor = dados.get(campo, "")
        if not valor:
            continue

        pyautogui.click(coordenada)
        pyautogui.hotkey("ctrl", "a")   # seleciona o conteúdo atual
        pyautogui.write(valor, interval=0.01)
        avisar(f"  preenchido: {campo}")

    preencher_estado(dados.get("estado", ""), avisar=avisar)

    pyautogui.click(BOTAO_CADASTRAR)
    avisar(f"cadastrado: {dados.get('nome')}")
    time.sleep(0.3)


def carregar_clientes() -> list[dict]:
    with open(CSV_PATH, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main(avisar=print, deve_continuar=lambda: True):
    """Roda a automação para todos os registros do CSV.

    avisar: callback(str) para log de progresso.
    deve_continuar: callback() -> bool, permite abortar no meio
                     (usado pelo botão "Parar" do painel).
    """
    clientes = carregar_clientes()
    avisar(f"{len(clientes)} registros carregados.")

    avisar("Você tem 3s para clicar na janela do sistema legado...")
    time.sleep(3)

    for i, cliente in enumerate(clientes, start=1):
        if not deve_continuar():
            avisar("Automação interrompida pelo usuário.")
            break
        avisar(f"[{i}/{len(clientes)}] preenchendo {cliente['nome']}...")
        preencher_cliente(cliente, avisar=avisar)

    avisar("Automação finalizada.")


if __name__ == "__main__":
    main()
