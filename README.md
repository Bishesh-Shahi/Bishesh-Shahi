<a href="https://www.bisheshshahi.com.np">
  <img src="assets/hero.svg" alt="Bishesh Shahi — Data Engineer. I make data that businesses, and their AI, can trust." width="100%">
</a>

<p align="center">
  <a href="https://www.bisheshshahi.com.np"><img src="https://img.shields.io/badge/portfolio-bisheshshahi.com.np-f0b429?style=for-the-badge&labelColor=0d1117" alt="Portfolio"></a>
  <a href="https://www.linkedin.com/in/bisheshshahi"><img src="https://img.shields.io/badge/linkedin-bisheshshahi-58a6ff?style=for-the-badge&labelColor=0d1117" alt="LinkedIn"></a>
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

<sub>`1 row returned · refreshed Dec 10, 13:34 CT · auto-rebuilds every 6h`</sub>

<br>

## `lineage.graph`

Every model upstream of me, materialized:

<img src="assets/lineage.svg" alt="Lineage graph: bronze skills (python, spark, kafka, cloud) feed silver experience (insurance, healthcare, open source), which feeds gold: bishesh_shahi" width="100%">

<br>

## `monitor.volume`

Data observability on my own output: weekly contributions with a μ ± 2σ band, and spikes flagged as anomalies.

<img src="assets/monitor.svg" alt="Volume monitor: weekly GitHub contributions over the last 52 weeks, with anomaly detection" width="100%">

<br>

## `gold.featured_projects`

| model | what it does | built with | stars · last push |
|:--|:--|:--|:--|
| [**governed-lakehouse-mcp**](https://github.com/Bishesh-Shahi/governed-lakehouse-mcp) | An MCP server that lets AI agents query a lakehouse *safely*: role-based row & column policy, PHI masking, cost caps, and a hash-chained audit log. | `python` `iceberg` `duckdb` `mcp` | ★&nbsp;1&nbsp;·&nbsp;4d&nbsp;ago |
| [**temporal-knowledge-system**](https://github.com/Bishesh-Shahi/temporal-knowledge-system) | Answers questions over versioned website snapshots: "what is true now" vs. "what was true then", deterministically. | `python` | ★&nbsp;1&nbsp;·&nbsp;18d&nbsp;ago |
| [**bisheshshahi.com.np**](https://github.com/Bishesh-Shahi/bisheshshahi.com.np) | My portfolio + data engineering blog. | `astro` `typescript` | ★&nbsp;1&nbsp;·&nbsp;1h&nbsp;ago |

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

| status | project | pull request |
|:--|:--|:--|
| 🟢&nbsp;in&nbsp;review | <img src="https://github.com/dbt-labs.png" width="16"> **dbt** | [Don't re-run a dbt_*.py script during plugin discovery](https://github.com/dbt-labs/dbt/pull/17484) |
| 🟢&nbsp;in&nbsp;review | <img src="https://github.com/dbt-labs.png" width="16"> **dbt** | [Fix dbt deps when git is configured with column.ui = always](https://github.com/dbt-labs/dbt/pull/17483) |
| 🟢&nbsp;in&nbsp;review | <img src="https://github.com/run-llama.png" width="16"> **llama_index** | [fix(couchbase): parameterize SQL++ metadata filters in CouchbaseQueryVectorStore.query()](https://github.com/run-llama/llama_index/pull/24825) |
| ⚪&nbsp;closed | <img src="https://github.com/apache.png" width="16"> **airflow** | [Fix API server OOMKill: release row lock before asset event emission under high concurr…](https://github.com/apache/airflow/pull/66932) |
| ⚪&nbsp;closed | <img src="https://github.com/apache.png" width="16"> **airflow** | [Add airflowctl tasks clear command](https://github.com/apache/airflow/pull/66926) |

<br>

## `github.events`

```sql
SELECT ts, event, repo, detail
FROM   github.events
WHERE  actor = 'Bishesh-Shahi'
ORDER  BY ts DESC
LIMIT  6;
```

| ts | event | repo | detail |
|:--|:--|:--|:--|
| Dec&nbsp;10&nbsp;12:27 | `push` | [bisheshshahi.com.np](https://github.com/Bishesh-Shahi/bisheshshahi.com.np) | → `main` |
| Dec&nbsp;10&nbsp;12:08 | `pr.opened` | [dbt-labs/dbt](https://github.com/dbt-labs/dbt) | #17484 Don't re-run a dbt_*.py script during plugin discovery |
| Dec&nbsp;10&nbsp;12:08 | `pr.opened` | [dbt-labs/dbt](https://github.com/dbt-labs/dbt) | #17483 Fix dbt deps when git is configured with column.ui = always |
| Dec&nbsp;10&nbsp;8:46 | `fork` | [duckdb/duckdb](https://github.com/duckdb/duckdb) | forked to contribute |
| Dec&nbsp;10&nbsp;7:55 | `pr.opened` | [run-llama/llama_index](https://github.com/run-llama/llama_index) | #24825 fix(couchbase): parameterize SQL++ metadata filters in Couchbas |
| Dec&nbsp;10&nbsp;2:32 | `push` | [dbt](https://github.com/Bishesh-Shahi/dbt) | → `fix/8562-plugin-discovery-reimports-main` |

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

> **SLA**: replies within 24h · **Schema changes**: announced, never silent · **Freshness**: this README rebuilds itself every 6h from live GitHub data.
>
> Hiring for data engineering, building data infra for AI, or want to pair on an Iceberg/DuckDB problem? → [bisheshshahi.com.np](https://www.bisheshshahi.com.np) or [LinkedIn](https://www.linkedin.com/in/bisheshshahi).

<p align="right"><sub><code>-- end of model · PASS=6 WARN=0 ERROR=0 · built by GitHub Actions at Dec 10, 13:34 CT</code></sub></p>
