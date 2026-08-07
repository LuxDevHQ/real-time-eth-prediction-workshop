# Real-Time ETH Prediction Workshop

A production-style **educational analytics** project that ingests public Binance ETHUSDT candles, persists them through Kafka into PostgreSQL, engineers leakage-safe features, predicts **UP / DOWN / NEUTRAL** 15 minutes ahead, resolves predictions, simulates paper PnL, and visualizes results in Grafana. It never places an order and needs no Binance trading or withdrawal permission.

## Architecture

```text
Binance archives ──checksum/cache──> bulk COPY staging ─┐
Binance REST ──validation/gap repair────────────────────┤
Binance WebSocket (closed 1m only) -> Confluent Kafka -> PostgreSQL
                                                        ├-> features -> model artifact
                                                        ├-> predictor -> resolver/paper PnL
                         Airflow scheduled jobs ---------┤
USD/KES daily cache ------------------------------------┴-> SQL views -> Grafana
```

Reusable code lives in `src/eth_pipeline`; `scripts/` are entry points. SQL, Airflow DAGs, Grafana assets, systemd units, tests, model artifacts, and cached/raw data have dedicated directories shown in the repository tree.

## Prerequisites and Level 0: setup

Python 3.11+, PostgreSQL 14+, and (for streaming) Confluent Cloud are expected. Docker is optional for local PostgreSQL.

```bash
cp .env.example .env                 # fill local secrets; never commit it
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# convenience database: docker compose up -d postgres
python scripts/init_db.py
```

`pydantic-settings` validates environment values. `DATABASE_URL` overrides individual PostgreSQL fields. Keys are optional for Binance public data. Logs redact credential-shaped fields. Never print `.env`, grant trading access, embed passwords in Grafana JSON, or reuse the application role for Grafana.

## Level 1: REST and PostgreSQL

`BinanceRESTClient` demonstrates `/ping`, `/time`, `/ticker/price`, `/ticker/24hr`, and `/klines` against `https://data-api.binance.vision`, with timeouts, retries, status checks, UTC conversion, and no authentication headers. SQL is idempotent and defines candles, 24h stats, FX, models, predictions, ingestion/DQ runs, and heartbeats. The logical candle key is `(symbol, open_time)`.

## Level 2: six-year history and integrity

Binance's [public archive](https://data.binance.vision) and [archive documentation](https://github.com/binance/binance-public-data) are the primary source: venue-consistent monthly ZIPs are efficient for roughly 3.1M one-minute records. Completed months use monthly files; the incomplete month and repair use daily files or REST. Cache, optional SHA-256 checksums, ZIP/CSV parsing, OHLC validation, UTC normalization, staging `COPY`, and conflict-safe merge make backfill resumable and idempotent.

**Timestamp warning:** Spot archives from **1 January 2025** may use microseconds. The implementation detects seconds, milliseconds, microseconds, and nanoseconds by magnitude; never divide every timestamp by 1000.

```bash
python scripts/backfill_history.py --symbol ETHUSDT --interval 1m --years 6 --verify-checksum --resume
python scripts/backfill_history.py --symbol ETHUSDT --interval 1m --start 2020-08-08 --end 2026-08-08
python scripts/validate_history.py
python scripts/recover_missing_candles.py
```

Validation reports range, count, duplicates, missing minutes, nulls, negative volume, OHLC violations, largest gap, and freshness. Coinbase `ETH-USD` is a different venue and must retain an explicit source. CoinGecko is useful for broad daily validation, not the preferred six-year Binance minute training series.

## Level 3: WebSocket and Kafka

The producer reconnects with exponential backoff and publishes only `k.x == true` closed candles. Its versioned JSON schema validates both sides. Confluent uses SASL/SSL, `acks=all`, idempotence, symbol keys, delivery callbacks, and flush. The consumer disables auto-commit, validates messages, upserts, and commits offsets **only after** PostgreSQL succeeds; duplicate redelivery is safe.

```bash
python scripts/run_market_consumer.py
python scripts/run_market_producer.py
```

Do not run the infinite WebSocket process in Airflow.

## Level 4: features, labels, training, and evaluation

