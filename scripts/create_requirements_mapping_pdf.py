"""Create a requirement-to-code traceability PDF for AutoVal AI."""
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/reports/AutoVal-AI-Requirements-Traceability.pdf"

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="BodyR", parent=styles["BodyText"], fontName="Helvetica", fontSize=9.2, leading=13.2, textColor=colors.HexColor("#243142"), spaceAfter=7))
styles.add(ParagraphStyle(name="SmallR", parent=styles["BodyText"], fontName="Helvetica", fontSize=7.8, leading=10.2, textColor=colors.HexColor("#243142")))
styles.add(ParagraphStyle(name="LeadR", parent=styles["BodyText"], fontName="Helvetica", fontSize=12, leading=17, spaceAfter=12))
styles.add(ParagraphStyle(name="TitleR", parent=styles["Title"], alignment=TA_CENTER, textColor=colors.HexColor("#a11825"), fontSize=24, leading=30))
styles.add(ParagraphStyle(name="H1R", parent=styles["Heading1"], textColor=colors.HexColor("#a11825"), spaceBefore=4, spaceAfter=9))
styles.add(ParagraphStyle(name="H2R", parent=styles["Heading2"], textColor=colors.HexColor("#334d66"), spaceBefore=10, spaceAfter=6))

story = []
def P(text, style="BodyR"):
    story.append(Paragraph(text, styles[style]))
def H(text):
    P(text, "H1R")
def h2(text):
    P(text, "H2R")
def br():
    story.append(PageBreak())
def tbl(headers, rows, widths):
    data = [[Paragraph(str(x), styles["SmallR"]) for x in row] for row in [headers] + rows]
    t = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#e8edf2")),
        ("TEXTCOLOR",(0,0),(-1,0),colors.HexColor("#152535")),
        ("VALIGN",(0,0),(-1,-1),"TOP"),
        ("GRID",(0,0),(-1,-1),0.25,colors.HexColor("#ccd3dc")),
        ("TOPPADDING",(0,0),(-1,-1),6),
        ("BOTTOMPADDING",(0,0),(-1,-1),6),
    ]))
    story.append(t)
    story.append(Spacer(1, 8))
def section(title, source):
    br()
    H(title)
    P("<i>Project source: " + source + "</i>", "SmallR")
    story.append(Spacer(1, 6))

story.append(Spacer(1, 40))
P("AutoVal AI", "TitleR")
P("Semester requirements traceability guide", "TitleR")
P("How the implemented project satisfies the attached Web Engineering & AI requirements, where each concept appears in the repository, and how to explain it in the demo and viva.", "LeadR")
P("<b>Important distinction:</b> The attached DOCX is the instructor's rubric and project instructions. Your request is for an explanatory mapping of those instructions to this existing project. This PDF treats the DOCX as requirements, not as code or evidence.")
P("<b>Source document reviewed:</b> Semester Project Requirements AI-Powered Full-Stack Web Application (1).docx")
P("<b>Project reviewed:</b> AutoVal AI in the supplied workspace. Status labels are evidence-based: <b>Implemented</b> means visible in code and/or tests; <b>Documented</b> means explained in README/report; <b>Pending</b> means a group or instructor action remains.")
P("<b>Current model evidence:</b> CarDekho v4 snapshot, 8,128 source rows, 6,890 cleaned rows, 5,507 fitted training rows, 1,360 held-out rows; Histogram Gradient Boosting; R² 0.890696, MAE INR 73,294.78, RMSE INR 150,902.37.")

