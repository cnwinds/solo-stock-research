.PHONY: install test test-data test-strategy test-backtest test-risk lint format data-quality backtest-smoke

# === 安装 ===
install:
	pip install -e ".[dev]"

# === 测试 ===
test:
	pytest -v

test-data:
	pytest tests/test_data/ -v

test-strategy:
	pytest tests/test_strategy/ -v

test-backtest:
	pytest tests/test_backtest/ -v

test-risk:
	pytest tests/test_risk/ -v

test-cov:
	pytest --cov=src --cov-report=html

# === 代码质量 ===
lint:
	ruff check src/ interfaces/

format:
	ruff format src/ interfaces/

type-check:
	mypy src/

# === 数据 ===
collect-data:
	python -m src.data.data_collector

data-quality:
	python -m src.data.quality_report

# === 回测 ===
backtest-smoke:
	python -m src.backtest.smoke_test

backtest-momentum:
	python -m src.backtest.run --strategy momentum

backtest-mean-reversion:
	python -m src.backtest.run --strategy mean_reversion

# === 清理 ===
clean:
	rm -rf __pycache__ .pytest_cache .mypy_cache .ruff_cache
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
