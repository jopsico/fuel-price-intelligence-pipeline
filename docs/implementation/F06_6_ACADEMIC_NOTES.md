# F06.6 · Fundamentação das oito competências C

Referências de célula usam os índices e as siglas do inventário acadêmico. Cada linha confronta o conceito com um objeto do FPIP e registra a conclusão da revisão. [Plano acadêmico](../requirements/ACADEMIC_DEMONSTRATION_PLAN.md)

| ID | Objeto concreto | Verificação técnica |
| --- | --- | --- |
| C-DAD-002 | `versions/<run_id>/prices/*.parquet` e o contrato CD-008 | Um data warehouse poderia reunir preços, cadastros versionados e séries econômicas com governança e consulta histórica comum. O histórico integrado demonstra o grão e a linhagem necessários a esse destino. O repositório implementa persistência local versionada e não instala um servidor de warehouse. |
| C-DAD-003 | `territorial.csv` (DP-02) e `brands.csv` (DP-03) | Cada projeção organiza preços no grão de uma pergunta. A comparação CE, NE e Brasil usa DP-02 com recortes sobrepostos. Um data mart físico poderia materializar esse recorte para um consumidor com schema e controle de acesso próprios. |
| C-DAD-005 | `Pipeline.run` em `src/fpip/pipeline.py` | A sequência explícita das três chamadas tipadas deixa a ordem e o fluxo de falhas visíveis. Um registro dinâmico seria justificável se a ordem ou as tarefas variassem; a linha-base fixa três estágios. |
| C-DAD-007 | `venda`, `venda_real`, `unidade` e `medida` em CD-008, CD-010 e CD-011 | Os nomes distinguem nominal de real e a unidade identifica BRL/L ou BRL/m³. A competência e a base do IPCA têm campos próprios. Sem unidade, uma média de GNV poderia ser interpretada indevidamente como preço por litro. |
| C-DAD-009 | `extract/result.py::file_hash`, usado na reabertura e na carga | O mesmo cálculo SHA-256 em fluxo serve aos artefatos extraídos, normalizados, integrados e finais. A responsabilidade pelo conjunto esperado e seu schema fica em cada estágio. |
| C-DAD-010 | `load/publish.py::promote` e `current.json` | O consumidor lê um ponteiro local. O produtor prepara uma versão e troca esse arquivo após conferência e comparação sob trava. Uma base de metadados seria opção para múltiplos hosts. O contrato atual cobre publicação no filesystem local. |
| C-DAD-025 | `ExtractTask`, `AnalyticalTransformTask` e `LoadTask` | A extração preserva os envelopes, a transformação consome os valores tipados e a carga decide a visibilidade da versão. O teste de composição após retirada dos brutos sintéticos comprova a fronteira entre extração e cálculo. |
| C-DAD-026 | `transform/normalize.py::parse_price`, revisada por `tests/test_academic_contracts.py::test_tipos_contrato_assinatura_e_fatiamento` | A revisão conferiu o contrato de conversão textual e identificou duas fronteiras úteis para regressão: entrada parecida com expressão e uma célula com duas linhas numéricas. O novo teste exige rejeição em ambas e confirma o resultado Decimal da entrada válida. A mudança ficou na verificação da transformação. |

[Catálogo de produtos](../requirements/DATA_PRODUCTS_CATALOG.md) · [Contratos físicos](../architecture/PHYSICAL_DATA_CONTRACTS.md) · [Relatório anterior de carga](F06_5_LOAD_END_TO_END_REPORT.md)
