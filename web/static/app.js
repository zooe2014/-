const API = '/api';
const state = {
  userId: null,
  username: '',
  authMode: 'login',
  authError: '',
  bootstrap: null,
  settings: null,
  selectedIngredients: new Set(),
  selectedSeasonings: new Set(),
  ingredientQuery: '',
  seasoningQuery: '',
  cuisine: 'any',
  servings: 2,
  page: 'search',
  previousPage: 'search',
  results: [],
  resultFilter: 'all',
  favorites: [],
  folders: [],
  favoriteFolder: 'all',
  detail: null,
  detailSource: 'search',
  detailUnit: new Map(),
  toastTimer: null,
};

const root = document.querySelector('#app');
let rootExitArmedAt = 0;

function recordPageState({ replace = false } = {}) {
  const route = {
    recipeApp: true,
    page: state.page,
    previousPage: state.previousPage,
    detailSource: state.detailSource,
    slug: state.page === 'detail' ? state.detail?.recipe?.slug : null,
  };
  const method = replace ? 'replaceState' : 'pushState';
  window.history[method](route, '', `${location.pathname}${location.search}${location.hash}`);
}

function navigateTo(page) {
  rootExitArmedAt = 0;
  if (state.page === page) return;
  state.page = page;
  recordPageState();
}

function navigateBack(fallbackPage) {
  if (window.history.state?.recipeApp && window.history.state.page !== 'login') {
    window.history.back();
    return;
  }
  state.page = fallbackPage;
  recordPageState({ replace: true });
  render();
}

function addRootBackGuard() {
  const route = { ...window.history.state, rootEntry: true };
  const url = `${location.pathname}${location.search}${location.hash}`;
  window.history.replaceState(route, '', url);
  window.history.pushState({ ...route, rootGuard: true }, '', url);
}

window.addEventListener('popstate', async (event) => {
  const route = event.state;
  if (!route?.recipeApp) return;
  if (!state.userId) {
    state.page = 'login';
    render();
    return;
  }
  if (route.rootEntry) {
    if (Date.now() - rootExitArmedAt < 2000) {
      rootExitArmedAt = 0;
      window.history.back();
      return;
    }
    rootExitArmedAt = Date.now();
    toast('再按一次返回鍵即可離開食譜網站');
    window.history.pushState({ ...route, rootGuard: true }, '', `${location.pathname}${location.search}${location.hash}`);
    state.page = 'search';
    render();
    return;
  }
  if (route.page === 'detail' && route.slug && state.detail?.recipe?.slug !== route.slug) {
    await openRecipe(route.slug, route.detailSource || 'search', {
      pushHistory: false,
      previousPage: route.previousPage || 'results',
    });
    return;
  }
  state.page = route.page;
  state.previousPage = route.previousPage || 'search';
  state.detailSource = route.detailSource || 'search';
  render();
});

document.querySelector('.topbar').addEventListener('click', async (event) => {
  const logout = event.target.closest('[data-action="logout"]');
  if (logout) {
    await logoutUser();
    return;
  }
  const button = event.target.closest('[data-nav="settings"]');
  if (!button) return;
  navigateTo('settings');
  render();
});

document.querySelector('.bottom-nav').addEventListener('click', async (event) => {
  const button = event.target.closest('[data-nav]');
  if (!button) return;
  navigateTo(button.dataset.nav);
  render();
});

function escapeHtml(value) {
  return String(value ?? '').replace(/[&<>"']/g, (char) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
  })[char]);
}

