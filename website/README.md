# website

Vite and TypeScript, no framework. `npm ci`, then `npm run build` (runs build/project_data.py, which needs the released CSVs, then writes dist/) and `npm run check` (build/check_projection.py rebuilds the data and compares every field). `npm run preview` serves on 127.0.0.1. SITE_BASE sets the base path (default ./). tools/check_export.py <file> checks a case exported from the site. UI-SPEC.md records the design.
