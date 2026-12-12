ifeq ($(OS),Windows_NT)
PYTHON ?= python
else
PYTHON ?= python3
endif

SEED ?= 67695242
ORDERS ?= 30000
AS_OF ?=
OUTPUT ?= data.sql

.DEFAULT_GOAL := generate
.PHONY: generate team small help

team: AS_OF := 2026-12-12T18:00

small: ORDERS := 1000
small: OUTPUT := data_small.sql

generate team small: generate_data.py
	"$(PYTHON)" "$<" --seed "$(SEED)" --orders "$(ORDERS)" $(if $(strip $(AS_OF)),--as-of "$(AS_OF)") --output "$(OUTPUT)"

help:
	@echo make generate   - Generate data up to the current Moscow time
	@echo make team       - Reproduce the team dataset for 2026-12-12T18:00
	@echo make small      - Generate 1000 orders in data_small.sql
	@echo make generate ORDERS=5000 SEED=42 AS_OF=2026-12-01T12:00 OUTPUT=sample.sql