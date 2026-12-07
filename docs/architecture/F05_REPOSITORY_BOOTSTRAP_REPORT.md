# F05 · Bootstrap do repositório e validação do ambiente

**06/12/2026 · READY FOR REVIEW · 21 PASS, 0 FAIL, 0 NOT VERIFIED nos critérios da F05.** O proprietário aprovou a F04 e DEC042–DEC046 e autorizou este bootstrap. A F06 aguarda autorização. [Decisões](../DECISIONS.md) · [Status](../PROJECT_STATUS.md)

## Ambiente e verificações locais

Windows x64 com 228,85 GiB livres na inspeção inicial. Python **3.13.2** e pip **24.3.1** na .venv. Git **2.45.1.windows.1**, identidade existente consultada e preservada. O acesso inicial ao Python do perfil e a gravação do hook em .git exigiram execução autorizada fora do isolamento. Nenhuma configuração global ou do PATH foi alterada.

| Grupo | Versões diretas verificadas |
|---|---|
| Produção | PyArrow 26.0.1, Requests 2.34.2 |
| Desenvolvimento | pytest 9.2.0, pytest-cov 7.1.0, Ruff 0.17.6, pre-commit 4.7.0, build 1.6.1, Setuptools 84.2.1, DVC 3.67.1 |
| Acadêmico | Pandas 3.1.2, python-dotenv 1.2.4, Black 26.10.1, isort 9.0.2, Flake8 7.5.0, Pylint 4.1.5, Mypy 2.4.1, Bandit 1.9.4, Jupyter 1.1.1, Matplotlib 3.11.2, ipykernel transitivo 7.4.0 |

As versões diretas estão fixadas no pyproject.toml. O arquivo requirements-windows-py313.txt contém 215 restrições exatas da resolução Windows, excluindo o pacote editável e pip. requirements.txt delega ao pacote local. A tentativa exclusiva por wheels foi interrompida após o resolvedor recuar por muitas versões do DVC. A resolução concluída fixou DVC 3.67.1 e permitiu distribuições fonte com build isolado. As importações dos grupos e pip check passaram. A lista Windows registra versões, sem impor hashes a todas as transitivas. A resolução efetiva em CI Linux permanece NOT VERIFIED.

## Evidência e critérios

| ID | Estado | Evidência observada |
|---|---|---|
| AC01 | PASS | Aceite da F04 e DEC042–DEC046 registrado em 06/12/2026. |
| AC02 | PASS | Python 3.13.2 criou .venv. Versão e pip consultados pelo executável explícito. |
| AC03 | PASS | Grupos instalados localmente, importações concluídas. pip check retornou zero em ambos os ambientes. |
| AC04 | PASS | Grupos fixados no pyproject.toml e resolução Windows registrada em 215 restrições. |
| AC05 | PASS | Pacote src/fpip, testes e guia acadêmico criados. |
| AC06 | PASS | pip install --no-deps --no-build-isolation -e . e teste de metadados e importação. |
| AC07 | PASS | python -m fpip --help e fpip.exe --version (0.1.0). |
| AC08 | PASS | python -m build --no-isolation gerou sdist e wheel a partir dela. Arquivos internos inspecionados. |
| AC09 | PASS | Nova venv em diretório separado. pip install --no-index --find-links com seis wheels de dependências locais, pip check, importação de site-packages e duas entradas CLI. |
| AC10 | PASS | Duas provas Parquet em fixture, com schema Arrow idêntico, Decimal 34, nominal com escala, fator a 15 casas, real a oito, taxa negativa, datas, nulos e zeros iniciais. Empates HALF_UP e rejeição de conversão com perda verificados. |
| AC11 | PASS | git init -b main. Branch inicial sem commits e sem remoto. |
| AC12 | PASS | git check-ignore verificou 12 arquivos reais, 12 caminhos privados representativos e cinco inclusões previstas. Índice contém apenas três arquivos de inicialização DVC. |
| AC13 | PASS | ruff check src tests e ruff format --check src tests retornaram zero. |
| AC14 | PASS | Quatro testes passaram. pytest-cov gerou relatório sem aplicar a meta de 90% nesta fase. |
| AC15 | PASS | pre_commit validate-config, install e run --files. Ruff lint, formato e pytest passaram. O hook foi instalado apenas no Git local. |
| AC16 | PASS | dvc init executado no FPIP. |
| AC17 | PASS | dvc remote add --local -d fpip-local. Remoto fora do repositório e URL em .dvc/config.local ignorado. Push e pull comprovaram escrita e leitura. |
| AC18 | PASS | dvc add e push de uma fixture sintética. Pull em outro diretório, sem dados ou cache prévio. Um arquivo enviado e um recuperado. |
| AC19 | PASS | Workflow Windows/Linux criado e YAML conferido localmente. Ações fixadas por SHA, permissões de leitura e fixtures sintéticas. |
| AC20 | PASS | Cinco SHA-256 coincidem com manifesto e sete com o registro de abertura. Comparação antes e depois sem divergências. |
| AC21 | PASS | Este relatório, infraestrutura de bootstrap e evidências locais. F06 PENDING. |

