# Tasks: Tabler theme for Django REST framework

**Input**: spec.md, plan.md, contracts/public-api.md

## Phase 1: Setup

- [x] T001 Package metadata, Dev Container and CI
- [x] T002 Build of the stylesheets and licence notices in frontend/

## Phase 2: A project to look at

- [x] T003 Example API with every page in example/states.py
- [x] T004 Pictures in scripts/screenshot.py

## Phase 3: User Story 1 - Installing the theme (P1)

- [x] T005 [US1] Templates that extend their namesakes in templates/rest_framework/
- [x] T006 [US1] Check of the order in checks.py
- [x] T007 [US1] The body of every page against REST framework itself in tests/integration/test_states.py

## Phase 4: User Story 2 - Trying an API (P1)

- [x] T008 [US2] Light and dark, phones and contrast in tests/e2e/test_states.py
- [x] T009 [US2] Requests, menus, tabs and boxes in tests/e2e/test_use.py
- [x] T010 [US2] The parts against the stylesheet of Tabler in tests/e2e/test_fidelity.py

## Phase 5: User Story 3 - The look of the project (P2)

- [x] T011 [US3] Options and their checks in conf.py and kit.py

## Phase 6: User Story 4 - An update of REST framework (P2)

- [x] T012 [US4] Both markups in frontend/names.mjs, tried with the main branch

## Phase 7: Release

- [x] T013 README, docs/ and pictures
- [x] T014 Package check, preview and release workflow
- [x] T015 Older releases of REST framework in noxfile.py and CI

## Phase 8: Review of the tests

- [x] T016 [US2] What a visitor can see and read in tests/e2e/reading.py and tests/e2e/reading.js
- [x] T017 [US1] The checks as `manage.py check` runs them in tests/unit/test_options.py
- [x] T018 The jobs of CI with act in .devcontainer/, .actrc and scripts/act.sh
