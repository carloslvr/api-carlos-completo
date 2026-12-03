import logging

from fastapi import FastAPI, HTTPException, Path, Request
from fastapi.responses import JSONResponse
from mysql.connector import Error as MySQLError
from pydantic import BaseModel, Field

from database import executar_sql


app = FastAPI(
    title="API de Tutores e Pets",
    description="API para cadastrar e consultar tutores e seus animais.",
    version="1.0.0"
)


@app.exception_handler(MySQLError)
def tratar_erro_mysql(request: Request, exc: MySQLError):
    logging.getLogger("uvicorn.error").error("Falha no MySQL: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Não foi possível acessar o banco de dados."}
    )


# MODELOS UTILIZADOS PARA VALIDAR OS DADOS RECEBIDOS

class DadosTutor(BaseModel):
    nome: str = Field(min_length=1, max_length=100)
    telefone: str = Field(min_length=1, max_length=20)


class DadosPet(BaseModel):
    nome: str = Field(min_length=1, max_length=100)
    especie: str = Field(min_length=1, max_length=50)
    tutorId: int = Field(gt=0)


# FUNÇÕES QUE ORGANIZAM OS DADOS DEVOLVIDOS PELO MYSQL

def formatar_tutor(registro):
    return {
        "id": registro["id"],
        "nome": registro["nome"],
        "telefone": registro["telefone"]
    }


def formatar_pet(registro):
    return {
        "id": registro["id"],
        "nome": registro["nome"],
        "especie": registro["especie"],
        "tutorId": registro["tutorId"]
    }


def resposta_sql(comando, valores):
    return {
        "instrucaosql": {
            "sql": comando,
            "parametros": list(valores)
        }
    }


def buscar_tutor(id_tutor):
    return executar_sql(
        "SELECT * FROM tutores WHERE id = %s",
        (id_tutor,)
    )


def buscar_pet(id_pet):
    return executar_sql(
        "SELECT * FROM pets WHERE id = %s",
        (id_pet,)
    )


# TUTORES

@app.get("/listartutores")
def listar_tutores():
    comando = "SELECT * FROM tutores ORDER BY id"
    registros = executar_sql(comando)

    return {
        "dados": [formatar_tutor(item) for item in registros],
        **resposta_sql(comando, ())
    }


@app.get("/consultartutor/{id}")
def consultar_tutor(id: int = Path(gt=0)):
    comando = "SELECT * FROM tutores WHERE id = %s"
    valores = (id,)
    resultado = executar_sql(comando, valores)

    if not resultado:
        raise HTTPException(status_code=404, detail="Tutor não encontrado.")

    return {
        "dados": formatar_tutor(resultado[0]),
        **resposta_sql(comando, valores)
    }


@app.post("/criartutor")
def criar_tutor(tutor: DadosTutor):
    comando = """
        INSERT INTO tutores (nome, telefone)
        VALUES (%s, %s)
    """
    valores = (tutor.nome, tutor.telefone)
    novo_registro = executar_sql(comando, valores)

    tutor_inserido = buscar_tutor(novo_registro["id"])

    return {
        "dados": formatar_tutor(tutor_inserido[0]),
        **resposta_sql(comando, valores)
    }


@app.put("/atualizatutor/{id}")
def atualizar_tutor(tutor: DadosTutor, id: int = Path(gt=0)):
    if not buscar_tutor(id):
        raise HTTPException(status_code=404, detail="Tutor não encontrado.")

    comando = """
        UPDATE tutores
        SET nome = %s, telefone = %s
        WHERE id = %s
    """
    valores = (tutor.nome, tutor.telefone, id)
    executar_sql(comando, valores)

    atualizado = buscar_tutor(id)

    return {
        "dados": formatar_tutor(atualizado[0]),
        **resposta_sql(comando, valores)
    }


@app.delete("/excluitutor/{id}")
def excluir_tutor(id: int = Path(gt=0)):
    if not buscar_tutor(id):
        raise HTTPException(status_code=404, detail="Tutor não encontrado.")

    pets_vinculados = executar_sql(
        "SELECT id FROM pets WHERE tutorId = %s",
        (id,)
    )

    if pets_vinculados:
        raise HTTPException(
            status_code=409,
            detail="Este tutor possui pets cadastrados. Exclua os pets antes."
        )

    comando = "DELETE FROM tutores WHERE id = %s"
    valores = (id,)
    executar_sql(comando, valores)

    return {
        "mensagem": "Tutor excluído com sucesso.",
        **resposta_sql(comando, valores)
    }


# PETS

@app.get("/listarpets")
def listar_pets():
    comando = "SELECT * FROM pets ORDER BY id"
    registros = executar_sql(comando)

    return {
        "dados": [formatar_pet(item) for item in registros],
        **resposta_sql(comando, ())
    }


@app.get("/consultarpet/{id}")
def consultar_pet(id: int = Path(gt=0)):
    comando = "SELECT * FROM pets WHERE id = %s"
    valores = (id,)
    resultado = executar_sql(comando, valores)

    if not resultado:
        raise HTTPException(status_code=404, detail="Pet não encontrado.")

    return {
        "dados": formatar_pet(resultado[0]),
        **resposta_sql(comando, valores)
    }


@app.post("/criarpet")
def criar_pet(pet: DadosPet):
    if not buscar_tutor(pet.tutorId):
        raise HTTPException(status_code=404, detail="Tutor informado não existe.")

    comando = """
        INSERT INTO pets (nome, especie, tutorId)
        VALUES (%s, %s, %s)
    """
    valores = (pet.nome, pet.especie, pet.tutorId)
    novo_registro = executar_sql(comando, valores)

    pet_inserido = buscar_pet(novo_registro["id"])

    return {
        "dados": formatar_pet(pet_inserido[0]),
        **resposta_sql(comando, valores)
    }


@app.put("/atualizapet/{id}")
def atualizar_pet(pet: DadosPet, id: int = Path(gt=0)):
    if not buscar_pet(id):
        raise HTTPException(status_code=404, detail="Pet não encontrado.")

    if not buscar_tutor(pet.tutorId):
        raise HTTPException(status_code=404, detail="Tutor informado não existe.")

    comando = """
        UPDATE pets
        SET nome = %s, especie = %s, tutorId = %s
        WHERE id = %s
    """
    valores = (pet.nome, pet.especie, pet.tutorId, id)
    executar_sql(comando, valores)

    pet_atualizado = buscar_pet(id)

    return {
        "dados": formatar_pet(pet_atualizado[0]),
        **resposta_sql(comando, valores)
    }


@app.delete("/excluipet/{id}")
def excluir_pet(id: int = Path(gt=0)):
    if not buscar_pet(id):
        raise HTTPException(status_code=404, detail="Pet não encontrado.")

    comando = "DELETE FROM pets WHERE id = %s"
    valores = (id,)
    executar_sql(comando, valores)

    return {
        "mensagem": "Pet excluído com sucesso.",
        **resposta_sql(comando, valores)
    }
