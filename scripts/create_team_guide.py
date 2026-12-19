"""Build the team's printable handbook: py scripts/create_team_guide.py.

Uses ReportLab for layout. Source facts are checked against the repository and
docs/reports/team-guide-model-snapshot.json; no credentials are embedded.
"""
from pathlib import Path
import json
from html import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Image
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.utils import ImageReader

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/reports/AutoVal-AI-Team-Handbook.pdf'
DATA = json.loads((ROOT / 'docs/reports/team-guide-model-snapshot.json').read_text())
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='BodyGuide', fontName='Helvetica', fontSize=10, leading=15, spaceAfter=9, textColor=colors.HexColor('#263343')))
styles.add(ParagraphStyle(name='LeadGuide', fontName='Helvetica', fontSize=13, leading=19, spaceAfter=16))
styles.add(ParagraphStyle(name='CellGuide', fontName='Helvetica', fontSize=9, leading=12))
styles['Title'].textColor = colors.HexColor('#a11825')
styles['Heading1'].textColor = colors.HexColor('#a11825')
styles['Heading2'].fontSize = 12
styles['Heading2'].spaceBefore = 12
story = []
def p(s, style='BodyGuide'):
    story.append(Paragraph(s, styles[style]))
def heading(s):
    p(s, 'Heading2')
def section(n, title, source):
    story.append(PageBreak())
    p(f'{n:02d} / {title}', 'Heading1')
    p('Source: ' + escape(source), 'Italic')
    story.append(Spacer(1, 10))
def paras(text):
    for s in text.strip().split('\n\n'):
        p(s.replace('\n', ' '))
def table(headers, rows, widths=None):
    data = [[Paragraph(escape(str(c)), styles['CellGuide']) for c in row] for row in [headers, *rows]]
    t = Table(data, colWidths=widths, repeatRows=1, hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e8edf2')),('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7),('LINEBELOW',(0,0),(-1,-1),.3,colors.HexColor('#ccd3dc'))]))
    story.append(t)
    story.append(Spacer(1,10))
def picture(name, caption, maxheight=210):
    path=ROOT/'docs/screenshots'/name
    w,h=ImageReader(str(path)).getSize()
    ratio=min(475/w,maxheight/h)
    story.append(Image(str(path),w*ratio,h*ratio))
    p(caption,'Italic')
def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor('#cbd2da'))
    canvas.line(50,43,545,43)
    canvas.setFont('Helvetica',8)
    canvas.drawString(50,29,'AutoVal AI | Team handbook | 10 December 2026')
    canvas.drawRightString(545,29,str(doc.page))
    canvas.restoreState()

story.append(Spacer(1,45))
p('AutoVal AI', 'Title')
p('Project understanding &amp; viva handbook', 'Title')
p('A practical explanation for every teammate: what the application does, how the model learns, how requests move through the system, and how to demonstrate and operate it.', 'LeadGuide')
picture('chapter-1.png','Existing project screenshot: the public showroom.',250)
p('<b>Prepared:</b> 10 December 2026. Based on the checked local source and saved model; this is a handover guide, not a claim of authorship.')
p('<b>Model snapshot:</b> '+DATA['metadata']['version'])
p('<b>Verified during preparation:</b> four backend tests passed. The example valuation was computed from the saved artifact. Hosting remains pending Vercel access and hosted service configuration.')

section(1,'How to use this handbook','Repository source, README.md, REQUIREMENTS.md')
paras('''Start with sections 2-5 to understand the product and trace a prediction. Study sections 6-10 together for the machine-learning explanation. Sections 11-15 explain the application and security. Use sections 16-20 for running, deployment, demonstration and viva practice.

Every teammate should be able to explain the complete request flow and the difference between training and inference. Divide deeper study by area if helpful, but do not let any teammate know only their assigned screen. The examiner may ask anyone how a result was produced.''')
table(['Section','Topic'],[['2-3','Purpose, scope and architecture'],['4-5','User journey and input contract'],['6-7','Dataset, cleaning and leakage prevention'],['8-10','Features, training, metrics and inference'],['11-12','React, Next.js and the 3D scene'],['13-15','Authentication, MongoDB, REST and administration'],['16-17','Local operation and Vercel deployment'],['18-20','Verification, demo script, viva and limitations']],[65,410])
heading('The 30-second explanation')
paras('''AutoVal AI estimates historical Indian used-car asking prices from eight vehicle specifications. A trained scikit-learn regression pipeline runs in FastAPI. Next.js provides the showroom and private workspace; MongoDB stores accounts, saved cars, prediction history and model metadata. Express supplies public release information to a page that refreshes its cached data every 60 seconds. The 3D Ferrari is an illustration and does not determine the price.''')
heading('Evidence labels')
paras('''Numbers in this handbook come from the saved model bundle unless explicitly described as a conceptual example. Screenshots are existing repository captures, not new screenshots of a public deployment. Prior browser audits are documented in the repository; the fresh checks performed for this handbook are identified separately.''')

