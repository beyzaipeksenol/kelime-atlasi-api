const API_URL = "/api/kelimeler";
const THEME_KEY = "kelime-atlasi-theme";
const FAVORITES_KEY = "kelime-atlasi-favorites";

const searchForm = document.querySelector("#search-form");
const wordList = document.querySelector("#word-list");
const resultCount = document.querySelector("#result-count");
const statusMessage = document.querySelector("#status-message");
const storageWarning = document.querySelector("#storage-warning");
const favoritesOnly = document.querySelector("#favorites-only");
const wordDialog = document.querySelector("#word-dialog");
const wordForm = document.querySelector("#word-form");
const formError = document.querySelector("#form-error");
const dialogTitle = document.querySelector("#dialog-title");
const saveButton = document.querySelector("#save-word");

const collator = new Intl.Collator("tr", {
  sensitivity: "base",
  usage: "sort",
});

let editingWordId = null;
let favorites = loadFavorites();

function loadFavorites() {
  try {
    const savedValue = localStorage.getItem(FAVORITES_KEY);
    if (savedValue === null) {
      return new Set();
    }

    const saved = JSON.parse(savedValue);
    if (!Array.isArray(saved)) {
      showStorageWarning("Favori verileri okunamadı; tarayıcı depolama alanını kontrol edin.");
      return new Set();
    }
    return new Set(saved.map(String));
  } catch (error) {
    showStorageWarning("Favoriler okunamadı; tarayıcı depolama alanını kontrol edin.");
    return new Set();
  }
}

function saveFavorites() {
  try {
    localStorage.setItem(FAVORITES_KEY, JSON.stringify([...favorites]));
  } catch (error) {
    showStorageWarning("Favoriler kaydedilemedi; tarayıcı depolama alanını kontrol edin.");
  }
}

function showStorageWarning(message) {
  storageWarning.textContent = message;
  storageWarning.hidden = false;
}

function setStatus(message, isError = false) {
  statusMessage.textContent = message;
  statusMessage.classList.toggle("is-error", isError);
  statusMessage.hidden = !message;
}

async function readResponse(response) {
  const contentType = response.headers.get("content-type") || "";
  let body = null;

  if (contentType.includes("application/json")) {
    body = await response.json();
  }

  if (!response.ok) {
    throw new Error(body?.hata || `İstek tamamlanamadı (HTTP ${response.status}).`);
  }

  return body;
}

function makeElement(tagName, className, text) {
  const element = document.createElement(tagName);
  if (className) {
    element.className = className;
  }
  if (text !== undefined) {
    element.textContent = text;
  }
  return element;
}

function addIconButton(label, symbol, className, onClick) {
  const button = makeElement("button", `icon-button ${className}`, symbol);
  button.type = "button";
  button.setAttribute("aria-label", label);
  button.title = label;
  button.addEventListener("click", onClick);
  return button;
}

function createWordCard(word) {
  const card = makeElement("article", "word-card");
  const topLine = makeElement("div", "card-topline");
  topLine.append(
    makeElement("span", "word-length", `${word.harf_sayisi} HARF`),
    makeElement("span", "category-tag", word.kategori || "Kategorisiz"),
  );

  const title = makeElement("h3", "word-title", word.kelime);
  const meaning = makeElement("p", "word-meaning", word.anlam);
  const origin = makeElement(
    "p",
    "word-origin",
    word.koken ? `Köken: ${word.koken}` : "Köken bilgisi belirtilmemiş",
  );
  const originLabel = makeElement("strong", "", "Köken");
  origin.replaceChildren(originLabel, document.createTextNode(
    word.koken ? ` ${word.koken}` : " bilgisi belirtilmemiş",
  ));

  const bottom = makeElement("div", "card-bottom");
  const tags = makeElement("div", "word-tags");
  tags.append(
    makeElement("span", "difficulty-tag", word.zorluk || "Zorluk belirtilmemiş"),
  );
  bottom.append(tags);

  const actions = makeElement("div", "card-actions");
  const isFavorite = favorites.has(String(word.id));
  const favoriteButton = addIconButton(
    isFavorite ? "Favorilerden çıkar" : "Favorilere ekle",
    isFavorite ? "♥" : "♡",
    `favorite-button${isFavorite ? " is-favorite" : ""}`,
    () => toggleFavorite(word.id),
  );
  const editButton = addIconButton("Kelimeyi düzenle", "✎", "edit-button", () => {
    openWordDialog(word);
  });
  const deleteButton = addIconButton("Kelimeyi sil", "⌫", "delete-button", () => {
    deleteWord(word);
  });
  actions.append(favoriteButton, editButton, deleteButton);
  bottom.append(actions);
  card.append(topLine, title, meaning, origin, bottom);
  return card;
}

function renderEmptyState(title, description) {
  const empty = makeElement("div", "empty-state");
  empty.append(
    makeElement("span", "empty-symbol", "⌕"),
    makeElement("h3", "", title),
    makeElement("p", "", description),
  );
  wordList.replaceChildren(empty);
}

function renderWords(words) {
  const filteredWords = favoritesOnly.checked
    ? words.filter((word) => favorites.has(String(word.id)))
    : words;

  filteredWords.sort((first, second) =>
    collator.compare(first.kelime, second.kelime) || first.id - second.id,
  );
  resultCount.textContent = `${filteredWords.length} kelime bulundu`;
  setStatus("");

  if (filteredWords.length === 0) {
    renderEmptyState(
      favoritesOnly.checked ? "Henüz favorin yok." : "Bu aramada kelime bulunamadı.",
      favoritesOnly.checked
        ? "Beğendiğin kelimeleri kalp simgesiyle favorilerine ekleyebilirsin."
        : "Arama ölçütlerini değiştir ya da filtreleri temizle.",
    );
    return;
  }

  const cards = filteredWords.map(createWordCard);
  wordList.replaceChildren(...cards);
}

