# smolComp deployment guide

This guide deploys the React site to Firebase Hosting, the FastAPI API to Render, and the shared database to MongoDB Atlas. Visitors use the same public site and database from any device. Do not use the demo setup for real customer data or payments.

## What you'll need

- The GitHub repository: `gaayatri007/smolComp`
- Accounts for Firebase, Render, and MongoDB Atlas
- A private admin email and strong password
- A long random value for `JWT_SECRET`

Demo sample IDs and their shared password are in [DEMO_ACCOUNTS.md](./DEMO_ACCOUNTS.md). The shared demo curator can manage exhibitions and gallery letters only. Your separate full admin account is private and created from Render's `ADMIN_EMAIL` and `ADMIN_PASSWORD`.

## 1. Push the latest code to GitHub

In VS Code, review the Source Control changes, commit the intended files, and push them to the repository's deployment branch. Check that no `.env`, MongoDB URI, admin password, Stripe secret, or other private credential is included. `backend/.env.example` contains placeholders only.

Render can then deploy the backend from GitHub. Firebase Hosting is deployed separately from the local build in step 4.

## 2. Create the shared MongoDB Atlas database

1. In MongoDB Atlas, create a project and cluster.
2. Under **Database Access**, create a database user with a strong, unique password. This is not a smolComp login.
3. Under **Network Access**, allow connections from the Render service's outbound IP addresses when available. For a temporary public demo only, `0.0.0.0/0` can be used if Render's egress addresses cannot be allow-listed; protect the database with a strong user password and do not use that setting for production.
4. Copy the cluster connection string and replace the username, password, and database name. URL-encode special characters in the password. It should look like:

   ```text
   mongodb+srv://<db-user>:<encoded-password>@<cluster-host>/smolcomp?retryWrites=true&w=majority
   ```

The browser never connects directly to Atlas. Only the Render API uses this connection.

## 3. Deploy the API to Render

1. In Render, choose **New → Blueprint** and connect the GitHub repository. Select the repository's `render.yaml`. The service is named `smolcomp-api`.
2. In the new service's environment settings, provide:

   | Key | Value |
   | --- | --- |
   | `MONGO_URL` | The Atlas connection string from step 2 |
   | `DB_NAME` | `smolcomp` |
   | `JWT_SECRET` | A newly generated, long random secret |
   | `ADMIN_EMAIL` | Your private curator login email |
   | `ADMIN_PASSWORD` | A unique, strong curator password |
   | `CORS_ORIGINS` | `http://localhost:3000` for local development; replace after Firebase is live |
   | `STRIPE_API_KEY` | Optional; a Stripe test secret key if enabling INR checkout |
   | `STRIPE_WEBHOOK_SECRET` | Optional; required only when configuring Stripe webhooks |

   Set secrets in Render's environment UI. Do not put them in GitHub or in frontend variables.
3. Wait for the service to finish deploying. The Render dashboard gives its API origin, such as `https://<service-name>.onrender.com`. Verify `https://<service-name>.onrender.com/api/` returns the API health response.
4. The first successful startup connects to MongoDB and seeds the sample exhibitions, fictional community posts, demo accounts, and catalog. It creates the admin account from the private environment values if that email is not already registered. Changing those values later does not reset an existing admin account's password.

The API uses cookie-based authentication with secure cross-origin cookies. Render's free service may also sleep when idle; the first request after a sleep can take longer. Browser privacy settings can block cookies between Firebase and Render. For reliable production sign-in, use custom Firebase and API subdomains under the same registered domain.

## 4. Build and deploy the frontend to Firebase

1. Create a Firebase project and enable **Hosting**. Firebase Hosting can serve the frontend on the Spark plan.
2. In a VS Code PowerShell terminal from the repository root, install/sign in to the Firebase CLI and select the project:

   ```powershell
   npm install -g firebase-tools
   firebase login
   firebase use --add
   ```

   Choose the project you created and the `default` alias. The repository's `firebase.json` publishes `frontend/build` and supports direct links to exhibition routes.
3. Build the frontend with the exact Render API origin from step 3. Do not add `/api` to the URL:

   ```powershell
   $env:REACT_APP_API_URL = "https://<your-render-service>.onrender.com"
   Set-Location frontend
   corepack yarn install --frozen-lockfile
   corepack yarn build
   Set-Location ..
   firebase deploy --only hosting
   ```

   `REACT_APP_API_URL` is embedded at build time. If it is missing, the frontend defaults to `http://localhost:8000`, which will not work for visitors.
4. Copy the Firebase HTTPS origin, for example `https://<project-id>.web.app`, into Render's `CORS_ORIGINS`. Use only the origin (no path or trailing slash), save the setting, and redeploy/restart the API.

## 5. Verify the shared demo

1. Open the Firebase URL on a second device or a private browser window. Refresh a direct link such as `/exhibition/dharwad-season`.
2. Open `/demo-accounts.html` or use [DEMO_ACCOUNTS.md](./DEMO_ACCOUNTS.md) for all sample IDs, the password, and initial customer credits.
3. Sign in with a collector and an artist account. Open the curator studio with the shared demo curator credentials, then verify the private admin account separately if needed.
4. Create an exhibition, publish it, and verify it from a second device. Take it offline and confirm the same public link is no longer available.
5. Check Render logs if API requests fail. Confirm `REACT_APP_API_URL` points to the Render API, `CORS_ORIGINS` matches the Firebase origin exactly, and MongoDB Atlas allows the Render service's connection.

Exhibitions and posts are shared through MongoDB; open pages poll for changes periodically. Demo credits are shared sandbox balances with no cash value. Sample people, artwork, reviews, and posts are fictional. Stripe checkout is optional and should remain in test mode for demonstrations; sample prices are INR.

## Redeploy after a code change

Push backend changes to GitHub and let Render finish deploying. Then rebuild the frontend with `REACT_APP_API_URL` set and run `firebase deploy --only hosting`. Updating GitHub alone does not publish the Firebase frontend, and a Firebase deployment alone does not update the Render API.
