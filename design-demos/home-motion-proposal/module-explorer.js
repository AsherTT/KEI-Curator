let explorerCount = 0;

const assets = [
  { name: '行业研究摘录', kind: '文本', source: '演示来源A', status: '已发布', version: 'v2' },
  { name: '公开指标样表', kind: '表格', source: '演示来源B', status: '已发布', version: 'v1' },
  { name: '图像样本集', kind: '图片', source: '演示来源C', status: '待核对', version: '—' },
  { name: '产品资料节选', kind: '文本', source: '演示来源A', status: '待核对', version: 'v2' },
  { name: '字段一致性样表', kind: '表格', source: '演示来源B', status: '已隔离', version: 'v1' },
  { name: '图像参考样本', kind: '图片', source: '演示来源C', status: '已发布', version: 'v1' },
];

function element(tag, className, text, attributes = {}) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  Object.entries(attributes).forEach(([name, value]) => node.setAttribute(name, String(value)));
  return node;
}

function button(text, action, attributes = {}) {
  const node = element('button', 'kme-button', text, { type: 'button', ...attributes });
  node.addEventListener('click', action);
  return node;
}

function note(text, live = false) {
  return element('p', 'kme-note', text, live ? { role: 'status', 'aria-live': 'polite' } : {});
}

function record(rows) {
  const list = element('dl', 'kme-record');
  rows.forEach(([label, value]) => {
    const row = element('div');
    row.append(element('dt', '', label), element('dd', '', value));
    list.append(row);
  });
  return list;
}

function choices(labels, label, onSelect) {
  const group = element('div', 'kme-choices', undefined, { role: 'group', 'aria-label': label });
  const buttons = labels.map((text, index) => {
    const item = button(text, () => {
      buttons.forEach((entry, i) => entry.setAttribute('aria-pressed', String(i === index)));
      onSelect(index);
    }, { 'aria-pressed': index === 0 });
    group.append(item);
    return item;
  });
  return group;
}

function sourcePreview(panel, prefix) {
  const form = element('form', 'kme-form', undefined, { 'aria-label': '来源登记示例' });
  const nameLabel = element('label', 'kme-field');
  nameLabel.append(element('span', '', '来源名称'));
  const name = element('input', '', undefined, { type: 'text', value: '演示来源A', maxlength: 80, required: true, 'data-testid': 'source-name' });
  nameLabel.append(name);
  const licenseLabel = element('label', 'kme-field');
  licenseLabel.append(element('span', '', '使用许可'));
  const license = element('select', '', undefined, { 'data-testid': 'source-license' });
  [['unchecked', '尚未核对'], ['internal', '已有内部使用依据（示例）']].forEach(([value, text]) => {
    license.append(element('option', '', text, { value }));
  });
  licenseLabel.append(license);
  const submit = element('button', 'kme-button kme-primary', '预览登记结果', { type: 'submit', 'data-testid': 'source-submit' });
  const result = note('填写后可查看页面内的登记示例，不会保存记录。', true);
  result.dataset.testid = 'source-result';
  form.addEventListener('submit', event => {
    event.preventDefault();
    const sourceName = name.value.trim();
    if (!sourceName) {
      name.setCustomValidity('请填写来源名称');
      name.reportValidity();
      return;
    }
    result.textContent = `登记结果示例：${sourceName}；${license.value === 'internal' ? '内部使用依据待复核' : '许可尚未核对，不可据此发布'}。仅在本页展示，未保存。`;
  });
  name.addEventListener('input', () => name.setCustomValidity(''));
  form.append(nameLabel, licenseLabel, submit);
  const details = element('details', 'kme-details');
  details.id = `${prefix}-license-details`;
  details.append(element('summary', '', '查看许可说明'), note('来源公开、能下载，不等于允许发布或再次分发。真实登记需要保留许可文本、适用范围与核对记录；这里的选项不构成许可批准。'));
  panel.append(form, result, details, note('已有来源登记和许可管理基础；订阅周期与自动检查仍在规划。'));
}