O SHA-256 da fixture DVC foi `6fccc994ea323dba560ef1839792a043c313af0d711b3002200710629d5ff3dc` nas duas pontas. O ensaio DVC usou dois diretórios privados sob .bootstrap, com apenas o ponteiro copiado na origem da restauração. dvc init adicionou automaticamente .dvc/.gitignore, .dvc/config e .dvcignore ao índice. Os dados reais e .dvc/config.local estão fora do índice. A primeira tentativa de pre-commit install recebeu erro de permissão na gravação de .git/hooks. A repetição autorizada gravou o hook e passou. A inspeção inicial da distribuição procurou um prefixo incorreto dentro do wheel. Corrigir o verificador confirmou conteúdo e separação dos materiais privados.

## Distribuições verificadas

| Arquivo local | SHA-256 |
|---|---|
| fpip-0.1.0-py3-none-any.whl | db75d1b5fe0a966d15537c33009dfd51f712476fff6df7f9048fe752178785e0 |
| fpip-0.1.0.tar.gz | d1cae24677b4ad8b1604e73a6492fc85541da7f35e5b9dd74a58bc6664bf1331 |
| pyarrow-26.0.1-cp313-cp313-win_amd64.whl | 8196f36a2f4cb8d2d6ef3651941b80e5ccf125d7653657d99af5bb298e7a7026 |
| requests-2.34.2-py3-none-any.whl | 2a0d60c172f83ac6ab31e4554906c0f3b3588d37b5cb939b1c061f4907e278e0 |

Os arquivos do pacote estão em dist e o wheelhouse de ensaio é local e ignorado. O workflow inicial fica em .github/workflows/ci.yml. As revisões das ações foram conferidas nas origens. [Checkout](https://github.com/actions/checkout/commit/11bd71901bbe5b1630ceea73d27597364c9af683) · [Setup Python](https://github.com/actions/setup-python/commit/a26af69be951a213d495a4c3e4e4022e16d87065)

## Arquivos e pendências

Criados pyproject.toml, requirements.txt, requirements-windows-py313.txt, .env.example, .pre-commit-config.yaml, .github/workflows/ci.yml, os três módulos iniciais em src/fpip, os dois testes, o guia em examples/academic, os metadados locais Git/DVC e este relatório. .venv, .bootstrap e dist foram criados para operação local. Atualizados .gitignore, README.md, ENVIRONMENT.md, DECISIONS.md, PROJECT_STATUS.md e ROADMAP.md.

Os hooks locais usam .venv/Scripts/python.exe no Windows. A CI chama as ferramentas diretamente e a execução remota segue NOT VERIFIED, assim como o interpretador selecionado na interface do VS Code. A restauração integral dos snapshots, o estágio DVC, as demonstrações de bloqueio de commit, o desempenho e a meta de cobertura de produção permanecem para as fases autorizadas. O ambiente está apto a iniciar F06.0 após o aceite formal e a autorização do proprietário.
