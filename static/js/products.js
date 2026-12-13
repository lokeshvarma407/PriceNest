const form = document.getElementById("filters");
const results = document.getElementById("results");
const countBox = document.getElementById("count");
const chips = document.getElementById("chips");
const more = document.getElementById("more");
const sourceNote = document.getElementById("search-source");
const [minRange, maxRange, minBox, maxBox, sortBox] =
  ["range-min", "range-max", "min_price", "max_price", "sort"].map((id) => document.getElementById(id));
const PAGE = 24;
let products = [], shown = 0, latest = 0, timer;

function el(tag, className, text) {          // textContent keeps data from being read as HTML
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function card(p) {
  const box = el("article", "product-card");
  const img = el("img");
  img.src = p.image_url || "/static/images/fallback.svg"; img.alt = p.name; img.loading = "lazy";
  const body = el("div", "body");
  const title = el("h3"), link = el("a", "", p.name);
  const live = Boolean(p.product_url);
  link.href = live ? p.product_url : `/product/${p.id}`;
  if (live) { link.target = "_blank"; link.rel = "noopener noreferrer"; }
  title.append(link);
  const price = el("div");
  price.append(el("span", "price", p.price_display || (p.price ? rupees(p.price) : "Price unavailable")));
  if (p.discount) price.append(el("del", "", rupees(p.original_price)), " ", el("span", "discount", `${p.discount}% off`));
  const button = el("a", "btn btn-outline-brand btn-sm w-100", live ? "Open Google Shopping listing" : "View comparison");
  button.href = link.href;
  if (live) { button.target = "_blank"; button.rel = "noopener noreferrer"; }
  const detail = live
    ? (p.rating ? `${p.rating}★${p.reviews ? ` · ${p.reviews} reviews` : ""}` : (p.delivery || p.source))
    : `${p.sellers} seller${p.sellers === 1 ? "" : "s"}`;
  body.append(el("div", "muted small", live ? `${p.source} · Live listing` : `${p.brand} · ${p.category}`),
    title, price, el("div", "muted small mb-2", detail || ""), button);
  box.append(img, body);
  return box;
}

function showMore() {
  results.append(...products.slice(shown, shown + PAGE).map(card));
  shown = Math.min(shown + PAGE, products.length);
  more.hidden = shown >= products.length;
}

function params() {
  const p = new URLSearchParams();
  for (const [key, value] of new FormData(form)) if (value) p.set(key, value);
  return p;
}

function showChips(p) {
  const labels = { q: "Search", category: "Category", brand: "Brand", seller: "Seller",
    min_price: "Min ₹", max_price: "Max ₹", available: "In stock only" };
  chips.replaceChildren(...[...p].filter(([k]) => k in labels).map(([k, v]) => {
    const value = k === "seller" ? form.seller.selectedOptions[0].text : v;
    return el("span", "", k === "available" ? labels[k] : `${labels[k]}: ${value}`);
  }));
}

async function load() {
  const request = ++latest, p = params();
  showChips(p);
  history.replaceState(null, "", "?" + p);
  countBox.textContent = "Loading…";
  results.replaceChildren(...Array.from({ length: 6 }, () => el("div", "skeleton")));
  more.hidden = true;
  try {
    const response = await fetch("/api/products?" + p);
    const data = await response.json();
    if (request !== latest) return;          // an older, slower reply: ignore it
    if (!response.ok) throw new Error(data.error);
    products = data.products; shown = 0;
    countBox.textContent = data.live
      ? `${data.count} live Google Shopping result${data.count === 1 ? "" : "s"}`
      : `${data.count} sample product${data.count === 1 ? "" : "s"} found`;
    results.replaceChildren();
    if (!products.length) results.append(el("div", "empty", "No products match these filters."));
    showMore();
  } catch (error) {
    if (request !== latest) return;
    countBox.textContent = "";
    results.replaceChildren(el("div", "empty error", error.message || "Search failed. Please try again."));
  }
}

// Dual slider. The position is squared so low prices get more room.
const top_ = Number(document.querySelector(".dual-range").dataset.top);
const STEPS = 1000;
minRange.max = maxRange.max = STEPS;
const toPrice = (pos) => Math.round((pos / STEPS) ** 2 * top_);
const toPosition = (price) => Math.round(Math.sqrt(Math.min(price, top_) / top_) * STEPS);

function paint() {
  const fill = document.getElementById("fill");
  fill.style.left = (minRange.value / STEPS) * 100 + "%";
  fill.style.width = ((maxRange.value - minRange.value) / STEPS) * 100 + "%";
}
function syncSlider() {
  minRange.value = minBox.value ? toPosition(Number(minBox.value)) : 0;
  maxRange.value = maxBox.value ? toPosition(Number(maxBox.value)) : STEPS;
  paint();
}
function hasLiveQuery() { return Boolean(form.elements.q.value.trim()); }
function updateSearchMode() {
  const live = hasLiveQuery();
  if (live) clearTimeout(timer);
  document.querySelectorAll("[data-local-filter]").forEach((field) => { field.disabled = live; });
  sourceNote.textContent = live
    ? "Live Google Shopping search for India. Category, brand, seller and stock filters apply only to the sample catalog."
    : "Enter a search and submit to get live Google Shopping results. Browsing without a search shows the sample catalog.";
}
function later() {
  if (hasLiveQuery()) return;
  clearTimeout(timer); timer = setTimeout(load, 300);
}

[minRange, maxRange].forEach((slider) => slider.addEventListener("input", () => {
  if (Number(minRange.value) > Number(maxRange.value)) slider.value = slider === minRange ? maxRange.value : minRange.value;
  minBox.value = Number(minRange.value) === 0 ? "" : toPrice(minRange.value);
  maxBox.value = Number(maxRange.value) === STEPS ? "" : toPrice(maxRange.value);
  paint(); later();
}));
[minBox, maxBox].forEach((box) => box.addEventListener("input", () => { syncSlider(); later(); }));
form.elements.q.addEventListener("input", updateSearchMode);
["category", "brand", "seller", "available"].forEach((name) => form.elements[name].addEventListener("change", load));
sortBox.addEventListener("change", () => { if (!hasLiveQuery()) load(); });
form.addEventListener("submit", (e) => { e.preventDefault(); updateSearchMode(); load(); });
document.getElementById("clear").addEventListener("click", () => {
  form.reset(); syncSlider(); updateSearchMode(); load();
});
more.addEventListener("click", showMore);

// Start from the filters in the address bar (links from the home page).
for (const [key, value] of new URLSearchParams(location.search)) {
  const field = form.elements[key];
  if (!field) continue;
  if (field.type === "checkbox") field.checked = value === "1"; else field.value = value;
}
syncSlider();
updateSearchMode();
load();