function assetPreview(panel) {
  const count = note('', true);
  count.dataset.testid = 'asset-filter-result';
  const table = element('table', 'kme-table', undefined, { 'aria-label': '资产库示例' });
  const head = element('thead');
  const heading = element('tr');
  ['资料名称 / 来源', '类型', '最新状态', '可获取版本'].forEach(text => heading.append(element('th', '', text, { scope: 'col' })));
  head.append(heading);
  const body = element('tbody', '', undefined, { 'data-testid': 'asset-rows' });
  table.append(head, body);
  const render = index => {
    const rows = assets.filter(asset => index === 0 || asset.kind === ['全部', '文本', '表格', '图片'][index]);
    body.replaceChildren();
    rows.forEach(asset => {
      const row = element('tr');
      const title = element('td');
      title.append(element('strong', '', asset.name), element('small', '', asset.source));
      row.append(title, element('td', '', asset.kind), element('td', '', asset.status), element('td', '', asset.version));
      body.append(row);
    });
    count.textContent = `${rows.length} 条合成记录；筛选只作用于本页示例。`;
  };
  const filters = choices(['全部', '文本', '表格', '图片'], '筛选资产类型', render);
  filters.dataset.testid = 'asset-filters';
  const scroll = element('div', 'kme-table-scroll', undefined, { tabindex: 0, role: 'region', 'aria-label': '资产表格，可横向滚动' });
  scroll.append(table);
  panel.append(filters, count, scroll, note('“字段一致性样表”的新版本被隔离，旧的 v1 仍是示例中的可获取版本。'));
  render(0);
}

function qualityPreview(panel, prefix) {
  const summary = record([['资料', '字段一致性样表'], ['来源', '演示来源B']]);
  const state = element('div', 'kme-state', undefined, { 'data-testid': 'quality-version-result' });
  const failureId = `${prefix}-quality-failure`;
  const failure = note('失败项示例：第 8 行的字段数与 CSV 表头不一致。修正文件后需作为新版本导入，不覆盖原件。');
  failure.id = failureId;
  failure.hidden = true;
  const showFailure = button('查看失败项', () => {
    failure.hidden = !failure.hidden;
    showFailure.setAttribute('aria-expanded', String(!failure.hidden));
    showFailure.textContent = failure.hidden ? '查看失败项' : '收起失败项';
  }, { 'aria-expanded': false, 'aria-controls': failureId, 'data-testid': 'quality-failure-toggle' });
  const render = index => {
    state.replaceChildren(
      element('h4', '', index === 0 ? '新版 v2 · 隔离示例' : '旧版 v1 · 可用示例'),
      note(index === 0 ? '示例中的基础检查未通过，不能发布这次导入。上一可用版本 v1 保留。' : '查看的是旧的固定版本；新版 v2 出现问题，不会覆盖 v1。真实获取还需检查当前许可与发布状态。'),
    );
    showFailure.hidden = index !== 0;
    failure.hidden = true;
    showFailure.setAttribute('aria-expanded', 'false');
    showFailure.textContent = '查看失败项';
  };
  panel.append(summary, choices(['新版 v2', '旧可用版 v1'], '选择质量示例版本', render), state, showFailure, failure, note('这里只演示基础检查与版本保留规则。文档解析、OCR 和标注集加工尚未接入。'));
  render(0);
}

function acquisitionPreview(panel) {
  const explanation = element('div', 'kme-state', undefined, { role: 'status', 'data-testid': 'acquisition-step-result' });
  const steps = [
    ['发现版本', '以“公开指标样表”为例：先比较上游固定版本与已保存版本。这里不访问任何数据源。'],
    ['取得新增', '正式接入后才会按许可获取新增或修订文件，失败时记录原因并重试。本页不执行下载。'],
    ['保留快照', '每次获取保存输入版本与摘要，再交给加工和质量检查；不会直接把下载结果标为可信。'],
  ];
  const render = index => explanation.replaceChildren(element('h4', '', steps[index][0]), note(steps[index][1]));
  panel.append(choices(steps.map(step => step[0]), '查看持续获取步骤', render), explanation, record([['示例资料', '公开指标样表'], ['计划来源', '官方 API、Hugging Face、Roboflow'], ['当前能力', '持续获取与调度尚未实现']]));
  render(0);
}

