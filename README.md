# smolComp

smolComp is a React single-page application with a FastAPI API and MongoDB storage. The API also supports Stripe payments and an optional object-storage integration.

For the step-by-step GitHub, MongoDB Atlas, Render, and Firebase Hosting setup, see [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md).

## Deployment readiness

The original frontend page files were absent from this copy, so the frontend has been reconstructed from the routes in `frontend/src/App.js`, `design_guidelines.json`, and the FastAPI endpoints. The reconstructed pages call the backend, but they are not a verified recovery of the original UI. The production frontend build has been verified; the complete checkout/authentication flow still needs testing against configured MongoDB and Stripe services.

The project also needs deployment-specific settings and external services: a MongoDB database and secure admin credentials. Stripe checkout is optional and stays disabled until a test API key is configured. Do not commit credentials or put backend secrets in frontend variables.

## Deploy from VS Code

The deployment setup uses GitHub as the source, Render for the FastAPI backend, MongoDB Atlas for the database, and Firebase Hosting for the React frontend. Firebase Hosting can serve the static frontend on its free Spark plan; the FastAPI backend remains on Render.

### 1. Review and publish the project to GitHub

1. Open the project folder in VS Code and inspect the reconstructed pages under `frontend/src/pages`.
2. Use **Source Control → Initialize Repository**, review the changes, and commit the project.
3. Publish the repository to GitHub. Check that no `.env` files, API keys, database passwords, or real credentials are included. The shared demo password documented in [DEMO_ACCOUNTS.md](./DEMO_ACCOUNTS.md) is intentionally public and must never be reused for a real account.

### 2. Create and configure MongoDB Atlas

1. Create a MongoDB Atlas cluster and database named `smolcomp` (or choose another name and update `DB_NAME`).
2. Create a database user with a strong password and copy the MongoDB connection string.
3. Configure Atlas Network Access for the backend host. Avoid opening database access to all IP addresses for a production deployment; use the host's supported static egress/networking option where possible.

### 3. Deploy the backend to Render

1. In Render, create a **Blueprint** from the GitHub repository and select the repository's `render.yaml`, or create a Web Service manually with the settings below.
2. For a manual service, set the root directory to `backend`, the build command to `pip install -r requirements.txt`, and the start command to `uvicorn server:app --host 0.0.0.0 --port $PORT`.
3. In the Render service's environment settings, provide the variables prompted by `render.yaml`. For the initial `CORS_ORIGINS` value, use `http://localhost:3000`; replace it with the deployed frontend's exact HTTPS origin after Firebase Hosting is ready.
   - `MONGO_URL`: the Atlas connection URI
   - `DB_NAME`: `smolcomp`
   - `JWT_SECRET`: a newly generated, long random secret
   - `STRIPE_API_KEY`: optional; add a Stripe **test** secret key to enable checkout
   - `STRIPE_WEBHOOK_SECRET`: optional; add the endpoint signing secret to enable verified webhook events
   - `ADMIN_EMAIL` and `ADMIN_PASSWORD`: set a real admin login and a unique strong password
   - `CORS_ORIGINS`: set this after deploying the frontend, to its exact HTTPS origin (for example `https://your-project-id.web.app`)
4. Wait for the service to become healthy. The API health check is `https://<your-render-service>.onrender.com/api/`; interactive API documentation is at `/docs`.

The backend reads environment settings at startup. Without `STRIPE_API_KEY`, checkout is disabled while the rest of the API can run; payment verification via webhooks also requires `STRIPE_WEBHOOK_SECRET`. `EMERGENT_LLM_KEY` is optional and is only needed for the configured object-storage integration; add it privately in Render if required. Without it, storage-dependent upload features may not work.

A fresh database is seeded automatically when the backend starts: the bundled catalog, the completed fictional Dharwad exhibition, five limited blind-box series (five pieces each, one secret), sample reviews and gallery posts, and 14 approved demo artist/collector accounts. Their shared demo-only password, login IDs, and starting credits are documented in [DEMO_ACCOUNTS.md](./DEMO_ACCOUNTS.md). You can also use **Set up sample seasons & artists** in the curator studio to safely restore missing sample content; it does not rotate passwords or replenish spent credits.

All demo email addresses use reserved `example.com` addresses and are login identifiers only; no mailboxes are created and no email is sent. Demo customer accounts receive sandbox credits with no cash value. Demo checkout can spend those credits without contacting Stripe or affecting real inventory. Previous-exhibition demo purchases power the customer recommendations. The Dharwad packaging concepts include recycled materials and two QR links (maker/series and fictional packaging illustrator); sample reviews use a 1–10 flower rating. Sample people, posts, reviews, art, and production details are fictional.

Curators can create an exhibition as live, upcoming, or draft, then copy its public URL. Taking a live exhibition offline changes its status to draft and makes its public link unavailable; publishing it again restores access. Exhibition, review, and post changes are stored in MongoDB, and open gallery pages refresh every 10 seconds so other devices using the same deployment pick up changes quickly. To use the link across devices, deploy the frontend and API to public/shared hosts (as in the steps below); a `localhost` link is only reachable on that computer.

#### If admin access or demo credentials are missing