section("1. Project overview and learning objectives", "DOCX sections 1 and Learning Objectives; README.md; docs/reports/PROJECT.md")
P("The rubric requires a secure full-stack AI web application where a React/Next.js frontend communicates with FastAPI, FastAPI runs an end-to-end machine-learning pipeline, and MongoDB stores users, logs and metrics. AutoVal AI implements that architecture.")
tbl(["Requirement concept", "Where it is implemented", "How to explain / demonstrate", "Status"], [
["Responsive data-driven React/Next.js UI", "frontend/app; frontend/components; frontend/app/globals.css", "Show the public showroom, dashboard, form validation, responsive layout and mobile fallback.", "Implemented"],
["RESTful FastAPI with validation and MongoDB", "backend/app/main.py, schemas.py, auth.py, workspace.py; MongoDB indexes in main.py", "Open /docs; show a typed POST /predict and a persisted garage/history record.", "Implemented"],
["Five-stage AI pipeline", "backend/pipeline/gather.py, clean.py, features.py, model.py, evaluate.py", "Trace one listing from checksum and validation to saved model and held-out metrics.", "Implemented"],
["Password hashing, OAuth2, JWT and RBAC", "backend/app/auth.py and security.py; admin.py", "Register, sign in, show a user gets 403 at admin routes, then explain admin operations.", "Implemented"],
["Integrated, documented system", "README.md, REQUIREMENTS.md, VIVA_GUIDE.md, scripts/services.py, frontend and backend folders", "Start with start.bat and follow the README URLs.", "Implemented"],
["Maximum group size three / instructor approval", "Administrative project requirement, not an application feature", "Fill group members, roll numbers and approval details before submission.", "Pending group action"],
], [125, 155, 155, 60])

section("2. Tier A — frontend and user experience", "DOCX Tier A, A1")
P("The DOCX instructions are about visible behavior and code structure. They are not satisfied only by a screenshot; the components, hooks, routes, validation and states must be visible in the repository and explainable in the viva.")
tbl(["A1 rubric item", "Implementation and evidence", "Status"], [
["Reusable functional components with JSX, props and lifted state", "Valuation, Workspace, SpecsForm, AuthForm, Metrics, Records, Settings, PublicNav, States, Pagination and Three.js components are functional components. Specs state is owned by Valuation and passed into SpecsForm; this is lifted state.", "Implemented"],
["useState/useEffect without unnecessary re-renders; keyed lists", "useState/useEffect appear in client forms, session/resource hooks and scene components. Mapped lists use stable keys such as record IDs, versions or names.", "Implemented"],
["Controlled forms and client validation", "AuthForm and SpecsForm use controlled values. Backend Pydantic validation is authoritative; frontend displays validation/API errors. Email, password strength, required fields and numeric bounds are enforced.", "Implemented"],
["Loading, empty and error states for API calls", "components/States.tsx plus useResource.ts; dashboard, metrics, history, garage and settings display Busy, Empty, Failure and retry states.", "Implemented"],
["Phone and desktop responsive layout", "globals.css responsive rules; mobile showroom and tablet/mobile browser checks recorded in REQUIREMENTS.md.", "Implemented / documented"],
], [185, 250, 60])
h2("How a teammate should explain A1")
P("A component is a function that renders from props and state. Controlled inputs keep their displayed value in React state. A parent owns shared state when multiple children depend on it. useEffect handles browser effects and data loading. Every asynchronous request has a loading path, a success/empty path and an error/retry path. A list key lets React preserve item identity.")

section("3. Tier A — Next.js rendering strategy", "DOCX Tier A, A2; frontend/app; frontend/next.config.ts")
tbl(["Required page", "Rubric strategy", "Project route / implementation", "Status"], [
["Public landing", "SSG", "app/page.tsx is a public shell with the client-only Experience/WebGL island. Production build records it as static.", "Implemented"],
["Model accuracy documentation", "SSG or SSR", "app/about-model/page.tsx is public documentation and statically rendered.", "Implemented"],
["Login and Register", "CSR", "app/login/page.tsx and app/register/page.tsx use AuthForm and browser-side requests.", "Implemented"],
["AI workspace dashboard", "CSR", "app/(studio)/dashboard/page.tsx and Workspace gate load authenticated data in the browser.", "Implemented"],
["Metrics visualization", "CSR", "app/(studio)/metrics/page.tsx and Metrics fetch /metrics after login.", "Implemented"],
["ISR example", "Required", "app/model-updates/page.tsx exports revalidate=60 and fetches Express release data with Next revalidation.", "Implemented"],
["App Router and client/server split", "Required", "app/ route folders; use client appears only in interactive components; Showroom is dynamically loaded with SSR disabled.", "Implemented"],
["Private-route protection", "Required", "Workspace checks session and redirects unauthenticated users; FastAPI independently rejects private endpoints.", "Implemented"],
], [95, 80, 260, 60])
P("The key viva distinction is that page-shell rendering and data authorization are separate. A static shell does not make private data public: FastAPI still requires a token for prediction, metrics, history and garage routes.")

