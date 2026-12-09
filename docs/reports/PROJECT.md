# Implementation report

AutoVal AI addresses historical vehicle resale-price estimation. The application couples a cinematic public showroom to a private regression workspace.

## Pipeline

```mermaid
flowchart LR
 Gather[Versioned CSV and Pydantic validation] --> Clean[Normalize and deduplicate]
 Clean --> Split[Group train/test partition]
 Split --> Features[Training-fitted imputation, age, encoding and scaling]
 Features --> Compare[Validation MAE model selection]
 Compare --> Refit[Refit selected regression]
 Refit --> Evaluate[Untouched holdout metrics]
 Evaluate --> Artifact[Atomic joblib artifact]
 Artifact --> API[FastAPI inference and MongoDB logs]
```

The five modules under backend/pipeline implement these stages. Versioned raw data and source checksums support reproducibility. The report MODEL.md records candidate comparisons and exact counts.

## Application behavior

The static public landing page contains one persistent WebGL scene with six scroll-controlled camera chapters. A licensed detailed car and HDR lighting are stored locally. The dashboard permits orbit, zoom, reset and cosmetic paint changes. Controlled specifications flow to the protected prediction endpoint.

The reusable Workspace component gates protected pages, while server dependencies enforce authentication and ownership. MongoDB indexes support uniqueness and user-scoped record retrieval. Express returns public model release metadata to the Next.js ISR route.

## Evidence

Production compilation includes TypeScript and reports the landing and documentation as static routes and model-updates with a one-minute interval. Four pytest tests pass. Chrome exercised registration, prediction, saving, history and metrics with no page errors. Actual screenshots accompany the repository.

## Academic responsibility

OpenAI Codex assisted implementation and verification. The group must study the source and explain its choices independently during the viva. Instructor approval, group identities and repository submission remain pending.
