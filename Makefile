PYTHON ?= python
install:
	$(PYTHON) -m pip install -e . -r requirements.txt
init-db:
	$(PYTHON) scripts/init_db.py
backfill:
	$(PYTHON) scripts/backfill_history.py --years 6 --verify-checksum --resume
validate-history:
	$(PYTHON) scripts/validate_history.py
recover-gaps:
	$(PYTHON) scripts/recover_missing_candles.py
producer:
	$(PYTHON) scripts/run_market_producer.py
consumer:
	$(PYTHON) scripts/run_market_consumer.py
train:
	$(PYTHON) scripts/train_model.py
predictor:
	$(PYTHON) scripts/run_predictor.py
resolve:
	$(PYTHON) scripts/resolve_predictions.py
test:
	pytest -q
smoke-test:
	$(PYTHON) scripts/smoke_test.py