Features include multi-window returns, SMA/EMA, RSI, MACD, volatility, ATR, Bollinger width, volume/trade/taker signals, and cyclical UTC time. Rolling calculations only use rows at or before `t`. At horizon 15, return is `((future/current)-1)*100`: `>= +0.10` is UP, `<= -0.10` DOWN, otherwise NEUTRAL; unavailable tail labels are omitted.

Training uses a scikit-learn preprocessing `Pipeline`, Logistic Regression (or configured HistGradientBoosting), and chronological 70/15/15 splits—never shuffle. Metrics include accuracy, balanced accuracy, macro precision/recall/F1, log loss, confusion matrix, distribution, and majority baseline. Accuracy above 50% alone is not evidence of value. Timestamped joblib plus JSON metadata preserves feature order, thresholds, horizon, dates, metrics, and Git revision.

```bash
python scripts/train_model.py
python scripts/run_predictor.py
python scripts/resolve_predictions.py
```

The predictor processes persisted candles and relies on a unique symbol/reference/model/horizon key. Resolution is idempotent and uses the first target candle. Paper strategy is long for UP, simulated short for DOWN, flat for NEUTRAL, with configured fees/slippage; it never trades.

## Level 5: FX, Airflow, Grafana, and deployment

USD/KES is fetched daily and stored—not fetched per ETH event. A provider failure leaves the last good DB value available. Airflow DAGs schedule hourly DQ, daily guarded model workflow, five-minute resolution, and daily FX refresh; install `requirements-airflow.txt` in its own environment.

Import `grafana/dashboards/eth_prediction_dashboard.json` and select the PostgreSQL datasource. It contains all 13 required price, prediction, accuracy, distribution, PnL, market, and recent-result panels plus symbol/model/horizon variables. Provisioning templates contain environment placeholders only. Create the read-only role locally, then run `sql/004_grafana_reader.sql`; it grants SELECT only on dashboard views.

Install edited systemd templates (replace user/path only), then:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now eth-market-producer eth-market-consumer eth-predictor
journalctl -u eth-market-producer -f
journalctl -u eth-market-consumer --since today
```

## Final level: tests and operations

```bash
pytest -q
python scripts/smoke_test.py
make test                 # other targets: init-db, backfill, validate-history,
make smoke-test           # recover-gaps, producer, consumer, train, predictor, resolve
```

Unit tests need no credentials. PostgreSQL/Confluent integration requires local configuration. Smoke checks clearly mark missing optional services `SKIP` and never reveal values.

### Troubleshooting

* **401/403:** public endpoints should not receive an API key; check the configured public base URL.
* **429/5xx:** retries back off; reduce repair/backfill concurrency.
* **Checksum mismatch:** the corrupt cached ZIP is removed; retry.
* **Kafka lag:** verify group/topic ACLs and database health; offsets intentionally wait for DB commits.
* **No prediction:** train a model, ensure 60+ ordered candles, and inspect service journal.
* **Stale Grafana:** check views, datasource UID `eth-postgres`, time range, FX freshness, and service heartbeats.

## Definition of done

Package/config/logging; REST/WebSocket/archive/checksum/timestamps/bulk load/validation/recovery; schema and idempotent Kafka persistence; features/labels/chronological model/metrics/artifacts; prediction/resolution/backtest/FX; views/dashboard/read-only SQL; DAGs/systemd/Compose/Makefile; unit tests/smoke test and this guide are implemented. Remote connectivity remains an operator credential-dependent acceptance test.

## Official references

[Binance Spot API](https://developers.binance.com/docs/binance-spot-api-docs/rest-api), [Binance WebSocket streams](https://developers.binance.com/docs/binance-spot-api-docs/web-socket-streams), [Binance public data](https://github.com/binance/binance-public-data), [Confluent Python client](https://docs.confluent.io/kafka-clients/python/current/overview.html), [PostgreSQL COPY](https://www.postgresql.org/docs/current/sql-copy.html), [Airflow](https://airflow.apache.org/docs/), and [Grafana PostgreSQL](https://grafana.com/docs/grafana/latest/datasources/postgres/).
