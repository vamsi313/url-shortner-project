import React, { useState } from 'react';

function ShortUrlResult({ shortUrl }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    if (!shortUrl) return;
    navigator.clipboard.writeText(shortUrl).then(() => {
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    });
  };

  return (
    <div className="result-container">
      <div className="result-title">Your shortened URL:</div>
      <div className="result-row">
        <a 
          href={shortUrl} 
          target="_blank" 
          rel="noopener noreferrer" 
          className="short-url-link"
        >
          {shortUrl}
        </a>
        <button 
          onClick={handleCopy} 
          className={`copy-btn ${copied ? 'copied' : ''}`}
        >
          {copied ? 'Copied!' : 'Copy'}
        </button>
      </div>
    </div>
  );
}

export default ShortUrlResult;
