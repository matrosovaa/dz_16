.PHONY: install test run

install:
	python -m pip install -r requirements.txt

test:
	python -m unittest discover -s tests -v

run:
	python src/main.py --output result.yaml