section("4. Tier A — data visualization", "DOCX Tier A, A3; frontend/components/Metrics.tsx")
P("Because AutoVal AI is a regression project, the rubric's regression branch applies. Classification-only charts such as a confusion matrix and ROC curve are not appropriate for this target.")
tbl(["Required regression visualization", "Where / how it is covered", "Status"], [
["Actual vs Predicted scatter", "Metrics.tsx ScatterPanel uses Recharts ScatterChart with actual on x and predicted on y, plus a diagonal reference line.", "Implemented"],
["Error Residuals plot", "The same chart component switches x=predicted and y=residual; residual is actual minus predicted and includes a zero reference line.", "Implemented"],
["Bar chart of R², MAE and RMSE", "Metrics.tsx renders metric boxes and a Recharts BarChart for R² and monetary errors.", "Implemented"],
["Live secure API values", "Metrics calls protected GET /metrics through useResource; the API returns stored model metrics and all evaluation points.", "Implemented"],
], [165, 270, 60])
P("Demonstrate the metrics page while signed in. Explain that a chart is not hard-coded: changing the active model version changes the API response and chart data. The held-out values are stored in MongoDB under model_metrics and published by admin.publish().")

section("5. Five-stage AI lifecycle — overview", "DOCX FastAPI and Python section; backend/pipeline")
tbl(["Stage", "Plain-language meaning", "Project module", "Output"], [
["1. Gather", "Obtain a fixed, approved dataset and validate raw records.", "pipeline/gather.py", "Validated DataFrame, rejection log, checksum"],
["2. Clean", "Normalize values, deduplicate, preserve missingness for fitted imputation and identify training outliers.", "pipeline/clean.py", "Cleaned feature/target table and cleaning report"],
["3. Engineer features", "Derive age and fit imputation, scaling and categorical encoding on training rows.", "pipeline/features.py", "Reusable sklearn preprocessing pipeline"],
["4. Deploy model", "Compare regressors, fit the winner, atomically save the bundle and load it at FastAPI startup.", "pipeline/model.py; app/main.py", "valuation.joblib and in-memory app.state.bundle"],
["5. Evaluate", "Score untouched held-out rows and retain metrics/points for secure charts.", "pipeline/evaluate.py", "R², MAE, RMSE, residual points"],
], [80, 190, 145, 80])
P("The pipeline is not a single notebook hidden from the application. It is organized into separate Python modules with docstrings, called from training and connected to FastAPI through the saved artifact and model-management endpoints.")

section("6. Problem choice, data gathering and B1", "DOCX Choosing a Problem and B1; backend/pipeline/gather.py; backend/data/raw/cardekho-v4")
P("The selected problem is historical Indian used-car selling-price regression. The approved-source requirement is addressed with the versioned Kaggle Vehicle dataset, stored under backend/data/raw/cardekho-v4. The source notice credits the publisher and license.")
tbl(["B1 requirement", "Exact implementation / evidence", "Status"], [
["Public/approved source, at least 1,000 rows and 5 features", "CarDekho v4; 8,128 source rows; eight deployed features: brand, year, km_driven, fuel, transmission, owner, engine_cc and power_bhp.", "Implemented"],
["Raw record structure defined with Pydantic", "RawListing in gather.py defines all source columns and value constraints.", "Implemented"],
["Invalid records logged and rejected", "gather() validates each CSV line; rejected line number and fields are collected and logged.", "Implemented"],
["Raw data stored in versioned data/raw folder", "backend/data/raw/cardekho-v4/Car details v3.csv plus NOTICE.md and SHA-256 check.", "Implemented"],
["Instructor approval", "The code documents the source but approval is an external group/instructor action.", "Pending verification"],
], [180, 255, 60])
P("The stored CSV is preferred when present so a retraining run is reproducible and offline. If absent, gather.py downloads the exact dataset version and checks the digest before writing it.")

