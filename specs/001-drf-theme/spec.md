# Feature Specification: Tabler theme for Django REST framework

**Feature Branch**: `001-drf-theme`

**Created**: 2027-01-01

**Status**: Accepted

**Input**: The browsable API of Django REST framework in the design of Tabler, installed from PyPI. It is one of several
designs, so it is installed and configured like the others.

## User Scenarios & Testing

### User Story 1 - Installing the theme (P1)

A developer installs the package and adds one line to `INSTALLED_APPS`. The browsable API has the new look.

**Acceptance Scenarios**:

1. **Given** a project with REST framework, **When** the app stands before `rest_framework`, **Then** lists, details,
   forms, filters, the pages of `AdminRenderer` and the sign-in page have the new look.
2. **Given** a project with its own `rest_framework/api.html` or `login.html`, **When** the theme is installed, **Then**
   these templates still count and have the new look.
3. **Given** a client that asks for JSON, **When** the theme is installed, **Then** the answer is the same.
4. **Given** the app after `rest_framework`, **When** `manage.py check` runs, **Then** it says what to change.

### User Story 2 - Trying an API (P1)

A developer reads answers and sends requests on a computer or a phone, with the colours of their system.

**Acceptance Scenarios**:

1. **Given** a dark system, **When** a page loads, **Then** it is dark from the first paint, with the code in it.
2. **Given** a window of 360 pixels, **When** any page loads, **Then** it is not wider than the window.
3. **Given** a menu, a tab or a box, **When** it is used, **Then** it works as before.

### User Story 3 - The look of the project (P2)

A developer sets the name, a logo, one colour scheme or own colours.

**Acceptance Scenarios**:

1. **Given** an own stylesheet, **When** a page loads, **Then** it wins over the theme.
2. **Given** a wrong value, **When** `manage.py check` runs, **Then** it names the option and the possible values.

### User Story 4 - An update of REST framework (P2)

A developer installs the next version of REST framework, whose pages have the class names of another Bootstrap.

**Acceptance Scenarios**:

1. **Given** the main branch of REST framework, **When** the pages are opened, **Then** they have the same look.

### Edge Cases

- A description, a renderer or a project brings elements that REST framework does not write.
- A list has more columns than the window has room for.
- Forms of django-filter have no class names.

## Requirements

- **FR-001**: The HTML and the scripts are those of REST framework.
- **FR-002**: No JavaScript, no inline styles and no requests to other servers by the theme.
- **FR-003**: The rules of Tabler come from its npm package and are not copied by hand.
- **FR-004**: The stylesheets of Bootstrap are not loaded.

## Success Criteria

- **SC-001**: Installing needs one line in the settings.
- **SC-002**: The body of every page is the same as without the theme.
- **SC-003**: Text, hints in empty fields included, has a contrast of 4.5 on every page, light or dark, wide or narrow, and
  under the mouse. The same texts can be seen as without the theme, in windows from 320 pixels.
- **SC-004**: Buttons, fields and tables have the computed styles of Tabler.
- **SC-005**: The wheel works in an empty project with hashed static files, without Node.js.
- **SC-006**: The tests pass on every supported Python and Django, and on REST framework from 3.15 to the newest
  release.

## Out of Scope

- Changes of the HTML, such as labels for fields.
- A switch between light and dark on the page.
- The pages of the documentation of an API.
