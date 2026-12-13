package com.urlshortener.controller;

import com.urlshortener.model.dto.ShortenRequest;
import com.urlshortener.model.dto.ShortenResponse;
import com.urlshortener.service.UrlShortenerService;
import jakarta.validation.Valid;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.CacheControl;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import java.net.URI;
import java.util.Map;

@RestController
public class UrlController {
    @Autowired
    private UrlShortenerService service;

    @PostMapping("/api/urls/shorten")
    public ShortenResponse shorten(@Valid @RequestBody ShortenRequest request) {
        return new ShortenResponse(service.shortenUrl(request.getOriginalUrl()));
    }

    @GetMapping("/{shortCode}")
    public ResponseEntity<Void> redirect(@PathVariable String shortCode) {
        String originalUrl = service.findOriginalUrl(shortCode);
        return ResponseEntity.status(HttpStatus.FOUND)
                .location(URI.create(originalUrl)).cacheControl(CacheControl.noStore()).build();
    }

    @GetMapping("/health")
    public Map<String, String> health() {
        return Map.of("status", "UP", "application", "url-shortener");
    }
}