section("7. Cleaning and B2", "DOCX B2; backend/pipeline/clean.py")
tbl(["B2 requirement", "How AutoVal AI covers it", "Evidence"], [
["Missing values", "Engine and power are extracted as numeric values; unusable/non-positive values become missing. SimpleImputer later uses training medians.", "205 engine and 206 power missing after deduplication"],
["Duplicate removal", "clean() retains model features plus target and drops exact duplicate rows.", "1,232 duplicates removed; 6,890 cleaned rows"],
["Outlier detection/removal", "trim_training_outliers() calculates a wide upper IQR fence Q3 + 3×IQR on km_driven for training only.", "23 development outliers removed; fence 280,000 km"],
["Text/structural normalization", "Whitespace is collapsed and stripped; fuel, transmission and owner casing is normalized; engine/max_power units are parsed.", "Cleaning report records before/after counts"],
["Before/after summary", "cleaning_report and gather_report are retained in model metadata and logged during training.", "Metadata in valuation.joblib and model report"],
], [125, 245, 125])
P("The reason for training-only outlier removal is important: test rows remain untouched so the evaluation includes difficult high-mileage cases. Missing-value medians are learned from training data rather than calculated from the full dataset.")

section("8. Feature engineering and B3", "DOCX B3; backend/pipeline/features.py; backend/pipeline/model.py")
tbl(["Transformation required", "Project implementation", "Why it matters"], [
["Custom feature", "vehicle_age = 2020 - year in engineer().", "Historical reference year makes the feature stable across calendar time."],
["Median imputation", "SimpleImputer(strategy='median') inside the numeric pipeline.", "Handles missing engine/power without leaking test statistics."],
["Standard scaling", "StandardScaler fit in the numeric training pipeline.", "Puts numeric columns on comparable scales; especially useful for Ridge."],
["One-hot encoding", "OneHotEncoder(handle_unknown='ignore') for brand, fuel, transmission and owner.", "Represents categories without inventing numeric ordering."],
["Persisted identical transforms", "All transforms are inside a fitted sklearn Pipeline saved in valuation.joblib.", "Inference calls the same learned medians, scales and category mapping."],
], [125, 220, 150])
P("The crucial leakage explanation is fit versus transform: fit learns statistics only from training rows; transform applies those saved statistics to validation, test and future requests. Calling fit on the test set would make the reported score unreliable.")

section("9. Model implementation and B4", "DOCX B4; backend/pipeline/model.py; backend/app/main.py; workspace.py")
tbl(["B4 requirement", "Where it appears", "Status"], [
["Compare and fit a model", "Ridge, Extra Trees and Histogram Gradient Boosting candidates compete on inner validation MAE; Histogram Gradient Boosting wins and is refit on development data.", "Implemented"],
["Load model once at startup", "FastAPI lifespan calls load_bundle() and stores it in app.state.bundle.", "Implemented"],
["Protected POST /predict", "workspace.py uses @router.post('/predict') with Depends(current); Specs validates input and Prediction defines output.", "Implemented"],
["Prediction saved to MongoDB", "predict() stores user_id, specs, amount, currency, model version and timestamp in predictions.", "Implemented"],
["Confidence score where available", "This is regression; no calibrated confidence score is produced. The UI shows point estimate and separate model error metrics.", "Not applicable / document limitation"],
], [150, 300, 60])
P("A prediction is inference, not retraining. FastAPI reuses the active in-memory bundle for each request. Admin retrain/reload is a separate protected operation.")

section("10. Evaluation and B5", "DOCX B5; backend/pipeline/evaluate.py; workspace.py; components/Metrics.tsx")
tbl(["B5 requirement", "Project evidence", "Status"], [
["Held-out test set at least 80/20", "GroupShuffleSplit uses a 20% outer test fraction: 5,530 development rows and 1,360 untouched test rows.", "Implemented"],
["Regression metrics", "evaluate() computes R², mean absolute error and root mean squared error.", "Implemented"],
["Model version and timestamp", "Version AV-20261209-171202303306 and evaluated_at timestamp are included in the bundle and MongoDB model_metrics/model_versions.", "Implemented"],
["Dedicated secure endpoint", "GET /metrics depends on current(); it retrieves metrics for the active version and React charts consume it.", "Implemented"],
["Live visual output", "Metrics page maps returned points to actual/predicted and residual charts.", "Implemented"],
], [160, 290, 60])
P("Explain the metrics carefully: R² is not 89% accuracy; MAE is average absolute rupee error; RMSE weights large errors more strongly. Residual = actual minus predicted, so positive residual means underprediction.")