section(2,'What the project does','frontend/components/Valuation.tsx; backend/app/workspace.py')
paras('''The product combines a public automotive presentation with an authenticated vehicle valuation workspace. A visitor can explore the showroom and read the model explanation. An account holder can enter specifications, calculate a price estimate, save a vehicle, review prediction history and inspect model performance.

The learning task is supervised regression: the training examples contain both vehicle attributes and a numeric selling-price target. Regression predicts a continuous amount. This is neither classification into price categories nor a chatbot or large language model.

The target is the historical advertised selling price in Indian rupees (INR). It does not prove the final transaction price. The dataset is historical; the output should not be presented as a current Pakistani market valuation, a live dealer quote or a guaranteed sale price.''')
table(['User type','Capabilities'],[['Visitor','Showroom, model explanation, credits, release notes, register/sign in'],['Signed-in user','Predict; view own history; create, view, edit and delete own saved cars; view model metrics; edit own name'],['Administrator','User listing and access management; all-user prediction logs; reload or retrain model']],[105,370])
heading('Two important distinctions')
paras('''Prediction history is written automatically when a valuation succeeds. Saving a car to the garage is a separate operation and stores specifications and cosmetic paint. A saved car is not the same document as a historical prediction.

The displayed Ferrari 458 does not mean the model has Ferrari training coverage. Ferrari is not an accepted brand in the inference schema. Paint changes the preview and saved appearance; it is not a regression input.''')

section(3,'Architecture and responsibilities','frontend/next.config.ts; backend/app/main.py; express-service/src/index.mjs')
table(['Layer','Responsibility','Local address'],[['Browser / React','Forms, interaction, charts, session state, 3D rendering','User browser'],['Next.js','Page rendering; /api proxy; release-page caching','localhost:3000'],['FastAPI / Python','Validation, authentication, regression, database operations','127.0.0.1:8000'],['Express / Node','Public release-feed gateway','127.0.0.1:4001'],['MongoDB','Persistent application records','127.0.0.1:27017'],['Saved model','Fitted preprocessing, estimator, metadata, metrics','backend/artifacts/valuation.joblib']],[100,250,125])
heading('Two request paths')
paras('''Private workflow: Browser &rarr; Next.js /api/... rewrite &rarr; FastAPI &rarr; fitted model and MongoDB &rarr; JSON response &rarr; React display.

Release journal: Next.js server &rarr; Express /releases &rarr; FastAPI /public/releases &rarr; MongoDB model_versions. This returns public model metadata; it does not expose private prediction logs.''')
heading('Why multiple services?')
paras('''React handles interactive state; Next.js organizes routes and rendering. Python hosts the pandas/scikit-learn pipeline. FastAPI validates typed requests and exposes REST endpoints. MongoDB persists documents. Express demonstrates a separate Node service and provides the release feed used by ISR. This division also matches the academic integration requirements.

FastAPI startup creates a MongoDB client, initializes indexes, loads the trusted saved bundle and publishes model metadata/metrics into MongoDB. Prediction requests reuse that in-memory bundle; they do not retrain on each call. MongoDB availability and a valid artifact are required for startup.''')

section(4,'Trace one real valuation','frontend/lib/api.ts; Valuation.tsx; backend/app/workspace.py; pipeline/model.py')
table(['Field','Value'],[[k,v] for k,v in DATA['example']['specs'].items()],[160,315])
p('<b>Actual output from the saved bundle:</b> INR '+format(DATA['example']['prediction'],',.2f')+'. This is an inference-only check; it did not create a user prediction record.')
paras('''1. A React controlled form holds the eight specification values. Submitting sends JSON to /api/predict. The API helper adds the access token in the Authorization: Bearer header.

2. Next.js rewrites the request to FastAPI /predict. Authentication checks the token signature, audience and expiry, then loads the current active user from MongoDB.

3. Pydantic validates the input. The pipeline derives age = 2020 - 2015 = 5, applies the saved numerical and categorical transformations, then predicts a log-transformed price and converts it back to INR.

4. FastAPI stores user_id, submitted specifications, amount, currency, model version and timestamp in predictions. The response includes id, amount, currency, version and timestamp. The UI displays the amount rounded for presentation; the API retains two decimal places.

5. The history panel refreshes. Clicking Save vehicle separately posts name, specifications and paint to /vehicles. A different user cannot retrieve that saved vehicle because database lookups include the owner's user_id.''')

