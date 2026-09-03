import React from 'react';

function UrlForm({ originalUrl, setOriginalUrl, handleSubmit, isLoading }) {
  return (
    <form className="url-form" onSubmit={handleSubmit}>
      <input
        type="text"
        className="url-input"
        placeholder="Enter your long URL"
        value={originalUrl}
        onChange={(e) => setOriginalUrl(e.target.value)}
        disabled={isLoading}
      />
      <button 
        type="submit" 
        className="submit-btn" 
        disabled={isLoading}
      >
        {isLoading ? 'Shortening URL...' : 'Shorten URL'}
      </button>
    </form>
  );
}

export default UrlForm;
