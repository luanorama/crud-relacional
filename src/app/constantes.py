"""Valores estáveis compartilhados pela API."""

SCHEMA_UNIVERSIDADE = "universidade"
CAMINHO_HEALTH = "/healthz"
CAMINHO_DOCS = "/docs"
CAMINHO_OPENAPI = "/openapi.json"
CAMINHOS_PUBLICOS = frozenset({CAMINHO_HEALTH, CAMINHO_DOCS, CAMINHO_OPENAPI})
NOME_HEADER_API_KEY = "X-API-Key"
MAX_SMALLINT = 32767
