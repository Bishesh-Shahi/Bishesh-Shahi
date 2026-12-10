<a href="https://www.bisheshshahi.com.np">
  <img src="assets/hero.svg" alt="Bishesh Shahi — Data Engineer. I make data that businesses, and their AI, can trust." width="100%">
</a>

<p align="center">
  <a href="https://www.bisheshshahi.com.np"><img src="https://img.shields.io/badge/portfolio-bisheshshahi.com.np-f0b429?style=for-the-badge&labelColor=0d1117" alt="Portfolio"></a>
  <a href="https://www.linkedin.com/in/bishesh-shahi"><img src="https://img.shields.io/badge/linkedin-bishesh--shahi-58a6ff?style=for-the-badge&labelColor=0d1117" alt="LinkedIn"></a>
  <img src="https://img.shields.io/badge/status-open_to_roles-3fb950?style=for-the-badge&labelColor=0d1117" alt="Open to roles">
</p>

```sql
-- whoami.sql
SELECT name, role, employer, based_in, ships
FROM   gold.engineers
WHERE  github = 'Bishesh-Shahi';
```

| name | role | employer | based_in | ships |
|:--|:--|:--|:--|:--|
| Bishesh Shahi | Data Engineer | a healthcare data platform | Fort Worth, TX · remote | lakehouses, streaming pipelines, governed data for AI |

<sub>`1 row returned · 0.042s · cache: miss`</sub>

<br>

## `lineage.graph`

Every model upstream of me, materialized:

<img src="assets/lineage.svg" alt="Lineage graph: bronze skills (python, spark, kafka, cloud) feed silver experience (insurance, healthcare, open source), which feeds gold: bishesh_shahi" width="100%">

<br>

## `gold.featured_projects`

| model | what it does | built with |
|:--|:--|:--|
| [**governed-lakehouse-mcp**](https://github.com/Bishesh-Shahi/governed-lakehouse-mcp) | An MCP server that lets AI agents query a lakehouse *safely*: role-based row & column policy, PHI masking, cost caps, and a hash-chained audit log. | `python` `iceberg` `duckdb` `mcp` |
| [**temporal-knowledge-system**](https://github.com/Bishesh-Shahi/temporal-knowledge-system) | Answers questions over versioned website snapshots: "what is true now" vs. "what was true then", deterministically. | `python` |
| [**bisheshshahi.com.np**](https://github.com/Bishesh-Shahi/bisheshshahi.com.np) | My portfolio + data engineering blog. | `astro` `typescript` |

<details>
<summary><b><code>silver.work_history</code></b>: production pipelines I've shipped (click to expand)</summary>
<br>

| where | pipeline | grain |
|:--|:--|:--|
| Healthcare data platform | Governed Bronze → Silver → Gold claims lakehouse on Delta Live Tables | ~5M claims / day |
| Healthcare data platform | RAG retrieval layer: parse, PHI-redact and embed payer policy docs into Databricks Vector Search | policy corpus |
| Insurance carrier | Migrated 30+ legacy ETL workflows to Spark on AWS Glue & EMR | ~40% faster |
| Insurance carrier | Kafka + Spark Streaming into analytics | ~2M events / day, < 5 min |

</details>

<br>

## `upstream.contributions`

I read the source of the tools I use, and send fixes back.

| project | pull request |
|:--|:--|
| <img src="https://github.com/dbt-labs.png" width="16"> **dbt** | [Fix `dbt deps` when git is configured with `column.ui = always`](https://github.com/dbt-labs/dbt/pull/17483) |
| <img src="https://github.com/dbt-labs.png" width="16"> **dbt** | [Don't re-run a `dbt_*.py` script during plugin discovery](https://github.com/dbt-labs/dbt/pull/17484) |
| <img src="https://github.com/run-llama.png" width="16"> **LlamaIndex** | [Parameterize SQL++ metadata filters in `CouchbaseQueryVectorStore`](https://github.com/run-llama/llama_index/pull/24825) |
| <img src="https://github.com/apache.png" width="16"> **Apache Airflow** | [Release row lock before asset event emission under high concurrency](https://github.com/apache/airflow/pull/66932) |
| <img src="https://github.com/apache.png" width="16"> **Apache Airflow** | [Add `airflowctl tasks clear` command](https://github.com/apache/airflow/pull/66926) |

<br>

## `schema.yml`

```yaml
version: 2
models:
  - name: bishesh_shahi
    description: "Data engineer. Builds the boring, reliable layer that AI gets to stand on."
    columns:
      - name: languages
        values: [python, sql, typescript, java]
      - name: processing
        values: [spark, pyspark, spark-streaming, kafka, dbt, airflow]
      - name: storage
        values: [delta-lake, apache-iceberg, duckdb, mongodb]
      - name: platforms
        values: [databricks, aws-glue, aws-emr, gcp]
      - name: ai_data
        values: [rag, vector-search, mcp, phi-redaction, llamaindex]
    tests:
      - not_null
      - unique          # there's only one
```

<br>

## `data_contract.md`

> **SLA**: replies within 24h · **Schema changes**: announced, never silent · **Freshness**: this README is rebuilt when I ship something.
>
> Hiring for data engineering, building data infra for AI, or want to pair on an Iceberg/DuckDB problem? → [bisheshshahi.com.np](https://www.bisheshshahi.com.np) or [LinkedIn](https://www.linkedin.com/in/bishesh-shahi).

<p align="right"><sub><code>-- end of model · PASS=1 WARN=0 ERROR=0</code></sub></p>