section("11. API quality and B6", "DOCX B6; backend/app/workspace.py; auth.py; admin.py")
tbl(["API requirement", "Implementation / example", "Status"], [
["Full CRUD on MongoDB collection", "Vehicles: GET /vehicles, POST /vehicles, GET/PUT/DELETE /vehicles/{vehicle_id}. Records are owner-scoped.", "Implemented"],
["Query parameters", "History uses offset, limit and brand; metrics and list endpoints use bounded pagination.", "Implemented"],
["Path parameters", "Vehicle and prediction IDs are validated as ObjectId-compatible values.", "Implemented"],
["Meaningful HTTP status codes", "401 unauthorized, 403 forbidden, 404 not found/unowned, 409 conflict, 422 validation, 429 throttling and 503 database failures.", "Implemented"],
["Custom exception handlers", "main.py converts RequestValidationError to readable 422 responses and PyMongoError to generic 503 responses.", "Implemented"],
], [150, 300, 60])

section("12. Tier C — registration, hashing, OAuth2 and JWT (C1, C2, C3)", "DOCX C1-C3; backend/app/auth.py; backend/app/security.py")
tbl(["Security rubric", "How the project covers it", "Status"], [
["POST /register with validation and uniqueness", "Register schema validates name/email/password; email is lowercased; unique MongoDB index rejects duplicates.", "Implemented"],
["Modern salted password hashing", "Argon2 PasswordHasher hashes before insert; plaintext is never stored, returned or logged.", "Implemented"],
["OAuth2 password flow", "POST /token uses OAuth2PasswordRequestForm.", "Implemented"],
["Signed short-lived JWT", "PyJWT token uses HS256, 20-minute expiry, audience, subject and role claims.", "Implemented"],
["Signing secret from environment", "config.py requires JWT_SECRET of at least 32 characters from backend/.env; not source code.", "Implemented"],
["Depends-protected routes", "current() dependency decodes/verifies token and loads active user; prediction, metrics, history and garage routes reject missing/invalid credentials.", "Implemented"],
["Refresh rotation", "Opaque refresh token is HttpOnly/SameSite Strict; only its digest is stored; refresh consumes old session and issues a new one.", "Bonus implemented"],
], [175, 275, 60])
P("Authentication answers “who are you?” Authorization answers “what may you do?” The JWT proves signed identity and expiry; current() then checks the active database account. A stale role is not trusted forever.")

section("13. Role-based access and security hygiene", "DOCX C4 and C6; backend/app/admin.py; config.py; .gitignore")
tbl(["C4/C6 requirement", "Implementation / demo", "Status"], [
["At least user and admin roles", "Registration creates user; seed_admin provisions admin; current admin dependency checks role.", "Implemented"],
["Admin-only model management", "POST /admin/model/reload and /admin/model/retrain require admin.", "Implemented"],
["Admin view/manage users and logs", "GET/PUT/DELETE /admin/users and GET /admin/logs; account operations audit and clean related records.", "Implemented"],
["403 for valid non-admin", "A valid user calling admin routes receives 403.", "Implemented"],
["Narrow CORS", "CORSMiddleware allows configured FRONTEND_ORIGIN only.", "Implemented"],
["Secrets outside repository", ".env is ignored; .env.example and frontend/.env.production.example document names without secrets.", "Implemented"],
["Generic failed-login errors", "Invalid credentials return a generic 401 message; login attempts are rate-limited.", "Implemented"],
["Input validation", "Pydantic strict contracts, bounds, enums and extra-field rejection.", "Implemented"],
], [180, 270, 60])
P("The repository still has external administrative items: group identities, roll numbers, instructor approval and final repository submission. Those cannot be completed by application code.")

