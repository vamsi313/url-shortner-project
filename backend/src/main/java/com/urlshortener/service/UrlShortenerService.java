package com.urlshortener.service;

import com.urlshortener.exception.ApiException;
import com.urlshortener.model.Url;
import com.urlshortener.repository.UrlRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import java.net.URI;
import java.net.URISyntaxException;
import java.security.SecureRandom;
import java.util.Optional;

@Service
public class UrlShortenerService {
    private static final String CHARACTERS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";
    private static final SecureRandom RANDOM = new SecureRandom();

    @Autowired
    private UrlRepository urls;

    @Value("${app.base-url}")
    private String baseUrl;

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

    private String generateCode() {
        StringBuilder code = new StringBuilder();
        for (int index = 0; index < 6; index++) {
            code.append(CHARACTERS.charAt(RANDOM.nextInt(CHARACTERS.length())));
        }
        return code.toString();
    }
}
