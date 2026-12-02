# Tieout

Auditable SEC & credit diligence compiler built on an upstream **Typed Filing Ledger** (Layer 1) and **strict zero-LLM deterministic verification + 1-turn `D_only` repair** (Layer 2).

- **Locked v1.0 Architecture:** [`docs/TIEOUT_PRODUCT_ARCHITECTURE.md`](docs/TIEOUT_PRODUCT_ARCHITECTURE.md)
- **M1 Preregistration & Sealed Split Protocol:** [`docs/M1_PREREG.md`](docs/M1_PREREG.md)
- **Issuer-Disjoint Splits:** [`data/splits/dev_20.json`](data/splits/dev_20.json) (open for Phase 1) · [`data/splits/reserve_30.json`](data/splits/reserve_30.json) (**sealed — do not inspect until `m1-freeze`**)

## Local Setup (Python 3.12)

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
cp .env.example .env  # set SEC_USER_AGENT="AppName your-email@domain"
pytest
```
