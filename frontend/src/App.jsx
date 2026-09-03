import React, { useState } from 'react';
import UrlForm from './components/UrlForm';
import ShortUrlResult from './components/ShortUrlResult';
import './App.css';

function App() {
  const [originalUrl, setOriginalUrl] = useState('');
  const [shortUrl, setShortUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  // Validates if URL has http:// or https:// protocol
  const isValidUrl = (url) => {
    try {
      const parsed = new URL(url);
      return parsed.protocol === 'http:' || parsed.protocol === 'https:';
    } catch {
      return false;
    }
  };

  const handleShorten = async (e) => {
    e.preventDefault();
    setError('');
    setShortUrl('');

    const trimmed = originalUrl.trim();

    // 1. Validate empty URL
    if (!trimmed) {
      setError('Please enter a URL.');
      return;
    }

    // 2. Validate URL format
    if (!isValidUrl(trimmed)) {
      setError('Please enter a valid URL (e.g., https://example.com).');
      return;
    }

    setLoading(true);

    try {
      // 3. Make Fetch API call to Spring Boot backend
      const response = await fetch('http://localhost:8080/api/urls/shorten', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ originalUrl: trimmed }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || 'Failed to shorten URL. Please try again.');
      }

      setShortUrl(data.shortUrl);
    } catch (err) {
      setError(err.message || 'Unable to connect to the backend server.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-container">
      <div className="header">
        <h1>URL Shortener</h1>
        <p>Convert long URLs into short, shareable links.</p>
      </div>

      <UrlForm
        originalUrl={originalUrl}
        setOriginalUrl={setOriginalUrl}
        handleSubmit={handleShorten}
        isLoading={loading}
      />

      {error && <div className="error-msg">{error}</div>}

      {shortUrl && <ShortUrlResult shortUrl={shortUrl} />}
    </div>
  );
}

export default App;
