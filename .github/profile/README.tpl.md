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

<sub>`1 row returned · refreshed {{REFRESHED}} · auto-rebuilds every {{SCHEDULE}}`</sub>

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
| [**governed-lakehouse-mcp**](https://github.com/Bishesh-Shahi/governed-lakehouse-mcp) | An MCP server that lets AI agents query a lakehouse *safely*: role-based row & column policy, PHI masking, cost caps, and a hash-chained audit log. | `python` `iceberg` `duckdb` `mcp` | {{meta:governed-lakehouse-mcp}} |
| [**temporal-knowledge-system**](https://github.com/Bishesh-Shahi/temporal-knowledge-system) | Answers questions over versioned website snapshots: "what is true now" vs. "what was true then", deterministically. | `python` | {{meta:temporal-knowledge-system}} |
| [**bisheshshahi.com.np**](https://github.com/Bishesh-Shahi/bisheshshahi.com.np) | My portfolio + data engineering blog. | `astro` `typescript` | {{meta:bisheshshahi.com.np}} |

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

{{UPSTREAM_TABLE}}

<br>

## `github.events`

```sql
SELECT ts, event, repo, detail
FROM   github.events
WHERE  actor = 'Bishesh-Shahi'
ORDER  BY ts DESC
LIMIT  6;
```

{{ACTIVITY_TABLE}}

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

> **SLA**: replies within 24h · **Schema changes**: announced, never silent · **Freshness**: this README rebuilds itself every {{SCHEDULE}} from live GitHub data.
>
> Hiring for data engineering, building data infra for AI, or want to pair on an Iceberg/DuckDB problem? → [bisheshshahi.com.np](https://www.bisheshshahi.com.np) or [LinkedIn](https://www.linkedin.com/in/bisheshshahi).

<p align="right"><sub><code>-- end of model · PASS={{PASS}} WARN={{WARN}} ERROR=0 · built by GitHub Actions at {{REFRESHED}}</code></sub></p>
