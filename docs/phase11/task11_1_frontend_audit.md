# Task 11.1 — Frontend audit

## Structure

The frontend is a React 18 application built with Vite 5. Navigation uses hash routes. The observed pages are Home, Countries, Country Profile, Compare, Chatbot, Current Events, Statistics, and About. API requests are centralized through the frontend API helper and target the backend API.

Compose does not run the frontend; local development uses Vite on port 5173 while the backend is served on port 8000.

## Verification

- `npm.cmd run build` completed successfully.
- Browser smoke checks loaded the eight routes listed above without an application error screen.
- Countries and country profile content rendered; comparison, chat, and current-events screens loaded.
- Statistics displayed `n/a` for population and GDP even though the SQLite database contains population and economy records.
- No frontend test script was present in the package scripts; automated component or browser regression coverage was not available in the repository.
- These were desktop smoke checks, not a comprehensive responsive, accessibility, or cross-browser audit.

## Defect: Statistics data helper does not invoke its callback

`frontend/src/pages/Statistics.jsx` defines a `safe(fn)` helper that awaits `fn` rather than calling `fn()`. Callers pass functions, so the helper receives a function value instead of the API result and the view falls back to `n/a`. Invoke the callback and add a focused test or a page-level check proving that seeded population and GDP values render.

## Follow-up

- Keep the documented API paths aligned with the actual `/api/v1` backend prefix.
- Add frontend tests for successful data rendering and API failure states, especially Statistics.
- Add at least one browser smoke check to the project’s repeatable validation workflow.
- Treat the successful production build as build verification only; it does not validate API data behavior.