section(5,'Inputs, validation and exclusions','backend/pipeline/features.py; backend/app/schemas.py')
table(['Input','Contract / interpretation'],[['brand','Case-insensitive match to the configured 32-brand allowlist'],['year','Integer from 1983 to 2020; age uses a fixed 2020 reference'],['km_driven','Integer 0 to 500,000; total distance travelled'],['fuel','Petrol, Diesel, CNG or LPG'],['transmission','Manual or Automatic'],['owner','First Owner; Second Owner; Third Owner; Fourth & Above Owner; Test Drive Car'],['engine_cc','Integer 500 to 4,000; engine displacement'],['power_bhp','Finite numeric value 10 to 450; engine output']],[105,370])
paras('''The request schema forbids unknown fields, strips surrounding whitespace and rejects non-finite numeric values. Sending paint to /predict fails validation because it is not a model feature. Pydantic can coerce some compatible input values; the schema is not configured as universally strict-type validation.

The source CSV contains additional columns, including full model name, seller type, mileage, torque and seats. These are not used by the final model. Brand is derived from the full name; exact model and trim information is discarded. Two different car models can therefore share the same visible features.

The raw-data contract and the inference contract are different. Raw validation accepts wider historical records and missing measurement strings; inference requires all eight inputs with tighter bounds. Do not say that every original training row necessarily satisfied the deployed request schema.''')
heading('Why not accept a 2025 vehicle?')
paras('''The training data and reference year end at 2020. Accepting later years without changing the data and design would create negative vehicle ages and unsupported predictions. Supporting newer cars requires an updated dataset, revised validation, retraining and fresh evaluation.''')

section(6,'Dataset and cleaning, step by step','backend/pipeline/gather.py; clean.py; data/raw/cardekho-v4/NOTICE.md')
paras('''The source is Nehal Birla and collaborators' Vehicle dataset on Kaggle, version 4. The actual file is Car details v3.csv. The project keeps the unchanged CSV locally so training can run offline once dependencies are installed. If absent, the gather stage downloads the versioned archive.

A SHA-256 checksum must match the documented snapshot before any rows are used. This catches accidental file edits, changed line endings or a different dataset version. Pydantic then validates each raw listing and logs rejected CSV line numbers and offending fields.''')
table(['Stage','Rows / details'],[['Original snapshot','8,128'],['Rejected raw rows','6, all flagged for max_power'],['Validated rows','8,122'],['Duplicate rows removed','1,232'],['Cleaned rows','6,890'],['Missing engine / power after deduplication','205 / 206']],[240,235])
paras('''Cleaning normalizes whitespace and category capitalization, takes the first word of name as brand with special mappings for Land Rover and Ashok Leyland, and extracts numeric values from engine and max_power strings. Non-positive measurements become missing values. It retains the eight inputs plus selling_price and removes exact duplicates across those retained columns.

Missing measurements are not globally filled during cleaning. They remain missing until the fitted preprocessing pipeline supplies training medians. Rows with the same inputs but different prices remain in the dataset; the group-based split keeps those rows together.

The local NOTICE records Open Database License / Database Contents License attribution. Preserve that notice and source credits when sharing data. This handbook reports the repository's licensing notice; it is not an independent legal assessment.''')

section(7,'Splits and preventing data leakage','backend/pipeline/model.py: split/train; clean.py: trim_training_outliers')
paras('''Data leakage means information from the evaluation population influences model fitting or model selection. This can make reported results look better than future performance. The project separates groups of identical API-visible vehicle specifications before fitting learned transformations.''')
table(['Partition / stage','Count and purpose'],[['Cleaned population','6,890 rows'],['Outer development partition','5,530 rows for selection and final training'],['Outer test partition','1,360 untouched rows for final evaluation'],['Inner training after trimming','4,405 rows to fit each candidate'],['Inner validation','1,106 rows to compare candidates'],['Final development outliers removed','23 rows above 280,000 km'],['Final fitted training population','5,507 rows']],[240,235])
paras('''GroupShuffleSplit uses hashes of the eight feature columns. The outer split uses seed 42 and a 20% group test fraction; the inner split repeats the process within development data using seed 43. Because the fraction is applied to groups, the resulting row counts are not an exact 80/20 row split.

For training only, the code calculates Q1 and Q3 of km_driven and removes values above Q3 + 3 x (Q3 - Q1). Inner training has its own fitted cutoff; final development training has its own cutoff. No validation or test outliers are removed. Difficult held-out examples remain in the score.

Each candidate learns imputation, scaling and category encoding from its inner training rows. Selection uses validation MAE, never test MAE. The selected model is rebuilt and fitted on the cleaned, trimmed development partition; only then is the outer test set evaluated.''')
heading('Remaining evaluation limits')
paras('''This is a random group holdout, not a chronological or geographic validation. Group separation reduces exact-feature overlap; it does not prove all dependence between listings has disappeared. Repeated redesign based on this same test set would eventually weaken its independence.''')

