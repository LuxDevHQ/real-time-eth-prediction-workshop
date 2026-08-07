CREATE INDEX IF NOT EXISTS idx_candles_time ON market_candles_1m(open_time DESC);
CREATE INDEX IF NOT EXISTS idx_predictions_time ON predictions(prediction_time DESC);
CREATE INDEX IF NOT EXISTS idx_predictions_due ON predictions(target_time) WHERE resolved_at IS NULL;
CREATE INDEX IF NOT EXISTS idx_predictions_model ON predictions(model_version,horizon_minutes);

