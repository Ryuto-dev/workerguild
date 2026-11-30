.PHONY: install test demo web clean

install:
	python -m pip install -e ".[dev]"

test:
	python -m pytest

demo:
	python scripts/demo.py

web:
	python -m uvicorn server.app:app --reload

clean:
	rm -rf .pytest_cache build dist *.egg-info state
