# Banco no Terminal

Simulador de conta bancária em Python, com menu no terminal e dados salvos entre execuções.

## O que faz
- Depósito, saque e consulta de saldo.
- Limite de cheque especial configurável.
- Histórico de movimentações com data, tipo, categoria e saldo após cada operação.
- Resumo de gastos por categoria.
- Valida as entradas (aceita `150,50` ou `150.50`, recusa valores negativos ou inválidos).
- Salva os dados em JSON local, que não vai para o repositório.

## Tecnologias
Python 3 (biblioteca padrão: `json`, `datetime`, `os`).

## Como rodar
```
python banco.py
```
