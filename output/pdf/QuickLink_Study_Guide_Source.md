# QuickLink - Complete Project Study Guide
Student edition / 13 December 2026


## Page 1: QuickLink: complete study guide

A simple-English guide to your PostgreSQL-only React and Spring Boot project. Learn the full workflow, read important real methods, and practise explaining the application in an interview.

[Vector diagram: architecture]
| Project snapshot | What is in this version |
| --- | --- |
| Backend | 11 main Java files; 1 entity, 1 repository, 1 service and 1 controller. |
| Frontend | 3 React components, an entry file and one API helper. |
| Storage | One PostgreSQL table: urls. |
| Dependency style | @Autowired fields for Spring service/repository dependencies. |
| Configuration | application.properties locally; application-prod.properties online. |
| Removed | Redis dependency, Redis configuration, cache reads/writes and TTL settings. |

> **Prepared from your source** 13 December 2026. Application commit: ea4858ceccae12bedbb9635ab69e53fc93ce8e41. Excerpts load the actual local files and show line ranges. Private passwords and verification codes are excluded.

The separate ten-page deployment guide explains GitHub, Vercel, Render Docker and PostgreSQL. This book includes the main deployment ideas too.


## Page 2: Contents and how to study

Read the application story before memorising Java or JSX. You already know Spring basics; spend more time connecting React state, the HTTP request and the redirect response.

- Page 3: The problem and the two complete workflows
- Page 6: Modules, PostgreSQL and the entity
- Page 9: Repositories, Spring startup and @Autowired
- Page 11: Controllers, DTOs and service methods
- Page 13: Random codes, validation and collisions
- Page 16: Redirects, errors and API responses
- Page 19: React state, forms, props and copying
- Page 23: Fetch and backend wake-up handling
- Page 25: UI, errors and local configuration
- Page 28: Testing and public-link behaviour
- Page 30: Cloud architecture and Docker
- Page 33: Complete file inventories
- Page 35: Interview questions and practice
### Three useful passes

- First: explain paste -> save -> redirect using the workflow diagrams.
- Second: trace handleShorten, the API helper, the controller, the service and the repository in your editor.
- Third: practise invalid input, an unknown code, and a saved link. Explain each response.
> **Reading excerpts** Each source caption names the file and its lines. Printing may wrap long lines and normalise punctuation. A Teaching example uses fictional data. Repetitive getters/setters are explained once instead of printed for every field.


## Page 3: The problem and the small solution

A long address with a path and query parameters can be inconvenient to share. The application gives it a short code and remembers which original address that code represents.

Teaching example - fictional addresses, not another source file
```
Original: https://example.com/articles/a-very-long-title?source=college
Short:    https://your-backend.example/aB3x9Z
```

The hostname also contributes to link length. A long hosting hostname can make a result longer than a very short input. The project demonstrates compact code mapping; it does not promise fewer total characters for every address.

| Action | Application responsibility |
| --- | --- |
| Paste an address | Check that it is a complete supported HTTP or HTTPS URL. |
| Press Shorten link | Generate a code and save its destination. |
| Press Copy link | Ask the browser clipboard to copy the result. |
| Open the short link | Find its code and return an HTTP redirect. |

### What is outside this version

There are no accounts, JWTs, admin dashboard, photos, analytics, AI predictions, custom aliases or link-expiry feature. There is no Redis cache.

> **Interview introduction** This is a public URL mapping service. React provides the form, Spring Boot validates and creates mappings, PostgreSQL stores them, and a 302 response sends visitors to the saved destination.


## Page 4: Journey one: creating a short link

[Vector diagram: architecture]
- 1. App remembers the entered URL in React state. UrlForm displays that value.
- 2. handleShorten prevents a normal form reload and checks the browser URL format.
- 3. api.js waits for a bounded successful backend health check, then sends one JSON POST.
- 4. UrlController converts JSON into ShortenRequest and runs @Valid checks.
- 5. UrlShortenerService validates the destination, generates a code and checks for a collision.
- 6. UrlRepository.saveAndFlush writes a new Url row. The unique column protects the code.
- 7. The service combines the configured backend origin with the code. ShortenResponse returns it as JSON.
- 8. React stores shortUrl in state, causing ShortUrlResult to appear.
> **Keep the addresses separate** Vercel serves the form. The generated short address points at Render because Spring Boot owns the redirect route.


## Page 5: Journey two: opening the short link

[Vector diagram: workflow]
Teaching example - fictional addresses, not another source file
```
GET /aB3x9Z

HTTP/1.1 302 Found
Location: https://example.com/articles/the-original-page
Cache-Control: no-store
```

The browser navigates directly to the backend. The controller asks the service for the destination. The repository reads PostgreSQL by shortCode. A successful response contains the Location header, which the browser follows.

React does not fetch or render the destination website. The backend does not download that website while shortening either. It saves and later returns the address.

A malformed code or a code with no saved row returns 404. A valid-looking code alone is not proof that a database mapping exists.

> **What survives a restart** The mapping is in PostgreSQL. Replacing the Java container does not by itself erase the row. The database and its records must still exist and remain reachable.


## Page 6: Four responsibilities and familiar layers

