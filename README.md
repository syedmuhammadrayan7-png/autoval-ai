# AutoVal AI — Intelligent Automotive Valuation

A Next.js automotive showroom with scroll-driven Three.js rendering, a private valuation workspace, a fitted regression pipeline and MongoDB persistence.

## Group

| Member | Roll number |
| --- | --- |
| Rayan | To be supplied |

The group must obtain instructor approval for the dataset and submit the repository link. Maximum group size is three.

## Run on Windows

Requires Node.js 24 and Python 3.13. From this directory run `setup.bat` once, followed by `start.bat`. Open http://localhost:3000. Run `stop.bat` to stop the recorded project processes.

The setup script installs local dependencies, generates an ignored signing secret and downloads MongoDB Community Server from its official distribution. MongoDB listens on loopback. Its files are kept under ignored `.runtime/database`. Docker users may instead run `docker compose up -d mongodb` before starting.

Run `train-model.bat` to retrain the included model, then reload it from the admin workspace or restart the services. The included original dataset permits offline training after dependency installation.

Manual service startup from separate terminals follows these commands.

```powershell
# backend directory
.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
# express-service directory
npm start
# frontend directory
npm run build
npm start
```

MongoDB must be running first. Copy backend/.env.example to backend/.env and set JWT_SECRET to at least 32 random characters when using manual setup. Configure MONGO_URI, MONGO_DB and FRONTEND_ORIGIN there. Frontend server configuration supports FASTAPI_URL and RELEASE_SERVICE_URL.

## Administrator setup

From backend, set ADMIN_EMAIL, ADMIN_PASSWORD and optionally ADMIN_NAME in your terminal environment, then run `.venv\Scripts\python.exe -m app.seed_admin`. Use a password of at least ten characters with uppercase, lowercase and a digit. Clear the environment variables afterwards. Public sign-up creates a user role.

## Architecture

```mermaid
flowchart LR
 Browser --> Next[Next.js and React]
 Next -->|same-origin API proxy| FastAPI
 Next -->|ISR release fetch| Express
 Express -->|public metadata| FastAPI
 FastAPI --> MongoDB
 FastAPI --> Model[Fitted sklearn pipeline]
```

The WebGL island uses React Three Fiber, Drei, GSAP ScrollTrigger and a persistent canvas. The workspace uses controlled forms, a session hook, Recharts and authenticated API calls. Express serves public release metadata used by the 60-second ISR page.

## Live deployment

The production frontend is deployed on Vercel and the FastAPI and Express services run on Render. MongoDB is hosted on MongoDB Atlas.

| Service | Address |
| --- | --- |
| Production frontend | https://autoval-ai-hazel.vercel.app |
| FastAPI health/API docs | https://autoval-ai-ery4.onrender.com/health and https://autoval-ai-ery4.onrender.com/docs |
| Express release feed | https://autoval-release.onrender.com/releases |

The frontend uses FASTAPI_URL and RELEASE_SERVICE_URL environment variables. The backend uses Atlas through MONGO_URI, and FRONTEND_ORIGIN is set to the production Vercel origin. Secrets are configured in the hosting dashboards and are not committed to this repository.

## Model

8,128 source rows from Nehal Birla's CarDekho dataset version 4 produce 6,890 cleaned records. The histogram gradient boosting model fits 5,507 records after training-only outlier filtering and evaluates 1,360 untouched held-out records.

| Metric | Held-out value |
| --- | --- |
| R² | 0.890696 |
| MAE | ₹73,294.78 |
| RMSE | ₹150,902.37 |

Inputs are brand, manufacturing year, kilometres driven, fuel, transmission, ownership, engine displacement and power. The source market is India and the target is historical advertised selling price in INR. See [model report](docs/reports/MODEL.md) for source licensing, split design and limitations.

## Rendering

