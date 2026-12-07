# Roadmap

A numeração é a definida pelo proprietário. Cada transição exige revisão das evidências e autorização explícita. As entregas abaixo orientam o planejamento.

| Fase | Nome | Resultado a revisar |
|---|---|---|
| F00 | Academic Discovery | Enunciado e conteúdos rastreados. |
| F01 | Product Discovery | Problema, público e recortes definidos. |
| F02 | Data Discovery | Viabilidade das fontes e de suas relações. |
| F03 | Requirements Engineering | Requisitos verificáveis e priorizados. |
| F04 | System Design | Desenho do sistema e contratos. |
| F05 | Repository Bootstrap | Repositório e ambiente reproduzíveis. |
| F06 | Implementation | ETL com evidências de execução. |
| F07 | Quality Assurance | APPROVED pelo proprietário em 07/12/2026, com 16 PASS e CI Windows/Linux. [Relatório F07](quality/F07_QUALITY_ASSURANCE_REPORT.md) |
| F08 | Final Audit | APPROVED pelo proprietário em 07/12/2026, com oito critérios PASS. [Relatório F08](quality/F08_FINAL_AUDIT_REPORT.md) |
| F09.1 | Publication Readiness | READY FOR REVIEW, sete PASS. Exposição prematura contida, Wiki desabilitada e TA-048 evidenciado. A decisão sobre materiais históricos precede a liberação. [Relatório F09.1](quality/F09_1_PUBLICATION_READINESS_REPORT.md) |
| F09.2 | Publication & Delivery | Aguarda autorização para publicação, comprovação de C-QA-002/C-QA-010 e submissão até 10/12/2026. |

## Detalhamento de F02

| Fase | Nome | Evidência para revisão |
|---|---|---|
| F02.0 | Project Discovery Bootstrap & Academic Requirements Validation | Documentos, inspeção e matriz de aceite. |
| F02.1 | Source Validation | Acesso, termos de uso, formatos e recorte disponível. |
| F02.2 | Data Acquisition | Aquisição autorizada e integridade por arquivo. |
| F02.3 | Data Profiling | Schemas, contagens, cobertura e anomalias observadas. |
| F02.4 | Integration & Feasibility Assessment | Chaves, lacunas de junção e viabilidade do ajuste econômico. |
| F02.5 | Discovery Report & Approval | Síntese de viabilidade e decisão formal do proprietário. |

F02.0 a F02.3 receberam aceite em 04/12/2026. Em 05/12/2026 o proprietário aprovou F02.4 e F02.5, encerrou a F02 e autorizou a F03. A baseline documental está READY FOR REVIEW. A F04 aguarda autorização. [Status](PROJECT_STATUS.md) · [Relatório F03](requirements/F03_REQUIREMENTS_REPORT.md)

**Atualização de 05/12/2026.** O proprietário aprovou a F03 e autorizou a F04. O desenho está READY FOR REVIEW e a F05 aguarda autorização. Os incrementos F06.0–F06.7 e suas dependências constam no [plano de implementação](architecture/IMPLEMENTATION_PLAN.md).

**Atualização de 06/12/2026.** O proprietário aprovou F04 e DEC042–DEC046. A F05 preparou o ambiente local, confirmou 21 critérios e está READY FOR REVIEW. A F06.0 aguarda aceite e autorização. [Evidências do bootstrap](architecture/F05_REPOSITORY_BOOTSTRAP_REPORT.md)
