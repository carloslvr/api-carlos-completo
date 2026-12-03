# API de Tutores e Pets

Projeto FastAPI para cadastrar tutores e os pets relacionados a eles, utilizando MySQL.

## Estrutura

- `main.py`: rotas da API, validação e respostas.
- `database.py`: conexão com MySQL e execução dos comandos SQL.
- `database.sql`: criação do banco e das tabelas.
- `.env.example`: exemplo das configurações de conexão.
- `requirements.txt`: bibliotecas necessárias.

## Preparar o banco

1. Abra o MySQL Workbench.
2. Execute o conteúdo de `database.sql`.
3. Copie `.env.example` para um arquivo chamado `.env`.
4. Informe usuário e senha do seu MySQL no `.env`.

O script cria o banco `hotel_pet` e as tabelas `tutores` e `pets`. A tabela `pets` possui uma chave estrangeira `tutorId` que aponta para `tutores.id`. Um tutor não pode ser excluído enquanto ainda tiver pets cadastrados.

## Instalar e iniciar

No terminal, dentro desta pasta, execute:

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

A documentação interativa fica em `http://127.0.0.1:8000/docs`.

## Endpoints

### Tutores

- `GET /listartutores`
- `GET /consultartutor/{id}`
- `POST /criartutor`
- `PUT /atualizatutor/{id}`
- `DELETE /excluitutor/{id}`

### Pets

- `GET /listarpets`
- `GET /consultarpet/{id}`
- `POST /criarpet`
- `PUT /atualizapet/{id}`
- `DELETE /excluipet/{id}`

## Exemplos de JSON

### Criar tutor

```json
{
  "nome": "Carlos Silva",
  "telefone": "47999999999"
}
```

### Criar pet

Use o ID de um tutor que já exista:

```json
{
  "nome": "Rex",
  "especie": "Cachorro",
  "tutorId": 1
}
```

As rotas de consulta e alteração retornam HTTP 404 quando o registro não existe. A criação ou atualização de pet também verifica se o tutor informado existe.
