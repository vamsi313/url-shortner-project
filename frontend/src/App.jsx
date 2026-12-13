import { useState } from 'react';
import UrlForm from './components/UrlForm';
import ShortUrlResult from './components/ShortUrlResult';
import { shortenUrl } from './services/api';
import './App.css';

export default function App() {
  const [originalUrl, setOriginalUrl] = useState('');
  const [shortUrl, setShortUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [status, setStatus] = useState('');

  async function handleShorten(event) {
    event.preventDefault();
    setError('');
    setShortUrl('');
    const value = originalUrl.trim();
    try {
      const address = new URL(value);
      if (!['http:', 'https:'].includes(address.protocol) || !address.hostname
          || address.username || address.password) throw new Error();
    } catch {
      setError('Enter a complete http:// or https:// URL without embedded login details.');
      return;
    }
    setLoading(true);
    try {
      const result = await shortenUrl(value, setStatus);
      setShortUrl(result);
    } catch (failure) {
      setError(failure.name === 'TimeoutError'
        ? 'The request timed out. Please try again.'
        : failure.message || 'Could not reach the server. Please try again.');
    } finally {
      setLoading(false);
      setStatus('');
    }
  }

  return (
    <div className="app-shell">
      <header className="site-header">
        <a className="brand" href="/" aria-label="URL Shortener home">
          <span className="brand-icon" aria-hidden="true">↗</span> URL<span>Shortener</span>
        </a>
        <span className="header-note"><i /> Small links. Simple sharing.</span>
      </header>
      <main>
        <section className="intro">
          <p className="eyebrow">LESS LINK. MORE POSSIBILITY.</p>
          <h1>Long link?<br />Let's make it <span>simple.</span></h1>
          <p className="intro-copy">Turn a long web address into a clean, shareable link.<br className="desktop-break" /> Paste it below, shorten it, and pass it on.</p>
        </section>
        <section className="form-card" aria-labelledby="form-title">
          <div className="card-heading"><span className="small-icon" aria-hidden="true">↗</span><div><h2 id="form-title">A shorter way to share</h2><p>Your next small link starts here.</p></div></div>
          <UrlForm originalUrl={originalUrl} setOriginalUrl={setOriginalUrl}
            handleSubmit={handleShorten} isLoading={loading} />
          {loading && <p className="server-status" role="status"><span className="spinner" />{status}</p>}
          {error && <p className="error-msg" role="alert">{error}</p>}
          {shortUrl && <ShortUrlResult key={shortUrl} shortUrl={shortUrl} />}
          <p className="form-note">No account needed. Just paste, shorten, and share.</p>
        </section>
        <section className="steps" aria-label="How it works">
          <article><span>01</span><h3>Paste your link</h3><p>Use a complete web address beginning with http:// or https://.</p></article>
          <article><span>02</span><h3>Make it shorter</h3><p>We create a unique link that points to your original destination.</p></article>
          <article><span>03</span><h3>Share it anywhere</h3><p>Copy your link. Opening it takes visitors to the original page.</p></article>
        </section>
      </main>
      <footer>Made for the little things that make sharing easier.</footer>
    </div>
  );
}
