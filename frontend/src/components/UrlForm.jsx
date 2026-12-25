import Icon from './Icon';

export default function UrlForm({ originalUrl, setOriginalUrl, handleSubmit, isLoading }) {
  return (
    <form onSubmit={handleSubmit}>
      <label htmlFor="original-url">Your long URL</label>
      <div className="input-row">
        <div className="url-input-wrap"><Icon size={20} /><input id="original-url" type="url" placeholder="https://example.com/something-worth-sharing"
          value={originalUrl} onChange={event => setOriginalUrl(event.target.value)}
          required maxLength={2048} disabled={isLoading} autoComplete="url" spellCheck="false" /></div>
        <button type="submit" disabled={isLoading}>
          {isLoading ? 'Creating...' : 'Shorten link'} <Icon name="arrow" size={19} />
        </button>
      </div>
    </form>
  );
}
