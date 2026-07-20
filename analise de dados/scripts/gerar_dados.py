"""
ETAPA 3 — Inserir dados no banco (MariaDB)

O script:
    1. Conecta no banco
    2. Insere os dados (clientes, produtos, vendas)
    3. Trata erros de conexão e de inserção

Configuração:
    Crie um .env na raiz do projeto com:
        DB_HOST=127.0.0.1
        DB_PORT=3306
        DB_USER=root
        DB_PASSWORD=2471
        DB_NAME=projeto_dados

Execução:
    python scripts/gerar_dados.py
"""
import os
import random
from datetime import date, timedelta

import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "projeto_dados"),
    "charset": "utf8mb4",
}

random.seed(42)

N_CLIENTES = 40
N_PRODUTOS = 20
N_VENDAS = 200

NOMES = [
    "Ana Silva", "Bruno Souza", "Carla Oliveira", "Daniel Santos", "Eduarda Costa",
    "Felipe Pereira", "Gabriela Almeida", "Henrique Rodrigues", "Isabela Carvalho", "João Ferreira",
    "Karina Gomes", "Lucas Martins", "Mariana Barbosa", "Nicolas Ribeiro", "Otávio Lima",
    "Patrícia Araújo", "Rafael Nascimento", "Sabrina Cardoso", "Thiago Teixeira", "Vanessa Correia",
    "William Dias", "Yasmin Castro", "Alexandre Pinto", "Beatriz Rocha", "Caio Mendes",
    "Débora Nunes", "Emerson Moreira", "Fernanda Cavalcanti", "Guilherme Reis", "Helena Monteiro",
    "Igor Freitas", "Juliana Pires", "Kevin Borges", "Larissa Azevedo", "Marcelo Tavares",
    "Natália Vieira", "Otto Campos", "Priscila Farias", "Rodrigo Sales", "Sandra Macedo",
]

CIDADES_ESTADOS = [
    ("São Paulo", "SP"), ("Rio de Janeiro", "RJ"), ("Belo Horizonte", "MG"), ("Curitiba", "PR"),
    ("Porto Alegre", "RS"), ("Salvador", "BA"), ("Recife", "PE"), ("Fortaleza", "CE"),
    ("Brasília", "DF"), ("Manaus", "AM"), ("Goiânia", "GO"), ("Belém", "PA"),
    ("Vitória", "ES"), ("Florianópolis", "SC"), ("Campo Grande", "MS"), ("Natal", "RN"),
    ("João Pessoa", "PB"), ("Maceió", "AL"), ("Teresina", "PI"), ("Cuiabá", "MT"),
]

PRODUTOS = [
    ("Notebook Pro 15", "Eletrônicos", 4500.00),
    ("Smartphone X20", "Eletrônicos", 2300.00),
    ("Fone de Ouvido Bluetooth", "Eletrônicos", 250.00),
    ("Smart TV 50\"", "Eletrônicos", 3200.00),
    ("Tablet 10\"", "Eletrônicos", 1500.00),
    ("Camiseta Básica", "Vestuário", 49.90),
    ("Calça Jeans", "Vestuário", 129.90),
    ("Jaqueta de Couro", "Vestuário", 399.00),
    ("Tênis Esportivo", "Vestuário", 259.90),
    ("Vestido Floral", "Vestuário", 159.00),
    ("Cafeteira Elétrica", "Eletrodomésticos", 320.00),
    ("Liquidificador", "Eletrodomésticos", 180.00),
    ("Micro-ondas", "Eletrodomésticos", 650.00),
    ("Aspirador de Pó", "Eletrodomésticos", 540.00),
    ("Air Fryer", "Eletrodomésticos", 420.00),
    ("Sofá 3 Lugares", "Móveis", 1899.00),
    ("Mesa de Jantar", "Móveis", 1200.00),
    ("Cadeira Gamer", "Móveis", 899.00),
    ("Estante de Livros", "Móveis", 350.00),
    ("Cama Box Casal", "Móveis", 1599.00),
]

assert len(NOMES) == N_CLIENTES
assert len(PRODUTOS) == N_PRODUTOS


def gerar_clientes() -> list[dict]:
    clientes = []
    for nome in NOMES:
        cidade, estado = random.choice(CIDADES_ESTADOS)
        clientes.append({"nome": nome, "cidade": cidade, "estado": estado})
    return clientes


def gerar_produtos() -> list[dict]:
    return [
        {"nome_produto": nome, "categoria": categoria, "preco": preco}
        for nome, categoria, preco in PRODUTOS
    ]


def gerar_vendas(ids_clientes: list[int], ids_produtos: list[int]) -> list[dict]:
    data_inicio = date(2024, 1, 1)
    data_fim = date(2024, 12, 31)
    intervalo_dias = (data_fim - data_inicio).days

    vendas = []
    for _ in range(N_VENDAS):
        vendas.append({
            "id_cliente": random.choice(ids_clientes),
            "id_produto": random.choice(ids_produtos),
            "quantidade": random.randint(1, 10),
            "data_venda": data_inicio + timedelta(days=random.randint(0, intervalo_dias)),
        })
    return vendas


def tabelas_ja_tem_dados(cursor) -> bool:
    contagens = {}
    for tabela in ("clientes", "produtos", "vendas"):
        cursor.execute(f"SELECT COUNT(*) FROM {tabela}")
        contagens[tabela] = cursor.fetchone()[0]
    if any(contagens.values()):
        print(f"[AVISO] Tabelas já contêm dados: {contagens}")
        print("Script abortado para evitar duplicar. Limpe as tabelas antes de rodar de novo, se for o caso.")
        return True
    return False


def main():
    conn = None
    cursor = None
    try:
        # 1. Conectar no banco
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        print(f"Conectado ao banco '{DB_CONFIG['database']}' em {DB_CONFIG['host']}:{DB_CONFIG['port']}")

        # Idempotência: não insere de novo se as tabelas já têm dados
        if tabelas_ja_tem_dados(cursor):
            return

        # 2. Inserir os dados
        clientes = gerar_clientes()
        cursor.executemany(
            "INSERT INTO clientes (nome, cidade, estado) VALUES (%s, %s, %s)",
            [(c["nome"], c["cidade"], c["estado"]) for c in clientes],
        )

        produtos = gerar_produtos()
        cursor.executemany(
            "INSERT INTO produtos (nome_produto, categoria, preco) VALUES (%s, %s, %s)",
            [(p["nome_produto"], p["categoria"], p["preco"]) for p in produtos],
        )

        # Busca os IDs reais gerados pelo AUTO_INCREMENT (não assume um range fixo)
        cursor.execute("SELECT id_cliente FROM clientes")
        ids_clientes = [row[0] for row in cursor.fetchall()]

        cursor.execute("SELECT id_produto FROM produtos")
        ids_produtos = [row[0] for row in cursor.fetchall()]

        vendas = gerar_vendas(ids_clientes, ids_produtos)
        cursor.executemany(
            "INSERT INTO vendas (id_cliente, id_produto, quantidade, data_venda) VALUES (%s, %s, %s, %s)",
            [(v["id_cliente"], v["id_produto"], v["quantidade"], v["data_venda"]) for v in vendas],
        )

        conn.commit()
        print(f"Inseridos: {len(clientes)} clientes, {len(produtos)} produtos, {len(vendas)} vendas.")

    except Error as e:
        # 3. Tratar erros
        print(f"[ERRO] Falha ao conectar ou inserir dados: {e}")
        if conn is not None:
            conn.rollback()

    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None and conn.is_connected():
            conn.close()
            print("Conexão encerrada.")


if __name__ == "__main__":
    main()
