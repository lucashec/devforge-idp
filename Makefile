.DEFAULT_GOAL := help

.PHONY: help tree validate

help:
	@echo "Forge IDP - Available commands"
	@echo ""
	@echo "  make tree       Show repository structure"
	@echo "  make validate   Validate repository files"

tree:
	tree -a -I '.git|.terraform|node_modules|.venv'

validate:
	@echo "Checking repository structure..."
	@test -f README.md
	@test -f specs/constitution.md
	@test -f specs/product/vision.md
	@echo "Repository foundation OK"