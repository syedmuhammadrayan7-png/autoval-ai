# Viva guide

Explain a complete valuation by following the request from the controlled React form through the API proxy, OAuth dependency, fitted pipeline and MongoDB prediction insert.

- React functional components use props and lifted specification state. useResource fetches data with loading, error and retry handling.
- Next.js statically renders public shells. Protected data loads in the browser. The release page revalidates every 60 seconds through Express.
- FastAPI validates Pydantic inputs and injects authentication dependencies. REST methods implement collection CRUD.
- MongoDB stores users, vehicles, prediction logs, model metrics, releases and refresh sessions. Unique email indexes prevent duplicate registration.
- OAuth2PasswordRequestForm implements the required password flow. JWTs contain identity, role and expiry. Argon2 salts and hashes passwords.
- RBAC checks the current account role. Ownership filters protect vehicle and history records.
- Gathering validates real source rows. Cleaning normalizes units, removes duplicates and filters training outliers.
- Feature engineering derives age, scales numerical inputs and one-hot encodes categories. Fit occurs on training data.
- Regression candidates compete using validation MAE. The test set stays isolated by specification groups.
- R² measures explained variance. MAE is average absolute price error. RMSE emphasizes larger errors.
- Three.js renders geometry and physically based materials. React Three Fiber connects React state to the scene.
- GSAP ScrollTrigger converts document scroll into normalized progress. Camera paths interpolate that progress in either direction.
- Express exposes public release data while private metrics remain in FastAPI.
- Review pipeline/model.py and tests before the viva. Explain limitations of historical asking prices and omitted condition information.
