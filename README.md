# NYC Cab – Data Engineering (AWS ) | 

![Arquitetura – NYC Cab Data Pipeline](./ny_taxy_data_engineering_project_staff_level_v1-batch-aws.jpg)


Arquitetura de engenharia de dados na AWS para os dados de táxi de NYC, com ingestão **batch**, tabelas **Iceberg**, e orquestração por **Step Functions**.  
Todo o deploy e run acontecem pelo **GitHub Actions** (sem nada local além de git).

## Chat utilizado no projeto

Usei o GPT na versão 5, conta paga. 

## 📁 Estrutura do repositório

```
.
├── .github/workflows/
│   ├── cicd.yml                       # Pipeline de Infra (Terraform) c/ opção de destroy
│   └── glue-artifacts.yml             # Empacota e publica scripts + libs dos Glue Jobs
├── src/
│   ├── app/
│   │   └── glue/
│   │       ├── src/
│   │       │   ├── ingestion.py                        # transient → SOR (Iceberg)
│   │       │   ├── harmonization.py                    # SOR → SOT (usa Strategy)
│   │       │   ├── harmonization_batch_sot_spec.py     # SOT → SPEC (serving)
│   │       │   └── interface/                          # pacote “Strategy” por dataset
│   │       │       ├── __init__.py
│   │       │       ├── dataset.py                      # interface/contrato (ABC)
│   │       │       ├── get_strategy.py                 # factory (yellow/green)
│   │       │       ├── yellow.py                       # regras específicas (yellow)
│   │       │       └── green.py                        # regras específicas (green)
│   │       ├── utils/                                  # pacote utilitário (vai no ZIP de libs)
│   │       │   ├── __init__.py
│   │       │   ├── commons.py                          # Spark session, logging, markers
│   │       │   ├── lib_harmonization.py                # mapping/transforms p/ SOT
│   │       │   └── mapping.py                          # constantes (dbs/tabelas/paths)
│   │       └── batch_architecture_nyc_cab_v1.jpg
│   ├── lambda/src/lambda_handler.py                    # Lambda (S3 → Step Functions)
│   └── lambda_bootstrap/src/lambda_handler.py          # Bootstrap: cria DBs/tabelas
├── infra/
│   ├── athena/        # Workgroup
│   ├── glue/          # Glue Jobs + Catálogo (Terraform)
│   ├── iam/           # Roles/Policies
│   ├── lambda/        # Infra Lambda (Terraform)
│   ├── lambda_bootstrap/
│   ├── s3/            # Buckets
│   └── stf/           # Step Functions (ASL + TF)
├── infra/backend.tf
├── infra/main.tf
├── infra/variables.tf
├── infra/terraform.tfvars
└── README.md
```

## 🧩 O que é criado

- **S3**: buckets *transient* (landing), *sor*, *sot/curated* e *spec* (serving).
- **Glue Catalog**: database(s) e tabelas **Iceberg**.
- **Glue Jobs**: `ingestion` (transient→SOR), `harmonization` (SOR→SOT), `spec` (SOT→SPEC).
- **Lambda**: acionada por S3; detecta dataset, gera `processing_window_id` e inicia a **State Machine** e executa o DDL das tabelas no bootstrap.
- **Step Functions**: orquestra trans→SOR → SOR→SOT → SOT→SPEC, propagando o `processing_window_id`.
- **IAM**: roles/policies mínimas para Glue, Lambda, SFN, S3 e Logs.
- **Athena**: Workgroup para consultar SOR/SOT/SPEC.

### Arquitetura

![Arquitetura Batch NYC Cab](ny_taxy_data_engineering_project_staff_level_v1-batch-aws.jpg)

> Obs.: **FHV** está provisionado no fluxo, mas **desabilitado** por ora.

## ✅ Pré-requisitos

