
import os
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv


load_dotenv(Path(__file__).with_name(".env"))


def executar_sql(comando, valores=()):
    """Executa uma instrução SQL e devolve linhas ou dados da alteração."""

    conexao = None
    cursor = None

    try:
        conexao = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", "3306")),
            database=os.getenv("DB_NAME", "hotel_pet"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", "")
        )

        cursor = conexao.cursor(dictionary=True)
        cursor.execute(comando, valores)

        if cursor.with_rows:
            return cursor.fetchall()

        conexao.commit()

        return {
            "id": cursor.lastrowid,
            "linhas_afetadas": cursor.rowcount
        }

    except Exception:
        if conexao is not None and conexao.is_connected():
            conexao.rollback()
        raise

    finally:
        if cursor is not None:
            cursor.close()

        if conexao is not None and conexao.is_connected():
            conexao.close()
