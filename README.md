# SFDBC — Shallow Foundation Design & Bearing Capacity Software

First working prototype built with Python and Streamlit.

## Included in this version
- Shallow foundation bearing-capacity calculation framework.
- General c-phi soil input and friction-angle bearing factors.
- Shape, depth, load-inclination and groundwater adjustments (clearly identified as preliminary assumptions).
- Effective footing dimensions for biaxial eccentricity.
- Immediate elastic settlement estimate.
- 1-D consolidation settlement estimate using user-supplied compression parameters.
- Layered-soil settlement summation using sublayers and user-supplied modulus.
- PDF calculation summary and Excel input/output export.
- Basic calculation tests.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Engineering limitations — read before use
This is an engineering prototype, not a certified design program and not a substitute for the licensed standards, geotechnical interpretation, peer review or the responsible engineer's judgement.

The bearing-capacity module is an explicitly labelled **IS 6403-style framework**, not a clause-by-clause verified implementation. Bearing-capacity factor equations and shape/depth/inclination factors in this prototype are exposed as provisional calculation assumptions and must be checked against the project-adopted edition of IS 6403 before design use. In particular, do not assume that every factor formulation here reproduces the exact code provisions.

The immediate settlement module uses a simplified elastic half-space estimate. The consolidation module uses conventional one-dimensional consolidation equations and requires appropriate laboratory parameters. The layered-soil module is a simplified elastic sublayer summation and does not model stress history, nonlinearity, drainage interaction or complex stratigraphy.

The software currently does not perform:
- liquefaction, cyclic loading, seismic bearing capacity or seismic settlement;
- punching/local shear transitions or automatic selection of failure mechanism;
- rigorous layered bearing-capacity analysis;
- raft interaction, group effects, adjacent foundations or slope-edge effects;
- groundwater fluctuation/time-dependent consolidation;
- automatic SPT-to-design-parameter correlations;
- structural footing design, reinforcement design or punching shear checks.

## Design basis and verification
1. Confirm the current project-adopted editions and amendments of IS 6403, IS 8009 (Part 1), IS 1904 and other applicable standards.
2. Check every implemented equation and correction factor against the licensed standards.
3. Independently verify the software against hand calculations and benchmark examples.
4. Record the selected factor of safety and whether pressures are gross or net.
5. Compare shear and settlement limits on a consistent pressure basis.
6. Have all calculations reviewed and approved by the responsible geotechnical engineer.

## Units
- Length: m
- Force: kN
- Pressure/modulus/cohesion: kPa (kN/m²)
- Unit weight: kN/m³
- Settlement: mm
- Angles: degrees

## Project data
The prototype stores no project information remotely. Downloaded exports are saved by the user's browser. A local `data/projects` folder is reserved for future project persistence.
