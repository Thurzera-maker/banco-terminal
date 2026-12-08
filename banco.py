import os
import json
from datetime import datetime

ARQUIVO_DADOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "banquinho_dados.json")

# ---------- Persistência ----------

def carregar_dados():
    if os.path.exists(ARQUIVO_DADOS):
        with open(ARQUIVO_DADOS, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                print("Aviso: arquivo de dados corrompido, começando do zero.")
    return {"saldo": 0.0, "limite": 0.0, "historico": []}


def salvar_dados(dados):
    with open(ARQUIVO_DADOS, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=2, ensure_ascii=False)


# ---------- Utilitários de input ----------

def ler_valor(mensagem):
    while True:
        entrada = input(mensagem).replace(",", ".").strip()
        try:
            valor = float(entrada)
            if valor <= 0:
                print("Valor precisa ser maior que zero.")
                continue
            return round(valor, 2)
        except ValueError:
            print("Digite um número válido (ex: 150.50).")


def ler_opcao(min_op, max_op):
    while True:
        entrada = input("Digite a opção: ").strip()
        if entrada.isdigit() and min_op <= int(entrada) <= max_op:
            return int(entrada)
        print("Opção inválida, tenta de novo.")


def registrar(dados, tipo, valor, categoria=""):
    dados["historico"].append({
        "data": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "tipo": tipo,
        "categoria": categoria,
        "valor": valor,
        "saldo_depois": dados["saldo"],
    })


# ---------- Ações do menu ----------

def ver_saldo(dados):
    saldo = dados["saldo"]
    if saldo < 0:
        print(f"Seu saldo atual é: R$ {saldo:.2f} (você está devendo R$ {abs(saldo):.2f})")
    else:
        print(f"Seu saldo atual é: R$ {saldo:.2f}")
    if dados["limite"] > 0:
        print(f"Limite disponível (cheque especial): R$ {dados['limite']:.2f}")


def depositar(dados):
    valor = ler_valor("Quanto entrou na conta? R$ ")
    categoria = input("De onde veio? (salário, pix, venda... ou enter pra pular): ").strip() or "outros"
    dados["saldo"] = round(dados["saldo"] + valor, 2)
    registrar(dados, "deposito", valor, categoria)
    salvar_dados(dados)
    print(f"Novo saldo: R$ {dados['saldo']:.2f}")


def sacar(dados):
    valor = ler_valor("Quanto você gastou? R$ ")
    categoria = input("Categoria do gasto (mercado, transporte, lazer... ou enter pra pular): ").strip() or "outros"

    saldo_projetado = round(dados["saldo"] - valor, 2)

    if saldo_projetado < -dados["limite"]:
        print(f"\nEssa despesa estoura seu limite!")
        print(f"Saldo atual: R$ {dados['saldo']:.2f} | Limite: R$ {dados['limite']:.2f}")
        print(f"Ficaria devendo: R$ {abs(saldo_projetado):.2f} (limite máximo de dívida: R$ {dados['limite']:.2f})")
        confirmar = input("Quer registrar mesmo assim? (s/n): ").strip().lower()
        if confirmar != "s":
            print("Gasto cancelado.")
            return

    dados["saldo"] = saldo_projetado
    registrar(dados, "gasto", valor, categoria)
    salvar_dados(dados)

    if dados["saldo"] < 0:
        print(f"Pô, saldo negativo! Você ficou devendo: R$ {abs(dados['saldo']):.2f}")
    else:
        print(f"Novo saldo: R$ {dados['saldo']:.2f}")


def definir_limite(dados):
    print(f"Limite atual: R$ {dados['limite']:.2f}")
    valor = input("Novo limite de cheque especial (enter pra manter): R$ ").replace(",", ".").strip()
    if valor:
        try:
            dados["limite"] = round(float(valor), 2)
            salvar_dados(dados)
            print(f"Limite atualizado para R$ {dados['limite']:.2f}")
        except ValueError:
            print("Valor inválido, mantendo o limite anterior.")


def ver_historico(dados, quantidade=10):
    historico = dados["historico"]
    if not historico:
        print("Nenhuma movimentação registrada ainda.")
        return
    print(f"\n--- Últimas {min(quantidade, len(historico))} movimentações ---")
    for item in historico[-quantidade:][::-1]:
        sinal = "+" if item["tipo"] == "deposito" else "-"
        print(f"{item['data']} | {sinal}R$ {item['valor']:.2f} | {item['categoria']:12} | saldo: R$ {item['saldo_depois']:.2f}")


def resumo_por_categoria(dados):
    gastos = {}
    for item in dados["historico"]:
        if item["tipo"] == "gasto":
            gastos[item["categoria"]] = gastos.get(item["categoria"], 0) + item["valor"]

    if not gastos:
        print("Nenhum gasto registrado ainda.")
        return

    total = sum(gastos.values())
    print("\n--- Gastos por categoria ---")
    for categoria, valor in sorted(gastos.items(), key=lambda x: x[1], reverse=True):
        percentual = (valor / total) * 100
        barra = "█" * int(percentual / 5)
        print(f"{categoria:12} R$ {valor:8.2f} ({percentual:5.1f}%) {barra}")
    print(f"{'TOTAL':12} R$ {total:8.2f}")


# ---------- Loop principal ----------

def main():
    dados = carregar_dados()

    while True:
        print("\n=== MEU BANQUINHO PESSOAL ===")
        print("1 - Ver saldo")
        print("2 - Depositar / Receber dinheiro")
        print("3 - Sacar / Registrar gasto")
        print("4 - Ver histórico")
        print("5 - Resumo de gastos por categoria")
        print("6 - Definir limite de cheque especial")
        print("7 - Sair")

        opcao = ler_opcao(1, 7)

        if opcao == 1:
            ver_saldo(dados)
        elif opcao == 2:
            depositar(dados)
        elif opcao == 3:
            sacar(dados)
        elif opcao == 4:
            ver_historico(dados)
        elif opcao == 5:
            resumo_por_categoria(dados)
        elif opcao == 6:
            definir_limite(dados)
        elif opcao == 7:
            print("Valeu! Tudo salvo com sucesso.")
            break


if __name__ == "__main__":
    main()