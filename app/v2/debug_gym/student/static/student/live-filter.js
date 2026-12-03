// [Student Dev] Live filters: forms marked data-live-filter="#results" update the list while you type.
// Same approach as static/js/professor-catalog.js: the server renders only the results
// (?fragment=1), and the address bar keeps the filters so reload and Back still work.
document.querySelectorAll("form[data-live-filter]").forEach((form) => {
  const results = document.querySelector(form.dataset.liveFilter);
  const error = document.querySelector("[data-live-filter-error]");
  const clear = form.querySelector("[data-live-filter-clear]");
  if (!results) return;
  let controller;
  let sequence = 0;
  let timer;

  async function refresh() {
    clearTimeout(timer);
    const current = ++sequence;
    controller?.abort();
    controller = new AbortController();
    const query = new URLSearchParams(new FormData(form));
    for (const [name, value] of [...query]) if (!value) query.delete(name);
    const address = new URL(form.action || location.href);
    address.search = query.toString();
    const fragment = new URL(address);
    fragment.searchParams.set("fragment", "1");
    results.setAttribute("aria-busy", "true");
    if (error) error.hidden = true;
    try {
      const response = await fetch(fragment, { signal: controller.signal, credentials: "same-origin" });
      if (!response.ok || response.redirected) throw new Error("Filter request failed");
      const html = await response.text();
      if (current !== sequence) return;
      results.innerHTML = html;
      history.replaceState(null, "", address.pathname + address.search);
    } catch (problem) {
      if (current === sequence && problem.name !== "AbortError" && error) error.hidden = false;
    } finally {
      if (current === sequence) results.removeAttribute("aria-busy");
    }
  }

  form.addEventListener("submit", (event) => { event.preventDefault(); refresh(); });
  form.addEventListener("change", refresh);
  form.querySelectorAll('input[type="search"], input[type="text"]').forEach((input) => {
    input.addEventListener("input", () => {
      // Drop results still on their way, then wait for a short pause in typing.
      ++sequence; controller?.abort(); clearTimeout(timer);
      timer = setTimeout(refresh, 250);
    });
  });
  clear?.addEventListener("click", (event) => {
    event.preventDefault();
    form.reset();
    form.querySelectorAll("input[type=search], input[type=text]").forEach((input) => { input.value = ""; });
    form.querySelectorAll("select").forEach((select) => { select.selectedIndex = 0; });
    refresh();
  });
});