| Responsibility | Main files |
| --- | --- |
| Form and result | App, UrlForm and ShortUrlResult. |
| HTTP communication | api.js and UrlController. |
| Business rules | UrlShortenerService and request validation. |
| Persistence | Url entity and UrlRepository. |

Teaching example - fictional addresses, not another source file
```
Controller -> Service -> Repository -> PostgreSQL
             DTO response -> browser
```

The controller understands HTTP. The service understands URL rules and code generation. The repository handles database access. The entity describes stored data. DTOs describe data crossing the API.

CorsConfig allows the intended browser origin. GlobalExceptionHandler supplies readable errors. UrlShortenerApplication starts Spring Boot. These supporting files do not add new business features.

### Why this stack fits

React provides an interactive form. Spring Boot exposes Java REST endpoints. JPA supplies common database operations. PostgreSQL stores persistent rows and enforces uniqueness. Plain JavaScript and CSS keep the frontend small.

> **Same learning pattern** An item report, citizen complaint and URL submission all start with React state and a request DTO. The business action here is storing a mapping and redirecting a visitor.


## Page 7: One table stores one mapping per row

[Vector diagram: database]
| Column | Meaning |
| --- | --- |
| id | Generated numeric primary key, used internally. |
| original_url | Required destination; at most 2048 stored characters. |
| short_code | Required unique code; this service generates six characters. |
| created_at | Creation timestamp assigned before insertion. |

The Java entity is Url; the database table is urls. The numeric id and short code are different values. The code is random, not the database ID encrypted or encoded.

Local development uses the urlshortener database. Production uses the url_shortener schema on the existing Render PostgreSQL database. A schema is a namespace inside that database.

> **No cache expiry** There is no Redis key or one-hour TTL. There is also no application expiry column. Availability still depends on database retention, hosting and the original destination.


## Page 8: Url entity: fields, dates and accessors

backend/src/main/java/com/urlshortener/model/Url.java | lines 16-32; excerpt
```
@Entity
@Table(name = "urls")
public class Url {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "original_url", nullable = false, length = 2048)
    private String originalUrl;

    @Column(name = "short_code", nullable = false, unique = true, length = 10)
    private String shortCode;

    @Column(name = "created_at", nullable = false)
    private LocalDateTime createdAt;
```

backend/src/main/java/com/urlshortener/model/Url.java | lines 41-47; excerpt
```
@PrePersist
protected void onCreate() {
    if (this.createdAt == null) {
        this.createdAt = LocalDateTime.now();
    }
}
```

JPA maps the class to a table. @Id identifies the primary key. IDENTITY lets the database generate it. @Column describes required values, lengths and uniqueness. @PrePersist fills a missing creation timestamp before insertion.

The no-argument constructor lets JPA create an entity. The two-argument constructor lets the service create a mapping from a destination and code. These constructors create data objects; they are separate from injecting dependencies.

> **Getters and setters** getOriginalUrl returns a field; setOriginalUrl replaces it. The other accessors follow the same pattern. Each getter is not a separate business rule.


## Page 9: Read repository method names aloud

backend/src/main/java/com/urlshortener/repository/UrlRepository.java | lines 9-15; excerpt
```
@Repository
public interface UrlRepository extends JpaRepository<Url, Long> {

    Optional<Url> findByShortCode(String shortCode);

    boolean existsByShortCode(String shortCode);
}
```

| Method | Meaning |
| --- | --- |
| findByShortCode(code) | Return Optional<Url>: a mapping or an empty result. |
| existsByShortCode(code) | Check whether the code is already stored. |
| saveAndFlush(entity) | Save and send changes to PostgreSQL within the repository transaction. |

JpaRepository supplies common persistence operations. Spring Data interprets the declared finder names and generates the queries. This project needs no custom repository implementation.

### What Optional means

Optional can contain a Url or be empty. findOriginalUrl checks isEmpty before calling get. The service decides the 404 response; the repository only finds data.

> **The final protection is in PostgreSQL** An exists check reduces ordinary collisions. It cannot stop two simultaneous requests both seeing a free code. The unique column prevents duplicate saved codes.


## Page 10: Startup, @Autowired and configuration

backend/src/main/java/com/urlshortener/UrlShortenerApplication.java | lines 1-12; excerpt
```
package com.urlshortener;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class UrlShortenerApplication {

    public static void main(String[] args) {
        SpringApplication.run(UrlShortenerApplication.class, args);
    }
}
```

backend/src/main/java/com/urlshortener/service/UrlShortenerService.java | lines 21-25; excerpt
```
@Autowired
private UrlRepository urls;

@Value("${app.base-url}")
private String baseUrl;
```

Spring Boot starts the application and discovers components under com.urlshortener. Spring creates the repository and assigns it to the @Autowired field. The controller similarly receives its service.

This is field injection. The controller does not repeatedly call new UrlShortenerService. @Value reads configuration such as app.base-url rather than injecting a repository.

| Annotation | Job |
| --- | --- |
| @RestController | Expose HTTP handlers and response bodies. |
| @Service | Identify managed application behaviour. |
| @Repository / JpaRepository | Identify and provide persistence operations. |
| @Valid | Validate the incoming request DTO. |
| @Configuration | Register framework configuration. |