section(8,'Feature engineering and preprocessing','backend/pipeline/features.py; model.py: build_estimator')
table(['Transformation','What it does and why'],[['Vehicle age','2020 minus year. A fixed reference keeps the same inputs stable across calendar years.'],['Median imputation','Replaces missing numeric values with medians learned from training.'],['StandardScaler','Subtracts training mean and divides by training scale for numeric features. Useful for Ridge; shared across candidates.'],['OneHotEncoder','Creates category indicator columns for brand, fuel, transmission and owner.'],['Target transform','Fits regression on log1p(price), then applies expm1 to return rupees.']],[125,350])
paras('''The numeric columns reaching the model are vehicle_age, km_driven, engine_cc and power_bhp. The categorical columns are brand, fuel, transmission and owner. Year is used to create age; raw year is not passed alongside age to the final regressor.

One-hot encoding represents a category with indicator columns instead of giving unrelated categories an arbitrary numeric ranking. handle_unknown="ignore" produces zero indicators for an unseen category at transformation time. The API still limits allowed inputs, so this is an encoder safeguard rather than unrestricted brand support.

The target transformation is y_log = ln(1 + price), with inverse price = exp(y_log) - 1. It compresses the large price range while preserving positive-price ordering. Candidate scores and reported errors are computed after converting predictions back to rupees. The back-transformed output is not automatically a statistically unbiased conditional mean; the code applies no bias correction.

A scikit-learn Pipeline stores the entire feature transform and regressor together. This is crucial: inference must use the fitted training statistics rather than calculating fresh medians or encodings from each incoming vehicle.''')
heading('Fit versus transform')
paras('''Fit learns state from training examples. Transform applies that saved state. Calling fit on the test data or separately fitting preprocessing for a prediction would invalidate the training-serving contract.''')

section(9,'How the model is trained and selected','backend/pipeline/model.py')
table(['Candidate','Inner validation MAE (INR)'],[[k,f'{v:,.2f}'] for k,v in DATA['metadata']['validation_mae'].items()],[300,175])
paras('''Ridge regression is a regularized linear baseline. alpha=1.0 penalizes large coefficients. It helps establish whether more flexible nonlinear models actually improve prediction.

Extra Trees averages many randomized decision trees. The configuration uses 96 estimators, minimum leaf size 2, two parallel jobs and random seed 42. Individual trees divide feature space into regions; averaging reduces instability.

Histogram gradient boosting builds an additive sequence of trees, using each step to improve the current loss. Numeric values are binned to make split finding efficient. It uses 200 boosting iterations, at most 23 leaves per tree, minimum 12 samples per leaf, no early stopping and seed 42. This candidate has the lowest inner validation MAE and becomes the final model.

The selected model is rebuilt and refitted on 5,507 rows. The test set is used once for final metrics. This is a three-candidate comparison with fixed hyperparameters, not exhaustive hyperparameter search or k-fold cross-validation. The small validation advantage over Extra Trees does not establish a statistically significant universal superiority.''')
heading('What training creates')
paras('''The bundle contains version, metadata, metrics including every evaluation point, the fitted estimator and a JSON input schema. Training writes a compressed temporary joblib file, reloads it to verify the version and atomically replaces valuation.joblib. This reduces the chance of leaving a partially written active file.

Training can be invoked with train-model.bat, python -m pipeline.model from backend, or an administrator retrain operation. It uses the stored CSV; ordinary user predictions and saved cars do not become new training examples automatically.''')

section(10,'Metrics, charts and inference limits','backend/pipeline/evaluate.py; frontend/components/Metrics.tsx')
table(['Held-out metric','Saved value','Interpretation'],[['R-squared',f"{DATA['metrics']['r2']:.6f}",'1 - SSE/SST, relative to predicting the holdout mean'],['MAE',f"INR {DATA['metrics']['mae']:,.2f}",'Average absolute prediction error'],['RMSE',f"INR {DATA['metrics']['rmse']:,.2f}",'Square root of average squared error'],['Evaluation population','1,360 listings','All outer holdout rows, including difficult cases']],[100,120,255])
paras('''For actual value y and prediction p: MAE = mean(abs(y - p)); RMSE = sqrt(mean((y - p)^2)); R-squared = 1 - sum((y - p)^2) / sum((y - mean(y))^2). R-squared can be negative for a model worse than that mean baseline.

R-squared 0.890696 is not an 89% classification accuracy, nor a promise that each estimate is within 11% of the true price. MAE summarizes average error over this holdout. It is not an individual confidence interval. RMSE being much larger than MAE indicates that large errors materially affect the squared-error measure.''')
heading('Reading the charts')
paras('''Actual versus predicted: points near the diagonal are close estimates. Above the diagonal means overprediction when actual is the horizontal axis and prediction is vertical. Residual plot: residual = actual - predicted, so positive residual means underprediction and negative residual means overprediction. The horizontal zero line represents no error.

The UI shows currency axes in lakh: one lakh equals 100,000 INR. R-squared and monetary errors have different units, so they are plotted separately. The model provides no calibrated uncertainty interval, subgroup fairness report or causal explanation of a particular prediction.''')
picture('metrics.png','Existing metrics-screen capture; numerical values above were independently read from the artifact.',170)

