# QADAPT-1 developer commands
PYTHON ?= python3
PYTEST ?= pytest
BUILD ?= build

.PHONY: help validate test render lint clean all release

help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-12s %s\n", $$1, $$2}'

validate: ## Validate core ledgers and registered domain seeds
	$(PYTHON) tools/validate.py

test: ## Run regression tests
	$(PYTHON) -m unittest discover -s tests -v

render: ## Render Markdown artifacts
	$(PYTHON) render.py --out $(BUILD)

lint: ## Compile-check Python sources
	$(PYTHON) -m py_compile tools/validate.py tools/score_exhibit.py render.py veilpool_qadapt.py release.py

clean: ## Remove generated artifacts and caches
	rm -rf $(BUILD) __pycache__ .pytest_cache tests/__pycache__ tools/__pycache__

all: lint validate test render ## Run the complete local pipeline

release: ## Update package version metadata (VERSION=x.y.z)
	@test -n "$(VERSION)" || (echo "usage: make release VERSION=x.y.z" && exit 1)
	$(PYTHON) release.py --version $(VERSION)
