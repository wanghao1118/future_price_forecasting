// Modern, certificate-verified TLS for macOS hosts whose system Python uses old LibreSSL.
// Request credentials travel on stdin, never argv or a temporary file.
let input = '';
for await (const chunk of process.stdin) input += chunk;
try {
  const request = JSON.parse(input);
  const maxBytes = Math.min(Number(request.max_bytes) || 12 * 1024 * 1024, 32 * 1024 * 1024);
  const url = new URL(request.url);
  if (url.protocol !== 'https:') throw new Error('https_required');
  const response = await fetch(url, {
    method: request.method || 'GET', headers: request.headers || {},
    body: request.body, signal: AbortSignal.timeout(request.timeout_ms || 25000),
  });
  const chunks = [];
  let size = 0;
  for await (const chunk of response.body || []) {
    size += chunk.length;
    if (size > maxBytes) throw new Error('response_too_large');
    chunks.push(chunk);
  }
  const headers = {};
  for (const name of ['Content-Type', 'Last-Modified', 'ETag', 'Mcp-Session-Id']) {
    if (response.headers.has(name)) headers[name] = response.headers.get(name);
  }
  process.stdout.write(JSON.stringify({status: response.status, headers,
    body_base64: Buffer.concat(chunks).toString('base64')}));
} catch (error) {
  process.stdout.write(JSON.stringify({error: error.name, code: error.cause?.code || null}));
  process.exitCode = 1;
}