The 14 public demo accounts are provisioned automatically when the backend can connect to MongoDB. See [DEMO_ACCOUNTS.md](./DEMO_ACCOUNTS.md) for all sample IDs, the shared password, and initial credit balances. Artists are approved so every sample artist can sign in. The admin setup action can restore catalog content without rotating demo passwords.

If you cannot sign in as admin and control the Render backend, set `ADMIN_EMAIL` to a new, unique admin email and `ADMIN_PASSWORD` to a new strong password in the Render service's private environment settings, then restart/redeploy the backend. On startup, the API creates that admin account if the email is not already in the database. It deliberately does not reset an existing account's password when the same email is configured. Sign in with the new admin account, open the admin studio, and generate the demo accounts. If you do not have Render access, ask the person who manages the backend to perform this step; Firebase Hosting access alone cannot create admin users or demo accounts.

The demo password is intentionally public and is not suitable for real accounts. Collector credit balances are persistent shared demo balances, so test purchases can change them across devices. A curator can use the setup action to restore missing sample catalog content, but it does not reset spent credits.

Deploy code changes before trying these flows on the hosted site: push the repository changes to GitHub, let Render deploy the latest backend, then build and deploy `frontend/build` to Firebase Hosting using the steps below. Opening the public site does not update it from the local workspace. Use a separate private/incognito browser profile for each demo role when testing, so auth cookies do not replace each other.

For local development, configure `backend/.env` with a MongoDB database and start the backend. Its startup routine loads the bundled catalog and shared demo accounts automatically. You can also run the catalog seed directly from the backend directory:

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
py seed.py
```

The API creates the full administrator account from private `ADMIN_EMAIL` and `ADMIN_PASSWORD` settings only when no account with that email exists. A separate shared demo curator account can manage exhibition and gallery content but cannot manage users or artist submissions; see [DEMO_ACCOUNTS.md](./DEMO_ACCOUNTS.md). Never publish the private admin credentials.

The gallery includes an approved-artists directory and a browser-local shopping basket. Basket contents are not an order: checkout remains unavailable until Stripe is configured, and no payment is taken by the demo.

The admin studio lists all accounts returned by the API, supports artist approval and artist-submission review, manages seasons, collections, artwork, blind boxes, and polls, and publishes newsletters. Signed-in customers and artists can publish, edit, and remove their own gallery posts, review and rate series, and comment on published posts. Approved artists have linked profile pages from the artist directory and exhibitions. The curator studio refreshes automatically every 15 seconds and can also be refreshed manually.

### 4. Deploy the frontend to Firebase Hosting

1. Create a Firebase project in the Firebase console and keep it on the **Spark (no-cost)** plan. Do not enable billing or select the Blaze plan.
2. Install and sign in to the Firebase CLI from the repository root:

   ```powershell
   npm install -g firebase-tools
   firebase login
   firebase use --add
   ```

   Select the project you created and use the `default` alias. The root `firebase.json` is already configured to publish `frontend/build` and route client-side paths to `index.html`.
3. Set the frontend's API origin and build it:

   ```powershell
   $env:REACT_APP_API_URL = "https://<your-render-service>.onrender.com"
   corepack yarn --cwd frontend install --frozen-lockfile
   corepack yarn --cwd frontend build
   ```

   Replace the placeholder with the exact API origin shown in the Render dashboard. Do not append `/api`.
4. Publish the frontend:

   ```powershell
   firebase deploy --only hosting
   ```

5. Copy the deployed `https://<project-id>.web.app` origin into Render's `CORS_ORIGINS` setting, then redeploy/restart the backend.

The backend uses secure, cross-origin auth cookies. For production, test sign-in in the browsers you plan to support; privacy settings may block cross-site cookies when the frontend and API use their default Firebase and Render domains. A custom frontend/API domain pair under the same registrable domain (for example `app.example.com` and `api.example.com`) is the more reliable production setup.

### 5. Verify the deployment

- Open the frontend and check that its main pages load, including a direct refresh on a nested route.
- Open the API health check and `/docs`.
- Check Render logs for startup/database errors.
- Test authentication and checkout with non-production test accounts and Stripe test mode.
- Before going live, replace the Stripe test key with the live key in Render only, configure the corresponding Stripe webhook, and verify the payment flow end to end.

## Local backend setup (Windows PowerShell)

The backend loads `backend/.env`; start the commands from the backend directory:

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env with your local MongoDB and development credentials.
uvicorn server:app --reload --host 127.0.0.1 --port 8000
```

The sample environment file is a template, not usable credentials. Keep your real `.env` file private.

For the frontend, open a second VS Code terminal:

```powershell
cd frontend
Copy-Item .env.example .env.local
corepack yarn install --frozen-lockfile
corepack yarn start
```

The local API URL defaults to `http://localhost:8000`. Configure the real hosted backend origin as `REACT_APP_API_URL` before building the frontend for Firebase Hosting.

## Deployment files

- `render.yaml` defines the Render FastAPI service and the environment variables that must be supplied privately.
- `firebase.json` configures Firebase Hosting to publish the frontend build and support client-side routing.
- `frontend/vercel.json` is retained for optional Vercel deployments.
- `frontend/.env.example` documents the frontend's local API URL.
- `backend/.env.example` documents the backend's local environment variables.