section("14. Minimum frontend checklist — 5.1", "DOCX Minimum Requirements 5.1; frontend/")
tbl(["Checklist item", "Exact evidence in this project", "Status"], [
["At least one custom hook", "frontend/hooks/useResource.ts loads data, tracks loading/error/data and exposes reload.", "Implemented"],
["At least five reusable components", "More than five in frontend/components: PublicNav, AuthForm, SpecsForm, Workspace, Valuation, Metrics, Records, Settings, States, Pagination and Admin.", "Implemented"],
["useState and useEffect", "Auth, resource loading, workspace state, charts and WebGL behavior use both hooks.", "Implemented"],
["At least four pages", "Many App Router routes: /, /about-model, /login, /register, /dashboard, /metrics, /garage, /history, /settings, /admin.", "Implemented"],
["Controlled validated form", "Registration/login and valuation inputs are controlled and validated.", "Implemented"],
["Keyed list", "History, garage, user and release lists use stable key props.", "Implemented"],
["Rendering split", "Landing/documentation static; auth/workspace/metrics client; model-updates ISR.", "Implemented"],
["At least three live charts", "Actual-vs-predicted, residual and R²/error bar chart from /metrics.", "Implemented"],
["Dashboard/metrics only after login", "Workspace gate plus protected API dependencies.", "Implemented"],
], [170, 280, 60])

section("15. Minimum backend checklist — 5.2", "DOCX Minimum Requirements 5.2; backend/")
tbl(["Checklist item", "Exact evidence", "Status"], [
["Five stages as separate Python files with docstrings", "pipeline/gather.py, clean.py, features.py, model.py and evaluate.py.", "Implemented"],
["Passwords hashed; short JWT returned", "Argon2 and 20-minute JWT flow in auth.py/security.py.", "Implemented"],
["Model loaded once at startup", "FastAPI lifespan loads bundle into app.state.bundle.", "Implemented"],
["Users, logs and metrics in MongoDB", "users, predictions, vehicles, model_metrics, model_versions and session collections.", "Implemented"],
["User/admin roles and refresh tokens", "Both roles and rotating refresh sessions are implemented; the rubric marks refresh/RBAC as optional bonus but they are present.", "Implemented bonus"],
], [170, 280, 60])

section("16. GitHub repository, README and academic integrity", "DOCX Minimum Requirements 5.3 and D5; README.md; ASSET_CREDITS.md; NOTICE.md")
tbl(["Repository/integrity requirement", "Project state and evidence", "Status"], [
["frontend/ and backend/ folders", "Both folders exist; Express service is an additional integration folder.", "Implemented"],
["README title/problem/setup/run", "README explains AutoVal AI, architecture, model, Windows setup/start/stop, routes, limitations and verification.", "Implemented"],
["At least three screenshots with final metrics", "docs/screenshots contains showroom, prediction, metrics, admin and other captures.", "Implemented"],
["No secrets; .env.example", ".env is ignored; backend/.env.example and frontend production template are present.", "Implemented"],
["Instructor can run from README", "setup.bat/start.bat and manual commands are documented; local services were verified.", "Implemented locally"],
["Group members and roll numbers", "README currently contains placeholders 'To be supplied'.", "Pending group action"],
["Repository link submitted", "External submission is not performed by code.", "Pending group action"],
["Dataset/library/AI acknowledgement", "NOTICE.md, ASSET_CREDITS.md, README dependency/AI acknowledgement and report references are present.", "Implemented"],
["Every member can explain code", "Required by D5; handbook and viva guide support study but individual preparation remains required.", "Pending individual preparation"],
], [175, 275, 60])
P("The rubric explicitly says copied or unexplained code scores zero for that part. The safest response in a viva is to explain the data flow, state what the code actually does, and state limitations rather than claiming unsupported features.")

