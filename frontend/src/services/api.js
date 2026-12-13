export const API_BASE_URL = (import.meta.env.VITE_API_URL || 'http://localhost:8082/api').replace(/\/+$/, '');

// Only health checks are repeated. A create request is sent once.
async function waitForServer(onStatus) {
  const deadline = Date.now() + 180000;
  const healthUrl = new URL('/health', API_BASE_URL);
  onStatus('Connecting to the server. The first visit may take a little longer...');
  while (Date.now() < deadline) {
    try {
      const response = await fetch(healthUrl, {
        signal: AbortSignal.timeout(Math.min(10000, deadline - Date.now())),
        cache: 'no-store',
      });
      if (response.ok && response.headers.get('content-type')?.includes('application/json')) {
        const data = await response.json();
        if (data.status === 'UP' && data.application === 'url-shortener') return;
      }
    } catch {
      // A sleeping backend may not answer the first health request.
    }
    const remaining = deadline - Date.now();
    if (remaining > 0) await new Promise(resolve => setTimeout(resolve, Math.min(3000, remaining)));
  }
  throw new Error('The server is taking longer than expected. Please try again.');
}

export async function shortenUrl(originalUrl, onStatus) {
  await waitForServer(onStatus);
  onStatus('Creating your short link...');
  const response = await fetch(`${API_BASE_URL}/urls/shorten`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ originalUrl }),
    signal: AbortSignal.timeout(20000),
  });
  if (!response.headers.get('content-type')?.includes('application/json')) {
    throw new Error('The server returned an unexpected response. Please try again.');
  }
  const data = await response.json();
  if (!response.ok) throw new Error(data.message || 'Could not create the short link.');
  return data.shortUrl;
}