function knowledgePreview(panel) {
  const result = element('div', 'kme-state', undefined, { role: 'status', 'data-testid': 'knowledge-result' });
  const examples = [
    ['文档', '行业研究摘录', '查看来源与固定版本后，返回带引用的片段。当前仅展示预置说明，没有运行检索。'],
    ['表格', '公开指标样表', '按字段、单位和期间查询；口径不明确时需要核对。当前没有连接查询服务。'],
    ['图片', '图像参考样本', '按类别与使用条件筛选固定版本图片集。当前没有执行数据集筛选。'],
  ];
  const render = index => result.replaceChildren(element('h4', '', examples[index][1]), note(examples[index][2]));
  panel.append(choices(examples.map(item => item[0]), '查看数据服务示例', render), result, note('知识检索、结构化查询和数据集交付按后续阶段建设；资产原件预览和下载属于已有基础能力。'));
  render(0);
}

function curatorPreview(panel) {
  const request = element('p', 'kme-request', '示例请求：找出可以使用的表格，并说明版本和来源。');
  const result = element('div', 'kme-state', undefined, { role: 'status', 'data-testid': 'curator-result' });
  result.hidden = true;
  const show = button('查看预置回答', () => {
    result.hidden = false;
    result.replaceChildren(element('h4', '', '预置回答，未接入 Agent'));
    const list = element('ul', 'kme-results');
    list.append(element('li', '', '公开指标样表 · v1 · 演示来源B'), element('li', '', '字段一致性样表 · v1 · 演示来源B；新版 v2 为隔离示例'));
    result.append(list, note('这些结果来自页面内固定样例，没有检索、模型推理或补采。真实 Agent 也必须复用许可与质量规则。'));
    show.setAttribute('aria-expanded', 'true');
  }, { 'aria-expanded': false, 'data-testid': 'curator-request' });
  const reset = button('收起回答', () => {
    result.hidden = true;
    show.setAttribute('aria-expanded', 'false');
  });
  panel.append(request, element('div', 'kme-actions'), result, note('Curator 的需求理解、数据调查及任务编排尚未接入。'));
  panel.querySelector('.kme-actions').append(show, reset);
}

function operationsPreview(panel) {
  const result = element('div', 'kme-state', undefined, { role: 'status', 'data-testid': 'operations-result' });
  const render = retried => {
    result.replaceChildren(element('h4', '', retried ? '重试说明' : '失败记录示例'), note(retried ? '正式重试会保留本次失败，创建新的运行尝试，再检查结果。本页只切换说明，没有创建任务或恢复服务。' : '“公开指标样表”的上游请求超时。保留失败原因和上一可用版本，待检查后再决定是否重试。'));
  };
  panel.append(record([['示例任务', '公开指标样表 · 更新检查'], ['状态', '超时示例，非真实任务']]), result, button('演示重试', () => render(true), { 'data-testid': 'operations-retry' }), note('运行保障与部署能力逐步建设；本页没有实时监控、成本数据或生产恢复能力。'));
  render(false);
}