> **Your requested style** Service/repository dependencies use @Autowired fields. Ordinary constructors in data objects and custom exceptions are still useful.


## Page 11: Create endpoint and request/response DTOs

backend/src/main/java/com/urlshortener/controller/UrlController.java | lines 20-24; excerpt
```
@PostMapping("/api/urls/shorten")
public ShortenResponse shorten(@Valid @RequestBody ShortenRequest request) {
    return new ShortenResponse(service.shortenUrl(request.getOriginalUrl()));
}
```

backend/src/main/java/com/urlshortener/model/dto/ShortenRequest.java | lines 6-11; excerpt
```
public class ShortenRequest {

    @NotBlank(message = "Original URL cannot be empty")
    @Size(max = 2048, message = "The URL must be at most 2048 characters")
    private String originalUrl;
```

POST /api/urls/shorten accepts originalUrl as JSON. @RequestBody converts that JSON into ShortenRequest. @Valid rejects blank or oversized input before the service runs.

The request setter trims surrounding spaces. The service also validates its input because it owns the destination rules. Browser validation remains useful but cannot be the only check.

backend/src/main/java/com/urlshortener/model/dto/ShortenResponse.java | lines 3-14; excerpt
```
public class ShortenResponse {

    private String shortUrl;

    public ShortenResponse() {
    }

    public ShortenResponse(String shortUrl) {
        this.shortUrl = shortUrl;
    }

    public String getShortUrl() {
```

> **A narrow response** React only needs shortUrl. It does not need the entire entity or the internal ID. Success returns HTTP 200 in this implementation.


## Page 12: shortenUrl: the complete save operation

backend/src/main/java/com/urlshortener/service/UrlShortenerService.java | lines 27-43; excerpt
```
public String shortenUrl(String originalUrl) {
    String destination = validateUrl(originalUrl);
    // Each repository save has its own transaction, so a collision can be retried.
    for (int attempt = 0; attempt < 10; attempt++) {
        String code = generateCode();
        if (urls.existsByShortCode(code)) continue;
        try {
            urls.saveAndFlush(new Url(destination, code));
            return baseUrl.replaceAll("/+$", "") + "/" + code;
        } catch (DataIntegrityViolationException error) {
            // The unique database column also protects simultaneous requests.
            if (!urls.existsByShortCode(code)) throw error;
        }
    }
    throw new ApiException(HttpStatus.SERVICE_UNAVAILABLE, "Please try creating the link again.");
}
```

- validateUrl returns a checked, trimmed ASCII destination.
- A loop permits at most ten attempts to choose and save a code.
- An already-used code is skipped before saving.
- saveAndFlush makes a uniqueness conflict visible before success returns.
- The backend origin and saved code become the returned short URL.
> **Read it as a story** Check destination -> choose code -> save row -> return link. The catch block handles an unusual simultaneous collision.


## Page 13: generateCode: six random characters

backend/src/main/java/com/urlshortener/service/UrlShortenerService.java | lines 77-84; excerpt
```
    private String generateCode() {
        StringBuilder code = new StringBuilder();
        for (int index = 0; index < 6; index++) {
            code.append(CHARACTERS.charAt(RANDOM.nextInt(CHARACTERS.length())));
        }
        return code.toString();
    }
}
```

CHARACTERS contains lowercase letters, uppercase letters and digits: 62 choices. The loop selects one character six times and appends each choice to a StringBuilder. SecureRandom supplies the random index.

Teaching example - fictional addresses, not another source file
```
Alphabet: a-z, A-Z, 0-9
Example:  aB3x9Z
Possible combinations: 62^6 = 56,800,235,584
```

This is a random code using a Base62-style alphabet. It is not a Base62 conversion of a numeric ID. It is not encryption and is not a password or secret access token.

A large set makes collisions less frequent, not impossible. Generation, database uniqueness and retry handling therefore remain separate responsibilities.

> **Case matters** aB3x9Z and ab3x9z can point to different destinations. Preserve the exact code when copying and opening a link.


## Page 14: validateUrl: complete web addresses

backend/src/main/java/com/urlshortener/service/UrlShortenerService.java | lines 55-76; excerpt
```
private String validateUrl(String originalUrl) {
    if (originalUrl == null || originalUrl.isBlank()) {
        throw new ApiException(HttpStatus.BAD_REQUEST, "Please enter a URL.");
    }
    try {
        URI address = new URI(originalUrl.trim()).parseServerAuthority();
        String scheme = address.getScheme();
        boolean http = "http".equalsIgnoreCase(scheme) || "https".equalsIgnoreCase(scheme);
        if (!http || address.getHost() == null || address.getHost().isBlank()
                || address.getUserInfo() != null || address.getPort() == 0 || address.getPort() > 65535) {
            throw new URISyntaxException("", "Invalid web address");
        }
        String destination = address.toASCIIString();
        if (destination.length() > 2048) {
            throw new ApiException(HttpStatus.BAD_REQUEST, "The URL must be at most 2048 characters after encoding.");
        }
        return destination;
    } catch (URISyntaxException error) {
        throw new ApiException(HttpStatus.BAD_REQUEST, "Enter a complete http:// or https:// URL without embedded login details.");
    }
}
```

