// The public publication repository is the only target; no credentials are sent.
(() => {
  const badge = document.getElementById('github-star');
  const counter = document.getElementById('github-star-count');
  if (!badge || !counter) return;
  const key = 'weight-editor-blog:stars:v1';
  const ttl = 15 * 60 * 1000;
  const valid = n => Number.isSafeInteger(n) && n >= 0;
  const show = (count, state) => {
    counter.textContent = String(count);
    badge.dataset.counterState = state;
    badge.setAttribute('aria-label', `在GitHub给博客点Star，当前${count}个Star（新窗口）`);
    badge.title = `GitHub上有${count}个Star，点击支持博客`;
  };
  try {
    const cached = JSON.parse(localStorage.getItem(key));
    const age = Date.now() - cached?.at;
    if (valid(cached?.count) && age >= 0 && age < ttl) {
      show(cached.count, 'cached');
      return;
    }
  } catch { /* Storage may be disabled; the public request still works. */ }
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 5000);
  fetch('https://api.github.com/repos/xiaolanliu/weight-editor-blog', {
    credentials: 'omit', referrerPolicy: 'no-referrer',
    headers: {Accept: 'application/vnd.github+json'}, signal: controller.signal
  }).then(async response => {
    if (!response.ok) throw new Error('GitHub statistics unavailable');
    const data = await response.json();
    if (!valid(data.stargazers_count)) throw new Error('Invalid star count');
    show(data.stargazers_count, 'loaded');
    try { localStorage.setItem(key, JSON.stringify({count: data.stargazers_count, at: Date.now()})); } catch {}
  }).catch(() => {
    counter.textContent = '—';
    badge.dataset.counterState = 'unavailable';
    badge.title = '暂时无法读取Star数，仍可点击前往GitHub';
  }).finally(() => clearTimeout(timer));
})();
