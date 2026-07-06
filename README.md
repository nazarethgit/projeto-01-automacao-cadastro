# Projeto 1 — Automação de Cadastro (PyAutoGUI + NiceGUI)

Criei um robô que preenche um sistema desktop legado a partir de uma planilha de
dados, controlado por um painel gráfico feito com NiceGUI.

## Estrutura

```
legacy_app/legacy_app.py       -> o "sistema legado" (alvo da automação)
dados/gerar_dados.py           -> gera dados/clientes.csv (dados fake)
automacao/preencher_cadastro.py -> lógica PyAutoGUI que preenche o sistema
painel/painel.py               -> painel de controle em NiceGUI
```

## Como rodar (na sua máquina, com tela)

```bash
pip install -r requirements.txt

# 1. gerar a massa de dados
python dados/gerar_dados.py

# 2. abrir o sistema legado e deixar a janela aberta
python legacy_app/legacy_app.py

# 3. em outro terminal, abrir o painel de controle
python painel/painel.py
```

No painel, clique em **Iniciar automação**. Você tem 3 segundos (definido
em `preencher_cadastro.py`) para clicar na janela do sistema legado antes
do robô começar a digitar.

## Calibrando as coordenadas

As posições dos campos em `automacao/preencher_cadastro.py` (dicionário
`CAMPOS`) foram estimadas para a janela abrindo em `480x480+100+100`
(definido em `legacy_app.py`). Se a resolução da sua tela for diferente,
ajuste:

```bash
python -c "import pyautogui, time; time.sleep(3); print(pyautogui.position())"
```

Rode esse comando, passe o mouse em cima de cada campo dentro dos 3
segundos, anote o `(x, y)` impresso e atualize o dicionário `CAMPOS`.

