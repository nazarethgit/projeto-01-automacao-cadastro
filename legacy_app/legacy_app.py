"""
Sistema de Cadastro de Clientes — v1998
=========================================
Este é o "sistema legado" que a automação (PyAutoGUI) vai operar.
É um app Tkinter de propósito, simulando um ERP antigo: janela de
tamanho fixo, sem redimensionar, campos em posição sempre igual —
exatamente o tipo de sistema que só se automatiza no "grito" (clique
+ digita), sem API disponível.

Rode este arquivo primeiro e deixe a janela aberta. Depois rode a
automação (automacao/preencher_cadastro.py) apontando para ela.
"""
import tkinter as tk
from tkinter import ttk, messagebox


class SistemaLegado(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sistema de Cadastro de Clientes - v1998")
        self.geometry("480x480+100+100")   # tamanho E posição fixos -> importante para o pyautogui
        self.resizable(False, False)
        self.configure(bg="#C0C0C0")       # cinza clássico "sistema antigo"

        self.clientes_cadastrados = []
        self._montar_form()

    def _montar_form(self):
        estilo_label = {"bg": "#C0C0C0", "font": ("MS Sans Serif", 10)}
        pad = {"padx": 12, "pady": 6}

        titulo = tk.Label(
            self, text="CADASTRO DE CLIENTE",
            bg="#000080", fg="white", font=("MS Sans Serif", 12, "bold"),
        )
        titulo.pack(fill="x")

        form = tk.Frame(self, bg="#C0C0C0")
        form.pack(fill="both", expand=True, **pad)

        self.campos = {}
        rotulos = [
            ("nome", "Nome completo:"),
            ("cpf", "CPF:"),
            ("nascimento", "Data de nascimento (dd/mm/aaaa):"),
            ("telefone", "Telefone:"),
            ("email", "E-mail:"),
            ("endereco", "Endereço:"),
            ("cidade", "Cidade:"),
        ]

        for i, (chave, rotulo) in enumerate(rotulos):
            tk.Label(form, text=rotulo, anchor="w", **estilo_label).grid(
                row=i, column=0, sticky="w", pady=4
            )
            entrada = tk.Entry(form, width=32, font=("MS Sans Serif", 10))
            entrada.grid(row=i, column=1, pady=4, padx=(8, 0))
            self.campos[chave] = entrada

        # Estado (combobox, igual sistema antigo teria)
        tk.Label(form, text="Estado (UF):", anchor="w", **estilo_label).grid(
            row=len(rotulos), column=0, sticky="w", pady=4
        )
        self.campo_estado = ttk.Combobox(
            form, width=29,
            values=["DF", "SP", "RJ", "MG", "RS", "PR", "BA", "GO", "SC", "PE"],
            state="readonly",
        )
        self.campo_estado.grid(row=len(rotulos), column=1, pady=4, padx=(8, 0))

        botoes = tk.Frame(self, bg="#C0C0C0")
        botoes.pack(fill="x", pady=10)

        btn_cadastrar = tk.Button(
            botoes, text="Cadastrar", width=14,
            command=self.cadastrar, font=("MS Sans Serif", 10, "bold"),
        )
        btn_cadastrar.pack(side="left", padx=(12, 6))

        btn_limpar = tk.Button(botoes, text="Limpar", width=14, command=self.limpar)
        btn_limpar.pack(side="left")

        rodape = tk.Label(
            self, text=f"Clientes cadastrados nesta sessão: 0",
            bg="#C0C0C0", font=("MS Sans Serif", 9), name="contador",
        )
        rodape.pack(side="bottom", pady=6)
        self.label_contador = rodape

    def cadastrar(self):
        dados = {chave: campo.get() for chave, campo in self.campos.items()}
        dados["estado"] = self.campo_estado.get()

        if not dados["nome"] or not dados["cpf"]:
            messagebox.showwarning("Atenção", "Nome e CPF são obrigatórios.")
            return

        self.clientes_cadastrados.append(dados)
        self.label_contador.config(
            text=f"Clientes cadastrados nesta sessão: {len(self.clientes_cadastrados)}"
        )
        self.limpar()

    def limpar(self):
        for campo in self.campos.values():
            campo.delete(0, tk.END)
        self.campo_estado.set("")
        self.campos["nome"].focus()


if __name__ == "__main__":
    app = SistemaLegado()
    app.mainloop()
