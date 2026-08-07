-- Run as an administrator after replacing the placeholder password locally:
-- CREATE ROLE grafana_reader LOGIN PASSWORD 'REPLACE_LOCALLY';
-- Never place the password in version control.
GRANT CONNECT ON DATABASE eth_prediction TO grafana_reader;
GRANT USAGE ON SCHEMA public TO grafana_reader;
GRANT SELECT ON v_latest_eth_market,v_eth_price_1m,v_prediction_probability,v_prediction_distribution_24h,v_model_accuracy_24h,v_model_accuracy_hourly,v_recent_predictions,v_market_overview_24h,v_pnl_curve,v_prediction_counts_24h TO grafana_reader;

