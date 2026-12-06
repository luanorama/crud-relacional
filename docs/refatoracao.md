# Relatório de refatoração

## Resumo

A refatoração reorganiza nomes, configuração, autenticação, repositórios, rotas, evidências, scripts e testes. As rotas, métodos, status HTTP, mensagens, campos JSON, regras transacionais, SQLSTATE e o schema `universidade` foram preservados. `sql/universidade.sql` e `requirements.txt` não foram alterados.

As técnicas foram conferidas nas edições anexadas: *Refactoring*, 2ª ed.; *Clean Code*; e *Fluent Python*, 2ª ed. “Replace Magic Literal” não aparece como nome de técnica no catálogo de *Refactoring* consultado; constantes foram extraídas com **Extract Variable** (Fowler, cap. 6) e nomes intencionais (Clean Code, cap. 2).

## Cheiros, princípios e mudanças

| Cheiro ou problema | Princípio e referência | Refatoração aplicada | Arquivos afetados |
|---|---|---|---|
| `limpar_senha` formatava CPF; funções e parâmetros com nomes imprecisos ou sem uso | Clean Code, cap. 2; Fowler, cap. 3 (code smells) e catálogo de refatorações | **Rename Function**, **Remove Dead Code**, **Change Function Declaration** | `src/app/repositorios/comum.py`, `src/app/repositorios/auxiliares.py`, `src/app/rotas/auxiliares.py` |
| Literais de schema, caminhos, header e faixa `smallint` repetidos | Clean Code, cap. 2; Fowler, cap. 6 | **Extract Variable** para constantes nomeadas | `src/app/constantes.py`, `src/app/main.py`, `src/app/esquemas.py`, `src/app/repositorios/*.py`, `src/app/seguranca.py`, `scripts/demo_crud.py`, `tests/conftest.py` |
| Middleware e módulo principal acumulavam etapas; tratamento de validação estava comprimido; logging ocorria ao importar | Clean Code, caps. 3 e 7; Fowler, caps. 6 e 9 | **Extract Function**, **Split Phase**; introdução de `criar_app()` | `src/app/main.py`, `src/app/erros.py`, `src/app/seguranca.py` |
| Configuração de ambiente fixada na definição da classe; validação de API key dentro do módulo de banco | Fluent Python, cap. 5 (dataclasses); Fowler, cap. 6 | **Extract Function** para leitura tipada de variáveis; validação em `Config.validar()` | `src/app/config.py`, `src/app/db.py` |
| Repositório genérico escolhia consultas de dependentes por nome da tabela; montagem de chaves e apresentação repetidas | Fowler, caps. 3, 6, 7, 9 e 10; Fluent Python, cap. 8 (Type Hints) | **Replace Conditional with Polymorphism**, **Extract Function**, **Separate Query from Modifier**; aliases `Chave` e `Linha` | `src/app/repositorios/base.py`, `comum.py`, `usuario.py`, `professor.py`, `turma.py`, `leciona.py` |
| Rota de professor continha regra de criação; paginação e respostas 404 repetiam estruturas | Fowler, caps. 6 e 7; Clean Code, cap. 3 | **Move Function**, **Introduce Parameter Object**, **Extract Function** | `src/app/servicos.py`, `src/app/rotas/comum.py`, `src/app/rotas/*.py` |
| `POST /semestres` executava SQL diretamente na rota; allowlist de recursos auxiliares era recriada | Clean Code, cap. 7; Fowler, caps. 6 e 7 | **Extract Function** e separação da operação em repositório dedicado | `src/app/repositorios/semestre.py`, `src/app/rotas/auxiliares.py`, `src/app/repositorios/auxiliares.py` |
| Constraints de tipo repetidas nos esquemas | Fluent Python, cap. 8; Clean Code, cap. 2 | **Extract Variable** em aliases anotados (`Login`, `Senha`, `Departamento`, `CodDisciplina`) | `src/app/esquemas.py` |
| Evidência tinha lista extensa de parâmetros e montagem de Markdown/JSON repetida | Clean Code, caps. 3 e 10; Fowler, cap. 6; Fluent Python, cap. 5 | **Introduce Parameter Object** (`Evidencia` congelada), **Extract Function** | `src/app/evidencia.py`, `src/app/repositorios/comum.py`, repositórios e rotas |
| Demonstração e testes continham funções longas, conexões e dados repetidos | Clean Code, caps. 3, 14 e 15; Fowler, caps. 4 e 6 | **Extract Function**; fixture compartilhada de conexão e factory de CPF | `scripts/demo_crud.py`, `tests/conftest.py`, `tests/test_api.py`, `tests/test_concorrencia.py`, `tests/test_papeis.py` |

## Métricas

Contagem de linhas físicas nos arquivos principais; o aumento reflete extração em helpers, tipagem, casos de caracterização e formatação legível.