function makeSearchUrl() {
  const formData = new FormData(searchForm);
  const query = new URLSearchParams();

  for (const [name, value] of formData.entries()) {
    const normalizedValue = String(value).trim();
    if (normalizedValue) {
      query.set(name, normalizedValue);
    }
  }

  const suffix = query.toString();
  return suffix ? `${API_URL}?${suffix}` : API_URL;
}

async function loadWords() {
  resultCount.textContent = "Kelimeler yükleniyor";
  setStatus("Sözlük kayıtları getiriliyor…");
  wordList.setAttribute("aria-busy", "true");

  try {
    const response = await fetch(makeSearchUrl(), {
      headers: { Accept: "application/json" },
    });
    const words = await readResponse(response);
    renderWords(words);
  } catch (error) {
    resultCount.textContent = "Kayıtlar yüklenemedi";
    wordList.replaceChildren();
    setStatus(error.message || "Sözlük yüklenirken bir hata oluştu.", true);
  } finally {
    wordList.removeAttribute("aria-busy");
  }
}

function toggleFavorite(wordId) {
  const id = String(wordId);
  if (favorites.has(id)) {
    favorites.delete(id);
  } else {
    favorites.add(id);
  }
  saveFavorites();
  loadWords();
}

function openWordDialog(word = null) {
  editingWordId = word ? word.id : null;
  wordForm.reset();
  formError.textContent = "";
  formError.hidden = true;
  dialogTitle.textContent = word ? "Kelimeyi düzenle" : "Yeni kelime";
  saveButton.textContent = word ? "Değişiklikleri kaydet" : "Kaydet";

  if (word) {
    for (const [field, value] of Object.entries({
      kelime: word.kelime,
      anlam: word.anlam,
      koken: word.koken || "",
      kategori: word.kategori || "",
      zorluk: word.zorluk || "",
    })) {
      wordForm.elements.namedItem(field).value = value;
    }
  }

  wordDialog.showModal();
  wordForm.elements.namedItem("kelime").focus();
}

async function saveWord(event) {
  event.preventDefault();
  const payload = Object.fromEntries(new FormData(wordForm).entries());
  payload.kelime = payload.kelime.trim();
  payload.anlam = payload.anlam.trim();
  payload.koken = payload.koken.trim() || null;
  payload.kategori = payload.kategori || null;
  payload.zorluk = payload.zorluk || null;

  saveButton.disabled = true;
  saveButton.textContent = "Kaydediliyor…";
  formError.hidden = true;

  try {
    const response = await fetch(
      editingWordId ? `${API_URL}/${editingWordId}` : API_URL,
      {
        method: editingWordId ? "PUT" : "POST",
        headers: {
          Accept: "application/json",
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
      },
    );
    await readResponse(response);
    wordDialog.close();
    await loadWords();
  } catch (error) {
    formError.textContent = error.message || "Kelime kaydedilemedi.";
    formError.hidden = false;
  } finally {
    saveButton.disabled = false;
    saveButton.textContent = editingWordId
      ? "Değişiklikleri kaydet"
      : "Kaydet";
  }
}

async function deleteWord(word) {
  if (!window.confirm(`“${word.kelime}” kelimesini silmek istediğine emin misin?`)) {
    return;
  }

  setStatus("Kelime siliniyor…");
  try {
    const response = await fetch(`${API_URL}/${word.id}`, {
      method: "DELETE",
      headers: { Accept: "application/json" },
    });
    await readResponse(response);
    favorites.delete(String(word.id));
    saveFavorites();
    await loadWords();
  } catch (error) {
    setStatus(error.message || "Kelime silinemedi.", true);
  }
}

function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  const isDark = theme === "dark";
  const toggle = document.querySelector("#theme-toggle");
  toggle.setAttribute("aria-label", isDark ? "Açık temaya geç" : "Koyu temaya geç");
  toggle.querySelector(".theme-icon").textContent = isDark ? "☀" : "☾";
  toggle.querySelector(".theme-label").textContent = isDark ? "Gündüz modu" : "Gece modu";
}

function initializeTheme() {
  let savedTheme = null;
  try {
    savedTheme = localStorage.getItem(THEME_KEY);
    if (savedTheme !== null && !["light", "dark"].includes(savedTheme)) {
      showStorageWarning("Kaydedilen tema tercihi geçersiz; sistem teması kullanılacak.");
      savedTheme = null;
    }
  } catch (error) {
    showStorageWarning("Tema tercihi tarayıcıda saklanamadı.");
  }

  const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
  setTheme(savedTheme || (prefersDark ? "dark" : "light"));
}

searchForm.addEventListener("submit", (event) => {
  event.preventDefault();
  loadWords();
});

document.querySelector("#clear-filters").addEventListener("click", () => {
  searchForm.reset();
  favoritesOnly.checked = false;
  loadWords();
});

document.querySelector("#add-word").addEventListener("click", () => {
  openWordDialog();
});

document.querySelector("#theme-toggle").addEventListener("click", () => {
  const nextTheme = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  setTheme(nextTheme);
  try {
    localStorage.setItem(THEME_KEY, nextTheme);
  } catch (error) {
    showStorageWarning("Tema tercihi kaydedilemedi; tarayıcı depolama alanını kontrol edin.");
  }
});

document.querySelector("#cancel-dialog").addEventListener("click", () => {
  wordDialog.close();
});

document.querySelector(".dialog-close").addEventListener("click", () => {
  wordDialog.close();
});

wordForm.addEventListener("submit", saveWord);
favoritesOnly.addEventListener("change", loadWords);
initializeTheme();
loadWords();
