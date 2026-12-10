.PHONY: install test run

install:
	python -m pip install -r requirements.txt
	python -m pip install -e .

test:
	python -m pytest -q

run:
	python -m configlang -o output.xml