URI parsing checks syntax and server authority. The method accepts HTTP/HTTPS, requires a hostname, rejects embedded username/password details, and rejects invalid explicit ports.

toASCIIString encodes non-ASCII path characters for an HTTP Location header. The encoded result must still fit the 2048-character database column.

> **Validation is not website verification** An accepted address has supported syntax. This method does not confirm that the website exists, its content is safe, or it will remain available.


## Page 15: Why collision retries are necessary

| Moment | Request A | Request B |
| --- | --- | --- |
| 1 | Generates abc123. | Generates abc123. |
| 2 | Sees that code is free. | Sees that code is free. |
| 3 | Saves successfully. | Tries to save the same code. |
| 4 | Returns its link. | Unique constraint rejects the save; retry. |

The initial existence check is not a lock. Requests can read before either commits. Only one mapping can own a code because the database enforces uniqueness.

backend/src/main/java/com/urlshortener/service/UrlShortenerService.java | lines 36-42; excerpt
```
        } catch (DataIntegrityViolationException error) {
            // The unique database column also protects simultaneous requests.
            if (!urls.existsByShortCode(code)) throw error;
        }
    }
    throw new ApiException(HttpStatus.SERVICE_UNAVAILABLE, "Please try creating the link again.");
}
```

After a failed save, the service checks whether that code now exists. If yes, a different code can be tried. Otherwise it rethrows the unexpected database failure.

There is deliberately no outer @Transactional on shortenUrl. Each repository write has its own transaction; a failed write rolls back before another attempt. The service does not retry inside one rollback-only transaction.

> **Keep the small reliability rule** Do not remove the unique column or the ten-attempt limit merely to shorten the method.


## Page 16: Lookup and the 302 redirect response

backend/src/main/java/com/urlshortener/service/UrlShortenerService.java | lines 44-54; excerpt
```
public String findOriginalUrl(String shortCode) {
    if (!shortCode.matches("[a-zA-Z0-9]{6}")) {
        throw new ApiException(HttpStatus.NOT_FOUND, "This short link was not found.");
    }
    Optional<Url> savedUrl = urls.findByShortCode(shortCode);
    if (savedUrl.isEmpty()) {
        throw new ApiException(HttpStatus.NOT_FOUND, "This short link was not found.");
    }
    return savedUrl.get().getOriginalUrl();
}
```

backend/src/main/java/com/urlshortener/controller/UrlController.java | lines 25-31; excerpt
```
@GetMapping("/{shortCode}")
public ResponseEntity<Void> redirect(@PathVariable String shortCode) {
    String originalUrl = service.findOriginalUrl(shortCode);
    return ResponseEntity.status(HttpStatus.FOUND)
            .location(URI.create(originalUrl)).cacheControl(CacheControl.noStore()).build();
}
```

The regex accepts exactly six letters or digits. An invalid or missing code produces a 404 ApiException. A stored code returns its destination.

ResponseEntity controls status and headers. FOUND is 302. location sets the Location header. noStore asks clients not to cache this redirect.

> **Two response types** Creation returns JSON for React. Redirection returns a status and Location header for browser navigation. The browser then requests the original website.


## Page 17: Readable errors and safe responses

backend/src/main/java/com/urlshortener/model/dto/ErrorResponse.java | lines 3-8; excerpt
```
public class ErrorResponse {
    private final String message;

    public ErrorResponse(String message) { this.message = message; }
    public String getMessage() { return message; }
}
```

| Failure | Response |
| --- | --- |
| Invalid, blank or oversized destination | 400 and a readable message. |
| Malformed JSON | 400 explaining the expected input. |
| Missing code or route | 404. |
| Unsupported method / content type | 405 / 415. |
| Ten unavailable code attempts | 503 asking the caller to retry. |
| Unexpected internal failure | 500 with generic public text; details in server logs. |

backend/src/main/java/com/urlshortener/exception/GlobalExceptionHandler.java | lines 50-55; excerpt
```
    @ExceptionHandler(Exception.class)
    public ResponseEntity<ErrorResponse> handleUnexpected(Exception error) {
        LOG.error("Request could not be completed", error);
        return ResponseEntity.internalServerError().body(new ErrorResponse("The server could not complete your request. Please try again."));
    }
}
```

ApiException carries a chosen status/message. The shared handler formats it. Validation returns the first field error. Ordinary HTTP mistakes have their own handlers rather than becoming misleading 500 responses.

> **Remember the boundary** Expected input errors help the person correct a request. Unexpected server and database details stay out of the public response.


## Page 18: Requests and responses to recognise

Teaching example - fictional addresses, not another source file
```
POST /api/urls/shorten
Content-Type: application/json

{"originalUrl":"https://example.com/articles/a-long-title"}
```

Teaching example - fictional addresses, not another source file
```
HTTP 200
{"shortUrl":"https://your-backend.example/aB3x9Z"}
```

Teaching example - fictional addresses, not another source file
```
GET /missing-code

HTTP 404
{"message":"This short link was not found."}
```

### Health is a separate request

