# website

Static site (Vite, TypeScript) for the study. Data comes only from the validated progress files and claims.json.

- build/project_data.py writes the site data; build/check_projection.py rebuilds it and compares every field.
- tools/check_export.py checks an exported pair record against dist/data.json.
- Build: `npm ci && npm run build && npm run check`. Preview: `npm run preview` (127.0.0.1).
- SITE_BASE sets the base path (default ./).
