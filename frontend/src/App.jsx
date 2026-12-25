import { useState } from 'react';
import UrlForm from './components/UrlForm';
import ShortUrlResult from './components/ShortUrlResult';
import { shortenUrl } from './services/api';
import Icon from './components/Icon';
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
      <a className="skip-link" href="#shorten-workspace">Skip to URL shortener</a>
      <header className="site-header">
        <a className="brand" href="/" aria-label="QuickLink home">
          <span className="brand-icon"><Icon size={23} /></span> Quick<span>Link</span><span className="brand-period">.</span>
        </a>
        <span className="header-note"><i /> LESS FRICTION. MORE CONNECTION.</span>
      </header>
      <main>
        <section className="intro">
          <p className="eyebrow"><span /> SMALL LINKS. BIG POSSIBILITIES.</p>
          <h1>Long story.<br /><span>Short link.</span></h1>
          <p className="intro-copy">Give your next destination a shorter address.<br className="desktop-break" /> Clean links. Easy sharing. Straight to the point.</p>
          <div className="intro-tags"><span><Icon name="bolt" size={14} /> Simple by design</span><span><Icon name="shield" size={14} /> HTTP &amp; HTTPS</span><span><Icon name="globe" size={14} /> No account needed</span></div>
        </section>
        <section className="form-card" id="shorten-workspace" aria-labelledby="form-title">
          <div className="workspace-bar"><div className="window-dots"><i /><i /><i /></div><span>THE LINK WORKSPACE</span><span className="workspace-number">01 / CREATE</span></div>
          <div className="workspace-content">
          <div className="card-heading"><span className="small-icon"><Icon size={24} /></span><div><h2 id="form-title">Make room for a shorter link.</h2><p>Paste a destination. We’ll take it from here.</p></div></div>
          <UrlForm originalUrl={originalUrl} setOriginalUrl={setOriginalUrl}
            handleSubmit={handleShorten} isLoading={loading} />
          {loading && <p className="server-status" role="status"><span className="spinner" />{status}</p>}
          {error && <p className="error-msg" role="alert">{error}</p>}
          {shortUrl && <ShortUrlResult key={shortUrl} shortUrl={shortUrl} />}
          <p className="form-note"><Icon name="shield" size={14} /> Just the link. No sign-up, no extra steps.</p>
          </div>
        </section>
        <section className="steps" aria-label="How it works">
          <article><div className="step-top"><span>01</span><Icon size={20} /></div><h3>Drop a destination.</h3><p>Start with any complete HTTP or HTTPS web address.</p></article>
          <article><div className="step-top"><span>02</span><Icon name="bolt" size={20} /></div><h3>Keep the essentials.</h3><p>Get a unique short link to your original destination.</p></article>
          <article><div className="step-top"><span>03</span><Icon name="arrow" size={20} /></div><h3>Send it into the world.</h3><p>Copy, share, and take people straight where they need to go.</p></article>
        </section>
      </main>
      <footer><span className="footer-brand"><Icon size={16} /> QuickLink</span><span>A little less link. A lot less friction.</span><a href="#shorten-workspace">MAKE A LINK <Icon name="arrow" size={14} /></a></footer>
    </div>
  );
}
