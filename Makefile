.DEFAULT_GOAL := help

.PHONY: help tree validate validate-phase2 validate-phase3 validate-phase4 validate-phase5 validate-phase6 validate-phase7 validate-phase8

help:
	@echo "Forge IDP - Available commands"
	@echo ""
	@echo "  make tree       Show repository structure"
	@echo "  make validate   Validate repository files"
	@echo "  make validate-phase2  Validate the Phase 2 infrastructure files"
	@echo "  make validate-phase3  Validate the Phase 3 Kubernetes files"
	@echo "  make validate-phase4  Validate the Phase 4 CI/CD and GitOps files"
	@echo "  make validate-phase5  Validate the Phase 5 application onboarding files"
	@echo "  make validate-phase6  Validate the Phase 6 observability files"
	@echo "  make validate-phase7  Validate the Phase 7 security and governance files"
	@echo "  make validate-phase8  Validate the Phase 8 end-to-end test setup"

tree:
	tree -a -I '.git|.terraform|node_modules|.venv'

validate:
	@echo "Checking repository structure..."
	@test -f README.md
	@test -f specs/constitution.md
	@test -f specs/product/vision.md
	@test -f specs/product/requirements.md
	@test -f specs/product/user-journeys.md
	@test -f specs/product/roadmap.md
	@test -f specs/architecture/overview.md
	@test -f specs/architecture/network-topology.md
	@test -f specs/architecture/security-model.md
	@test -f specs/architecture/deployment-model.md
	@test -f specs/contracts/application.schema.json
	@python -m json.tool specs/contracts/application.schema.json > /dev/null
	@echo "Repository Phase 1 validation OK"

validate-phase2:
	@python scripts/validate_phase2.py

validate-phase3:
	@python scripts/validate_phase3.py

validate-phase4:
	@python scripts/validate_phase4.py

validate-phase5:
	@python scripts/validate_phase5.py
	@python -m unittest discover -s tests

validate-phase6:
	@python scripts/validate_phase6.py

validate-phase7:
	@python scripts/validate_phase7.py

validate-phase8:
	@python scripts/validate_phase8.py
	@python -m unittest discover -s tests
