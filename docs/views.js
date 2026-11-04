// The production page records PV using the official Busuanzi service.
(() => {
  const display = document.getElementById('page-views');
  const value = document.getElementById('busuanzi_value_page_pv');
  if (!display || !value) return;
  if (location.hostname !== 'xiaolanliu.github.io' || location.pathname !== '/weight-editor-blog/') {
    display.dataset.counterState = 'preview';
    return;
  }
  if (document.querySelector('script[data-blog-pv]')) return;
  display.dataset.counterState = 'loading';
  const observer = new MutationObserver(() => {
    if (/^\d+$/.test(value.textContent.trim())) {
      display.dataset.counterState = 'loaded';
      observer.disconnect(); clearTimeout(timer);
    }
  });
  observer.observe(value, {childList:true,characterData:true,subtree:true});
  const timer = setTimeout(() => {
    if (display.dataset.counterState !== 'loaded') display.dataset.counterState = 'unavailable';
    observer.disconnect();
  }, 8000);
  const script = document.createElement('script');
  script.async = true;
  script.dataset.blogPv = 'true';
  script.src = 'https://busuanzi.ibruce.info/busuanzi/2.3/busuanzi.pure.mini.js';
  script.onerror = () => {
    display.dataset.counterState = 'unavailable';
    observer.disconnect(); clearTimeout(timer);
  };
  document.head.appendChild(script);
})();
