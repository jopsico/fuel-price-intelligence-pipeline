# Reconciliação dos 63 critérios práticos

A revisão de 07/12/2026 vinculou os 63 critérios a evidências e pendências. Após a comprovação de TA-048 na F09.1, o balanço é **60 evidenciados, dois parciais e um condicional**. O aceite formal de requisitos permanece no processo do projeto. [Cenários e oráculos originais](../requirements/ACCEPTANCE_CRITERIA.md) · [Resultados da F07](F07_QUALITY_ASSURANCE_REPORT.md)

| ID | Evidência | Referência e condição |
| --- | --- | --- |
| TA-001 | EVIDENCIADO | F06.1 e tests/test_transport.py. Respostas HTTP simuladas, indisponibilidade ANP e transporte local com verificação de bytes. |
| TA-002 | EVIDENCIADO | F06.1 e test_bad_snapshots_fail_without_publishing. Alteração no conteúdo e bloqueio da publicação. |
| TA-003 | EVIDENCIADO | F06.1/F06.2 e test_bad_snapshots_fail_without_publishing. Estruturas inválidas e registro delimitável tratados separadamente. |
| TA-004 | EVIDENCIADO | test_academic_threshold_uses_extracted_rows e F06.5 AC14. Fronteiras de 9.999/10.000 e 1.241.732 na execução real. |
| TA-005 | EVIDENCIADO | F06.2/F06.3. Linhagem e duplicidade em lotes invertidos com PartitionIndex. |
| TA-006 | EVIDENCIADO | F06.2/F06.3. test_empty_optional_and_invalid_identifier_do_not_disqualify_price e integração dos vínculos. |
| TA-007 | EVIDENCIADO | F06.2/F06.5. Campo compra ausente na origem observada e ausente dos contratos analíticos dos cinco produtos. |
| TA-008 | EVIDENCIADO | F06.2 e test_end_to_end_from_typed_extraction_and_global_dedup. Cinco classes em lotes e partições. |
| TA-009 | EVIDENCIADO | test_cnpj_format_and_check_digits e test_cep. Zeros, DV e formato da fixture. |
| TA-010 | EVIDENCIADO | F06.3. test_fallback_and_inconsistent_regions, test_collisions_and_missing_keys e test_alias_disagreement_and_duplicate_dimension_code. |
| TA-011 | EVIDENCIADO | F06.3. test_documented_alias_only_applies_to_literal_and_uf e test_transformation_composes_normalization_and_both_left_joins. |
| TA-012 | EVIDENCIADO | F06.2. test_liquid_products_have_distinct_names_and_units e test_gnv_controlled_equivalence. |
| TA-013 | EVIDENCIADO | F06.2. test_type_seven_histogram e test_iqr_uses_all_batches_and_keeps_valid_high_price. |
| TA-014 | EVIDENCIADO | F06.3. test_months_missing_duplicate_invalid_and_outside e teste dos dois left joins com 31/01 e 01/02. |
| TA-015 | EVIDENCIADO | F06.3. Referência racional de 18 meses, base 1 e fator da taxa negativa. |
| TA-016 | EVIDENCIADO | F06.3–F06.5. Decimal HALF_UP, escalas exatas, reabertura sem perda e comparação dos agregados. |
| TA-017 | EVIDENCIADO | test_observation_and_municipal_means_use_complete_groups_and_type7. Contagens, médias e níveis sobrepostos. |
| TA-018 | EVIDENCIADO | test_brands_units_empty_real_and_national_use_without_reference. Grafias distintas, ausência e universo elegível. |
| TA-019 | EVIDENCIADO | test_pair_estimands_have_distinct_denominators_and_analytic_percent e test_pair_conflicts_invalid_denominator_date_and_cross_territory. |
| TA-020 | EVIDENCIADO | test_rejection_count_uses_only_primary_destination e test_support_boundaries_for_prices_and_pairs. |
| TA-021 | EVIDENCIADO | F06.5 AC05–AC11. Cinco contratos reabertos e falha mantém ponteiro anterior. |
| TA-022 | EVIDENCIADO | test_config_rejects_invalid_options, test_cli_run_rejects_invalid_config e diretórios distintos em TA-041. |
| TA-023 | EVIDENCIADO | F06.5 AC04/AC12/AC13. CLI, sequência e bloqueio de dependentes. |
| TA-024 | EVIDENCIADO | test_failure_preserves_published_version e F06.5 AC10/AC11. Interrupção e nova tentativa íntegra. |
| TA-025 | EVIDENCIADO | test_decorator_preserves_metadata_and_execution_contract, test_fatal_failure_stops_dependent_tasks_and_keeps_cause e test_logging_com_duas_instancias_e_sigilo. |
| TA-026 | EVIDENCIADO | F06.7 AC05–AC09. Duas revisões fictícias, recuperação da primeira, cinco snapshots e acesso privado local. |
| TA-027 | PARCIAL | 206 de 208 competências integrais. Entrega e referência publicada aguardam a F09. |
| TA-028 | EVIDENCIADO | Histórico original preservado. Cópia saneada com árvores equivalentes, revisão Git e push privado autorizado. |
| TA-029 | PARCIAL | F06.7 conferiu a instalação Windows pelo guia. URL de publicação e comprovante do portal pertencem à F09. |
| TA-030 | EVIDENCIADO | F06.4. DP-05 reconciliou 22.139 sinais nacionalmente e na soma por UF e competência. test_iqr_reconciliation_by_uf_keeps_unlinked_signals_and_one_incidence. |
| TA-031 | CONDICIONAL | Painel opcional condicionado à priorização. Nenhuma execução exigida nesta fase. |
| TA-032 | EVIDENCIADO | F06.5 AC12/AC13 e F06.7 AC11. CLI executou sem visualização, hospedagem ou serviço de produção externo. |
| TA-033 | EVIDENCIADO | F06.7 AC08–AC10. Restauração e comparação lógica de cinco produtos, com verificação de hashes e metadados voláteis tratados. |
| TA-034 | EVIDENCIADO | F06.2 e test_end_to_end_from_typed_extraction_and_global_dedup. Ordem invertida e dois lotes. |
| TA-035 | EVIDENCIADO | test_bad_snapshots_fail_without_publishing e test_integration_rejects_bad_inputs_without_promoting_outputs. |
| TA-036 | EVIDENCIADO | test_transporte_substituivel_e_independente e test_analytic_transform_consumes_only_the_previous_artifacts. Fronteiras exercitadas sem rede real. |
| TA-037 | EVIDENCIADO | test_factory_switches_transport_with_same_parser e test_http_permanent_errors_and_integrity_never_publish. Estratégias intercambiáveis e falhas. |
| TA-038 | EVIDENCIADO | F06.7 e F07. Ruff rejeitou F401 e formatação inválida, código 1. A fixture corrigida passou em ambos. |
| TA-039 | EVIDENCIADO | F06.7 e F07. Baseline 92,37830320%. Prova isolada com 100 linhas: 89 retornou 2, 90 retornou 0. Cenários funcionais documentados na suíte. |
| TA-040 | EVIDENCIADO | test_real_cli_composition_reloads_products_and_repeats_on_fixtures e test_fatal_failure_stops_dependent_tasks_and_keeps_cause. Sequência de eventos, interrupção e dependentes. |
| TA-041 | EVIDENCIADO | F07. Mesma fixture em duas raízes distintas com espaços. CLI e comparação de cinco produtos passaram, com 3/28/24/5/116 linhas por DP-01 a DP-05. |
| TA-042 | EVIDENCIADO | Sentinelas excluídas e envio do histórico bloqueado até o saneamento. CI usou somente fixtures sintéticas. |
| TA-043 | EVIDENCIADO | test_logging_com_duas_instancias_e_sigilo, test_fatal_failure_stops_dependent_tasks_and_keeps_cause e testes de entrada passiva em tests/test_academic_contracts.py. |
| TA-044 | EVIDENCIADO | [Main](https://github.com/jopsico/fuel-price-intelligence-pipeline/actions/runs/47916572563): Python 3.13.2, instalação e oráculos sintéticos passaram em Windows e Linux. Um caso exclusivo de Windows é ignorado no Linux. |
| TA-045 | EVIDENCIADO | F06.5 AC17. Relógio monotônico do início à publicação, com máquina e concorrência registradas. |
| TA-046 | EVIDENCIADO | F06.5 AC17. Medição de working set com psutil. As tarefas do ETL executaram no mesmo processo. |
| TA-047 | EVIDENCIADO | DVC e ETL locais já demonstrados. CI privada executada com runners padrão e orçamento zero dentro da franquia confirmada por capturas fornecidas pelo proprietário. |
| TA-048 | EVIDENCIADO | F09.1 validou em ambiente limpo o roteiro comum aos dois idiomas, incluindo instalação, CLI, cinco saídas sintéticas e recuperação após falha. F06.7 comprova restauração e reprodução integral autorizada. [Relatório e evidência](F09_1_PUBLICATION_READINESS_REPORT.md#reprodução-integração-e-f092) |
| TA-049 | EVIDENCIADO | F06.7 AC11. Sdist/wheel isolados, instalação limpa e execução fora do clone. |
| TA-050 | EVIDENCIADO | F06.5 AC09–AC11 e test_compare_and_swap_and_exclusive_lock. Concorrente obsoleto e preservação da versão válida. |
| TA-051 | EVIDENCIADO | F06.7 comprovou o hook local. Na F07, a [CI rejeitou a regressão](https://github.com/jopsico/fuel-price-intelligence-pipeline/actions/runs/47899001731) e [aprovou a correção](https://github.com/jopsico/fuel-price-intelligence-pipeline/actions/runs/47916101508). |
| TA-052 | EVIDENCIADO | F06.7 AC08/AC16. Cinco SHA-256 conferidos contra manifesto. |
| TA-053 | EVIDENCIADO | F02.3, F06.2 e F06.5 AC14/AC15. Três contagens estruturais e 1.236.143 = 1.227.029 + 9.114. |
| TA-054 | EVIDENCIADO | F02.4 e F06.3. Dimensão, alias, 419 chaves e reconciliação territorial. |
| TA-055 | EVIDENCIADO | F06.3 e F06.5. 18 meses, vinculação de datas, referência independente e deflação de agosto. |
| TA-056 | EVIDENCIADO | F06.2/F06.3. Domínios, unidades, origens únicas e incompletas contabilizadas. |
| TA-057 | EVIDENCIADO | F06.2/F06.4. IQR por semestre, compra ausente e elegibilidade independente de complementos e bairro. |
| TA-058 | EVIDENCIADO | F02.4 e F06.4. Pares, órfãs e universo conciliados com referência anterior. |
| TA-059 | EVIDENCIADO | F06.4. Médias por observação e por município comparadas com o universo da F02.4. |
| TA-060 | EVIDENCIADO | test_trace_price_from_origin_to_group_and_back. Origem, grupo e mudança de preço rastreados em fixture. |
| TA-061 | EVIDENCIADO | test_support_boundaries_for_prices_and_pairs e test_pair_conflicts_invalid_denominator_date_and_cross_territory. Fronteiras e denominador zero. |
| TA-062 | EVIDENCIADO | test_descriptive_price_and_structural_conflicts_stay_separate e test_equivalent_copies_are_linked_and_price_conflicts_remain. |
| TA-063 | EVIDENCIADO | test_failure_preserves_published_version e F06.5 AC09–AC11. Falhas exercitadas em extração, transformação e carga. |

Os nomes de testes referem-se à [suíte do projeto](../../tests). Evidências históricas consultadas incluem [descoberta](../discovery/F02_5_DISCOVERY_REPORT.md), [extração](../implementation/F06_1_EXTRACTION_REPORT.md), [normalização](../implementation/F06_2_VALIDATION_NORMALIZATION_REPORT.md), [integração](../implementation/F06_3_DATA_INTEGRATION_REPORT.md), [produtos analíticos](../implementation/F06_4_ANALYTICAL_PRODUCTS_REPORT.md), [carga](../implementation/F06_5_LOAD_END_TO_END_REPORT.md), [demonstrações](../implementation/F06_6_ACADEMIC_DEMONSTRATIONS_REPORT.md) e [reprodução](../implementation/F06_7_REPRODUCIBILITY_ENGINEERING_REPORT.md).
