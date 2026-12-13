# QuickLink deployment

Verified on 13 December 2026. Initial backend source: `67ea4d8e990c14f748b13cd6a52aa2411805760b`.

## Addresses

- Website: https://url-shortener-vamsi313.vercel.app
- Backend: https://url-shortener-vamsi313.onrender.com
- Health: https://url-shortener-vamsi313.onrender.com/health
- GitHub: https://github.com/vamsi313/url-shortner-project
- Vercel: https://vercel.com/vamsi313s-projects/url-shortener-vamsi313
- Render: https://dashboard.render.com/web/srv-dcfb4rt6e07s73c63tt0
- Initial Render deployment: https://dashboard.render.com/web/srv-dcfb4rt6e07s73c63tt0/deploys/dep-dcfb4s56e07s73c63ur0
- Initial Vercel deployment: https://vercel.com/vamsi313s-projects/url-shortener-vamsi313/AMeinxdRa5nynNmAhXgySgGdYwQ8
- Shared PostgreSQL dashboard: https://dashboard.render.com/d/dpg-dcf1shnf3r2c73feofr0-a

## Vercel frontend

Git-connected `main`, root `frontend`, Vite framework, `npm run build`, output `dist`.
Set `VITE_API_URL=https://url-shortener-vamsi313.onrender.com/api` before building. This is a public browser setting. The site has one page; generated short paths belong to Render.

## Render backend

Git-connected `main`, Docker runtime, repository-root `./Dockerfile`, Oregon region, free 512 MB compute, health path `/health`. Docker builds the Java 17 JAR and runs it as a non-root account with the `prod` profile.

Private environment settings: `DB_URL`, `DB_USERNAME`, `DB_PASSWORD`, `FRONTEND_URL`, `PUBLIC_BASE_URL`. Use the exact Vercel origin for FRONTEND_URL and the Render origin without /api for PUBLIC_BASE_URL. Actual credentials are not included in this guide or repository.

## PostgreSQL

The existing Render PostgreSQL server is reused. Citizen Connect uses `citizen_connect`, CampusFind uses `public`, and this application uses `url_shortener`. These are separate namespaces on shared infrastructure, not independent security accounts.

The database dashboard displayed **12 January 2027** as its expiry on 13 December 2026. Recheck the dashboard and arrange a backup/migration or suitable database plan before expiry. No paid plan was selected. An application without link expiry can still lose availability if its database expires.

Local data was preserved in the separate `urlshortener` database on localhost:5433. Local frontend: 5190; local backend: 8082. No Redis process is needed.

## Verification

- 26 backend JUnit invocations, zero failures/errors.
- 26 running local HTTP/PostgreSQL checks, including preservation of both original local mappings.
- 22 HTTPS workflow/status/CORS checks against Render.
- Frontend production build; no reported production npm vulnerabilities at verification time.
- Live Vercel submission, clipboard equality and navigation through the generated Render short link to GitHub.

See `deployment-verification.json` for the non-secret result summary. The local workflow script removes only its own exact synthetic row. Public synthetic test links and the public repository demo link are retained.

## Repeat checks

```powershell
mvn -f backend/pom.xml test
python tests/verify_workflow.py --local-db
python tests/verify_workflow.py --base https://url-shortener-vamsi313.onrender.com --origin https://url-shortener-vamsi313.vercel.app
```

Install the optional Python verification dependencies from `tests/requirements.txt`. From `frontend`, run `npm ci` and `npm run build`.

The frontend performs bounded health GET retries before sending a create POST once. It is not a background keep-alive. A sleeping Render service may delay both API creation and direct redirects.

QuickLink frontend branding commit: `ea4858ceccae12bedbb9635ab69e53fc93ce8e41`. Existing service domains and generated-link addresses were preserved.
