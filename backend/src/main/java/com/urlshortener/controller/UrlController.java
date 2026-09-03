package com.urlshortener.controller;

import com.urlshortener.model.dto.ShortenRequest;
import com.urlshortener.model.dto.ShortenResponse;
import com.urlshortener.service.UrlShortenerService;
import jakarta.validation.Valid;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

import java.net.URI;
import java.util.HashMap;
import java.util.Map;
import java.util.Optional;

@RestController
public class UrlController {

    private final UrlShortenerService urlShortenerService;

    public UrlController(UrlShortenerService urlShortenerService) {
        this.urlShortenerService = urlShortenerService;
    }

    /**
     * API 1: Shorten URL
     * POST /api/urls/shorten
     */
    @PostMapping("/api/urls/shorten")
    public ResponseEntity<?> shortenUrl(@Valid @RequestBody ShortenRequest request) {
        if (request.getOriginalUrl() == null || request.getOriginalUrl().trim().isEmpty()) {
            Map<String, String> error = new HashMap<>();
            error.put("error", "URL cannot be empty");
            return ResponseEntity.status(HttpStatus.BAD_REQUEST).body(error);
        }

        if (!urlShortenerService.isValidUrl(request.getOriginalUrl())) {
            Map<String, String> error = new HashMap<>();
            error.put("error", "Please provide a valid URL starting with http:// or https://");
            return ResponseEntity.status(HttpStatus.BAD_REQUEST).body(error);
        }

        try {
            String shortUrl = urlShortenerService.shortenUrl(request.getOriginalUrl());
            return ResponseEntity.ok(new ShortenResponse(shortUrl));
        } catch (Exception e) {
            Map<String, String> error = new HashMap<>();
            error.put("error", "Failed to shorten URL: " + e.getMessage());
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(error);
        }
    }

    /**
     * API 2: Redirect
     * GET /{shortCode}
     */
    @GetMapping("/{shortCode}")
    public ResponseEntity<Void> redirectToOriginal(@PathVariable String shortCode) {
        // Prevent intercepting favicon or special requests if any
        if ("favicon.ico".equals(shortCode)) {
            return ResponseEntity.notFound().build();
        }

        Optional<String> originalUrlOptional = urlShortenerService.getOriginalUrl(shortCode);

        if (originalUrlOptional.isPresent()) {
            HttpHeaders headers = new HttpHeaders();
            headers.setLocation(URI.create(originalUrlOptional.get()));
            return new ResponseEntity<>(headers, HttpStatus.FOUND); // 302 Redirect
        } else {
            return ResponseEntity.status(HttpStatus.NOT_FOUND).build(); // 404 Not Found
        }
    }
}