section(11,'React and Next.js concepts in this code','frontend/app; components; hooks/useResource.ts; lib/api.ts')
paras('''React components are functions that return UI. Props pass data down; callbacks pass requested changes upward. Valuation owns specification and paint state, then passes values to SpecsForm and Showroom. This is lifted state: related parts share one controlling source of truth.

Controlled inputs display values from React state and update that state through change handlers. Changing vehicle specifications clears an old estimate so it is not displayed as if it belongs to new inputs. Loading, error, empty and retry components handle asynchronous operations consistently. Stable record IDs provide list keys.''')
table(['Rendering strategy','Where it appears / meaning'],[['SSG','Public route shells generated at build time, including landing, about-model and credits.'],['CSR','Browser-side interactivity, login forms, private data fetching, 3D scene and charts.'],['ISR','model-updates sets revalidate=60 and fetches Express with a 60-second revalidation policy.'],['Server work','Release-page fetch and Next.js proxy configuration; server code is distinct from browser state.']],[100,375])
paras('''The 3D component is dynamically loaded with server rendering disabled because WebGL requires a browser. A static shell can still contain browser-rendered interactive islands. A static protected-page shell does not expose private data; FastAPI separately enforces authorization on every protected request.

The API helper uses /api paths, cache:no-store, JSON headers and a bearer token. If a protected request gets 401 it attempts a refresh and retries. A shared promise prevents overlapping refresh attempts within the same module instance. Failure clears local session state and informs the workspace.

ISR is cache revalidation, not a timer that pushes updates to every open browser at exactly 60 seconds. Requests and framework caching behavior determine when regenerated content becomes visible.''')

section(12,'How the 3D showroom works','components/Experience.tsx; three/Showroom.tsx; Car.tsx; ScrollTimeline.ts')
paras('''Three.js provides scene geometry, materials, lights and cameras. React Three Fiber expresses that scene through React components; Drei supplies helpers such as GLTF loading, an environment map and orbit controls. The project loads a local Ferrari GLB model, Draco decoder assets and an HDR environment.

The landing experience has six chapters. GSAP ScrollTrigger maps scroll position to normalized progress from 0 to 1. ScrollTimeline sends synchronous samples to the scene. Camera and target positions follow Catmull-Rom curves; field of view is interpolated between chapter values. Scrolling backward samples the same path in reverse.

The dashboard uses orbit controls so the user can drag to rotate and zoom within set limits. Reset restores the configured camera. Paint updates cloned body materials; changing an instance does not require changing the source model file. Material roughness, metalness, transparency and environmental lighting create the appearance of paint, glass and metal.

The canvas renders on demand while visible and stops rendering while out of view. Pixel ratio is limited for smaller or lower-resource devices. An IntersectionObserver delays activation until the scene approaches the viewport. Reduced-motion preference changes animation behavior; loading and WebGL failure states provide user feedback and still-image fallback.''')
heading('The rendering pipeline is separate from machine learning')
paras('''The backend never reads the rendered pixels to estimate value. It uses the typed numerical and categorical form fields. There is no computer-vision damage detector, image recognition model or 3D geometry feature in the regression pipeline.''')
picture('configurator-blue.png','Existing configurator screenshot: paint and camera are presentation features.',190)

section(13,'Authentication and authorization','backend/app/auth.py; security.py; frontend/lib/api.ts')
paras('''Registration validates name, email and password. Passwords need 10-128 characters with lowercase, uppercase and a digit. Email is lowercased and protected by a unique MongoDB index. The password is salted and hashed using Argon2; the plaintext password is not stored.

Login accepts an OAuth2 password-form request. After password verification and an active-account check, the API issues an HS256-signed JWT lasting 20 minutes. Claims include subject, role, issued-at, expiry and audience autoval. A JWT is signed, not encrypted: do not place secrets in its payload.

The access token lives in JavaScript module memory. Local storage contains only an autoval.session marker, not the token. A random opaque refresh token lives in an HttpOnly, SameSite=Strict cookie lasting seven days; only its SHA-256 digest is stored in MongoDB. On HTTPS-configured origins the cookie is also Secure.

Refresh consumes and deletes the old stored token, checks the current account and issues a new pair. Logout removes the refresh credential and cookie. A previously issued access JWT remains potentially usable until expiry, subject to current account checks; logout does not create an access-token blacklist.''')
heading('Authentication is not authorization')
paras('''Authentication identifies the caller. Authorization determines allowed actions. current() checks the signature, claims and active database account. admin() checks the current database role, so a stale role claim does not preserve removed privileges. Ownership filters separately protect one user's vehicles and history from another user.

Origin checks protect login, refresh and logout against unrecognized browser origins; CORS permits the configured frontend origin. Origin alone is not authentication and some non-browser requests have no Origin. Login throttling counts attempts per observed client address in five-minute windows, with MongoDB TTL cleanup. Reverse-proxy address handling must be verified in the deployed topology.''')

