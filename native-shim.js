/* Native helpers for the Android app: file download/save, print, and iframe support.
   The original HTML is not changed; this file only adds the missing browser features. */
(function () {
  var topWin = window;
  function plugins() { return (topWin.Capacitor && topWin.Capacitor.Plugins) || {}; }
  function isNative() { return !!(topWin.Capacitor && topWin.Capacitor.isNativePlatform && topWin.Capacitor.isNativePlatform()); }
  if (!isNative()) return;

  function toBase64(blob) {
    return new Promise(function (ok, no) {
      var r = new FileReader();
      r.onload = function () { var s = String(r.result); ok(s.slice(s.indexOf(',') + 1)); };
      r.onerror = no;
      r.readAsDataURL(blob);
    });
  }

  function saveAndShare(w, href, name) {
    name = (name || 'file').replace(/[\\/:*?"<>|]+/g, '_');
    return w.fetch(href).then(function (r) { return r.blob(); }).then(toBase64).then(function (b64) {
      var P = plugins();
      return P.Filesystem.writeFile({ path: name, data: b64, directory: 'CACHE' }).then(function (res) {
        return P.Share.share({ title: name, dialogTitle: name, url: res.uri });
      });
    }).catch(function (e) {
      if (e && /cancel/i.test(String(e.message || e))) return;
      try { w.alert('SAVE FAILED: ' + (e && e.message ? e.message : e)); } catch (x) {}
    });
  }

  function isDl(a) {
    return a && a.tagName === 'A' && a.hasAttribute('download') && /^(blob:|data:)/.test(a.href || '');
  }

  function patch(w) {
    try {
      if (!w || w.__nativePatched) return;
      w.__nativePatched = true;

      var origClick = w.HTMLAnchorElement.prototype.click;
      w.HTMLAnchorElement.prototype.click = function () {
        if (isDl(this)) { saveAndShare(w, this.href, this.getAttribute('download')); return; }
        return origClick.apply(this, arguments);
      };

      var origDispatch = w.EventTarget.prototype.dispatchEvent;
      w.EventTarget.prototype.dispatchEvent = function (ev) {
        if (ev && ev.type === 'click' && isDl(this)) { saveAndShare(w, this.href, this.getAttribute('download')); return true; }
        return origDispatch.apply(this, arguments);
      };

      w.document.addEventListener('click', function (e) {
        var a = e.target && e.target.closest ? e.target.closest('a') : null;
        if (isDl(a)) { e.preventDefault(); e.stopPropagation(); saveAndShare(w, a.href, a.getAttribute('download')); }
      }, true);

      w.print = function () {
        var P = plugins();
        var name = (w.document.title || 'Report').replace(/[\\/:*?"<>|]+/g, '_');
        if (!P.PrintPlugin) return;
        if (w === topWin) { P.PrintPlugin.printCurrent({ name: name }); return; }
        var html = '<!DOCTYPE html>' + w.document.documentElement.outerHTML;
        P.PrintPlugin.printHtml({ html: html, name: name });
      };

      var origAlert = w.alert;
      w.confirm = w.confirm || function () { return true; };
    } catch (e) { /* cross-origin or not ready: ignore */ }
  }

  function hook(f) {
    var go = function () { try { if (f.contentWindow) patch(f.contentWindow); } catch (e) {} };
    f.addEventListener('load', go);
    go();
  }

  patch(window);
  function scan(root) { (root.querySelectorAll ? root.querySelectorAll('iframe') : []).forEach(hook); }
  new MutationObserver(function (muts) {
    muts.forEach(function (m) {
      m.addedNodes.forEach(function (n) {
        if (n.tagName === 'IFRAME') hook(n); else if (n.querySelectorAll) scan(n);
      });
    });
  }).observe(document.documentElement, { childList: true, subtree: true });
  document.addEventListener('DOMContentLoaded', function () { scan(document); });
})();