async function api(path, options = {}) {
  const response = await fetch(`${API}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  });
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(payload.error || `連線失敗（${response.status}）`);
  return payload;
}

function toast(message) {
  let element = document.querySelector('.toast');
  if (!element) {
    element = document.createElement('div');
    element.className = 'toast';
    document.body.append(element);
  }
  element.textContent = message;
  element.classList.add('show');
  clearTimeout(state.toastTimer);
  state.toastTimer = setTimeout(() => element.classList.remove('show'), 2300);
}

function renderLogin() {
  const registering = state.authMode === 'register';
  root.innerHTML = `
    <section class="auth-page">
      <div class="auth-intro">
        <span class="auth-illustration" aria-hidden="true">🍲</span>
        <div class="eyebrow">菜就多煉 · 個人食譜管家</div>
        <h1>${registering ? '建立你的下廚帳號' : '登入，開始找今晚的菜'}</h1>
        <p>收藏、口味偏好和常用器具，會跟著你的帳號保存。</p>
      </div>
      <form class="auth-card" id="auth-form" autocomplete="on">
        <div class="auth-card-heading"><span class="eyebrow">${registering ? 'CREATE ACCOUNT' : 'WELCOME BACK'}</span><h2>${registering ? '建立帳號' : '歡迎回來'}</h2><p>使用帳號和密碼${registering ? '開始使用' : '登入'}</p></div>
        <label class="auth-label" for="auth-username">帳號</label>
        <input class="auth-input" id="auth-username" name="username" type="text" minlength="3" maxlength="32" pattern="[A-Za-z0-9_.-]+" autocomplete="username" placeholder="3–32 字元，可用英文、數字、. _ -" required>
        <label class="auth-label" for="auth-password">密碼</label>
        <input class="auth-input" id="auth-password" name="password" type="password" minlength="${registering ? 5 : 1}" maxlength="128" autocomplete="${registering ? 'new-password' : 'current-password'}" placeholder="${registering ? '至少 5 個字元' : '輸入密碼'}" required>
        ${state.authError ? `<p class="auth-error" role="alert">${escapeHtml(state.authError)}</p>` : ''}
        <button class="primary-button auth-submit" type="submit">${registering ? '建立帳號並登入' : '登入'} <span aria-hidden="true">→</span></button>
        <button class="auth-switch" data-action="toggle-auth" type="button">${registering ? '已經有帳號？登入' : '還沒有帳號？建立帳號'}</button>
        <p class="auth-note">帳號資料保存在這台電腦，密碼以雜湊方式保存。此版本尚未提供忘記密碼功能。</p>
      </form>
    </section>
  `;
}

root.addEventListener('submit', async (event) => {
  if (event.target.id !== 'auth-form') return;
  event.preventDefault();
  const form = event.target;
  const submitButton = form.querySelector('[type="submit"]');
  submitButton.disabled = true;
  state.authError = '';
  const formData = new FormData(form);
  try {
    const session = await api(state.authMode === 'register' ? '/register' : '/login', {
      method: 'POST',
      body: JSON.stringify({ username: formData.get('username'), password: formData.get('password') }),
    });
    if (!session.authenticated || !session.user) throw new Error('登入狀態無法確認，請再試一次。');
    state.userId = session.user.id;
    state.username = session.user.username;
    state.authError = '';
    state.page = 'search';
    recordPageState({ replace: true });
    addRootBackGuard();
    await loadUserData();
  } catch (error) {
    state.authError = error.message;
    render();
  }
});

function setNav() {
  const activePage = state.page === 'detail'
    ? (state.detailSource === 'favorites' ? 'favorites' : 'search')
    : (state.page === 'results' ? 'search' : state.page);
  document.querySelectorAll('.nav-item').forEach((button) => {
    button.classList.toggle('active', button.dataset.nav === activePage);
  });
}

function currentFavoriteSlugs() {
  return new Set(state.favorites.map((recipe) => recipe.slug));
}

function foodEmoji(name) {
  if (/湯/.test(name)) return '🥣';
  if (/蛋|蛋炒/.test(name)) return '🍳';
  if (/麵/.test(name)) return '🍜';
  if (/馬鈴薯|氣炸/.test(name)) return '🥔';
  if (/菠菜|青江|高麗|蔬菜/.test(name)) return '🥬';
  if (/豆腐/.test(name)) return '🍲';
  return '🍽️';
}

function tasteLabel(level) {
  return ({ light: '清淡', medium: '適中', strong: '重口味' })[level] || '適中';
}

function cuisineLabel(value) {
  return ({ chinese: '中式', taiwanese: '台式', japanese: '日式', korean: '韓式', western: '西式', dessert: '甜點', other: '其他', any: '不限' })[value] || '不限';
}

function recipeTime(value) { return value == null ? '原文未註明時間' : `${value} 分鐘`; }

function navHeader(eyebrow, title, subtitle) {
  return `<div class="page-heading"><div class="eyebrow">${escapeHtml(eyebrow)}</div><h1 class="page-title">${escapeHtml(title)}</h1><p class="page-subtitle">${escapeHtml(subtitle)}</p></div>`;
}

function renderIngredientOptions() {
  const search = state.ingredientQuery.trim().toLocaleLowerCase();
  const matched = state.bootstrap.ingredients.filter((item) =>
    !search || `${item.name} ${item.category}`.toLocaleLowerCase().includes(search));
  const selected = matched.filter((item) => state.selectedIngredients.has(item.id));
  const ingredients = [...selected, ...matched.filter((item) => !state.selectedIngredients.has(item.id)).slice(0, Math.max(0, 40 - selected.length))];
  const categoryLabel = (item) => item.category === '替代食材' ? '其他食材' : item.category;
  const categories = [...new Set(ingredients.map(categoryLabel))];
  return categories.length ? categories.map((category) => `
    <div class="category-title">${escapeHtml(category)}</div>
    <div class="chip-list">${ingredients.filter((item) => categoryLabel(item) === category).map((item) => `
      <button class="chip ${state.selectedIngredients.has(item.id) ? 'selected' : ''}" data-ingredient="${item.id}" aria-pressed="${state.selectedIngredients.has(item.id)}">${escapeHtml(item.name)}</button>
    `).join('')}</div>
  `).join('') : '<div class="empty-filter">找不到符合的食材，可以試試別的名稱。</div>';
}

function renderSeasoningOptions() {
  const search = state.seasoningQuery.trim().toLocaleLowerCase();
  const matched = state.bootstrap.seasonings.filter((item) => !search || item.name.toLocaleLowerCase().includes(search));
  const selected = matched.filter((item) => state.selectedSeasonings.has(item.id));
  const seasonings = [...selected, ...matched.filter((item) => !state.selectedSeasonings.has(item.id)).slice(0, Math.max(0, 20 - selected.length))];
  return seasonings.length ? seasonings.map((item) => `
    <button class="chip ${state.selectedSeasonings.has(item.id) ? 'selected' : ''} ${item.is_spicy && state.selectedSeasonings.has(item.id) ? 'danger-selected' : ''}" data-seasoning="${item.id}" aria-pressed="${state.selectedSeasonings.has(item.id)}">${escapeHtml(item.name)}${item.is_spicy ? ' 🌶' : ''}</button>
  `).join('') : '<div class="empty-filter">找不到符合的調味料，試試其他名稱。</div>';
}

function renderSearch() {
  const selectedIngredientNames = state.bootstrap.ingredients
    .filter((item) => state.selectedIngredients.has(item.id)).map((item) => item.name);
  const selectedSeasoningNames = state.bootstrap.seasonings
    .filter((item) => state.selectedSeasonings.has(item.id)).map((item) => item.name);

  root.innerHTML = `
    <section class="hero">
      <span class="step-label">STEP 02 · 食材選擇</span>
      <div class="eyebrow">依照冰箱現有食材</div>
      <h1 class="page-title">今天想煮什麼？</h1>
      <p class="page-subtitle">勾選手邊的材料和器具，找一份現在就能開始的食譜。</p>
    </section>

    <section class="section-card">
      <div class="section-head">
        <div><h2>🥬 現有食材</h2><p>先顯示約 40 項，可搜尋其他食材</p></div>
        <span class="count-note">已選 ${state.selectedIngredients.size} 項</span>
      </div>
      <input class="field-search" id="ingredient-search" type="search" placeholder="搜尋食材，例如：豆腐、蔬菜" value="${escapeHtml(state.ingredientQuery)}">
      <div id="ingredient-options">${renderIngredientOptions()}</div>
      <div class="selection-summary"><span>${selectedIngredientNames.length ? `已選：${escapeHtml(selectedIngredientNames.join('、'))}` : '尚未選擇食材也可以搜尋。'}</span><button class="text-button" data-action="clear-ingredients">清除</button></div>
    </section>

    <section class="section-card">
      <div class="section-head"><div><h2>🧂 現有調味料</h2><p>先顯示約 20 項，可搜尋其他調味料</p></div><span class="count-note">已選 ${state.selectedSeasonings.size} 項</span></div>
      <input class="field-search" id="seasoning-search" type="search" placeholder="搜尋調味料，例如：醬油、胡椒" value="${escapeHtml(state.seasoningQuery)}">
      <div id="seasoning-options" class="chip-list">${renderSeasoningOptions()}</div>
      <div class="selection-summary"><span>${selectedSeasoningNames.length ? `已選：${escapeHtml(selectedSeasoningNames.join('、'))}` : '調味料會另外比對並提示缺少項目。'}</span><button class="text-button" data-action="clear-seasonings">清除</button></div>
    </section>

    <section class="section-card">
      <div class="section-head"><div><h2>🍳 料理類型</h2><p>器具依照你的常備設定自動套用</p></div></div>
      <div class="choice-row">${[
        ['any', '不限'], ['taiwanese', '台式'], ['japanese', '日式'], ['korean', '韓式'], ['western', '西式'], ['chinese', '中式'], ['dessert', '甜點'], ['other', '其他'],
      ].map(([value, label]) => `<label class="choice-pill"><input type="radio" name="cuisine" value="${value}" ${state.cuisine === value ? 'checked' : ''}><span>${label}</span></label>`).join('')}</div>
      <div class="selection-summary"><span>口味：${tasteLabel(state.settings.taste_level)}${state.settings.eats_spicy ? '・吃辣' : '・不吃辣'}</span><button class="text-button" data-nav="settings">調整設定</button></div>
    </section>

    <section class="section-card">
      <div class="section-head"><div><h2>🍚 預計份數</h2><p>調味建議會按份數調整</p></div>
        <div class="servings-control"><button data-action="servings-down" aria-label="減少份數">−</button><span class="servings-value">${state.servings} 人</span><button data-action="servings-up" aria-label="增加份數">＋</button></div>
      </div>
    </section>
    <button class="primary-button search-submit" data-action="run-search">幫我找食譜 <span aria-hidden="true">→</span></button>
    <p class="helper-text">推薦依資料庫食譜、缺料情況和現有器具比對排序。</p>
  `;
}

function filterLabel(filter) {
  return ({ all: '全部推薦', complete: '食材齊全', substitute: '有替代食材', equipment: '器具不適用' })[filter];
}

function hasAvailableIngredientSubstitute(recipe) {
  return (recipe.missing_ingredients || []).some((item) =>
    (item.available_substitutes || []).some((substitute) => substitute.available));
}

function filteredResults() {
  return state.results.filter((recipe) => {
    if (state.resultFilter === 'complete') return recipe.ingredients_complete;
    if (state.resultFilter === 'substitute') return hasAvailableIngredientSubstitute(recipe);
    if (state.resultFilter === 'equipment') return !recipe.equipment_compatible;
    return true;
  });
}

function resultCard(recipe, favoriteSlugs) {
  const scoreClass = recipe.score >= 85 ? '' : recipe.score >= 65 ? 'medium' : 'low';
  const ingredientTags = recipe.ingredients_complete
    ? '<span class="mini-tag">✓ 食材齊全</span>'
    : recipe.ingredient_status === 'substitution_available'
      ? '<span class="mini-tag gold">↔ 可用替代食材</span>'
      : '<span class="mini-tag red">需準備材料</span>';
  const equipmentTag = recipe.equipment_compatible
    ? '<span class="mini-tag">✓ 器具適用</span>'
    : '<span class="mini-tag red">器具不適用</span>';
  const requiredMissing = recipe.missing_materials.filter((item) => item.required);
  const optionalMissing = recipe.missing_materials.filter((item) => !item.required);
  const visibleRequired = requiredMissing.slice(0, 3).map((item) => item.name);
  const visibleOptional = optionalMissing.slice(0, 2).map((item) => item.name);
  const alternatives = recipe.missing_materials.flatMap((item) =>
    (item.available_substitutes || []).filter((sub) => sub.available).map((sub) => `${item.name}可用${sub.name}替代`));
  return `
    <article class="recipe-card" data-open-recipe="${escapeHtml(recipe.slug)}">
      <div class="recipe-card-top">
        ${recipeImage(recipe)}
        <div class="recipe-card-main">
          <div class="recipe-title-line"><h3 class="recipe-title">${escapeHtml(recipe.name)}</h3><span class="score-badge ${scoreClass}">${recipe.score} 分</span></div>
          <p class="recipe-meta">${recipeTime(recipe.cook_time_min)}　·　${escapeHtml(recipe.cuisine_label || cuisineLabel(recipe.cuisine_type))}　·　${recipe.base_servings_text ? `原食譜份量：${escapeHtml(recipe.base_servings_text)}` : recipe.requested_servings == null ? '份量未註明（用量不換算）' : `${recipe.requested_servings} 人份`}</p>
          <div class="tag-row">${ingredientTags}${equipmentTag}</div>
        </div>
        <button class="heart-button ${favoriteSlugs.has(recipe.slug) ? 'saved' : ''}" data-heart="${escapeHtml(recipe.slug)}" aria-label="${favoriteSlugs.has(recipe.slug) ? '取消收藏' : '收藏食譜'}">${favoriteSlugs.has(recipe.slug) ? '♥' : '♡'}</button>
      </div>
      ${recipe.missing_materials.length ? `<div class="card-divider"></div>${visibleRequired.length ? `<p class="card-note"><strong>必要：</strong>${escapeHtml(visibleRequired.join('、'))}${requiredMissing.length > 3 ? '…' : ''}</p>` : ''}${visibleOptional.length ? `<p class="card-note"><strong>可省略：</strong>${escapeHtml(visibleOptional.join('、'))}${optionalMissing.length > 2 ? '…' : ''}</p>` : ''}` : ''}
      ${alternatives.length ? `<p class="card-alternatives">↳ ${escapeHtml(alternatives.slice(0, 2).join('；'))}</p>` : ''}
      <div class="card-bottom"><span>整體符合度 ${recipe.score} / 100</span><span>查看詳情　›</span></div>
    </article>
  `;
}

function recipeImage(recipe) {
  return recipe.image_path
    ? `<img class="recipe-photo" src="${escapeHtml(recipe.image_path)}" alt="${escapeHtml(recipe.name)}" loading="lazy" decoding="async">`
    : `<span class="food-art" aria-hidden="true">${foodEmoji(recipe.name)}</span>`;
}

function renderResults() {
  const recipes = filteredResults();
  const favoriteSlugs = currentFavoriteSlugs();
  root.innerHTML = `
    <button class="detail-back" data-action="back-search">← 修改搜尋條件</button>
    ${navHeader('STEP 03 · 推薦食譜', '找到這些料理', `依照${state.selectedIngredients.size} 項食材、${state.selectedSeasonings.size} 項調味料與目前器具排序。`)}
    <div class="result-toolbar"><span class="result-count">${recipes.length} 道符合目前篩選</span><span class="sort-label">${state.selectedIngredients.size ? '依已選食材關聯度及齊全度排序' : state.selectedSeasonings.size ? '優先符合較多已選調味料' : '依整體符合度排序'} ↓</span></div>
    <div class="filter-strip">${['all', 'complete', 'substitute', 'equipment'].map((filter) => `<button class="filter-chip ${state.resultFilter === filter ? 'active' : ''}" data-result-filter="${filter}">${filterLabel(filter)}</button>`).join('')}</div>
    <div class="recipe-list">${recipes.length ? recipes.map((recipe) => resultCard(recipe, favoriteSlugs)).join('') : `
      <div class="empty-state"><div class="empty-icon">🍲</div><h3>目前沒有符合條件的食譜</h3><p>可以調整已選食材、調味料、料理類型或結果篩選，再試一次。</p><button class="secondary-button" data-action="back-search">調整搜尋條件</button></div>
    `}</div>
  `;
}

function renderSettings() {
  const equipmentByCategory = {
    appliance: ['家電／爐具', state.bootstrap.equipment.filter((item) => item.category === 'appliance')],
    cookware: ['器具', state.bootstrap.equipment.filter((item) => item.category === 'cookware')],
    tool: ['工具', state.bootstrap.equipment.filter((item) => item.category === 'tool')],
  };
  root.innerHTML = `
    ${navHeader('STEP 01 · 個人設定', '先設定你的下廚習慣', '儲存一次，搜尋時就會自動套用口味和常用器具。')}
    <section class="section-card">
      <div class="settings-group"><h3>口味濃淡</h3><p>用來調整食譜中的可調味料用量。</p>
        <div class="choice-row">${[['light','清淡'],['medium','適中'],['strong','重口味']].map(([value,label]) => `<label class="choice-pill"><input type="radio" name="taste" value="${value}" ${state.settings.taste_level === value ? 'checked' : ''}><span>${label}</span></label>`).join('')}</div>
      </div>
      <div class="settings-group"><label class="choice-pill"><input id="eats-spicy" type="checkbox" ${state.settings.eats_spicy ? 'checked' : ''}><span>🌶 我吃辣</span></label></div>
      <div class="settings-group"><h3>預設烹煮份數</h3><p>之後的調味建議會先依這個份數計算。</p>
        <div class="servings-control"><button data-action="settings-servings-down" aria-label="減少份數">−</button><span class="servings-value" id="settings-servings">${state.settings.default_servings} 人</span><button data-action="settings-servings-up" aria-label="增加份數">＋</button></div>
      </div>
    </section>
    <section class="section-card">
      <div class="section-head"><div><h2>🥘 我有的烹飪器具</h2><p>推薦時會用這份清單判斷是否能製作。</p></div></div>
      ${Object.entries(equipmentByCategory).filter(([, [, items]]) => items.length).map(([category, [label, items]]) => `
        <div class="category-title">${label}</div><div class="chip-list">${items.map((item) => `
          <button class="chip ${state.settings.equipment_ids.includes(item.id) ? 'selected' : ''}" data-setting-equipment="${item.id}" aria-pressed="${state.settings.equipment_ids.includes(item.id)}">${escapeHtml(item.name)}</button>
        `).join('')}</div>
      `).join('')}
    </section>
    <div class="settings-actions"><button class="primary-button" data-action="save-settings">儲存個人設定</button><div id="settings-hint" class="settings-hint"></div></div>
  `;
}

function renderFavorites() {
  const selectedFolder = state.favoriteFolder;
  const filtered = state.favorites.filter((recipe) => {
    if (selectedFolder === 'all') return true;
    if (selectedFolder === 'uncategorized') return recipe.folder_id == null;
    return String(recipe.folder_id) === selectedFolder;
  });
  const folderCount = new Map(state.folders.map((folder) => [String(folder.id), folder.recipe_count]));
  const folderTabs = [
    `<button class="folder-tab ${selectedFolder === 'all' ? 'active' : ''}" data-favorite-folder="all">全部（${state.favorites.length}）</button>`,
    ...state.folders.map((folder) => `<button class="folder-tab ${selectedFolder === String(folder.id) ? 'active' : ''}" data-favorite-folder="${folder.id}">${escapeHtml(folder.name)}（${folderCount.get(String(folder.id)) || 0}）</button>`),
    `<button class="folder-tab ${selectedFolder === 'uncategorized' ? 'active' : ''}" data-favorite-folder="uncategorized">未分類（${state.favorites.filter((item) => item.folder_id == null).length}）</button>`,
    '<button class="folder-add" data-action="add-folder">＋ 新增資料夾</button>',
  ];
  root.innerHTML = `
    ${navHeader('STEP 05 · 收藏食譜', '我的收藏 ♥', '把喜歡的食譜收進資料夾，想煮時再快速找出來。')}
    <div class="folder-row">${folderTabs.join('')}</div>
    <div class="recipe-list">${filtered.length ? filtered.map((recipe) => `
      <article class="recipe-card favorite-card" data-open-recipe="${escapeHtml(recipe.slug)}">
        <div class="recipe-card-top">
          ${recipeImage(recipe)}
          <div class="recipe-card-main">
            <h3 class="recipe-title">${escapeHtml(recipe.name)}</h3>
            <p class="recipe-meta">${recipeTime(recipe.cook_time_min)}　·　${escapeHtml(recipe.cuisine_label || cuisineLabel(recipe.cuisine_type))}${recipe.base_servings_text ? `　·　原食譜份量：${escapeHtml(recipe.base_servings_text)}` : ''}</p>
            <div class="tag-row"><span class="mini-tag">已收藏</span>${recipe.folder_name ? `<span class="mini-tag gold">${escapeHtml(recipe.folder_name)}</span>` : '<span class="mini-tag neutral">未分類</span>'}</div>
          </div>
          <button class="heart-button saved" data-heart="${escapeHtml(recipe.slug)}" aria-label="取消收藏">♥</button>
        </div>
        <div class="card-bottom"><span>點擊食譜查看詳情</span>
          <select class="folder-select" data-move-favorite="${escapeHtml(recipe.slug)}" aria-label="移動到資料夾">
            <option value="">未分類</option>${state.folders.map((folder) => `<option value="${folder.id}" ${String(recipe.folder_id) === String(folder.id) ? 'selected' : ''}>${escapeHtml(folder.name)}</option>`).join('')}
          </select>
        </div>
      </article>
    `).join('') : `
      <div class="empty-state"><div class="empty-icon">♡</div><h3>${state.favorites.length ? '這個資料夾還沒有食譜' : '收藏清單還是空的'}</h3><p>在食譜卡片上點愛心，就能把喜歡的料理留在這裡。</p><button class="secondary-button" data-nav="search">去找食譜</button></div>
    `}</div>
  `;
}

function renderDetail() {
  if (!state.detail) return;
  const { recipe, ingredients, steps, equipment_groups, match, favorite_folder_id } = state.detail;
  const favorite = currentFavoriteSlugs().has(recipe.slug);
  const matched = new Set(match.matched_ingredients);
  const missingById = new Map(match.missing_ingredients.map((item) => [item.id, item]));
  const missingSeasoningById = new Map(match.missing_seasonings.map((item) => [item.id, item]));
  const currentUnit = state.detailUnit;
  const units = [['g','克'],['tsp','茶匙'],['tbsp','湯匙'],['ml','毫升']];
  root.innerHTML = `
    <button class="detail-back" data-action="detail-back">← 返回${state.detailSource === 'favorites' ? '收藏' : '推薦結果'}</button>
    <section class="detail-hero">
      ${recipeImage(recipe)}
      <div><div class="eyebrow">STEP 04 · 食譜詳情</div><h1>${escapeHtml(recipe.name)}</h1><p>${recipeTime(recipe.cook_time_min)}　·　${recipe.base_servings_text ? `原食譜份量：${escapeHtml(recipe.base_servings_text)}` : recipe.base_servings ? `原食譜份量：${recipe.base_servings} 人份` : match.requested_servings == null ? '份量未註明（用量不換算）' : `${match.requested_servings} 人份`}　·　${escapeHtml(recipe.cuisine_label || cuisineLabel(recipe.cuisine_type))}</p></div>
    </section>
    ${recipe.source_url ? `<p class="helper-text">食譜來源：<a href="${escapeHtml(recipe.source_url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(recipe.source_name)}（${escapeHtml(recipe.source_license || '授權資訊未註明')}）</a></p>` : ''}
    ${[...match.missing_ingredients, ...match.missing_seasonings].filter((item) => (item.available_substitutes || []).length).map((item) => `
      <div class="substitute-banner">↔ 缺少<strong>${escapeHtml(item.name)}</strong>：${item.available_substitutes.map((sub) => `${escapeHtml(sub.name)}${sub.available ? '（你有）' : '（可準備）'}${sub.cooking_adjustment ? `，${escapeHtml(sub.cooking_adjustment)}` : ''}`).join('；')}</div>
    `).join('')}
    <section class="detail-section">
      <h2>食材準備 <small>${match.ingredients_complete ? '必要食材齊全' : '缺料已標示'}</small></h2>
      ${match.requested_servings == null ? '' : `<p class="helper-text">食材用量依 ${match.requested_servings} 人份換算${recipe.base_servings_text && /[～~〜–—-]/.test(recipe.base_servings_text) ? '（原食譜份數為範圍，按中間值估算）' : ''}；同時保留原食譜用量供參考。</p>`}
      ${ingredients.map((item) => {
        const missing = missingById.get(item.ingredient_id);
        const status = !missing ? '<span class="mini-tag">手邊有</span>' : item.is_required ? '<span class="mini-tag red">必要 · 缺少</span>' : '<span class="mini-tag gold">可省略 · 缺少</span>';
        const alternatives = missing?.available_substitutes?.length ? `<span class="ingredient-note">替代：${missing.available_substitutes.map((sub) => `${escapeHtml(sub.name)}${sub.available ? '（手邊有）' : ''}`).join('、')}</span>` : '';
        const originalAmount = item.quantity_text || item.quantity_value || '原文未註明';
        const originalUnit = item.quantity_text || !item.quantity_value ? '' : ` ${escapeHtml(item.unit)}`;
        const amount = item.adjusted_quantity_text != null
          ? `<span>換算 ${escapeHtml(item.adjusted_quantity_text)}</span><span class="ingredient-note">原食譜：${escapeHtml(originalAmount)}${originalUnit}</span>`
          : item.adjusted_quantity_value == null
          ? `${escapeHtml(originalAmount)}${originalUnit}`
          : `<span>換算 ${escapeHtml(item.adjusted_quantity_value)}${originalUnit}</span><span class="ingredient-note">原食譜：${escapeHtml(originalAmount)}${originalUnit}</span>`;
        return `<div class="ingredient-line ${missing && item.is_required ? 'missing' : ''}"><div><span class="ingredient-name">${escapeHtml(item.name)}</span> ${status}<span class="ingredient-note">${escapeHtml(item.preparation_note || '')}</span>${alternatives}</div><span class="ingredient-amount">${amount}</span></div>`;
      }).join('')}
    </section>
    <section class="detail-section">
      <h2>精準調味 <small>${tasteLabel(match.taste_settings.taste_level)} · ${match.taste_settings.eats_spicy ? '吃辣' : '不吃辣'}</small></h2>
      ${match.adjusted_seasonings.map((item) => {
        const chosen = currentUnit.get(item.id) || item.unit;
        const availableValue = item.equivalents[chosen];
        const amount = item.unit === 'as_needed' || item.base_amount == null ? (item.quantity_text || item.amount) : (availableValue ?? item.amount);
        const displayUnit = availableValue ? chosen : item.unit;
        const warning = !availableValue && chosen !== item.unit ? item.unavailable_conversions[chosen] : '';
        const missing = missingSeasoningById.get(item.id);
        const alternatives = missing?.available_substitutes?.length ? `<span class="ingredient-note">替代：${missing.available_substitutes.map((sub) => `${escapeHtml(sub.name)}${sub.available ? '（手邊有）' : ''}`).join('、')}</span>` : '';
        const status = item.omitted_for_preference && !item.available
          ? '<span class="mini-tag neutral">依設定不加辣</span>'
          : !missing ? '<span class="mini-tag">手邊有</span>' : missing.required ? '<span class="mini-tag red">必要 · 缺少</span>' : '<span class="mini-tag gold">可省略 · 缺少</span>';
        return `<div class="seasoning-line"><div><span class="ingredient-name">${escapeHtml(item.name)}${item.spicy ? ' 🌶' : ''}</span>${status}${item.omitted_for_preference ? '<span class="ingredient-note">依你的設定不加辣</span>' : ''}${alternatives}${warning ? `<span class="ingredient-note">${escapeHtml(warning)}</span>` : ''}</div><div class="seasoning-amount"><strong>${escapeHtml(amount)}${item.unit === 'as_needed' || item.base_amount == null ? '' : ` ${escapeHtml(displayUnit)}`}</strong>${item.unit === 'as_needed' ? '' : ` <select class="detail-unit-select" data-unit-id="${item.id}" aria-label="${escapeHtml(item.name)}的顯示單位">${units.map(([unit, label]) => `<option value="${unit}" ${chosen === unit ? 'selected' : ''} ${item.equivalents[unit] === undefined ? 'disabled' : ''}>${label}</option>`).join('')}</select>`}</div></div>`;
      }).join('')}
      <p class="helper-text">克數與體積需有該調味料的已確認密度才能互換；資料不足時保留原單位。</p>
    </section>
    <section class="detail-section">
      <h2>適用器具 <small>${match.equipment_status === 'compatible' ? '目前器具可製作' : '目前器具不適用'}</small></h2>
      ${equipment_groups.map((group, index) => `<div class="ingredient-line"><span>${index === 0 ? '器具' : `需求 ${index + 1}`}</span><span class="ingredient-amount">${group.options.map((option) => escapeHtml(option.name)).join(' ／ ')}</span></div>`).join('')}
    </section>
    <section class="detail-section"><h2>步驟料理 <small>${steps.length} 個步驟</small></h2>
      ${steps.map((step) => `<div class="step-row"><span class="step-number">${step.step_number}</span><div class="step-text">${escapeHtml(step.instruction)}${step.duration_min ? `<span class="step-time">約 ${step.duration_min} 分鐘</span>` : ''}</div></div>`).join('')}
    </section>
    <div class="detail-actions"><button class="primary-button" data-heart="${escapeHtml(recipe.slug)}">${favorite ? '♥ 已收藏，點此取消' : '♡ 收藏這道食譜'}</button></div>
  `;
}

function render() {
  if (!state.userId) {
    document.body.classList.add('auth-screen');
    document.querySelector('.active-user').textContent = '';
    renderLogin();
    return;
  }
  document.body.classList.remove('auth-screen');
  document.querySelector('.active-user').textContent = state.username;
  setNav();
  if (!state.bootstrap) return;
  if (state.page === 'search') renderSearch();
  else if (state.page === 'results') renderResults();
  else if (state.page === 'favorites') renderFavorites();
  else if (state.page === 'settings') renderSettings();
  else if (state.page === 'detail') renderDetail();
}

async function refreshFavorites() {
  const library = await api('/library');
  state.favorites = library.favorites;
  state.folders = library.folders;
}

async function loadUserData() {
  try {
    const [data, library] = await Promise.all([
      api('/bootstrap'),
      api('/library'),
    ]);
    state.bootstrap = data;
    state.settings = { ...data.settings, equipment_ids: data.equipment_ids };
    state.servings = data.settings.default_servings;
    state.favorites = library.favorites;
    state.folders = library.folders;
    render();
  } catch (error) {
    root.innerHTML = `<div class="error-card">無法載入資料：${escapeHtml(error.message)}<br><br>請在專案根目錄執行 <code>python web/server.py</code> 後重新整理。</div>`;
  }
}

async function boot() {
  state.userId = null;
  state.username = '';
  state.bootstrap = null;
  state.settings = null;
  state.page = 'search';
  recordPageState({ replace: true });
  render();
}

async function logoutUser() {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 5000);
  const request = api('/logout', {
    method: 'POST',
    body: '{}',
    signal: controller.signal,
  });

  state.userId = null;
  state.username = '';
  state.bootstrap = null;
  state.settings = null;
  state.favorites = [];
  state.folders = [];
  state.results = [];
  state.detail = null;
  state.page = 'search';
  render();

  try {
    await request;
  } catch {
    toast('已退出目前畫面，但伺服器未確認登出；請檢查連線後重新整理。');
  } finally {
    clearTimeout(timeout);
  }
}

async function runSearch() {
  try {
    root.innerHTML = '<div class="loading-card"><span class="loading-dot"></span>正在比對資料庫食譜…</div>';
    const payload = await api('/match', {
      method: 'POST',
      body: JSON.stringify({
        ingredient_ids: [...state.selectedIngredients],
        seasoning_ids: [...state.selectedSeasonings],
        cuisine_filter: state.cuisine,
        servings: state.servings,
      }),
    });
    state.results = payload.results;
    state.resultFilter = 'all';
    state.previousPage = 'search';
    state.page = 'results';
    recordPageState();
    render();
  } catch (error) {
    toast(error.message);
    render();
  }
}

async function openRecipe(slug, source = 'search', { pushHistory = true, previousPage = state.page } = {}) {
  try {
    const body = { slug, servings: state.servings };
    if (source === 'search' && state.results.length) {
      body.ingredient_ids = [...state.selectedIngredients];
      body.seasoning_ids = [...state.selectedSeasonings];
    }
    const detail = await api('/recipe-detail', { method: 'POST', body: JSON.stringify(body) });
    state.previousPage = previousPage;
    state.detailSource = source;
    state.detail = detail;
    state.detailUnit = new Map();
    state.page = 'detail';
    if (pushHistory) recordPageState();
    render();
  } catch (error) {
    toast(error.message);
  }
}

async function toggleFavorite(slug) {
  const saved = currentFavoriteSlugs().has(slug);
  try {
    if (saved) {
      await api(`/favorites/${encodeURIComponent(slug)}`, { method: 'DELETE' });
      state.favorites = state.favorites.filter((recipe) => recipe.slug !== slug);
      if (state.detail?.recipe?.slug === slug) state.detail.favorite_folder_id = null;
      toast('已從收藏移除');
    } else {
      await api('/favorites', { method: 'POST', body: JSON.stringify({ recipe_slug: slug, folder_id: null }) });
      const recipe = state.detail?.recipe?.slug === slug
        ? state.detail.recipe
        : state.results.find((item) => item.slug === slug);
      if (recipe) state.favorites.unshift({ ...recipe, folder_id: null, folder_name: null });
      if (state.detail?.recipe?.slug === slug) state.detail.favorite_folder_id = null;
      toast('已收藏到未分類');
    }
    render();
  } catch (error) {
    toast(error.message);
  }
}

async function moveFavorite(slug, folderValue) {
  try {
    await api('/favorites', {
      method: 'PUT',
      body: JSON.stringify({ recipe_slug: slug, folder_id: folderValue ? Number(folderValue) : null }),
    });
    const folderId = folderValue ? Number(folderValue) : null;
    const folder = state.folders.find((item) => item.id === folderId);
    const favorite = state.favorites.find((item) => item.slug === slug);
    if (favorite) {
      favorite.folder_id = folderId;
      favorite.folder_name = folder?.name || null;
    }
    state.folders = state.folders.map((item) => ({
      ...item,
      recipe_count: state.favorites.filter((entry) => entry.folder_id === item.id).length,
    }));
    render();
    toast(folderValue ? '已移動到資料夾' : '已移至未分類');
  } catch (error) {
    toast(error.message);
  }
}

root.addEventListener('input', (event) => {
  if (event.target.id === 'ingredient-search') {
    state.ingredientQuery = event.target.value;
    // Do not replace the input while an IME is composing Chinese characters.
    if (event.isComposing) return;
    const options = document.querySelector('#ingredient-options');
    if (options) options.innerHTML = renderIngredientOptions();
  } else if (event.target.id === 'seasoning-search') {
    state.seasoningQuery = event.target.value;
    if (event.isComposing) return;
    const options = document.querySelector('#seasoning-options');
    if (options) options.innerHTML = renderSeasoningOptions();
  }
});

root.addEventListener('compositionend', (event) => {
  if (event.target.id === 'ingredient-search') {
    state.ingredientQuery = event.target.value;
    const options = document.querySelector('#ingredient-options');
    if (options) options.innerHTML = renderIngredientOptions();
  } else if (event.target.id === 'seasoning-search') {
    state.seasoningQuery = event.target.value;
    const options = document.querySelector('#seasoning-options');
    if (options) options.innerHTML = renderSeasoningOptions();
  }
});

root.addEventListener('change', async (event) => {
  if (event.target.name === 'cuisine') {
    state.cuisine = event.target.value;
  } else if (event.target.name === 'taste') {
    state.settings.taste_level = event.target.value;
  } else if (event.target.id === 'eats-spicy') {
    state.settings.eats_spicy = event.target.checked;
  } else if (event.target.dataset.moveFavorite) {
    await moveFavorite(event.target.dataset.moveFavorite, event.target.value);
  } else if (event.target.dataset.unitId) {
    const id = Number(event.target.dataset.unitId);
    const selected = event.target.value;
    // Preserve the chosen display unit across re-renders without changing stored amounts.
    state.detailUnit.set(id, selected);
    const item = state.detail.match.adjusted_seasonings.find((entry) => entry.id === id);
    const availableValue = item.equivalents[selected];
    const amount = event.target.closest('.seasoning-amount').querySelector('strong');
    if (availableValue) {
      amount.textContent = `${availableValue} ${selected}`;
      const note = event.target.closest('.seasoning-line').querySelector('.ingredient-note');
      if (note && note.textContent.includes('密度')) note.remove();
    } else {
      amount.textContent = `${item.amount} ${item.unit}`;
      let note = event.target.closest('.seasoning-line').querySelector('.conversion-note');
      if (!note) {
        note = document.createElement('span');
        note.className = 'conversion-note';
        event.target.closest('.seasoning-line').append(note);
      }
      note.textContent = item.unavailable_conversions[selected] || '此單位無法精確換算。';
    }
  }
});

root.addEventListener('click', async (event) => {
  rootExitArmedAt = 0;
  const nav = event.target.closest('[data-nav]');
  if (nav) {
    navigateTo(nav.dataset.nav);
    render();
    return;
  }
  const ingredient = event.target.closest('[data-ingredient]');
  if (ingredient) {
    const id = Number(ingredient.dataset.ingredient);
    state.selectedIngredients.has(id) ? state.selectedIngredients.delete(id) : state.selectedIngredients.add(id);
    renderSearch();
    return;
  }
  const seasoning = event.target.closest('[data-seasoning]');
  if (seasoning) {
    const id = Number(seasoning.dataset.seasoning);
    state.selectedSeasonings.has(id) ? state.selectedSeasonings.delete(id) : state.selectedSeasonings.add(id);
    renderSearch();
    return;
  }
  const heart = event.target.closest('[data-heart]');
  if (heart) {
    event.stopPropagation();
    await toggleFavorite(heart.dataset.heart);
    return;
  }
  const filter = event.target.closest('[data-result-filter]');
  if (filter) {
    state.resultFilter = filter.dataset.resultFilter;
    renderResults();
    return;
  }
  const folder = event.target.closest('[data-favorite-folder]');
  if (folder) {
    state.favoriteFolder = folder.dataset.favoriteFolder;
    renderFavorites();
    return;
  }
  const open = event.target.closest('[data-open-recipe]');
  if (open && !event.target.closest('select, button')) {
    await openRecipe(open.dataset.openRecipe, state.page === 'favorites' ? 'favorites' : 'search');
    return;
  }
  const action = event.target.closest('[data-action]')?.dataset.action;
  if (!action) return;
  if (action === 'toggle-auth') {
    state.authMode = state.authMode === 'login' ? 'register' : 'login';
    state.authError = '';
    render();
  }
  else if (action === 'run-search') await runSearch();
  else if (action === 'back-search') navigateBack('search');
  else if (action === 'detail-back') navigateBack(state.previousPage);
  else if (action === 'clear-ingredients') { state.selectedIngredients.clear(); renderSearch(); }
  else if (action === 'clear-seasonings') { state.selectedSeasonings.clear(); renderSearch(); }
  else if (action === 'servings-down') { state.servings = Math.max(1, state.servings - 1); renderSearch(); }
  else if (action === 'servings-up') { state.servings = Math.min(20, state.servings + 1); renderSearch(); }
  else if (action === 'settings-servings-down') { state.settings.default_servings = Math.max(1, state.settings.default_servings - 1); renderSettings(); }
  else if (action === 'settings-servings-up') { state.settings.default_servings = Math.min(20, state.settings.default_servings + 1); renderSettings(); }
  else if (action === 'save-settings') await saveSettings();
  else if (action === 'add-folder') await addFolder();
});

root.addEventListener('click', async (event) => {
  const equipment = event.target.closest('[data-setting-equipment]');
  if (!equipment) return;
  const id = Number(equipment.dataset.settingEquipment);
  const index = state.settings.equipment_ids.indexOf(id);
  if (index >= 0) state.settings.equipment_ids.splice(index, 1);
  else state.settings.equipment_ids.push(id);
  renderSettings();
});

async function saveSettings() {
  const selectedTaste = document.querySelector('input[name="taste"]:checked')?.value || state.settings.taste_level;
  const eatsSpicy = document.querySelector('#eats-spicy')?.checked || false;
  state.settings.taste_level = selectedTaste;
  state.settings.eats_spicy = eatsSpicy;
  const hint = document.querySelector('#settings-hint');
  if (hint) hint.textContent = '正在儲存…';
  try {
    await api('/settings', {
      method: 'PUT',
      body: JSON.stringify({
        taste_level: state.settings.taste_level,
        eats_spicy: state.settings.eats_spicy,
        default_servings: state.settings.default_servings,
        equipment_ids: state.settings.equipment_ids,
      }),
    });
    state.bootstrap.settings = { ...state.settings };
    state.servings = state.settings.default_servings;
    if (hint) hint.textContent = '設定已儲存，搜尋時會自動套用。';
    toast('個人設定已儲存');
  } catch (error) {
    if (hint) { hint.textContent = error.message; hint.classList.add('error'); }
  }
}

async function addFolder() {
  const name = window.prompt('請輸入新的收藏資料夾名稱');
  if (!name) return;
  try {
    const folder = await api('/folders', { method: 'POST', body: JSON.stringify({ name }) });
    state.folders.push({ ...folder, recipe_count: 0 });
    renderFavorites();
    toast('收藏資料夾已建立');
  } catch (error) {
    toast(error.message);
  }
}

boot();
