import random
import string
import os
import sqlite3
import bcrypt


# Lista de nomes, raças e gêneros para geração de dados aleatórios
nomes = [
    'Arthur', 'Bernardo', 'Carlos', 'Daniel', 'Eduardo', 'Felipe', 'Gabriel',
    'Hugo', 'Igor', 'João', 'Kevin', 'Lucas', 'Mateus', 'Nicolas', 'Otávio',
    'Pedro', 'Rafael', 'Samuel', 'Thiago', 'Vinícius', 'William', 'Xavier',
    'Yan', 'Zaqueu', 'Alexandre', 'Bruno', 'Cauã', 'David', 'Enzo',
    'Francisco', 'Gustavo', 'Henrique', 'Isaac', 'Joaquim', 'Leonardo',
    'Miguel', 'Noah', 'Paulo', 'Renato', 'Rodrigo', 'Tomás', 'Victor',
    'Yuri', 'André', 'César', 'Diego', 'Elias', 'Fernando', 'Guilherme',
    'Heitor', 'Alice', 'Beatriz', 'Clara', 'Diana', 'Emília', 'Fernanda',
    'Giovanna', 'Helena', 'Isadora', 'Júlia', 'Karen', 'Laís', 'Maria',
    'Nicole', 'Olívia', 'Paula', 'Rafaela', 'Sofia', 'Tainá', 'Valentina',
    'Vitória', 'Yasmin', 'Ana', 'Bárbara', 'Camila', 'Daniela', 'Elisa',
    'Fabiana', 'Gabriela', 'Helen', 'Ingrid', 'Jéssica', 'Larissa',
    'Letícia', 'Lívia', 'Luana', 'Marcela', 'Mariana', 'Natália', 'Paloma',
    'Rebeca', 'Sara', 'Tânia', 'Vera', 'Waldete', 'Ximena', 'Yolanda',
    'Zaira', 'Zoe', 'Cecília'
]

racas = [
    "Branco", "Negro", "Pardo", "Indígena", "Amarelo (ascendência asiática)",
    "Mulato", "Moreno claro", "Moreno escuro", "Cafuzo (indígena + negro)",
    "Mestiço", "Albino", "Pele clara", "Pele média", "Pele escura",
    "Pele oliva", "Pele bronzeada", "Pele negra retinta", "Pele clara rosada",
    "Pele amarelada", "Pele acobreada"
]
generos = [
    "Masculino", "Feminino", "Não-binário", "Transgênero Masculino",
    "Transgênero Feminino", "Gênero Fluido", "Agênero (sem identificação de gênero)",
    "Bigênero", "Outro"
]

def criar_tabela(cursor):
    """
    Cria a tabela 'info_p' no banco de dados, se ela ainda não existir.
    """
    try:
        # A nova tabela agora inclui um campo para o hash da senha
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS info_p (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT,
                idade INTEGER,
                email TEXT,
                raca TEXT,
                sexo TEXT,
                senha_hash TEXT
            )
        """)
        print("Tabela 'info_p' criada ou já existe.")
    except sqlite3.Error as erro:
        print(f"Erro ao criar tabela: {erro}")
        # Retorna False em caso de erro para interromper a execução
        return False
    return True

def inserir_dados_aleatorios(cursor, conn, num_registros=99999):
    """
    Gera e insere dados aleatórios na tabela 'info_p'.
    
    Args:
        cursor: O objeto cursor do SQLite.
        conn: O objeto de conexão com o banco de dados.
        num_registros: O número de registros a serem inseridos.
    """
    try:
        for i in range(num_registros):
            nome = random.choice(nomes)
            idade = random.randint(1, 100)
            
            # Gera um e-mail único para cada nome, ajustando caracteres especiais
            email_base = nome.lower().replace(' ', '').replace('á', 'a').replace('ã', 'a').replace('é', 'e').replace('ó', 'o').replace('ç', 'c')
            email = f"{email_base}{i}@exemplo.com"
            
            raca = random.choice(racas)
            genero = random.choice(generos)
            
            # Geração de senha aleatória e hash
            caracteres = string.ascii_letters + string.digits + string.punctuation
            senha_aleatoria = "".join(random.choice(caracteres) for _ in range(12))
            senha_bytes = senha_aleatoria.encode("utf-8")
            sal = bcrypt.gensalt()
            senha_hash = bcrypt.hashpw(senha_bytes, sal)

            # Insere os dados de forma segura com parâmetros de interrogação (?)
            cursor.execute(
                "INSERT INTO info_p (nome, idade, email, raca, sexo, senha_hash) VALUES (?, ?, ?, ?, ?, ?)",
                (nome, idade, email, raca, genero, senha_hash)
            )
            
            if (i + 1) % 10 == 0:
                print(f"Inseridos {i + 1} registros...")

        conn.commit()  # Confirma todas as transações
        print(f"\n{num_registros} registros inseridos com sucesso!")

    except sqlite3.Error as erro:
        print(f"Erro ao inserir dados: {erro}")
        conn.rollback() # Reverte as alterações em caso de erro

def remover_duplicatas(cursor, conn):
    """
    Remove registros duplicados da tabela 'info_p' com base no campo 'email'.
    Mantém o registro com o menor 'id' para cada email.
    """
    try:
        cursor.execute("""
            DELETE FROM info_p
            WHERE id NOT IN (
                SELECT MIN(id)
                FROM info_p
                GROUP BY email
            );
        """)
        conn.commit()
        print("Registros duplicados removidos com sucesso (se houver).")
    except sqlite3.Error as erro:
        print(f"Erro ao remover duplicatas: {erro}")
        conn.rollback()

def main():
    """
    Função principal que gerencia o fluxo de execução.
    """
    DB_NAME = 'dados_random.db'
    
    conn = None
    try:
        # Conecta ao banco de dados (será criado se não existir)
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        # Cria a tabela e verifica se a operação foi bem-sucedida
        if criar_tabela(cursor):
            # Limpa o console para melhor visualização
            os.system('cls' if os.name == 'nt' else 'clear')
            print(f"Conectado ao banco de dados: {DB_NAME}")
            
            # Chama a função para inserir os dados
            inserir_dados_aleatorios(cursor, conn)

            # Chama a função para remover duplicatas
            remover_duplicatas(cursor, conn)

    except sqlite3.Error as erro:
        print(f"Erro de conexão com o banco de dados: {erro}")
    finally:
        # Fecha a conexão se ela estiver aberta
        if conn:
            conn.close()
            print("Conexão com o banco de dados fechada.")

if __name__ == "__main__":
    main()