| Route | Strategy |
| --- | --- |
| / | SSG shell with client WebGL scene |
| /about-model, /credits | SSG |
| /model-updates | ISR with 60-second revalidation via Express |
| /login, /register | Static shell, CSR form and session logic |
| /dashboard, /metrics, /garage, /history, /settings, /admin | Static shell, protected CSR data and route gate |

Private API data requires an access token regardless of page-shell caching. ISR is visible in the production build output. Production requests returned STALE followed by HIT, confirming runtime regeneration.

## Security

Argon2 hashes, unique email indexes, OAuth2PasswordRequestForm and 20-minute signed access tokens protect the application. Access tokens stay in module memory. Rotating opaque refresh credentials use HttpOnly, SameSite Strict cookies and an origin check. JWT signing secrets stay in ignored environment files. Authorization reads the current database role and account status. Saved records are scoped to their owner.

The OAuth password flow satisfies the semester specification. Production third-party identity integration should use an authorization-code flow with PKCE. Local HTTP configuration requires HTTPS and secure hosting configuration for deployment. Logout revokes the refresh session. Existing short-lived access tokens expire normally.

API documentation is available at http://127.0.0.1:8000/docs.

## Verification

Four backend tests pass, covering pipeline reproduction, split isolation, schema validation and the authenticated API workflow. Chrome completed registration, prediction, saving a vehicle, history and metrics with zero page errors. The 390-pixel mobile showroom had no horizontal overflow. The production build and TypeScript compilation passed. ESLint and the separate TypeScript check passed during the overhaul audit.

Screenshots are in [docs/screenshots](docs/screenshots). Browser automation can be rerun from frontend using `node qa.mjs`.

![Showroom](docs/screenshots/chapter-1.png)
![Prediction](docs/screenshots/prediction.png)
![Model performance](docs/screenshots/metrics.png)

## Submission and limitations

The implementation and verification mapping is in [REQUIREMENTS.md](REQUIREMENTS.md). Model results describe historical Indian listings and omit condition, service history and present-day market changes. The showroom is a generic illustration for the valuation form. Instructor approval, member identities and external repository submission remain with the group.

The team handover documents are available as the [project handbook](docs/reports/AutoVal-AI-Team-Handbook.pdf) and [requirements traceability guide](docs/reports/AutoVal-AI-Requirements-Traceability.pdf). Deployment configuration uses the environment templates in frontend and the hosting variables described in the project handbook.

Admin login and model reload also passed in Chrome, with an admin screenshot captured. The API test checks the model-operation lock and vehicle ownership isolation. Chrome also exercised reduced-motion navigation, a tablet viewport, and the still-image fallback with WebGL disabled.

Assets and adaptations are credited in [ASSET_CREDITS.md](ASSET_CREDITS.md). Dataset credits accompany the raw CSV. Next.js, React, Three.js, Drei, GSAP, Motion, Recharts, Lucide, FastAPI, MongoDB, Express, pandas, NumPy and scikit-learn are acknowledged dependencies. OpenAI Codex assisted the implementation, research and testing.

## Automotive showroom revision

The revised showroom uses a red Ferrari 458, a warm studio environment and a dedicated camera viewport alongside the desktop copy. On mobile, the vehicle sits below the introduction. The configuration form uses a separate paint input that stays outside the regression schema.

[Previous showroom](docs/screenshots/before-overhaul.png) and [current showroom](docs/screenshots/chapter-1.png).

| Local page | Address |
| --- | --- |
| Showroom | http://localhost:3000/ |
| How it works | http://localhost:3000/about-model |
| Release notes | http://localhost:3000/model-updates |
| Create account / sign in | http://localhost:3000/register and http://localhost:3000/login |
| Valuation | http://localhost:3000/dashboard |
| Model performance | http://localhost:3000/metrics |
| Garage, history and settings | http://localhost:3000/garage , http://localhost:3000/history , http://localhost:3000/settings |
| Administrator | http://localhost:3000/admin |
| Asset credits | http://localhost:3000/credits |
