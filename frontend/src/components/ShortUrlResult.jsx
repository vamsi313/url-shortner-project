import { useState } from 'react';
import Icon from './Icon';

export default function ShortUrlResult({ shortUrl }) {
  const [copied, setCopied] = useState(false);
  const [error, setError] = useState('');

  async function copyLink() {
    setError('');
    try {
      await navigator.clipboard.writeText(shortUrl);
      setCopied(true);
    } catch {
      setError('Copy is unavailable here. Select the link and copy it manually.');
    }
  }

  return (
    <div className="result-container" aria-live="polite">
      <p className="result-title"><span><Icon name="check" size={14} /></span> SHORT, SWEET, READY TO SHARE.</p>
      <div className="result-row">
        <a href={shortUrl} target="_blank" rel="noopener noreferrer">{shortUrl}</a>
        <button type="button" className="copy-btn" onClick={copyLink}><Icon name={copied ? 'check' : 'copy'} size={16} />{copied ? 'Copied!' : 'Copy link'}</button>
      </div>
      {error && <p className="copy-error" role="alert">{error}</p>}
    </div>
  );
}
