import logging

from fastapi import FastAPI, HTTPException, Path, Query, Request, Response
from fastapi.responses import JSONResponse
from mysql.connector import Error as MySQLError

from api.database import executar_sql

app = FastAPI(title="API Hotel Pets")


@app.exception_handler(MySQLError)
def erro_de_banco(request: Request, exc: MySQLError):
    logging.getLogger("uvicorn.error").error("Erro no MySQL: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Não foi possível acessar o banco de dados."},
    )

def representar_tutor(tutor):
    return {
        "id": tutor["id"],
        "nome": tutor["nome"],
        "telefone": tutor["telefone"],
        "rua": tutor["rua"],
        "numero": tutor["numero"],
        "bairro": tutor["bairro"],
        "cidade": tutor["cidade"],
        "estado": tutor["estado"],
        "cep": tutor["cep"],
    }

@app.get("/tutores")
def listar_tutores():
    sql = """
        SELECT id, nome, telefone, rua, numero, bairro, cidade, estado, cep
        FROM tutores
        ORDER BY id
    """
    tutores = executar_sql(sql)

    return {
        "dados": [representar_tutor(tutor) for tutor in tutores],
        "didatica": {"sql": sql, "parametros": []},
    }

@app.get("/pets")
def listar_pets():
    sql = "SELECT id, nome, especie, tutor_id FROM pets ORDER BY id"
    pets = executar_sql(sql)

    return {
        "dados": pets,
        "didatica": {"sql": sql, "parametros": []},
    }

@app.get("/tutores/{id_tutor}")
def consultar_tutor(id_tutor: int = Path(gt=0)):
    sql = "SELECT id, nome, telefone, rua, numero, bairro, cidade, estado, cep FROM tutores WHERE id = %s"
    parametros = (id_tutor,)
    tutores = executar_sql(sql, parametros)

    if not tutores:
        raise HTTPException(status_code=404, detail="Tutor não encontrado.")

    return {
        "dados": representar_tutor(tutores[0]),
        "didatica": {"sql": sql, "parametros": list(parametros)},
    }

@app.get("/pets/{pet_id}")
def consultar_pet(pet_id: int = Path(gt=0)):
    sql = "SELECT id, nome, especie, tutor_id FROM pets WHERE id = %s"
    parametros = (pet_id,)
    pets = executar_sql(sql, parametros)

    if not pets:
        raise HTTPException(status_code=404, detail="Pet não encontrado")

    return {
        "dados": pets[0],
        "didatica": {"sql": sql, "parametros": list(parametros)},
    }