section(14,'Database and REST API map','backend/app/main.py; workspace.py; auth.py; admin.py')
table(['Collection','Contents'],[['users','Email, name, Argon2 hash, role, active status, creation time'],['predictions','User, input specs, amount, currency, model version, time'],['vehicles','User, name, specs, paint, timestamp'],['model_metrics / model_versions','Versioned evaluation points and training metadata'],['refresh_tokens / login_limits','Hashed refresh credentials and login counters with expiry'],['audit_logs','Administrative actor, action, target and time']],[175,300])
table(['HTTP route (FastAPI)','Meaning'],[['POST /register; POST /token','Create account; sign in'],['POST /refresh; POST /logout','Rotate session; revoke refresh session'],['GET /me; PUT /me','Read account; edit own profile name'],['POST /predict; GET /metrics','Create valuation; inspect evaluation'],['GET /history; GET /history/{id}','List own valuations; get one owned valuation'],['GET/POST /vehicles','List own saved cars; create one'],['GET/PUT/DELETE /vehicles/{id}','Read, replace editable fields, delete owned saved car'],['GET /health; GET /public/releases','Database/model health; public model metadata']],[220,255])
paras('''The browser prefixes these routes with /api. Path parameters identify a record; query parameters control pagination and, for history, exact brand filtering. Default page size is 15; limit is bounded between 1 and 100 and offset cannot be negative.

Useful status codes: 201 created, 204 successful no-content operation, 401 missing/invalid session, 403 forbidden role or origin, 404 missing or unowned record, 409 conflict, 422 validation failure, 429 login throttling and 503 database/service unavailable. Returning 404 for another user's record avoids confirming its existence.''')

section(15,'Administrator and model lifecycle','backend/app/admin.py; seed_admin.py; pipeline/model.py')
paras('''Public registration always creates a regular user. The separate seed_admin command provisions an administrator using ADMIN_EMAIL, ADMIN_PASSWORD and optional ADMIN_NAME environment variables. No default administrator password is built into this guide.

Administrators can list users, change a user's role/active status, remove another account, inspect all-user prediction logs and manage the model. The API blocks changing or deleting the acting administrator's own access through those routes. Account changes remove refresh sessions; account deletion also removes that user's saved vehicles and predictions.

Reload reads the existing trusted model artifact and publishes its metadata/metrics to MongoDB before making the bundle active in memory. Retrain runs the pipeline, creates a new artifact, reloads it and publishes it. Audit entries record these operations. The /admin/logs route is the all-user prediction log, not a route exposing every administrative audit record.''')
heading('Concurrency and deployment limits')
paras('''A nonblocking threading.Lock prevents simultaneous model operations within one FastAPI process, returning 409 for a conflict. This lock is not distributed across multiple workers or serverless instances. Atomic file replacement protects the on-disk artifact, but file promotion and database publication are not one cross-system transaction.

Existing prediction records retain their original model version and value after retraining. They are not recalculated automatically. Startup repopulates metrics and metadata for the loaded bundle using upserts. Current code does not implement a general artifact registry or one-click rollback to any historical version.

Joblib deserialization can execute code. Load only the project-owned artifact; it is not a safe format for accepting arbitrary uploaded models. Production model training is better run as a controlled offline job with durable versioned artifact storage than inside a short-lived request.''')

