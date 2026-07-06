"""
Gera uma massa de dados fake (não usa dados reais de ninguém) para
alimentar a automação de cadastro. Salva em dados/clientes.csv.

Rode: python dados/gerar_dados.py
"""
import csv
from pathlib import Path
from faker import Faker

fake = Faker("pt_BR")

QUANTIDADE = 20  # quantos registros o robô vai cadastrar
SAIDA = Path(__file__).parent / "clientes.csv"


def gerar_cliente() -> dict:
    return {
        "nome": fake.name(),
        "cpf": fake.cpf(),
        "nascimento": fake.date_of_birth(minimum_age=18, maximum_age=75).strftime("%d/%m/%Y"),
        "telefone": fake.phone_number(),
        "email": fake.email(),
        "endereco": fake.street_address(),
        "cidade": fake.city(),
        "estado": fake.estado_sigla(),
    }


def main():
    clientes = [gerar_cliente() for _ in range(QUANTIDADE)]

    with open(SAIDA, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=clientes[0].keys())
        writer.writeheader()
        writer.writerows(clientes)

    print(f"{QUANTIDADE} clientes fake gerados em: {SAIDA}")


if __name__ == "__main__":
    main()
