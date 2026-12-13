package com.urlshortener;

import com.urlshortener.config.CorsConfig;
import com.urlshortener.controller.UrlController;
import com.urlshortener.model.Url;
import com.urlshortener.repository.UrlRepository;
import com.urlshortener.service.UrlShortenerService;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.boot.test.mock.mockito.MockBean;
import org.springframework.context.annotation.Import;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.test.web.servlet.MockMvc;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.util.Map;
import java.util.Optional;
import static org.hamcrest.Matchers.*;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@WebMvcTest(value = UrlController.class, properties = {
        "app.base-url=http://localhost:8082", "app.frontend-url=http://localhost:5190" })
@Import({UrlShortenerService.class, CorsConfig.class})
class UrlShortenerApplicationTests {
    @Autowired private MockMvc http;
    @Autowired private ObjectMapper json;
    @MockBean private UrlRepository urls;

    @Test void healthIdentifiesThisApplication() throws Exception {
        http.perform(get("/health")).andExpect(status().isOk())
                .andExpect(jsonPath("$.application").value("url-shortener"));
    }

    @Test void validUrlIsSavedAndReturnsSixCharacterLink() throws Exception {
        http.perform(post("/api/urls/shorten").contentType("application/json")
                .content(json.writeValueAsString(Map.of("originalUrl", "  https://example.com/path?q=1#section  "))))
                .andExpect(status().isOk()).andExpect(jsonPath("$.shortUrl", matchesPattern("http://localhost:8082/[a-zA-Z0-9]{6}")));
        verify(urls).saveAndFlush(argThat(url -> url.getOriginalUrl().equals("https://example.com/path?q=1#section")));
    }

    @Test void unicodePathIsEncodedForTheLocationHeader() throws Exception {
        http.perform(post("/api/urls/shorten").contentType("application/json")
                .content(json.writeValueAsString(Map.of("originalUrl", "https://example.com/caf\u00e9"))))
                .andExpect(status().isOk());
        verify(urls).saveAndFlush(argThat(url -> url.getOriginalUrl().endsWith("caf%C3%A9")));
    }

    @ParameterizedTest
    @ValueSource(strings = {"", "  ", "example.com", "http:/missing-host", "https://", "ftp://example.com",
            "javascript:alert(1)", "https://user:password@example.com", "https://example.com:70000", "https://example.com:0", "https://example.com/a b"})
    void invalidUrlsAreRejectedWithoutSaving(String value) throws Exception {
        http.perform(post("/api/urls/shorten").contentType("application/json")
                .content(json.writeValueAsString(Map.of("originalUrl", value))))
                .andExpect(status().isBadRequest()).andExpect(jsonPath("$.message").isString());
        verify(urls, never()).saveAndFlush(any());
    }

    @Test void missingAndMalformedJsonAreRejected() throws Exception {
        http.perform(post("/api/urls/shorten").contentType("application/json").content("{}"))
                .andExpect(status().isBadRequest());
        http.perform(post("/api/urls/shorten").contentType("application/json").content("{broken"))
                .andExpect(status().isBadRequest());
    }

    @Test void tooLongUrlIsRejected() throws Exception {
        http.perform(post("/api/urls/shorten").contentType("application/json")
                .content(json.writeValueAsString(Map.of("originalUrl", "https://example.com/" + "a".repeat(2048)))))
                .andExpect(status().isBadRequest());
    }

    @Test void existingCodeRedirectsWithoutReturningTheWebpage() throws Exception {
        when(urls.findByShortCode("aB3x9Z")).thenReturn(Optional.of(new Url("https://example.com/path?q=1", "aB3x9Z")));
        http.perform(get("/aB3x9Z")).andExpect(status().isFound())
                .andExpect(header().string("Location", "https://example.com/path?q=1"))
                .andExpect(header().string("Cache-Control", "no-store"));
    }

    @Test void unknownAndMalformedCodesReturn404() throws Exception {
        when(urls.findByShortCode("aB3x9Z")).thenReturn(Optional.empty());
        http.perform(get("/aB3x9Z")).andExpect(status().isNotFound());
        http.perform(get("/favicon.ico")).andExpect(status().isNotFound());
    }

    @Test void simultaneousCollisionRetriesTheSave() throws Exception {
        when(urls.existsByShortCode(anyString())).thenReturn(false, true, false);
        when(urls.saveAndFlush(any())).thenThrow(new DataIntegrityViolationException("duplicate code"))
                .thenReturn(new Url());
        http.perform(post("/api/urls/shorten").contentType("application/json")
                .content("{\"originalUrl\":\"https://example.com\"}"))
                .andExpect(status().isOk());
        verify(urls, times(2)).saveAndFlush(any());
    }

    @Test void repeatedCollisionsStopAfterTenAttempts() throws Exception {
        when(urls.existsByShortCode(anyString())).thenReturn(true);
        http.perform(post("/api/urls/shorten").contentType("application/json")
                .content("{\"originalUrl\":\"https://example.com\"}"))
                .andExpect(status().isServiceUnavailable());
        verify(urls, times(10)).existsByShortCode(anyString());
    }

    @Test void unexpectedErrorsDoNotExposeDatabaseDetails() throws Exception {
        when(urls.existsByShortCode(anyString())).thenThrow(new RuntimeException("private database detail"));
        http.perform(post("/api/urls/shorten").contentType("application/json")
                .content("{\"originalUrl\":\"https://example.com\"}"))
                .andExpect(status().isInternalServerError())
                .andExpect(content().string(not(containsString("private database detail"))));
    }

    @Test void unknownRoutesReturn404() throws Exception {
        http.perform(get("/api/missing/route")).andExpect(status().isNotFound());
    }

    @Test void wrongMethodReturns405() throws Exception {
        http.perform(get("/api/urls/shorten")).andExpect(status().isMethodNotAllowed())
                .andExpect(header().string("Allow", containsString("POST")));
    }

    @Test void wrongContentTypeReturns415() throws Exception {
        http.perform(post("/api/urls/shorten").contentType("text/plain").content("hello"))
                .andExpect(status().isUnsupportedMediaType());
    }

    @Test void corsAllowsTheConfiguredFrontend() throws Exception {
        http.perform(options("/api/urls/shorten").header("Origin", "http://localhost:5190")
                .header("Access-Control-Request-Method", "POST").header("Access-Control-Request-Headers", "content-type"))
                .andExpect(status().isOk()).andExpect(header().string("Access-Control-Allow-Origin", "http://localhost:5190"));
    }

    @Test void corsRejectsAnUnconfiguredOrigin() throws Exception {
        http.perform(options("/api/urls/shorten").header("Origin", "https://unconfigured.example")
                .header("Access-Control-Request-Method", "POST"))
                .andExpect(status().isForbidden());
    }
}