const modules = [
  { id: 'sources', name: '来源与订阅', status: '已有来源与许可基础', description: '先确认资料来自哪里、允许怎样使用。订阅和更新周期后续接入。', render: sourcePreview },
  { id: 'acquisition', name: '获取与更新', status: '规划', description: '从发现上游版本，到保存新增和修订，了解每一步做什么。', render: acquisitionPreview },
  { id: 'quality', name: '加工与质量', status: '已有基础检查；加工规划', description: '查看一份样表的新旧版本，看看失败批次怎样与可用版本分开。', render: qualityPreview },
  { id: 'assets', name: '资产、版本与权限', status: '已有资产管理基础', description: '按资料类型找数据，查看来源、当前状态与可获取版本。', render: assetPreview },
  { id: 'knowledge', name: '知识与数据服务', status: '规划', description: '文档、表格和图片有不同的查询方式，结果都需要定位到来源。', render: knowledgePreview },
  { id: 'curator', name: 'Curator', status: '规划，未接入 Agent', description: '用一条取数需求，预览回答需要附带哪些信息。', render: curatorPreview },
  { id: 'operations', name: '运行保障', status: '规划', description: '让失败原因和重试过程可查，而不是只显示一个“失败”。', render: operationsPreview },
];

export function mountModuleExplorer(container) {
  const prefix = `kei-module-explorer-${++explorerCount}`;
  const root = element('section', 'kme', undefined, { 'aria-label': '七个模块功能示例', 'data-testid': 'module-explorer' });
  const notice = element('p', 'kme-notice', '功能示例，未连接业务服务。所有资料、版本和操作结果均为合成演示，不会保存或运行任务。');
  const layout = element('div', 'kme-layout');
  const tablist = element('div', 'kme-tabs', undefined, { role: 'tablist', 'aria-label': '选择平台模块' });
  const content = element('div', 'kme-content');
  const media = matchMedia('(max-width: 700px)');
  const syncOrientation = () => tablist.setAttribute('aria-orientation', media.matches ? 'horizontal' : 'vertical');
  syncOrientation();
  media.addEventListener('change', syncOrientation);
  const tabs = [];
  const panels = [];
  const select = (index, focus = false) => {
    tabs.forEach((tab, i) => {
      tab.setAttribute('aria-selected', String(i === index));
      tab.tabIndex = i === index ? 0 : -1;
      panels[i].hidden = i !== index;
    });
    root.dataset.activeModule = modules[index].id;
    if (focus) tabs[index].focus();
    if (media.matches) tabs[index].scrollIntoView({ block: 'nearest', inline: 'nearest' });
  };
  modules.forEach((module, index) => {
    const tabId = `${prefix}-tab-${module.id}`;
    const panelId = `${prefix}-panel-${module.id}`;
    const tab = button(module.name, () => select(index), { role: 'tab', id: tabId, 'aria-controls': panelId, 'aria-selected': index === 0, 'data-testid': `module-tab-${module.id}` });
    tab.className = 'kme-tab';
    tab.tabIndex = index === 0 ? 0 : -1;
    tab.addEventListener('keydown', event => {
      let next;
      if (event.key === 'ArrowDown' || event.key === 'ArrowRight') next = (index + 1) % modules.length;
      else if (event.key === 'ArrowUp' || event.key === 'ArrowLeft') next = (index - 1 + modules.length) % modules.length;
      else if (event.key === 'Home') next = 0;
      else if (event.key === 'End') next = modules.length - 1;
      if (next !== undefined) {
        event.preventDefault();
        select(next, true);
      }
    });
    const panel = element('div', 'kme-panel', undefined, { role: 'tabpanel', id: panelId, 'aria-labelledby': tabId, tabindex: 0, 'data-testid': `module-panel-${module.id}` });
    panel.hidden = index !== 0;
    const header = element('header', 'kme-panel-heading');
    header.append(element('h3', '', module.name), element('span', 'kme-status', module.status), note(module.description));
    const body = element('div', 'kme-panel-body');
    module.render(body, prefix);
    panel.append(header, body);
    tabs.push(tab);
    panels.push(panel);
    tablist.append(tab);
    content.append(panel);
  });
  layout.append(tablist, content);
  root.append(notice, layout);
  root.dataset.activeModule = modules[0].id;
  container.append(root);
  return () => {
    media.removeEventListener('change', syncOrientation);
    root.remove();
  };
}
