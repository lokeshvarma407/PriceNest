// Shared behaviour for every page.
const rupees = (v) => (v == null ? "—" : "₹" + Math.round(v).toLocaleString("en-IN"));

document.querySelectorAll(".toast").forEach((el) => bootstrap.Toast.getOrCreateInstance(el).show());

// Swap in a fallback picture when an image fails to load.
const useFallback = (img) => { if (!img.src.endsWith("fallback.svg")) img.src = "/static/images/fallback.svg"; };
document.addEventListener("error", (e) => { if (e.target.tagName === "IMG") useFallback(e.target); }, true);
document.querySelectorAll("img").forEach((img) => { if (img.complete && !img.naturalWidth) useFallback(img); });

document.querySelectorAll("form[data-confirm]").forEach((form) =>
  form.addEventListener("submit", (e) => { if (!confirm(form.dataset.confirm)) e.preventDefault(); }));