section(16,'Run, retrain and troubleshoot locally','README.md; scripts/services.py; batch entry points')
table(['Task','Command from D:\\AutoValAI'],[['First setup','setup.bat'],['Start services','start.bat'],['Stop recorded project processes','stop.bat'],['Retrain saved artifact','train-model.bat'],['Backend tests','cd backend, then .venv\\Scripts\\python.exe -m pytest pipeline tests -q'],['Frontend checks','cd frontend, then npm run lint and npm run typecheck'],['Production compilation','From frontend: npm run build; coordinate with any running server']],[150,325])
paras('''The README specifies Node.js 24 and Python 3.13. setup.bat installs dependencies, prepares a signing secret and obtains the local MongoDB binary when needed. start.bat invokes the project launcher: it checks MongoDB, FastAPI, Express and the frontend, reusing healthy services. If a Next.js production BUILD_ID exists it chooses production start; otherwise it starts development mode.

Open http://localhost:3000 for the site and http://127.0.0.1:8000/docs for API documentation. Runtime logs and recorded process IDs are under .runtime. Local database files are under .runtime/database. Do not delete that directory to fix a display error: it contains persistent local records.

If login or prediction fails, check /health, backend logs and MongoDB first. If only release notes fail, check http://127.0.0.1:4001/releases and its upstream. For 422 inspect exact field names and bounds. For 401 sign in again; for 403 inspect role and origin. If the model checksum fails, restore the original dataset rather than bypassing integrity checking.

Training outside the running API changes the saved file, not the already loaded model object. Use admin reload or restart FastAPI to activate it. Changing frontend source while using production start requires rebuilding; development mode watches source changes. Stop and rebuild deliberately so an active production process is not serving a partially replaced build.''')

section(17,'Vercel deployment and current readiness','frontend/vercel.json; .env.production.example; Vercel official documentation')
paras('''As checked during this handover, Vercel CLI is installed but logged out. No Vercel project link or public deployment was established. The local application is running; a localhost URL is not an internet deployment. Vercel access and reachable hosted services are still required.

The prepared frontend configuration selects Next.js, npm ci and npm run build. Use frontend as the Vercel project root. Set FASTAPI_URL and RELEASE_SERVICE_URL to real reachable HTTPS origins before building. Neither may point to localhost in the cloud. The release page fetches during prerendering, so an unavailable release service can also break the build.''')
table(['Location','Required configuration'],[['Vercel frontend','FASTAPI_URL; RELEASE_SERVICE_URL'],['Python host','MONGO_URI; MONGO_DB; JWT_SECRET (32+ random characters); FRONTEND_ORIGIN'],['Express host','FASTAPI_URL; PORT; externally reachable bind configuration'],['Hosted database','Persistent MongoDB deployment with appropriate network access']],[125,350])
paras('''A practical topology preserves the current design: Next.js on Vercel, FastAPI and Express on suitable service hosting, and a hosted MongoDB database. The current Express server explicitly binds 127.0.0.1; a public container host needs an appropriate bind address. Python hosting needs its dependencies, trusted artifact, startup command, reachable MongoDB and durable artifact strategy if administrative retraining remains enabled.

Vercel documents Python/FastAPI support, so Vercel is not categorically frontend-only. However, this project's local-file retraining, process lock and MongoDB dependency do not automatically become durable distributed services in serverless hosting. Moving all services there requires adaptation and testing; it has not been implemented here.

After signing in: link the frontend to the intended project, configure build/runtime variables, deploy, set the backend's FRONTEND_ORIGIN to the final HTTPS site origin, and verify registration, login, refresh, prediction, garage, metrics and release notes. Keep JWT and database secrets out of frontend bundles and NEXT_PUBLIC_ variables. Preview origins need deliberate configuration because the backend currently accepts one configured origin.''')
p('References: <link href="https://vercel.com/docs/cli/deploying-from-cli">Vercel CLI deployment</link>; <link href="https://vercel.com/docs/frameworks/backend/fastapi">FastAPI on Vercel</link>.')

section(18,'Verification and a teammate demo script','backend/pipeline/test_pipeline.py; backend/tests/test_api.py; docs/screenshots')
paras('''Fresh verification for this handbook: python -m pytest pipeline tests -q completed with 4 passed. It emitted one Starlette/httpx deprecation warning. The test suite uses a separate uniquely named local MongoDB database and removes it afterward. No production deployment has been tested.

Pipeline coverage checks source integrity, rejects an invalid raw record, confirms outer group separation, compares fitted imputation medians to training medians, recomputes saved held-out metrics, checks residuals and validates inference inputs. The API integration test covers registration, duplicates, bad passwords, authorization, prediction persistence, metrics, garage CRUD, cross-user isolation, admin reload, operation locking, refresh and logout.

These tests do not establish production scalability, comprehensive penetration testing or current-market accuracy. Earlier browser audits and screenshots are recorded in README/REQUIREMENTS; they are prior repository evidence, not fresh browser tests in this handover.''')
heading('Seven-minute demonstration')
paras('''Minute 1: explain the historical INR task and scroll through the showroom. State that the Ferrari is cosmetic. Minute 2: register or sign in using a dedicated demo account. Explain that private data is API-protected.

Minutes 3-4: enter the sample from section 4, calculate an estimate, explain the eight inputs, then save the car and open the garage/history. Change paint to show it is visual only. Demonstrate one safe edit of the demo record.

Minutes 5-6: open metrics, explain MAE/RMSE/R-squared and one residual point. Describe the grouped holdout and why test rows are untouched. Open the release journal and explain versioning and ISR.

Minute 7: show the source modules for gather, clean, features, model and evaluate. End with limitations and proposed improvements. If demonstrating administrator access, use reload rather than spending presentation time retraining. Each teammate should rehearse tracing one input from form to stored prediction without reading notes.''')