backend/src/main/java/com/urlshortener/controller/UrlController.java | lines 32-35; excerpt
```
@GetMapping("/health")
public Map<String, String> health() {
    return Map.of("status", "UP", "application", "url-shortener");
}
```

The application-name field lets React detect a different app accidentally running on the same local port. This handler confirms the HTTP service responds; it does not query PostgreSQL for every health request.

> **Method and path both matter** POST /api/urls/shorten creates a mapping. GET to that path returns 405. GET /aB3x9Z performs a redirect.

QuickLink is the public product name. The health JSON keeps the internal application identifier url-shortener, which the frontend checks. Technical package and repository names can remain stable when visible branding changes.


## Page 19: Components, state, props and events

frontend/src/main.jsx | lines 1-7; excerpt
```
import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App.jsx';

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode><App /></React.StrictMode>,
);
```

| Concept | Example here |
| --- | --- |
| Component | A function returning JSX: App, UrlForm, ShortUrlResult. |
| State | Remembered values: originalUrl, shortUrl, loading, error, status. |
| Props | Values/functions passed from App into its children. |
| Event handler | handleShorten runs when the form is submitted. |
| Conditional rendering | The result appears only when shortUrl has a value. |

main.jsx mounts App into the root element in index.html. StrictMode adds development checks. App owns the request lifecycle.

frontend/src/App.jsx | lines 8-12; excerpt
```
const [originalUrl, setOriginalUrl] = useState('');
const [shortUrl, setShortUrl] = useState('');
const [loading, setLoading] = useState(false);
const [error, setError] = useState('');
const [status, setStatus] = useState('');
```

> **What a setter does** setShortUrl(result) remembers the result and asks React to render again. It does not manually search the page and insert HTML. JSX describes what should be visible for the current state.


## Page 20: App.handleShorten: submit and display

frontend/src/App.jsx | lines 14-40; excerpt
```
async function handleShorten(event) {
  event.preventDefault();
  setError('');
  setShortUrl('');
  const value = originalUrl.trim();
  try {
    const address = new URL(value);
    if (!['http:', 'https:'].includes(address.protocol) || !address.hostname
        || address.username || address.password) throw new Error();
  } catch {
    setError('Enter a complete http:// or https:// URL without embedded login details.');
    return;
  }
  setLoading(true);
  try {
    const result = await shortenUrl(value, setStatus);
    setShortUrl(result);
  } catch (failure) {
    setError(failure.name === 'TimeoutError'
      ? 'The request timed out. Please try again.'
      : failure.message || 'Could not reach the server. Please try again.');
  } finally {
    setLoading(false);
    setStatus('');
  }
}
```

preventDefault stops a normal form navigation. The URL is trimmed and checked in the browser. A valid attempt sets loading, awaits the API helper, and stores its result.

catch chooses an error message. finally clears loading and progress whether the request succeeded or failed. The form can accept another submission.

> **One state owner** App manages the input, request status and result. The form and result components stay small because they do not each implement backend communication.


## Page 21: UrlForm: a controlled input

frontend/src/components/UrlForm.jsx | lines 1-15; excerpt
```
export default function UrlForm({ originalUrl, setOriginalUrl, handleSubmit, isLoading }) {
  return (
    <form onSubmit={handleSubmit}>
      <label htmlFor="original-url">Your long URL</label>
      <div className="input-row">
        <input id="original-url" type="url" placeholder="https://example.com/your-long-link"
          value={originalUrl} onChange={event => setOriginalUrl(event.target.value)}
          required maxLength={2048} disabled={isLoading} autoComplete="url" />
        <button type="submit" disabled={isLoading}>
          {isLoading ? 'Working...' : 'Shorten link'} <span aria-hidden="true">↗</span>
        </button>
      </div>
    </form>
  );
}
```

| Prop | Purpose |
| --- | --- |
| originalUrl | Current text displayed in the input. |
| setOriginalUrl | Update parent state while typing. |
| handleSubmit | Ask App to validate and submit. |
| isLoading | Disable input and button while waiting. |

value plus onChange makes a controlled input: React state is the source of its displayed text. htmlFor and id connect the label to the input. required, type=url and maxLength provide browser-level help.

> **First layer, not the only layer** A caller can send HTTP directly without using React. Request validation and the Java service still check incoming data.


## Page 22: ShortUrlResult and clipboard feedback

frontend/src/components/ShortUrlResult.jsx | lines 3-16; excerpt
```
export default function ShortUrlResult({ shortUrl }) {
  const [copied, setCopied] = useState(false);
  const [error, setError] = useState('');

  async function copyLink() {
    setError('');
    try {
      await navigator.clipboard.writeText(shortUrl);
      setCopied(true);
    } catch {
      setError('Copy is unavailable here. Select the link and copy it manually.');
    }
  }
```

frontend/src/components/ShortUrlResult.jsx | lines 21-23; excerpt
```
  <a href={shortUrl} target="_blank" rel="noopener noreferrer">{shortUrl}</a>
  <button type="button" className="copy-btn" onClick={copyLink}>{copied ? 'Copied!' : 'Copy link'}</button>
</div>
```

The component receives shortUrl as a prop. Opening its anchor navigates to the backend short link. target=_blank opens another tab; rel=noopener noreferrer limits the relationship with that tab.

