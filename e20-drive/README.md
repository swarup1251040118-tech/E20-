# E20 Drive – E20 Fuel Intelligence Platform

| Layer | Tech |
|---|---|
| Backend (OOP) | **C++17**, one small class per file (see table below) |
| Frontend | **Streamlit** (custom CSS, styled like a modern SaaS landing page) |
| ML | **scikit-learn** RandomForest predicts mileage drop on E20 |
| Data | **pandas / numpy**, `data/vehicles.csv` (no database needed) |

## Features
1. **E20 Checker** – brand/model/year search, status, manufacturer guidelines
2. **AI Mileage & Fuel Cost** – predicted mileage drop, monthly/yearly spend
3. **Vehicle X-Ray** – engine cc, configuration, cooling, tank, range and explainers
4. **Maintenance** – service reminders (Overdue / Due Soon / OK) and E20 care tips
5. **Find My Vehicle** – budget & category filters, ranked picks, side-by-side comparison

## C++ backend: where each syllabus concept is used
| File | Concepts shown |
|---|---|
| `Vehicle.hpp` | **Unit I:** class & objects, private data, constructor/destructor, `this` pointer, static member, friend function, operator overloading (`<`, `<<`). **Unit II:** abstract class with pure virtual functions, inheritance (`Bike`, `Scooter`, `Car`), function overriding, polymorphism |
| `E20Checker.hpp` | **Unit I:** function overloading (`check(v, year)` / `check(v)`) |
| `Utils.hpp`, `CostCalculator.hpp` | **Unit III:** function template (`clampValue<T>`) |
| `VehicleDatabase.hpp` | **Unit III:** STL `vector`. **Unit IV:** custom exception class, text file handling (`ifstream`) |
| `main.cpp`, `Recommender.hpp` | **Unit III:** STL `map`; **Unit IV:** try / catch |
| `XRay.hpp`, `Maintenance.hpp`, `Recommender.hpp` | The five project features, each a single class |

## Run
Requirements: Python 3.9+ and a C++ compiler (g++ or clang++; Windows: MinGW-w64/MSYS2).

    pip install -r requirements.txt
    streamlit run app.py        # the C++ backend compiles automatically on first run

Or use `run.sh` (Linux/macOS) / `run.bat` (Windows). Manual build: `make`.

## Architecture
`app.py` → `core/bridge.py` runs `backend/build/e20_backend <command> key=value…` and parses its JSON output.
Commands: `check`, `cost`, `xray`, `maintenance`, `recommend`, `compare`.

## Important notes
- `data/vehicles.csv` is an **illustrative** dataset (approximate specs and prices). Verify E20 status with the manufacturer.
- The ML model is trained on synthetic data built from published mileage-loss ranges, so treat predictions as estimates.
- To add vehicles, append rows to the CSV (no commas inside fields).
