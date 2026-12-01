# Data and licenses

## Data
No external dataset is used. Every number comes from data simulated by src/hcp.py with numpy's RandomState: the baseline replay uses seed 1234, the development slice seeds 9001 to 9008, and the evaluation cohort seeds 20001 to 20042. The simulated outputs in results/ are released under this package's MIT license.

## Code
- Our code (src/, scripts/, tests/, validate/, website/): MIT, see LICENSE.
- src/hcp.py ports functions from github.com/rebeccawillett/Distribution-free-inference-with-hierarchical-data at commit 8ac427c, MIT, Copyright (c) 2023 Anonymous; notice in src/LICENSE-upstream.txt.
- Python dependencies pinned in environment/uv.lock: numpy 1.26.1 (BSD-3-Clause), scipy 1.11.3 (BSD-3-Clause), pytest 8.3.3 (MIT).
- Site build: Vite and TypeScript, build-time only; versions in website/package-lock.json.

## Paper
Lee, Barber and Willett, "Distribution-free inference with hierarchical data", arXiv 2306.06342v4. The paper PDF is not redistributed; it is cited by link in SOURCES.md.
