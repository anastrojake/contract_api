# Contract API

Teste técnico baseado no gerenciamento de criação e cancelamentos de contrato

## Como rodar
O projeto inclui configuração com Docker (Postgres, Redis, API)
Pode ser utilizado para rodar tudo em containers:
```bash
docker-compose up --build
```
Mas, se quiser rodar na máquina localmente:
### 1 - Clone o projeto

```bash
git clone <repo-url>
cd contract_project
```
### 2 - Crie ambiente virtual
```bash
python -m venv .venv
```
####  Windows
```bash
.venv\Scripts\activate
```
#### Linux/macOs
```bash
source .venv/bin/activate
```
### 3 - Instalar Dependências
```bash
pip install -r requirements.txt
```
### 4 - Subir dependências (Postgres e Redis)
```bash
docker-compose up -d postgres redis
```

### 5 - Criar Tabelas
```bash
python app/create_tables.py
```
### 6 - Rodar API
```bash
uvicorn app.main:app --reload
```

### 7 - Acessar Aplicação
API: http://localhost:8000

Swagger: http://localhost:8000/docs

Health check: http://localhost:8000/health
## Testes
Os testes são focados na lógica de negócio e utilizam mocks para isolar dependências externas.

```bash
python -m pytest
````

## Decisões Técnicas
### 1 - Arquitetura em camadas

Routes (FastAPI): camada HTTP

Service: regras de negócio

Repository:  acesso ao banco

### 2 - Idempotência

O cancelamento de contratos utiliza idempotency_key, assim:
 - evita execução duplicada;
 - garante consistência em retries;
### 3 - Controle de concorrência

Lock distribuído com Redis:

lock:contract:{contract_id}

### 4 - Controle no banco
Para o cancelamento, o contrato é carregado com FOR UPDATE evitando race conditions no banco

### 5 -  Exceptions de domínio

A camada de serviço não depende de HTTP; a conversão para HTTP ocorre na camada de API.

### 6 - Logging com request_id
Middleware gera um request_id por requisição. Facilita rastreabilidade e debug
### 7 - Testes com mock

Os testes utilizam mocks para:
 - isolar banco e Redis;
 - executar rapidamente;
 - validar regras de negócio

## Pontos de Melhoria
- Criar ambientes dev e test
- Integrar logs com ferramentas para observação (Grafana/Datadog)
- Fazer migrations automáticas

## Observação

O arquivo `.env` normalmente não é versionado, pois pode conter informações sensíveis.

Neste caso, ele foi incluído exclusivamente para facilitar a execução do projeto em ambiente de avaliação, eliminando a necessidade de configuração adicional.