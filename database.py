import sqlite3

DB = "banco.db"


def criar_banco():

    conn = sqlite3.connect(DB)

    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS arquivos_enviados (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        caminho_arquivo TEXT UNIQUE,
        data_envio DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()


def arquivo_ja_enviado(caminho_arquivo):

    conn = sqlite3.connect(DB)

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id
        FROM arquivos_enviados
        WHERE caminho_arquivo = ?
        """,
        (caminho_arquivo,)
    )

    resultado = cursor.fetchone()

    conn.close()

    return resultado is not None


def registrar_arquivo(caminho_arquivo):

    conn = sqlite3.connect(DB)

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO arquivos_enviados
        (caminho_arquivo)
        VALUES (?)
        """,
        (caminho_arquivo,)
    )

    conn.commit()
    conn.close()


if __name__ == "__main__":
    criar_banco()