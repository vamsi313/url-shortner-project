# QuickLink deployment

Initial deployment verified on 13 December 2026. Initial backend source: `67ea4d8e990c14f748b13cd6a52aa2411805760b`.

## Addresses

- Website: https://url-shortener-vamsi313.vercel.app
- Backend: https://url-shortener-vamsi313.onrender.com
- Health: https://url-shortener-vamsi313.onrender.com/health
- GitHub: https://github.com/vamsi313/url-shortner-project
- Vercel: https://vercel.com/vamsi313s-projects/url-shortener-vamsi313
- Render: https://dashboard.render.com/web/srv-dcfb4rt6e07s73c63tt0
- Initial Render deployment: https://dashboard.render.com/web/srv-dcfb4rt6e07s73c63tt0/deploys/dep-dcfb4s56e07s73c63ur0
- Initial Vercel deployment: https://vercel.com/vamsi313s-projects/url-shortener-vamsi313/AMeinxdRa5nynNmAhXgySgGdYwQ8
- Database dashboard: [Neon production database](https://console.neon.tech/app/projects/calm-queen-68543233/branches/br-floral-rain-bfzemmfr)

## Vercel frontend

Git-connected `main`, root `frontend`, Vite framework, `npm run build`, output `dist`.
Set `VITE_API_URL=https://url-shortener-vamsi313.onrender.com/api` before building. This is a public browser setting. The site has one page; generated short paths belong to Render.

## Render backend

`quicklink-api` runs from GitHub `main` using the Docker runtime, repository-root `./Dockerfile`, Oregon region, free 512 MB compute, health path `/health`. Docker builds the Java 17 JAR and runs it as a non-root account with the `prod` profile.

Private environment settings: `DB_URL`, `DB_USERNAME`, `DB_PASSWORD`, `FRONTEND_URL`, `PUBLIC_BASE_URL`. Use the exact Vercel origin for FRONTEND_URL and the Render origin without /api for PUBLIC_BASE_URL. Actual credentials are not included in this guide or repository.

## PostgreSQL

QuickLink stores its links in `url_shortener.urls` in the shared Neon database `portfolio_apps`. ReFind uses `public`, and Voice2Gov uses `citizen_connect`.

Set `DB_URL` in Render to `jdbc:postgresql://NEON_HOST/portfolio_apps?sslmode=verify-full&sslfactory=org.postgresql.ssl.DefaultJavaSSLFactory` using the direct Neon hostname. Store the database username and password in their separate Render settings. Existing links continue using the original short-link host.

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