| Arquivo | Antes | Depois |
|---|---:|---:|
| `src/app/main.py` | 78 | 99 |
| `src/app/repositorios/comum.py` | 133 | 216 |
| `src/app/evidencia.py` | 36 | 92 |
| `scripts/demo_crud.py` | 101 | 188 |
| `tests/test_api.py` | 168 | 407 |
| `tests/test_concorrencia.py` | 64 | 116 |
| Produção (`src/app` e `scripts`, total) | 935 | 1.542 |
| Testes (total) | 279 | 593 |

- Maior função de produção: 74 linhas (`scripts/demo_crud.py::main`) → 20 linhas (`RepositorioSQL.atualizar`).
- Maior teste: 31 linhas (`test_crud_quatro_recursos_e_sem_senha`) → 20 linhas. As verificações foram divididas sem remover as asserções existentes.
- Repetições centralizadas: quatro blocos de normalização/condição de chave, cinco pontos de apresentação das linhas CRUD e uma definição duplicada de colunas/JOIN de professor. Agora ficam em helpers compartilhados ou constantes.
- As novas funções de produção e os testes têm no máximo 20 linhas, medidos por linhas físicas da função.

## Decisões de não refatorar

- Mantida a ABC `Repositorio`, exigida pela decisão D3 e pela implementação futura MongoDB.
- Mantida `UsuarioProfessor`: conserva um nome de domínio explícito no payload e evita mexer na definição OpenAPI; o esquema permaneceu equivalente.
- Mantidas as definições separadas de `UsuarioCriar` e `UsuarioPatch`: gerar campos por metaprogramação reduziria leitura e poderia alterar OpenAPI.
- Mantidos `salario: float`, `email: list[str]` e `telefone: list[str]`: mudanças de serialização ou validação seriam funcionais, não refatoração.
- Mantido o nome de coluna `data_fom` exatamente como no dump. O arquivo `sql/universidade.sql` não foi editado e nenhuma estrutura foi adicionada ao schema `universidade`.
- Não criada uma router factory genérica: `leciona` tem chave composta e professor tem regra própria; a abstração esconderia diferenças.
- A dependência `exigir_api_key` permanece declarada nos routers para documentar o esquema no OpenAPI. O middleware valida uma vez por requisição, e a dependência reutiliza essa validação; quando usada isoladamente, ela aplica a mesma função `validar_api_key`.
- Os testes com `monkeypatch` foram ajustados para controlar a configuração no módulo que passou a ser dono daquela configuração (`evidencia.settings`).

## Achados fora do escopo

- `GET /usuarios/abc` ainda levanta `ValueError` não tratado. O comportamento foi caracterizado, sem correção.
- `salario` continua sendo `float`; dinheiro em ponto flutuante pode introduzir imprecisão.
- Os itens de `email` e `telefone` continuam sem validação específica.
- `data_fom` permanece com a grafia do dump por compatibilidade.
- `scripts/explain_busca.py` e `scripts/gerar_matriz_restricoes.py` usam `DATABASE_URL`, enquanto a API usa variáveis `DB_*`; as interfaces foram mantidas.
- A suíte gera um aviso de depreciação de `starlette.testclient` sobre uso de `httpx`; nenhuma dependência foi trocada ou adicionada.

## Verificações

- Suíte base: **15 passaram**, 1 aviso.
- Suíte final, executada pelo compose autorizado com PostgreSQL 16 local: **30 passaram**, 1 aviso. O compose de teste foi encerrado com remoção do volume; nenhum teste foi apontado ao RDS.
- OpenAPI gerado antes/depois: **equivalente** após comparação estrutural, com 11 paths e 12 schemas em ambas as versões.
- `git diff --check`: sem erros de whitespace. `sql/universidade.sql` e `requirements.txt`: sem diferenças.
- `ruff check` e `ruff format --check` não foram executados porque `ruff` não está instalado; nenhuma dependência foi adicionada.

## Mensagens sugeridas para os commits do autor

Os arquivos ficaram sem commits para que o autor faça os commits, conforme solicitado. Sugestão de divisão por passo:

1. `refactor(nomes): Rename Function - nomear apresentação de CPF e remoção de senha`
2. `refactor(config): Extract Function - carregar e validar ambiente por instância`
3. `refactor(main): Split Phase - separar ciclo da aplicação, corpo e autenticação`
4. `refactor(repositorios): Replace Conditional with Polymorphism - especializar consultas de dependentes`
5. `refactor(repositorios): Extract Function - consolidar chave, apresentação e evidência`
6. `refactor(esquemas): Extract Variable - nomear constraints e tipos anotados`
7. `refactor(rotas): Introduce Parameter Object - agrupar paginação e respostas 404`
8. `refactor(professores): Move Function - extrair criação para serviço transacional`
9. `refactor(evidencia): Introduce Parameter Object - estruturar gravação sanitizada`
10. `refactor(scripts): Extract Function - separar etapas da demonstração CRUD`
11. `refactor(testes): Extract Function - compartilhar conexão e dividir cenários`
