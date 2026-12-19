const form = document.getElementById("reading-form");
const questionInput = document.getElementById("question");
const drawBtn = document.getElementById("draw-btn");
const btnLabel = drawBtn.querySelector(".btn-label");
const btnLoading = drawBtn.querySelector(".btn-loading");
const errorBox = document.getElementById("error-box");
const resultSection = document.getElementById("result-section");
const resultSpread = document.getElementById("result-spread");
const resultQuestion = document.getElementById("result-question");
const resultMeta = document.getElementById("result-meta");
const cardsGrid = document.getElementById("cards-grid");
const providerBadge = document.getElementById("provider-badge");
const interpretationText = document.getElementById("interpretation-text");

const PROVIDER_LABELS = {
  gemini: "Gemini AI 專屬解牌",
  openai: "OpenAI 專屬解牌",
  builtin: "內建牌義解讀",
};

function setLoading(loading) {
  drawBtn.disabled = loading;
  btnLabel.hidden = loading;
  btnLoading.hidden = !loading;
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}

function renderReading(data) {
  resultSpread.textContent = data.spread_label;
  resultQuestion.textContent = `「${data.question}」`;
  resultMeta.textContent = data.saved
    ? "已自動收藏至雲端 Postgres 歷史紀錄"
    : "目前為未存檔模式（設定 DATABASE_URL 後可自動保存紀錄）";

  providerBadge.textContent = PROVIDER_LABELS[data.ai_provider] || data.ai_provider;
  interpretationText.textContent = data.interpretation;

  cardsGrid.innerHTML = "";
  data.cards.forEach((card, index) => {
    const isReversed = card.orientation === "reversed";
    const cardEl = document.createElement("article");
    cardEl.className = `tarot-card${isReversed ? " reversed" : ""}`;
    cardEl.style.animationDelay = `${index * 0.14}s`;
    const suitLabel = card.suit_zh ? `${card.suit_zh} · ` : "";
    const hasImage = Boolean(card.image_url);
    const artworkHtml = hasImage
      ? `<div class="card-image-frame">
           <img
             class="card-image"
             src="${escapeHtml(card.image_url)}"
             alt="${escapeHtml(card.name_zh)} ${escapeHtml(card.name_en)}"
             loading="lazy"
           />
         </div>`
      : `<div class="card-symbol" aria-hidden="true">${escapeHtml(card.symbol)}</div>`;

    cardEl.innerHTML = `
      <span class="card-position">${escapeHtml(card.position)}</span>
      <div class="card-face">
        <div class="card-numeral">${escapeHtml(suitLabel)}${escapeHtml(card.numeral)}</div>
        ${artworkHtml}
        <h3 class="card-name-zh">${escapeHtml(card.name_zh)}</h3>
        <p class="card-name-en">${escapeHtml(card.name_en)}</p>
        <span class="orientation-tag">${escapeHtml(card.orientation_zh)}</span>
      </div>
      <p class="card-keywords">${escapeHtml(card.keywords.join("・"))}</p>
      <p class="card-meaning">${escapeHtml(card.meaning)}</p>
    `;

    const imgEl = cardEl.querySelector(".card-image");
    if (imgEl) {
      imgEl.addEventListener("error", () => {
        const frame = cardEl.querySelector(".card-image-frame");
        if (frame) {
          frame.outerHTML = `<div class="card-symbol" aria-hidden="true">${escapeHtml(card.symbol)}</div>`;
        }
      });
    }
    cardsGrid.appendChild(cardEl);
  });

  resultSection.hidden = false;
  resultSection.scrollIntoView({ behavior: "smooth", block: "start" });
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  errorBox.hidden = true;

  const question = questionInput.value.trim();
  const spreadInput = form.querySelector('input[name="spread_type"]:checked');
  const spread_type = spreadInput ? spreadInput.value : "three_card";

  if (!question) {
    errorBox.textContent = "請先輸入你想占卜的問題。";
    errorBox.hidden = false;
    return;
  }

  setLoading(true);
  try {
    const response = await fetch("/api/readings", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, spread_type }),
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || "占卜過程發生錯誤，請稍後再試。");
    }

    renderReading(data);
  } catch (err) {
    errorBox.textContent = err.message || "連線失敗，請稍後再試。";
    errorBox.hidden = false;
  } finally {
    setLoading(false);
  }
});
