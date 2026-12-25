# GCP Free Tier Deployment Guide — Upnishad.ai

This guide deploys **Upnishad.ai** using the hardened **Google Cloud Free Tier** architecture:
- **Firebase Hosting**: Static frontend + pre-rendered SEO verse pages (`/verses/*.html`) + `/api/**` rewrite to Cloud Run.
- **Cloud Run**: Slim `<150 MB` Python 3.12 container (`512Mi`, `1 vCPU`, `min-instances=0`, `max-instances=2`, `concurrency=80`).
- **Firestore (`us-central1`)**: 1-read `users/{uid}` profiles + exact-hash L1/L2 answer cache (well within 50k reads/day, 20k writes/day free quota).
- **Firebase Auth (Google Sign-In)**: Free up to 50,000 MAU.
- **GitHub Actions**: Free CI builds pushing to Artifact Registry with `keep-count=1` cleanup policy (stays inside **0.5 GB** Artifact Registry free cap).

---

## 1. Important Free-Tier & Billing Guardrails

1. **Billing Account Required**: Cloud Run, Artifact Registry, Cloud Scheduler, and Firebase Blaze require an active billing account.
2. **Region Trade-Off**:
   - `us-central1`: Strict Always Free calculation basis + colocated with `us-central1` Firestore (zero cross-region egress).
   - `asia-south1` (Mumbai): ~180–220 ms faster RTT for India users; compute overage at early traffic (~50k reqs/mo) is pennies/month.
3. **Hard Cost Controls (Do Not Rely on Email Budget Alerts Alone)**:
   - Cloud Run `--max-instances=2` bounds compute concurrency.
   - `DAILY_GLOBAL_LLM_CAP=1500` enforces an in-app daily LLM circuit breaker (auto-degrades to deterministic SQLite corpus search).
   - **Privacy (India DPDP Act 2023)**: Use Gemini API Free Tier for private dev/testing only; switch to Paid Tier `gemini-3.5-flash-lite` (zero-training SLA, ~\$1.50 per 1,000 sessions) before opening to the public.

---

## 2. One-Time GCP & Firebase Setup

```bash
export PROJECT_ID="your-gcp-project-id"
export REGION="us-central1"

gcloud config set project "$PROJECT_ID"
gcloud services enable run.googleapis.com artifactregistry.googleapis.com firestore.googleapis.com secretmanager.googleapis.com

# 1. Artifact Registry + Mandatory Cleanup Policy (keep-count=1 to stay under 0.5 GB free tier!)
gcloud artifacts repositories create upnishad --repository-format=docker --location="$REGION"
cat << 'EOF' > /tmp/cleanup-policy.json
[
  {"name": "delete-untagged", "action": {"type": "Delete"}, "condition": {"tagState": "untagged"}},
  {"name": "keep-latest-one", "action": {"type": "Keep"}, "mostRecentVersions": {"keepCount": 1}}
]
EOF
gcloud artifacts repositories set-cleanup-policies upnishad --location="$REGION" --policy=/tmp/cleanup-policy.json

# 2. Firestore Native Mode (colocated in same region as Cloud Run!)
gcloud firestore databases create --location="$REGION" --type=firestore-native

# 3. Store Gemini API key in Secret Manager (<=6 secrets free)
printf "%s" "YOUR_GEMINI_API_KEY" | gcloud secrets create gemini-api-key --data-file=-

# 4. Grant Cloud Run runtime service account access to Firestore & Secret Manager
PROJECT_NUMBER=$(gcloud projects describe "$PROJECT_ID" --format="value(projectNumber)")
RUNTIME_SA="${PROJECT_NUMBER}-compute@developer.gserviceaccount.com"
gcloud projects add-iam-policy-binding "$PROJECT_ID" --member="serviceAccount:${RUNTIME_SA}" --role="roles/datastore.user"
gcloud secrets add-iam-policy-binding gemini-api-key --member="serviceAccount:${RUNTIME_SA}" --role="roles/secretmanager.secretAccessor"
```

---

## 3. Deploy Cloud Run Service

```bash
IMAGE="${REGION}-docker.pkg.dev/${PROJECT_ID}/upnishad/app:v2"
docker build -t "$IMAGE" .
docker push "$IMAGE"

gcloud run deploy upnishad-ai \
  --image "$IMAGE" \
  --region "$REGION" \
  --platform managed \
  --allow-unauthenticated \
  --memory 256Mi \
  --cpu 1 \
  --min-instances 0 \
  --max-instances 2 \
  --concurrency 80 \
  --set-secrets="GEMINI_API_KEY=gemini-api-key:latest" \
  --set-env-vars="MODEL_FAST=gemini-3.5-flash-lite,MODEL_DEEP=gemini-3.5-flash-lite,USE_FIRESTORE=true,FIREBASE_PROJECT_ID=${PROJECT_ID},FIREBASE_WEB_API_KEY=YOUR_WEB_API_KEY,ALLOWED_ORIGINS=https://${PROJECT_ID}.web.app"
```
> **Note**: Verified live container RAM usage is ~39 MiB, so `--memory 256Mi` runs with >6× headroom while doubling your Cloud Run Always Free GiB-seconds runway. If you deploy to `asia-south1`, update `"region"` in `firebase.json` to match.

---

## 4. Deploy Static Frontend + SEO Verse Pages to Firebase Hosting

```bash
python scripts/build_corpus.py
python scripts/generate_seo_pages.py --limit 0   # Generate all ~692 SEO verse pages
firebase deploy --only hosting --project "$PROJECT_ID"
```

In the Firebase Console → **Authentication → Sign-in method**, enable **Google** provider and add your custom domain / `.web.app` domain to Authorized Domains.

---

## 5. Optional: Secure Daily Digest via Cloud Scheduler (OIDC Auth)

Because Cloud Run allows unauthenticated web traffic, `/api/trigger-daily-story` verifies Google OIDC JWTs inside FastAPI (`SCHEDULER_SERVICE_ACCOUNT` + `SCHEDULER_AUDIENCE`).

```bash
gcloud scheduler jobs create http daily-vedanta-digest \
  --location="$REGION" \
  --schedule="0 6 * * *" \
  --time-zone="Asia/Kolkata" \
  --uri="https://YOUR-CLOUD-RUN-URL/api/trigger-daily-story" \
  --http-method=POST \
  --oidc-service-account-email="scheduler-sa@${PROJECT_ID}.iam.gserviceaccount.com"
```