copyLink awaits the Clipboard API. Success changes the button to Copied!. Failure keeps the link visible and explains manual copying.

App supplies key={shortUrl}. A different returned link creates a fresh result component with fresh copied/error state.

> **A small responsibility** This component does not create or save mappings. It displays the returned link and helps the person copy it.


## Page 23: api.js: one create request

frontend/src/services/api.js | lines 1-1; excerpt
```
export const API_BASE_URL = (import.meta.env.VITE_API_URL || 'http://localhost:8082/api').replace(/\/+$/, '');
```

frontend/src/services/api.js | lines 27-42; excerpt
```
export async function shortenUrl(originalUrl, onStatus) {
  await waitForServer(onStatus);
  onStatus('Creating your short link...');
  const response = await fetch(`${API_BASE_URL}/urls/shorten`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ originalUrl }),
    signal: AbortSignal.timeout(20000),
  });
  if (!response.headers.get('content-type')?.includes('application/json')) {
    throw new Error('The server returned an unexpected response. Please try again.');
  }
  const data = await response.json();
  if (!response.ok) throw new Error(data.message || 'Could not create the short link.');
  return data.shortUrl;
}
```

VITE_API_URL is the full API base, including /api. The local fallback is http://localhost:8082/api. Vercel supplies the Render HTTPS API address at build time.

Fetch sends JSON with the Content-Type header. The helper checks content type before parsing JSON, then response.ok before returning the short URL. Failures become Errors for App to display.

> **Avoid accidental duplicate writes** The POST is sent once. Repeating it after an uncertain response could create another mapping. Only readiness GET requests are repeated automatically.


## Page 24: A bounded wait while Render wakes

frontend/src/services/api.js | lines 4-26; excerpt
```
async function waitForServer(onStatus) {
  const deadline = Date.now() + 180000;
  const healthUrl = new URL('/health', API_BASE_URL);
  onStatus('Connecting to the server. The first visit may take a little longer...');
  while (Date.now() < deadline) {
    try {
      const response = await fetch(healthUrl, {
        signal: AbortSignal.timeout(Math.min(10000, deadline - Date.now())),
        cache: 'no-store',
      });
      if (response.ok && response.headers.get('content-type')?.includes('application/json')) {
        const data = await response.json();
        if (data.status === 'UP' && data.application === 'url-shortener') return;
      }
    } catch {
      // A sleeping backend may not answer the first health request.
    }
    const remaining = deadline - Date.now();
    if (remaining > 0) await new Promise(resolve => setTimeout(resolve, Math.min(3000, remaining)));
  }
  throw new Error('The server is taking longer than expected. Please try again.');
}
```

The page stays visible while a sleeping backend starts. The helper checks GET /health for up to about three minutes. Each fetch is bounded by ten seconds or the remaining time.

It requires successful JSON with status=UP and application=url-shortener. A Render HTML wake-up page does not qualify. After readiness, the helper sends the POST once.

> **Not a permanent keep-alive** These requests happen during submission. They stop at a deadline. A person can retry after the unavailable-server message; no background process keeps calling Render.


## Page 25: Clear styling and accessible feedback

| Part | Purpose |
| --- | --- |
| Label and URL input | Explain the data and support keyboard/form tools. |
| Disabled button while loading | Show work in progress and reduce repeat clicks. |
| Progress with role=status | Explain connection and creation delays. |
| Errors with role=alert | Make failures visible and announce them. |
| Result with aria-live | Announce the returned short link. |
| Responsive CSS | Stack controls on narrow screens and wrap long links. |
| Focus outlines | Help keyboard users see the active control. |

The frontend uses plain CSS, simple React state and browser APIs. There is no router, Redux store, component framework, or authentication context to learn.

App.css contains colours, layout, focus states, the loading indicator and the narrow-screen breakpoint. The blue/white interface follows the familiar style of your other projects.

### Each visible state has a reason

Idle lets the person type. Connecting explains a startup wait. Creating explains the POST. Success displays the link. Failure provides the next useful action.

> **Keep implementation details in the guide** Visitors need a URL field and a usable result. Database settings and cloud setup instructions do not belong inside the public form.


## Page 26: Trace failures through both sides

| Example | Where it stops / visible result |
| --- | --- |
| Missing web scheme | Browser checks or service validation; clear input error. |
| Blank direct API request | Bean Validation; HTTP 400. |
| Encoded address too long | Service validation; HTTP 400. |
| Unknown code | Lookup method; HTTP 404. |
| Backend still sleeping | Progress, then success or a bounded timeout. |
| Database unavailable | Generic public error; server logs contain details. |
| Clipboard denied | Result stays visible with manual-copy instructions. |

### Debug in this order

- Read the visible error and the browser Network request.
- Check API origin, method, path, status and response body.
- Read Spring startup/application logs.
- Check the database address and configuration without sharing passwords.
> **Preserve useful checks** A rejected URL needs an explanation, not removal of validation. CORS needs the correct intended origin. A save failure needs investigation while the unique column remains enforced.


## Page 27: Run with application.properties

