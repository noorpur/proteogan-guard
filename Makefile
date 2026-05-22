install:
	pip install -e ".[dev]"
run:
	bash scripts/run_full_pipeline.sh configs/default.yaml
laptop:
	bash scripts/run_laptop_pipeline.sh
test:
	pytest -q
report:
	python3 -m proteogan_guard.report --config configs/default.yaml
