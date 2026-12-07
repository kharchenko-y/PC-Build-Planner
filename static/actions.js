const printButton = document.querySelector("[data-print]");
if (printButton) {
  printButton.hidden = false;
  printButton.addEventListener("click", () => window.print());
}

const filter = document.querySelector("#catalogue-filter");
if (filter) {
  const results = document.querySelector("#catalogue-results");
  const categories = document.querySelector(".cat-nav");
  const status = document.querySelector("#catalogue-status");
  let pending;

  filter.addEventListener("submit", async event => {
    event.preventDefault();
    pending?.abort();
    pending = new AbortController();
    const request = pending;
    const search = new URLSearchParams(new FormData(filter));
    results.setAttribute("aria-busy", "true");
    status.textContent = "Searching…";

    try {
      const location = "/components?" + search;
      const response = await fetch(location, { signal: request.signal });
      if (!response.ok) throw new Error("Search request failed");
      const markup = await response.text();
      if (request.signal.aborted) return;
      const updated = new DOMParser().parseFromString(markup, "text/html");
      const updatedResults = updated.querySelector("#catalogue-results");
      const updatedCategories = updated.querySelector(".cat-nav");
      if (!updatedResults || !updatedCategories) throw new Error("Search results are missing");
      results.replaceChildren(...updatedResults.childNodes);
      categories.replaceChildren(...updatedCategories.childNodes);
      status.textContent = "Search results updated.";
      history.replaceState(null, "", location);
    } catch (error) {
      if (!request.signal.aborted) {
        status.textContent = "Search could not load. Opening the full results page.";
        location.assign("/components?" + search);
      }
    } finally {
      if (pending === request) results.removeAttribute("aria-busy");
    }
  });
}
