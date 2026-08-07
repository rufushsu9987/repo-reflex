PYTHON ?= python3

.PHONY: test validate package clean all

all: test validate package

test:
	$(PYTHON) -m unittest discover -s tests -v

validate:
	$(PYTHON) scripts/validate_reflex.py . --strict
	$(PYTHON) scripts/validate_reflex.py examples/pnpm-ci-cache --strict
	$(PYTHON) scripts/validate_reflex.py examples/terraform-workload-identity --strict

package:
	$(PYTHON) scripts/package_skill.py --source . --output dist/repo-reflex.skill

clean:
	rm -rf __pycache__ scripts/__pycache__ tests/__pycache__ dist/repo-reflex.skill dist/SHA256SUMS
