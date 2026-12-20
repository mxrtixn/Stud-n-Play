FQ.define('api',function(require,module,exports){
"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.prettyXp = exports.post = void 0;
exports.api = api;
exports.initials = initials;
async function api(path, options = {}) {
  const controller = new AbortController();
  const timeout = path.includes('/voice/transcribe') ? 55000 : path.includes('/message') ? 13000 : 18000;
  const timer = setTimeout(() => controller.abort(), timeout);
  try {
    const response = await fetch('/api' + path, {
      ...options, signal: controller.signal, credentials: 'same-origin',
      headers: options.body instanceof FormData ? options.headers : {'Content-Type':'application/json', ...(options.headers || {})}, cache:'no-store'
    });
    const ct = response.headers.get('content-type') || '';
    const data = ct.includes('application/json') ? await response.json() : await response.text();
    if (!response.ok) {
      const d = typeof data === 'object' && data ? data.detail : data;
      const message = typeof d === 'string' ? d : Array.isArray(d) ? d.map(x=>x.msg).join('; ') : 'Server busy. Please try again.';
      throw Object.assign(new Error(message || 'Server busy. Please try again.'), {status:response.status});
    }
    return data;
  } catch (e) {
    if (controller.signal.aborted) throw new Error('The request took too long. Your saved progress is safe; try again.');
    if (e instanceof TypeError) throw new Error('Connection interrupted. Check the network and try again.');
    throw e;
  } finally {clearTimeout(timer);}
}
const post = (url, data) => api(url, { method: 'POST', body: JSON.stringify(data) });
exports.post = post;
function initials(name) {
    return name.trim().split(/\s+/).slice(0, 2).map(x => x.charAt(0).toUpperCase()).join('');
}
const prettyXp = (n) => new Intl.NumberFormat('en-US').format(n);
exports.prettyXp = prettyXp;

});