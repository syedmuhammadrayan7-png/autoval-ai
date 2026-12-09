# AutoVal AI academic traceability

The semester specification is the academic baseline. This table records the implementation plan before development. Final verification is appended after testing.

| Requirement | Planned implementation and verification |
|---|---|
| A1, 5.1 functional components, props, lifted state, hooks and stable keys | frontend/components, hooks; inspect shared forms, workspace and mapped records |
| A1 controlled validation and loading/error/empty states | sign-up, login, vehicle editor, paginated views; exercise in Chrome |
| A1 semantic responsive UI | mobile and desktop viewport checks |
| A2 App Router and SSG public landing | app/page.tsx with a browser-only WebGL island; verify production build |
| A2 documentation SSG/SSR and release ISR | about-model, model-updates and Express release feed; inspect cache behavior |
| A2 CSR authentication, private dashboard and metrics | browser session, authenticated API and redirect checks |
| A3 regression scatter, residual and metrics bar charts | protected metrics response and Recharts; verify against trained values |
| B1 source, >=1000 rows and >=5 inputs, raw validation, reject log, versioned storage | backend/data, pipeline/gather.py and model report |
| B2 normalize, missing, duplicate and outlier handling with before/after counts | pipeline/clean.py and training report |
| B3 >=3 transformations trained only on train split, persisted | pipeline/features.py and artifacts |
| B4 model deployed at startup, typed protected inference, persisted user/input/output/time | pipeline/model.py, FastAPI lifespan and MongoDB tests |
| B5 held-out evaluation, versioned timestamped metrics, authenticated retrieval | pipeline/evaluate.py, MongoDB and /metrics |
| B6 CRUD, query/path inputs, meaningful exceptions | garage ownership tests and OpenAPI |
| C1 validated unique registration and salted hashes | Argon2, unique MongoDB email index and authentication tests |
| C2 environment signing secret, OAuth2 password form, short JWT with identity/role/exp | OAuth2PasswordRequestForm and PyJWT |
| C3 dependency injection, missing/invalid/expired rejection | dependencies and API tests |
| C4 two roles, admin-only model management, all-user logs, user administration | admin and ordinary-user tests |
| C6 narrow CORS, input validation, generic failures, ignored secrets | configuration, gitignore and security tests |
| Integration of Next.js, Express, FastAPI, MongoDB | local launch scripts and public model-release ISR |
| 5.3 repository frontend/backend structure, reproducible setup, members, roll numbers, screenshots and metrics | Git, README, env examples, screenshots |
| Academic integrity, individual viva and acknowledgments | report, viva guide, dependency and asset references |
| Administrative items | instructor approval, member details (max three), external repository submission and individual viva require the group/instructors |

## Implementation and evidence

| Area | Actual paths | Current verification |
| --- | --- | --- |
| React components, forms, hooks and states | frontend/components, frontend/hooks/useResource.ts | Browser registration and valuation succeeded |
| SSG, CSR and ISR | frontend/app | Production build confirms static shells and 60-second ISR |
| Regression charts | frontend/components/Metrics.tsx | Protected API values rendered in Chrome |
| Five pipeline stages | backend/pipeline | Three pipeline tests pass |
| Auth, security and CRUD | backend/app | API integration test passes registration, login, refresh, role denial, CRUD and reload |
| MongoDB persistence | backend/app/main.py, workspace.py | Real local MongoDB used by API and isolated integration database |
| Express integration | express-service/src/index.mjs | Release feed returns model metadata |
| Showroom | frontend/components/three, Experience.tsx | Six chapter captures and mobile capture obtained |
| Reproducible setup | scripts/services.py, batch entry points | Application started locally |
| Submission material | README.md, VIVA_GUIDE.md, docs/reports | Present, member details remain placeholders |
| Additional verified behavior | Admin UI login/reload, runtime ISR cache regeneration, WebGL fallback, reduced-motion navigation, and concurrent model-operation rejection | Chrome / HTTP / pytest |
| External academic actions | Dataset approval, group details, GitHub submission | Pending user/instructor action |
Admin login and reload passed in Chrome. Screenshot saved as docs/screenshots/admin.png. Production build, TypeScript and browser suite passed again after the chart fix.

## Final visual and functional audit

The production showroom, public documentation and 60-second ISR route were built with Next.js. Chrome captured all six camera chapters, reverse navigation, login, dashboard, saved records, metrics and admin. Separate checks exercised 390-pixel mobile and 820-pixel tablet widths, reduced motion and disabled WebGL. Chrome completed registration, inference, saving, editing, deletion, history, metrics, a simulated metrics outage and retry, logout and sign-in. No uncaught page errors or horizontal mobile overflow were recorded in the final workflow run.

Four backend tests passed against the local dataset, serialized artifact and an isolated real MongoDB database. They cover recomputation of held-out metrics, group separation, fitted imputation, input validation, persistence, access denial, ownership isolation, refresh rotation, admin reload and conflicting-operation rejection. The running database contained prediction documents and evaluation metrics matching the loaded version. ESLint, TypeScript and production build passed. Semester administration still requires the group identities, roll numbers, instructor approval, repository submission and individual viva.
