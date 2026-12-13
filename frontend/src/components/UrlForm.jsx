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
