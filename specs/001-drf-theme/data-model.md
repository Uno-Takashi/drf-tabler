# Data model

The theme has no tables in the database.

## Option (`conf.py`, `kit.py`)

| Field | Meaning |
|---|---|
| name | A key of the setting `DRF_TABLER` |
| default | Used when the setting does not have the key |
| choices | The values that it can have, for options with a list |

## Name (`frontend/names.mjs`)

From a short name with a hyphen, such as `-button`, to the selectors of a part in the markup of Bootstrap 3 and of Bootstrap 5.

## Map (`frontend/kit.mjs`)

From a class, element or attribute of Tabler to one or more names.

## Sample (`frontend/samples.json`)

The markup of Tabler for a part, the element of a page it is compared with, and the properties that differ.

## State (`example/states.py`)

A name, such as `list-error`, and a function that returns the address and the HTML of a page, and what to click on. Tests, pictures
and the preview read the same states.