section("17. Demonstration script aligned to the DOCX", "DOCX demo visibility rules; existing application")
tbl(["Demo time", "Action", "Requirement demonstrated"], [
["0:00–1:00", "Open landing page and scroll through six chapters; mention SSG shell and WebGL client island.", "A1, A2, responsive/interactive UI"],
["1:00–2:00", "Register or sign in; show validation and explain Argon2, OAuth2 form, JWT and private route gate.", "A1, C1-C3"],
["2:00–3:30", "Enter eight vehicle values, calculate, then save the vehicle.", "Controlled form, protected /predict, model inference, MongoDB persistence"],
["3:30–4:30", "Open history and garage; edit/delete own saved record; explain ownership filter and CRUD status codes.", "B6, user-scoped persistence"],
["4:30–5:30", "Open metrics; identify actual/predicted, residual and metric bars; explain held-out evaluation.", "A3, B5"],
["5:30–6:30", "Open release notes; explain Express + ISR revalidate=60 and model version metadata.", "A2 ISR, service integration"],
["6:30–7:30", "Show code modules and admin page; explain reload/retrain lock and role check.", "B1-B5, C4"],
["Final", "State limitations, source credit, pending group details and that paint is cosmetic.", "D5 academic integrity and responsible claims"],
], [75, 295, 140])

section("18. Viva answer bank", "DOCX learning objectives and D5; VIVA_GUIDE.md")
tbl(["Likely question", "Accurate answer"], [
["Where is the AI?", "In the fitted scikit-learn regression pipeline loaded by FastAPI. The Three.js Ferrari is presentation code."],
["Why regression, not classification?", "The target is a continuous selling price, so R²/MAE/RMSE are the appropriate metrics."],
["Did all 8,128 rows train the model?", "No. Six raw records were rejected, duplicates were removed, splits were grouped, 23 development outliers were excluded from training, and 5,507 final rows were fitted."],
["Why group the split?", "Identical API-visible specifications may occur at different prices; grouping reduces the same-feature pattern leaking across train/test."],
["Why use log1p(price)?", "It compresses the skewed price range; expm1 converts predictions back to INR."],
["What does R²=0.890696 mean?", "The model reduced squared error relative to the held-out mean baseline by that proportion. It is not 89% per-car accuracy."],
["Does a user prediction retrain the model?", "No. It runs inference and is logged. Retraining is an admin operation using the versioned source data."],
["Why is paint not an input?", "It only changes the 3D preview and saved-car appearance; the regression schema forbids it."],
["How is another user's garage protected?", "Every query includes the authenticated user's ID as well as the record ID; missing ownership returns 404."],
["What remains to submit?", "Replace member/roll placeholders, obtain instructor/source approval if required, submit the repository link and prepare each member for the individual viva."],
], [145, 365])

section("19. Final compliance checklist", "DOCX Minimum Requirements and D5")
tbl(["Before submission", "Owner", "State"], [
["Replace README group member and roll-number placeholders", "Group", "Pending"],
["Record/retain instructor approval for the dataset/problem", "Group/instructor", "Pending verification"],
["Confirm repository link and deadline submission", "Group", "Pending"],
["Run setup/start from a clean machine or document any environment prerequisite", "Technical owner", "Locally verified; repeat before submission"],
["Run backend tests and frontend lint/typecheck/build", "Technical owner", "Backend 4 tests passed previously; repeat final checks"],
["Rehearse each member's architecture, pipeline, security and limitation explanation", "Each member", "Pending individual preparation"],
["Do not commit .env, database credentials or JWT secrets", "Group", "Check before push"],
["Keep dataset, asset, library and AI assistance credits", "Group", "Implemented in repository"],
], [300, 110, 100])
P("The attached DOCX tells you what the instructor will assess. The project code supplies the implementation. The remaining items that cannot be inferred from code are group identities, approval, final repository submission and each member's understanding.")

doc = SimpleDocTemplate(str(OUT), pagesize=(595.28, 841.89), leftMargin=45, rightMargin=45, topMargin=45, bottomMargin=55, title="AutoVal AI Requirements Traceability", author="AutoVal AI project documentation")
def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#cbd2da"))
    canvas.line(45, 38, 550, 38)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(45, 24, "AutoVal AI | Requirements traceability | 19 December 2026")
    canvas.drawRightString(550, 24, str(doc.page))
    canvas.restoreState()
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(OUT)