- Conta **AWS** válida.
- Repositório **GitHub** com **Actions** habilitado.
- **Secrets** no GitHub (`Settings → Secrets and variables → Actions`):
  - `AWS_ACCESS_KEY_ID`
  - `AWS_SECRET_ACCESS_KEY`
  - `AWS_REGION` (ex.: `us-east-1`)
  - `AWS_ACCOUNT_ID` ID da conta AWS

> Na **primeira execução**, use credenciais com **permissões de administrador**. O projeto cria um **usuário/role dedicado** para as próximas execuções do Actions. Assimq eu executa, pode retirar o admin e adicionar o novo usuário.

## 🚀 Como subir (100% via GitHub Actions)

1) **Fork/clone** o repo e **configure os Secrets** acima.  
2) As variáveis utilizadas serão iniciadas pela própria esteira.
3) Vá em **Actions** e rode, **nesta ordem**:
   1. **Infra (Terraform)** – arquivo: `.github/workflows/cicd.yml`  
      _Cria toda a infraestrutura_ (S3, IAM, Glue, Lambda, Step Functions, etc.).
   2. **Glue Artifacts** – arquivo: `.github/workflows/glue-artifacts.yml`  
      _Empacota e publica o código dos Glue Jobs_.

### O que o workflow de *artifacts* faz

- Copia **scripts** de `src/app/glue/src/` para `s3://…/scripts/`.
- Cria **um único ZIP de libs** com **`utils/` e `src/interface/`** → `nyccab_libs.zip`  
  e envia para `s3://…/libs/nyccab_libs.zip`.
> Ao finalizar, o **bootstrap** já terá criado DB(s) e tabelas no **Glue Catalog**. Nada local é necessário.

## ▶️ Como processar dados

1) **Envie arquivos para o bucket *transient*** com um destes **prefixos** e aprticioandos por anomesdia:
   - `yellow/…`
   - `green/…`
   - `nyc_zones/…`
   - `fhv/…` *(desabilitado por enquanto)*

2) **Lambda** (S3 event notification) → detecta dataset, cria `processing_window_id` e inicia a **State Machine**.

3) **Step Functions** executa o pipeline:
   - **ingestion.py**: *transient → SOR* (Iceberg) + metadados do lote.
   - **harmonization.py**: *SOR → SOT* (dedupe/normalização).
   - **spec.py**: *SOT → SPEC* (serving).

4) **Resultado esperado**:
   - Tabelas populadas em **SOR**, **SOT** e **SPEC** para *yellow* e *green*.
   - Consultas funcionando no **Amazon Athena**.

## 🔧 Convenções importantes

- O `processing_window_id` é **gerado na Lambda** e propagado a todos os Glue Jobs (idempotência por lote).
- O parâmetro `--dataset` roteia qual **tabela/LOCATION** usar (`yellow`, `green`, …).
- Tabelas usam **Iceberg** com particionamento apropriado e colunas de auditoria
  (`_ingestion_batch_id`, `_ingestion_timestamp_utc`, `_source_file`, `_row_hash`) e current_version. Recomendado usar sempre essa clausula em consultas.

## 🧪 Teste rápido

- Envie um arquivo para:
  ```
  s3://<bucket-transient>/yellow/anomesdia=YYYYMMDD/<arquivo>.parquet
  ```
- Verifique a execução em **Step Functions** e os logs no **CloudWatch**.
- Consulte no **Athena** a tabela SOR correspondente (ex.: `yellow_taxi_sor`) e siga para SOT/SPEC.

## 🧹 (Opcional) Destruir infraestrutura

Após validar seu repo recomendo destruir todos os recursos visando controle do ambiente. Execute a Action de **Infra** com a flag de destroy=true, conforme previsto no `.github/workflows/cicd.yml`.

## ⚠️ Limitações e próximos passos

- **FHV** está **desabilitado**.
- Planejado: **speed/near-real-time layer**, métricas de DQ em SPEC, testes de contrato (Great Expectations/Deequ).
- Possíveis evoluções: catálogos por domínio, mais regras de dedupe/qualidade, novos datasets, e módulo de ML inference.