section(19,'Viva questions and precise answers','Cross-reference sections 2-18 and the named source files')
qa=[
('Where is the AI?','In the fitted scikit-learn regression pipeline loaded by FastAPI. The 3D scene is presentation code.'),
('Why regression?','The target is a continuous price. Classification predicts discrete labels and uses different evaluation concepts.'),
('Did you train on all 8,128 rows?','No. Validation, deduplication, grouped splitting and training-only outlier filtering leave 5,507 final fitted rows.'),
('Why split before fitting preprocessing?','To keep test information out of medians, scaling parameters, category vocabulary and model selection.'),
('Why group identical specifications?','The same inputs may appear with different advertised prices. Keeping them together reduces leakage across partitions.'),
('Why is age based on 2020?','It matches the historical snapshot and avoids changing predictions simply because the calendar year changed.'),
('Which model won and why?','Histogram gradient boosting had the lowest internal validation MAE; it was refitted before final holdout evaluation.'),
('Does 0.89 R-squared mean 89% accurate?','No. It compares squared error with a mean-price baseline; it is not per-car accuracy or a confidence guarantee.'),
('Does every valuation train the system?','No. Inference uses a saved model. Retraining separately uses the versioned CSV, not user prediction history.'),
('Why both JWT and a database lookup?','JWT verifies signed identity/expiry; the lookup enforces current role and active status.'),
('Is hiding the dashboard enough security?','No. FastAPI authentication, role dependencies and ownership filters enforce access even for direct API requests.'),
('Why is a different user given 404?','The query requires both record ID and owner ID, so an unowned record is not exposed.'),
('What is the purpose of Express?','It serves public model-release metadata used by the Next.js revalidated release page.'),
('Can paint change the estimate?','No. Paint is stored for presentation and is forbidden in the prediction request schema.'),
('Can the project run fully offline?','Once dependencies, source data and assets are installed, local training and services can use local files and MongoDB. Initial setup may need internet.'),
]
for q,a in qa:
    p('<b>'+q+'</b> '+a)

section(20,'Limitations, study checklist and code index','Repository snapshot reviewed on 10 December 2026')
paras('''Known modeling limits: historical India listings; asking prices rather than confirmed sales; no direct condition, accident history, service records, location, trim or present-day market inputs; bounded vehicle years and brands; one grouped holdout rather than repeated or temporal evaluation; no confidence interval or automatic drift detection.

Operational limits: single-process model-operation locking; no durable distributed retraining workflow; local services are not automatically cloud-accessible; production origin, proxy, database connectivity, backups and secret management need verification. Future work could add recent licensed data, temporal evaluation, exact model/trim features, subgroup error analysis, calibrated uncertainty and a versioned artifact deployment process.''')
table(['Read this file','Be able to explain'],[['backend/pipeline/gather.py; clean.py','Source validation, checksum, cleaning, duplicates, outliers'],['backend/pipeline/features.py; model.py; evaluate.py','Contract, transformations, grouped splits, selection, metrics'],['backend/app/security.py; auth.py','Password hashes, JWT, refresh rotation, role checks'],['backend/app/workspace.py; admin.py','Ownership CRUD, prediction logs, model publication'],['frontend/lib/api.ts; hooks/useResource.ts','Session retries, fetching, loading/error states'],['frontend/components/Valuation.tsx; Metrics.tsx','Form state, result display, charts'],['frontend/components/three; Experience.tsx','WebGL loading, scroll sampling, camera and paint'],['scripts/services.py; frontend/next.config.ts','Local service lifecycle and API rewrites']],[265,210])
paras('''Before presenting, each person should be able to draw the architecture, explain the eight inputs, describe all five training stages, calculate a simple residual, distinguish validation from test data, explain ownership checks and perform the demo. Fill in group names and roll numbers, retain dataset/asset/dependency credits, and complete instructor approval and repository submission requirements.

The repository acknowledges AI-assisted implementation. Present the project and your learning honestly; understanding the code is essential even if you did not originally write it. This handbook supports that understanding and does not replace studying the source.''')
p('Local reference documents: README.md, REQUIREMENTS.md, VIVA_GUIDE.md, ASSET_CREDITS.md, docs/reports/MODEL.md and backend/data/raw/cardekho-v4/NOTICE.md.')

doc=SimpleDocTemplate(str(OUT),pagesize=(595.28,841.89),rightMargin=50,leftMargin=50,topMargin=47,bottomMargin=60,title='AutoVal AI - Team Handbook',author='AutoVal AI project handover')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
print(OUT)