backend/src/main/resources/application.properties.example | lines 1-10; excerpt
```
# Copy this file to application.properties for local development.
spring.application.name=url-shortener
server.port=8082
spring.datasource.url=jdbc:postgresql://localhost:5433/urlshortener
spring.datasource.username=postgres
spring.datasource.password=YOUR_LOCAL_POSTGRES_PASSWORD
spring.jpa.hibernate.ddl-auto=update
spring.jpa.open-in-view=false
app.base-url=http://localhost:8082
app.frontend-url=http://localhost:5190
```

Teaching example - fictional data, not another source file
```
From the project root:
mvn -f backend/pom.xml spring-boot:run

In another terminal:
cd frontend
npm ci
npm run dev
```

Enter the local database password in the real application.properties. The example file is safe to commit. No YAML or .env file is needed.

React uses port 5190 and Spring Boot 8082, separate from your other applications. PostgreSQL remains on 5433.

> **Local and cloud are separate** The two existing local URL rows were preserved. Uploading the code does not copy those rows into the cloud database.


## Page 28: What the checks actually cover

| Check | Evidence and scope |
| --- | --- |
| 26 backend JUnit invocations | MockMvc with real service logic and a mocked repository: validation, redirects, collisions, CORS and errors. |
| 26 local HTTP/database checks | Running Spring Boot with real PostgreSQL: new row saved, original links preserved, statuses and CORS. |
| Frontend production build | npm run build creates dist assets. |
| Browser checks | Local form/copy plus live Vercel submission, clipboard equality and navigation through the returned link to GitHub. |
| 22 public HTTPS checks | Live Render create/redirect flow, input errors, status codes and CORS. |

A mocked repository is useful for deterministic duplicate-code tests, but does not prove real database persistence. The separate Python script connects to PostgreSQL and checks the saved row.

backend/src/test/java/com/urlshortener/UrlShortenerApplicationTests.java | lines 89-98; excerpt
```
@Test void simultaneousCollisionRetriesTheSave() throws Exception {
    when(urls.existsByShortCode(anyString())).thenReturn(false, true, false);
    when(urls.saveAndFlush(any())).thenThrow(new DataIntegrityViolationException("duplicate code"))
            .thenReturn(new Url());
    http.perform(post("/api/urls/shorten").contentType("application/json")
            .content("{\"originalUrl\":\"https://example.com\"}"))
            .andExpect(status().isOk());
    verify(urls, times(2)).saveAndFlush(any());
}
```

> **Test data discipline** The local script removes only its own exact synthetic mapping and compares the pre-existing record IDs. Browser demo rows can remain for demonstration.


## Page 29: Privacy and realistic limits

Anyone who has a valid short link can follow it. There are no account checks, passwords for links, access tokens or administrator role. Treat it as a public address.

- A code is a lookup key; it does not encrypt the original URL.
- HTTPS protects traffic in transit; it does not establish that the destination is trustworthy.
- The service does not check website availability, scan for malware or moderate content.
- Original URLs are stored, so avoid entering private tokens or sensitive query parameters.
- There is no application expiry field. Database expiry or record deletion can still break links.
### Why there is no Spring Security module

The chosen feature is public shortening and public redirects. Adding login and account recovery would introduce a new workflow. Your other projects demonstrate authentication; this one demonstrates mapping, HTTP redirection and persistence.

| Concept | Meaning here |
| --- | --- |
| Shortening | Store an address under a smaller lookup code. |
| Encryption | Hide readable data using a key; this application does not do that. |
| Authentication | Identify a signed-in person; this public-link version does not require it. |

For example, shortening an address containing ?token=private does not remove that token from the saved destination. Someone who follows the short link receives the original destination in the redirect. Use ordinary public addresses when demonstrating the project.

> **Use accurate interview claims** This deployed version has no Redis, AI, analytics, distributed rate limiter or private-link feature. Describe the code that is actually present.


## Page 30: How the online pieces connect

[Vector diagram: deployment]
| Service | Role |
| --- | --- |
| GitHub | Source repository vamsi313/url-shortner-project. |
| Vercel | Build frontend; serve static HTML/CSS/JavaScript over HTTPS. |
| Render | Build Docker; run the Java backend. |
| PostgreSQL | Store url_shortener.urls mappings. |

