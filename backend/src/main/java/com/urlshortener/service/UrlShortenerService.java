package com.urlshortener.service;

import com.urlshortener.model.Url;
import com.urlshortener.repository.UrlRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Service;

import java.net.MalformedURLException;
import java.net.URISyntaxException;
import java.net.URL;
import java.security.SecureRandom;
import java.time.Duration;
import java.util.Optional;

@Service
public class UrlShortenerService {

    private static final Logger logger = LoggerFactory.getLogger(UrlShortenerService.class);

    // Characters used to generate Base62-style short codes (a-z, A-Z, 0-9)
    private static final String ALPHABET = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";
    private static final int CODE_LENGTH = 6;
    private static final SecureRandom RANDOM = new SecureRandom();

    private final UrlRepository urlRepository;
    private final StringRedisTemplate redisTemplate;

    @Value("${app.base-url:http://localhost:8080}")
    private String baseUrl;

    @Value("${app.redis.ttl-seconds:3600}")
    private long redisTtlSeconds;

    public UrlShortenerService(UrlRepository urlRepository, StringRedisTemplate redisTemplate) {
        this.urlRepository = urlRepository;
        this.redisTemplate = redisTemplate;
    }

    /**
     * Validates that the input string is a valid HTTP/HTTPS URL.
     */
    public boolean isValidUrl(String url) {
        if (url == null || url.trim().isEmpty()) {
            return false;
        }
        String trimmed = url.trim();
        try {
            URL u = new URL(trimmed);
            u.toURI();
            return "http".equalsIgnoreCase(u.getProtocol()) || "https".equalsIgnoreCase(u.getProtocol());
        } catch (MalformedURLException | URISyntaxException e) {
            return false;
        }
    }

    /**
     * Generates a 6-character random alphanumeric short code.
     */
    private String generateRandomCode() {
        StringBuilder sb = new StringBuilder(CODE_LENGTH);
        for (int i = 0; i < CODE_LENGTH; i++) {
            sb.append(ALPHABET.charAt(RANDOM.nextInt(ALPHABET.length())));
        }
        return sb.toString();
    }

    /**
     * Shortens a given original URL and saves it to PostgreSQL.
     */
    public String shortenUrl(String originalUrl) {
        String trimmedUrl = originalUrl.trim();

        // 1. Generate unique shortCode
        String shortCode;
        int maxAttempts = 10;
        int attempt = 0;
        do {
            shortCode = generateRandomCode();
            attempt++;
            if (attempt > maxAttempts) {
                throw new RuntimeException("Could not generate a unique short code. Please try again.");
            }
        } while (urlRepository.existsByShortCode(shortCode));

        // 2. Save in PostgreSQL
        Url urlEntity = new Url(trimmedUrl, shortCode);
        urlRepository.save(urlEntity);

        // 3. Pre-cache in Redis (Cache-aside optimization)
        try {
            redisTemplate.opsForValue().set(shortCode, trimmedUrl, Duration.ofSeconds(redisTtlSeconds));
            logger.info("Pre-cached shortCode [{}] in Redis", shortCode);
        } catch (Exception e) {
            logger.warn("Redis write failed for [{}]. Proceeding without cache: {}", shortCode, e.getMessage());
        }

        // 4. Return full shortened URL
        return baseUrl + "/" + shortCode;
    }

    /**
     * Retrieves the original URL implementing the Cache-Aside pattern:
     * 1. Check Redis (Cache Hit -> Return immediately)
     * 2. If Cache Miss -> Query PostgreSQL
     * 3. If found in PostgreSQL -> Store in Redis with TTL and return
     * 4. If not found in PostgreSQL -> Return empty Optional
     */
    public Optional<String> getOriginalUrl(String shortCode) {
        // Step 1: Check Redis
        try {
            String cachedUrl = redisTemplate.opsForValue().get(shortCode);
            if (cachedUrl != null && !cachedUrl.isEmpty()) {
                logger.info("⚡ REDIS CACHE HIT for shortCode [{}] -> {}", shortCode, cachedUrl);
                return Optional.of(cachedUrl);
            }
        } catch (Exception e) {
            logger.warn("Redis read failed for [{}], falling back to database: {}", shortCode, e.getMessage());
        }

        logger.info("🐢 REDIS CACHE MISS for shortCode [{}]. Querying PostgreSQL...", shortCode);

        // Step 2: Query PostgreSQL
        Optional<Url> optionalUrl = urlRepository.findByShortCode(shortCode);

        if (optionalUrl.isPresent()) {
            String originalUrl = optionalUrl.get().getOriginalUrl();
            logger.info("Found in PostgreSQL for shortCode [{}] -> {}", shortCode, originalUrl);

            // Step 3: Populate Redis cache for subsequent lookups
            try {
                redisTemplate.opsForValue().set(shortCode, originalUrl, Duration.ofSeconds(redisTtlSeconds));
                logger.info("Cached shortCode [{}] in Redis with TTL {} seconds", shortCode, redisTtlSeconds);
            } catch (Exception e) {
                logger.warn("Could not save to Redis for [{}]: {}", shortCode, e.getMessage());
            }

            return Optional.of(originalUrl);
        }

        // Step 4: Not found
        logger.info("Short code [{}] not found in PostgreSQL database", shortCode);
        return Optional.empty();
    }
}
