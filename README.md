# Foundry OCR Alloy Calculator

An OCR-assisted desktop application that reads foundry spectrometer results and calculates the alloy additions required to reach configurable production recipes.

Developed and deployed during an Industrial Engineering / Production Planning internship at Burdoksan.

## At a glance

| | |
| --- | --- |
| **User** | Foundry shop-floor operator |
| **Input** | Spectrometer result image |
| **Output** | Required alloy addition in kilograms for each active element |
| **Configuration** | JSON-based elements, recipes, purities, and targets |
| **Reported outcome** | Approximately 60% less manual calculation time |

## The problem

Operators had to read spectrometer values and calculate alloy additions manually for each production recipe. The process was repetitive, time-sensitive, and vulnerable to transcription or formula errors.

## Solution

```text
Spectrometer screenshot
          |
          v
 Region-based OCR and value normalization
          |
          v
 Recipe matching and operator correction
          |
          v
 Alloy addition calculation
          |
          v
 Shop-floor result screen
```

- Reads the analysis code and active element values from a fixed spectrometer layout.
- Normalizes decimal formats and low-value readings before calculation.
- Matches the analysis code to a configurable production recipe.
- Lets the operator review and correct OCR values before using them.
- Calculates required additions from target percentage, current percentage, batch weight, and material purity.
- Refreshes recipe and element settings without restarting the application.

## Impact

The application was used in a production environment and reduced manual calculation time by approximately **60%**. It also turned recipe and purity rules into editable configuration instead of hard-coded operator knowledge.

## Run locally

```bash
pip install -r requirements.txt
python main.py
```

Tesseract OCR must be installed separately and available on `PATH`.

## Stack

Python, PySide6, OpenCV, Tesseract OCR, pytesseract, JSON, and pytest.

## Documentation

See [docs/TECHNICAL.md](docs/TECHNICAL.md) for the original feature list, supported elements, constraints, and setup notes. The intentionally public [CLAUDE.md](CLAUDE.md) documents architecture and implementation conventions; machine-local Claude settings are excluded from Git.