Website: [https://url-shortener-vamsi313.vercel.app](https://url-shortener-vamsi313.vercel.app). API: [https://url-shortener-vamsi313.onrender.com/api](https://url-shortener-vamsi313.onrender.com/api).

Share the generated Render link returned by the API. Vercel does not own /{shortCode} or perform the database lookup.

> **Three settings connect the services** VITE_API_URL points React to Render /api. FRONTEND_URL permits the Vercel browser origin. PUBLIC_BASE_URL sets the origin used in generated short links.


## Page 31: Docker: build Java and run the JAR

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

The build stage uses Maven and a Java 17 JDK to download dependencies, compile source and package the executable JAR. The runtime stage copies that JAR into a Java runtime image.

A non-root shortener user runs the process. The prod profile loads production settings. JAVA_TOOL_OPTIONS bounds heap memory relative to the container and selects Serial GC.

> **Storage stays separate** The image contains code, not permanent mapping rows. PostgreSQL is a separate service. Vercel independently builds and serves the React frontend.


## Page 32: Properties, CORS and environments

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

The production file contains placeholders. Render supplies DB_URL, DB_USERNAME, DB_PASSWORD, PUBLIC_BASE_URL and FRONTEND_URL. There is no Redis setting.

The schema settings place this application table in url_shortener. That separates names, but does not create a separate account or server.

The browser calls a different HTTPS origin. CorsConfig must permit the exact frontend origin. CORS is a browser policy, not API authentication.

> **Build time versus runtime** VITE_API_URL is compiled into React and needs a frontend rebuild to change. Spring reads production properties when its process starts.


## Page 33: Every backend file and its methods

| File below com/urlshortener | What to study |
| --- | --- |
| UrlShortenerApplication.java | main starts Spring Boot. |
| controller/UrlController.java | shorten, redirect, health. |
| service/UrlShortenerService.java | shortenUrl, findOriginalUrl, validateUrl, generateCode. |
| repository/UrlRepository.java | findByShortCode, existsByShortCode; inherited saveAndFlush. |
| model/Url.java | Fields, constructors, onCreate and getters/setters. |
| model/dto/ShortenRequest.java | Input constraints and trimmed originalUrl. |
| model/dto/ShortenResponse.java | Constructor and accessors for shortUrl. |
| model/dto/ErrorResponse.java | Constructor and getter for message. |
| exception/ApiException.java | HttpStatus, message, getStatus. |
| exception/GlobalExceptionHandler.java | handleApi, handleValidation, handleJson, handleMissing, handleMethod, handleContentType, handleUnexpected. |
| config/CorsConfig.java | addCorsMappings permits the intended frontend. |

pom.xml declares dependencies and packaging. The properties example describes local settings. Production properties map private environment variables. Dockerfile packages the server.

> **Study exercise** Explain each file in one sentence. Trace one request through controller, service and repository before examining every accessor.


## Page 34: Frontend files and their interactions

| File | What to study |
| --- | --- |
| src/main.jsx | Mount App into the root element. |
| src/App.jsx | Input/result/loading/error/status state and handleShorten. |
| components/UrlForm.jsx | Controlled input, props, submit and disabled state. |
| components/ShortUrlResult.jsx | Result anchor, copyLink and copy feedback. |
| services/api.js | API_BASE_URL, waitForServer and shortenUrl. |
| src/App.css | Layout, colours, focus states, spinner and mobile rules. |
| index.html | Root element, title, description and favicon. |
| vite.config.js | React plugin and strict local port. |
| vercel.json | Vite framework, build and dist output. |
| package.json / lockfile | Scripts, dependencies and reproducible installation. |

Teaching example - fictional data, not another source file
```
main.jsx
  App
    UrlForm -> events -> App.handleShorten
    App.handleShorten -> api.shortenUrl -> Spring Boot
    App.shortUrl -> ShortUrlResult
```

> **Three authored components** App, UrlForm and ShortUrlResult are component functions. main.jsx is an entry file; api.js is a JavaScript helper module.


## Page 35: Interview questions in simple English

| Question | Answer to explain |
| --- | --- |
| What problem does it solve? | Map a long address to a code so visitors can share and follow a short link. |
| Why PostgreSQL? | Persist mappings beyond Java restarts and enforce code uniqueness. |
| How are codes generated? | Six random selections from letters and digits using SecureRandom. |
| What about two identical codes? | The unique column rejects the second save and the service retries. |
| Why HTTP 302? | Tell the browser to navigate to the Location destination. |
| Does React handle the redirect? | No. A shared backend link directly reaches Spring Boot. |
| Why remove Redis? | Keep one clear persistence path and fewer services to configure. |
| Does this encrypt a destination? | No. The short code is a database lookup key. |
| What does @Autowired do? | Spring assigns a managed dependency to the annotated field. |
| What if Render sleeps? | Bounded health checks run before one create request. |

> **Explain evidence honestly** Differentiate mocked JUnit checks, real PostgreSQL checks, public HTTPS checks and browser verification. Describe the current version rather than the original Redis implementation.


## Page 36: Revision sheet and practice plan

| Find this | In this file |
| --- | --- |
| Form submission and state | App.jsx -> handleShorten |
| Readiness and one POST | api.js -> waitForServer / shortenUrl |
| Create and redirect handlers | UrlController.java |
| Rules, generation, retry, lookup | UrlShortenerService.java |
| Columns and unique constraint | Url.java |
| Database finders | UrlRepository.java |
| Readable failures | GlobalExceptionHandler.java |
| Allowed browser origin | CorsConfig.java |
| Production startup | Dockerfile and application-prod.properties |

### Three short practice sessions

- Session 1: create and open a link. Explain the POST JSON and 302 Location.
- Session 2: explain @Autowired, entity fields, uniqueness and collision retries.
- Session 3: explain React props/state, readiness handling, CORS and cloud hosting.
Try a valid address, a missing scheme, an oversized URL and an unknown code. Watch the browser Network panel. Identify which checks happen in React and which still run in Spring.

> **Remember the full story** Paste -> React state -> POST JSON -> validate -> generate -> save PostgreSQL -> show link. Open link -> find row -> 302 Location -> browser opens the destination.
