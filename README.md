# URL Shortener Service

A simple, robust, and clean full-stack URL Shortener Service built for student resumes and interview demonstrations.

---

## 📌 Project Overview

The **URL Shortener Service** allows users to input any long URL and receive an alphanumeric short URL. When the shortened URL is visited in a web browser, the user is redirected immediately to the original destination. 

The backend employs a **Cache-Aside pattern using Redis** on top of **PostgreSQL** to handle fast, low-latency lookups during redirection.

---

## 🚀 Tech Stack

### Frontend
- **React** (v18)
- **Vite** (Build Tool & Dev Server)
- **JavaScript (ES6+)**
- **Fetch API**
- **Custom CSS** (Clean, centered card layout without bulky dependencies)

### Backend
- **Java 17**
- **Spring Boot 3**
- **Spring Web** (REST API & Redirection)
- **Spring Data JPA & Hibernate** (ORM)
- **PostgreSQL** (Primary Relational Database)
- **Redis & Spring Data Redis** (In-Memory Cache)
- **Maven** (Dependency & Build Management)

---

## 🏛️ Application Architecture

```
React Frontend (http://localhost:5173)
       │
       │ Fetch API (POST /api/urls/shorten)
       ▼
Spring Boot REST API (http://localhost:8080)
       │
       ├─────────────────────────┐
       ▼                         ▼
  Redis Cache            PostgreSQL Database
 (shortCode → URL)       (Persisted URL Entity)
```

---

## 📂 Project Structure

```
URL SHORTNER SERVICE/
├── backend/
│   ├── src/
│   │   ├── main/
│   │   │   ├── java/com/urlshortener/
│   │   │   │   ├── config/
│   │   │   │   │   ├── CorsConfig.java
│   │   │   │   │   └── RedisConfig.java
│   │   │   │   ├── controller/
│   │   │   │   │   └── UrlController.java
│   │   │   │   ├── model/
│   │   │   │   │   ├── Url.java
│   │   │   │   │   └── dto/
│   │   │   │   │       ├── ShortenRequest.java
│   │   │   │   │       └── ShortenResponse.java
│   │   │   │   ├── repository/
│   │   │   │   │   └── UrlRepository.java
│   │   │   │   ├── service/
│   │   │   │   │   └── UrlShortenerService.java
│   │   │   │   └── UrlShortenerApplication.java
│   │   │   └── resources/
│   │   │       └── application.properties
│   │   └── test/
│   │       └── java/com/urlshortener/UrlShortenerApplicationTests.java
│   └── pom.xml
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── UrlForm.jsx
│   │   │   └── ShortUrlResult.jsx
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
│
└── README.md
```

---

## 🗄️ Database Setup (PostgreSQL)

1. Open your PostgreSQL terminal (e.g. `psql`) or pgAdmin.
2. Create the database named `urlshortener`:
   ```sql
   CREATE DATABASE urlshortener;
   ```
3. Open `backend/src/main/resources/application.properties` and configure your credentials:
   ```properties
   spring.datasource.url=jdbc:postgresql://localhost:5432/urlshortener
   spring.datasource.username=YOUR_POSTGRES_USERNAME
   spring.datasource.password=YOUR_POSTGRES_PASSWORD
   ```
> *Note: Hibernate will automatically create the `urls` table on startup (`spring.jpa.hibernate.ddl-auto=update`).*

---

## ⚡ Redis Setup

Ensure Redis is running locally on the default port (`6379`).

- **Linux / Mac (Homebrew)**:
  ```bash
  redis-server
  ```
- **Windows**: Start the Redis service or run using WSL:
  ```bash
  redis-server
  ```

---

## 🛠️ Running the Application Locally

### 1. Start the Backend
Open a terminal in the `backend` folder:
```bash
cd backend
mvn clean spring-boot:run
```
The Spring Boot backend will start on `http://localhost:8080`.

### 2. Start the Frontend
Open a new terminal in the `frontend` folder:
```bash
cd frontend
npm install
npm run dev
```
The React frontend will start on `http://localhost:5173`.

---

## 📡 API Endpoints

### 1. Shorten URL
- **Endpoint**: `POST /api/urls/shorten`
- **Request Body**:
  ```json
  {
    "originalUrl": "https://www.example.com/very/long/url"
  }
  ```
- **Response** (`200 OK`):
  ```json
  {
    "shortUrl": "http://localhost:8080/aB3x9Z"
  }
  ```

### 2. URL Redirection
- **Endpoint**: `GET /{shortCode}`
- **Example**: `http://localhost:8080/aB3x9Z`
- **Response**: HTTP `302 Found` with `Location` header directing to the original URL. If not found, returns `404 Not Found`.

---

## 🧠 Redis Caching & Cache-Aside Pattern

When a redirection request (`GET /{shortCode}`) arrives:

1. **Cache Lookup**: Spring Boot checks Redis for key `shortCode`.
2. **Cache Hit (⚡ Fast)**: If found, the original URL is retrieved directly from memory and redirected immediately without querying PostgreSQL.
3. **Cache Miss (🐢 DB Fallback)**: If key is not in Redis:
   - Spring Boot queries PostgreSQL using `UrlRepository.findByShortCode(shortCode)`.
   - If found, it stores the mapping `shortCode -> originalUrl` in Redis with a **1-hour TTL (Time To Live)**.
   - The user is redirected to the original URL.
4. **Resilience**: If Redis is temporarily down, the service gracefully catches the exception, logs a warning, and falls back to PostgreSQL directly.

---

## 🎯 How URL Redirection Works

1. A user enters `https://example.com/articles/2026/react-spring-boot` in the React frontend.
2. React sends a `POST` request to `/api/urls/shorten`.
3. Backend generates a 6-character Base62 code (e.g. `k8W2qA`), stores the record in PostgreSQL, and caches it in Redis.
4. React displays `http://localhost:8080/k8W2qA` with a copy button.
5. Opening `http://localhost:8080/k8W2qA` hits Spring Boot's redirect endpoint, which responds with an HTTP `302 Found` header containing `Location: https://example.com/articles/2026/react-spring-boot`, causing the browser to redirect.

---

## 💡 Future Improvements (Interview Talking Points)

- **Custom Aliases**: Allow users to define their own custom short code (e.g., `http://localhost:8080/my-portfolio`).
- **Click Analytics**: Track click counts, timestamps, user-agent details, and referrers.
- **Expiration Policies**: Allow users to set custom expiry times for links.
- **Rate Limiting**: Protect the shortening API from abuse using Redis Token Bucket / Bucket4j.
