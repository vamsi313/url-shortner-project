# QuickLink

A small full-stack application that turns long web addresses into short, shareable links. Open a short link and your browser is redirected to the original website.

## Live project

- [Open the website](https://url-shortener-vamsi313.vercel.app)
- [Backend health](https://url-shortener-vamsi313.onrender.com/health)
- [Example short link to this repository](https://url-shortener-vamsi313.onrender.com/oFFoGr)

## How it works

1. Paste a complete HTTP or HTTPS URL into the React form.
2. Spring Boot validates it and generates a random six-character code.
3. PostgreSQL saves the original address and its unique code.
4. The application displays a link you can open or copy.
5. Opening the link returns an HTTP 302 redirect to the saved address.

## Tech stack

- **Frontend:** React, JavaScript, Vite, Fetch API, plain CSS.
- **Backend:** Java 17, Spring Boot, Spring Web, Bean Validation, Spring Data JPA.
- **Database:** PostgreSQL, hosted on Neon in production.
- **Structure:** Controller -> Service -> Repository -> Database, using `@Autowired` fields.

## Main parts

| Part | Responsibility |
| --- | --- |
| `App`, `UrlForm`, `ShortUrlResult` | Form state, submission, result display and copying |
| `api.js` | Backend connection, bounded wake-up checks and the POST request |
| `UrlController` | Create-link API, 302 redirect and health endpoint |
| `UrlShortenerService` | URL validation, code generation and collision handling |
| `UrlRepository` and `Url` | Store and find the mapping in PostgreSQL |
| `GlobalExceptionHandler` | Clear errors without exposing database details |

There is no Redis, account system, image upload, or AI model. Short links have no application expiry setting; they depend on the saved database records remaining available.

## Run locally

Create a PostgreSQL database named `urlshortener`. Copy `backend/src/main/resources/application.properties.example` to `application.properties` and set your local PostgreSQL password there. The real local file is excluded from Git.

```powershell
mvn -f backend/pom.xml spring-boot:run
```

In a second terminal:

```powershell
cd frontend
npm ci
npm run dev
```

Website: http://localhost:5190. Backend: http://localhost:8082. PostgreSQL: localhost:5433.

## Endpoints

| Request | Result |
| --- | --- |
| `POST /api/urls/shorten` with `{ "originalUrl": "https://example.com/path" }` | `{ "shortUrl": "http://localhost:8082/abc123" }` (example code) |
| `GET /{shortCode}` | 302 + Location header, or 404 |
| `GET /health` | JSON identifying this application |

Run backend checks with `mvn -f backend/pom.xml test` and build the frontend with `npm run build` from `frontend`.

## Learning guides

- [Complete study guide (36 pages)](output/pdf/QuickLink_Complete_Study_Guide.pdf)
- [Deployment guide (10 pages)](output/pdf/QuickLink_Deployment_Guide.pdf)
- [Deployment settings and verification](DEPLOYMENT.md)
