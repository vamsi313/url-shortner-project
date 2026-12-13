# QuickLink - Online Deployment Report
Student edition / 13 December 2026


## Page 1: QuickLink: deployment guide

A ten-page guide to the PostgreSQL-only deployment prepared on 13 December 2026. Understand the repository, frontend host, Java container, database namespace and public redirect links.

[Vector diagram: deployment]
| Page | Topic |
| --- | --- |
| 2 | Full website, API, source and management URLs. |
| 3 | GitHub source and private configuration. |
| 4 | Docker stages and the running JAR. |
| 5 | Render runtime and health checks. |
| 6 | PostgreSQL schema and private settings. |
| 7 | Vercel build and API environment variable. |
| 8 | HTTPS, CORS and backend wake-up handling. |
| 9 | Persistence and database lifecycle. |
| 10 | Verification, updates and troubleshooting. |

> **The key distinction** Vercel serves the form. Render owns the generated short links. PostgreSQL stores mappings. Opening a shared short link does not require the Vercel page.


## Page 2: All project addresses in one place

| Purpose | Full address |
| --- | --- |
| Website | [https://url-shortener-vamsi313.vercel.app](https://url-shortener-vamsi313.vercel.app) |
| API base | [https://url-shortener-vamsi313.onrender.com/api](https://url-shortener-vamsi313.onrender.com/api) |
| Health | [https://url-shortener-vamsi313.onrender.com/health](https://url-shortener-vamsi313.onrender.com/health) |
| Repository | [https://github.com/vamsi313/url-shortner-project](https://github.com/vamsi313/url-shortner-project) |
| Vercel project | [https://vercel.com/vamsi313s-projects/url-shortener-vamsi313](https://vercel.com/vamsi313s-projects/url-shortener-vamsi313) |
| Render service | [https://dashboard.render.com/web/srv-dcfb4rt6e07s73c63tt0](https://dashboard.render.com/web/srv-dcfb4rt6e07s73c63tt0) |
| Database dashboard | [https://dashboard.render.com/d/dpg-dcf1shnf3r2c73feofr0-a](https://dashboard.render.com/d/dpg-dcf1shnf3r2c73feofr0-a) |

### Local addresses

Website: http://localhost:5190. API: http://localhost:8082/api. Health: http://localhost:8082/health. PostgreSQL: localhost:5433, database urlshortener.

Use the website address to open QuickLink. Use health only to check the API identity. Test a generated short link by opening its returned backend address and checking the final destination. Repository and dashboard URLs help inspect source/builds; they are not substitutes for the public website.

> **The API is not another React website** The API base prefixes request endpoints. A generated short link uses the backend origin and a six-character code, without /api. Management pages require the owner account.


## Page 3: Source control and private configuration

Repository: vamsi313/url-shortner-project, branch main. Application deployment source: 67ea4d8e990c14f748b13cd6a52aa2411805760b. This snapshot removes Redis and uses @Autowired fields.

| Committed | Excluded |
| --- | --- |
| React source, CSS, lockfile | node_modules and dist |
| Java source, Maven build, tests | target, generated JARs, portable Maven tools |
| Dockerfile and .dockerignore | Private deployment records and logs |
| application.properties.example | Actual local application.properties |
| Production property placeholders | Actual database password and verification code |

The local password remains in application.properties as requested. That file is excluded from current tracked source and the Docker context. Removing it from a new commit does not erase older Git history.

Vercel imports frontend; Render imports the root Dockerfile from the same main branch. Neither host needs the laptop node_modules or target folders.

> **A push is not completion** Inspect the hosting build and verify public behaviour after a change. A repository existing on GitHub alone does not mean an application is online.

QuickLink branding was applied in commit ea4858ceccae12bedbb9635ab69e53fc93ce8e41. The backend keeps its original deployment source and internal identifier; visible branding does not require changing existing short-link domains.


## Page 4: Build once, then run the Java JAR

Dockerfile | lines 1-16; excerpt
```
FROM maven:3.9.9-eclipse-temurin-17 AS build
WORKDIR /build
COPY backend/pom.xml ./pom.xml
RUN mvn -B dependency:go-offline
COPY backend/src ./src
RUN mvn -B -DskipTests package

FROM eclipse-temurin:17-jre-jammy
WORKDIR /app
RUN groupadd --system shortener && useradd --system --gid shortener shortener
COPY --from=build /build/target/url-shortener-backend-0.0.1-SNAPSHOT.jar /app/app.jar
USER shortener
ENV SPRING_PROFILES_ACTIVE=prod
ENV JAVA_TOOL_OPTIONS="-XX:MaxRAMPercentage=60 -XX:+UseSerialGC -Djava.awt.headless=true"
EXPOSE 10000
CMD ["java", "-jar", "/app/app.jar"]
```

- Stage one uses Maven and a Java 17 JDK to resolve dependencies, compile and package the executable JAR.
- Stage two copies only the packaged application into a Java runtime image; the runtime does not need Maven or React development files.
- The non-root shortener account runs java -jar /app/app.jar.
- The prod profile and memory options configure the running process.
> **Image versus container** An image is the packaged template; a container is its running instance. URL rows live in external PostgreSQL rather than the Docker image.


## Page 5: How Render hosts the backend

| Setting | Value |
| --- | --- |
| Service | url-shortener-vamsi313 |
| Source / branch | vamsi313/url-shortner-project / main |
| Runtime / Dockerfile | Docker / ./Dockerfile |
| Root / build context | Repository root |
| Region | Oregon, alongside the database |
| Compute | Free: 0.1 CPU, 512 MB RAM, selected explicitly |
| Health path | /health |
| Internal port | PORT setting; production fallback 10000 |

backend/src/main/java/com/urlshortener/controller/UrlController.java | lines 32-35; excerpt
```
@GetMapping("/health")
public Map<String, String> health() {
    return Map.of("status", "UP", "application", "url-shortener");
}
```

Render checks out source, builds an image, starts Java and checks HTTP health. The handler identifies the application but does not query PostgreSQL itself. Full create-and-redirect checks verify persistence.

The first deployment is [https://dashboard.render.com/web/srv-dcfb4rt6e07s73c63tt0/deploys/dep-dcfb4s56e07s73c63ur0](https://dashboard.render.com/web/srv-dcfb4rt6e07s73c63tt0/deploys/dep-dcfb4s56e07s73c63ur0).

> **Public HTTPS and internal HTTP** Render exposes HTTPS. Spring listens inside its container behind that routing. Free compute can sleep between periods of use.


## Page 6: A separate schema on the existing server

backend/src/main/resources/application-prod.properties | lines 1-15; excerpt
```
spring.application.name=url-shortener
server.port=${PORT:10000}
server.shutdown=graceful
spring.datasource.url=${DB_URL}
spring.datasource.username=${DB_USERNAME}
spring.datasource.password=${DB_PASSWORD}
spring.datasource.hikari.maximum-pool-size=3
spring.datasource.hikari.minimum-idle=0
spring.jpa.hibernate.ddl-auto=update
spring.jpa.open-in-view=false
# Keep this project's table separate from CampusFind and Citizen Connect.
spring.jpa.properties.hibernate.default_schema=url_shortener
spring.jpa.properties.hibernate.hbm2ddl.create_namespaces=true
app.base-url=${PUBLIC_BASE_URL}
app.frontend-url=${FRONTEND_URL}
```

| Render variable | Purpose |
| --- | --- |
| DB_URL | JDBC address of existing Render PostgreSQL. |
| DB_USERNAME / DB_PASSWORD | Private connection credentials. |
| PUBLIC_BASE_URL | https://url-shortener-vamsi313.onrender.com |
| FRONTEND_URL | https://url-shortener-vamsi313.vercel.app |

Production stores urls in url_shortener. CampusFind uses public; Citizen Connect uses citizen_connect. The schema settings separate table names while reusing the database server.

> **What schema separation means** This is namespace organisation, not a separate account, independent server or security boundary. The applications share the underlying database resources and lifecycle.


## Page 7: Build and serve the React interface

| Setting | Value |
| --- | --- |
| Project | url-shortener-vamsi313 |
| Scope | vamsi313s-projects |
| Source / branch | vamsi313/url-shortner-project / main |
| Root | frontend |
| Framework / output | Vite / dist |
| Build | npm run build; dependencies from the npm lockfile |
| VITE_API_URL | https://url-shortener-vamsi313.onrender.com/api |

frontend/vercel.json | lines 1-1; excerpt
```
{"framework":"vite","buildCommand":"npm run build","outputDirectory":"dist"}
```

frontend/src/services/api.js | lines 1-1; excerpt
```
export const API_BASE_URL = (import.meta.env.VITE_API_URL || 'http://localhost:8082/api').replace(/\/+$/, '');
```

Vercel compiles React into static assets. Those files run in the visitor browser and call Render. Vercel does not run the Java JAR.

This one-page app has no React Router paths requiring a catch-all rewrite. Short-code paths belong to Spring Boot.

> **Frontend settings are public** VITE_API_URL becomes part of browser JavaScript. Never place a database password in a VITE_ variable. Changing this URL needs a new frontend build.


## Page 8: HTTPS, CORS and backend wake-up

backend/src/main/java/com/urlshortener/config/CorsConfig.java | lines 13-21; excerpt
```
    @Override
    public void addCorsMappings(CorsRegistry registry) {
        registry.addMapping("/**")
                .allowedOrigins(frontendUrl, "http://127.0.0.1:5190")
                .allowedMethods("GET", "POST", "OPTIONS")
                .allowedHeaders("Content-Type")
                .maxAge(3600);
    }
}
```

The two public services have different origins. CORS allows the configured frontend origin to read API responses. JSON requests can cause an OPTIONS preflight.

CORS is not authentication: it does not prevent command-line clients from calling a public API. HTTP and HTTPS are also different origins.

| Submission stage | Behaviour |
| --- | --- |
| Before creation | Show progress; check /health. |
| While Render starts | Retry health GET only, up to about three minutes. |
| Healthy JSON received | Send the create POST once. |
| Deadline reached | Show an error; allow a manual retry. |

> **The frontend opens separately** Vercel serves static files independently of Java. A sleeping backend can delay shortening and redirects while the form remains available.


## Page 9: Where links live and what can stop them

| Location | Data and lifetime |
| --- | --- |
| React state | Current input and result; reset on a full reload. |
| Render container | Running Java code; no Redis or permanent mapping files. |
| PostgreSQL url_shortener.urls | Saved destinations, codes, IDs and dates. |
| Original website | Destination content operated separately. |

A Java restart does not itself delete PostgreSQL rows. Local development data is separate from cloud data. Uploading source is not a database migration.

The shared database dashboard showed an expiry date of 12 January 2027 when checked on 13 December 2026. Recheck its lifecycle and arrange backup/migration or a suitable database plan before expiry. No paid plan was selected for this task.

There is no application expiry setting, Redis TTL, analytics dashboard, link password or malware scanning module.

> **A realistic persistence statement** Links depend on the backend domain, database, saved rows and destination remaining available. Shortening is not encryption or a guarantee that a destination stays online.


## Page 10: Release checks and troubleshooting

| Symptom | Check |
| --- | --- |
| Wrong local app opens | Use React 5190 and Spring Boot 8082. |
| Page appears, shortening waits | Render state, /health and progress text. |
| CORS failure | FRONTEND_URL must match the intended Vercel origin. |
| Returned cloud link says localhost | PUBLIC_BASE_URL and the prod profile. |
| Browser calls localhost online | VITE_API_URL; rebuild Vercel. |
| Short link returns 404 | Exact case-sensitive code and saved mapping. |
| Database/startup failure | Render logs, private variables and database availability. |

Verification passed 26 JUnit invocations, 26 local HTTP/PostgreSQL checks and 22 public HTTPS checks. The frontend build passed. Browser checks verified the live form, exact copied result and navigation through a generated Render link to the intended GitHub destination.

### For the next update

Edit and test locally, commit and push main, inspect the relevant host build, and check both a new link and an older saved link. Use build filters or the observed skip marker to avoid unnecessary backend restarts for documentation-only updates.

> **Remember these connections** GitHub stores source. Vercel serves React. Render runs Spring Boot in Docker. PostgreSQL stores mappings in url_shortener.
