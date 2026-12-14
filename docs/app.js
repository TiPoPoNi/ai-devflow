(function () {
  'use strict';

  const WEB_STAGES = [
    'Requirement Agent',
    'Architecture Agent',
    'Developer Agent',
    'Execution Manager',
    'Browser QA Validator',
    'Code Review Agent',
    'Deployment Adapter',
  ];

  const MOBILE_STAGES = [
    'Mobile Requirement Agent',
    'Mobile Architecture Agent',
    'Mobile Developer Agent',
    'Mobile QA/Build Agent',
  ];

  const form = document.getElementById('sim-form');
  const reqInput = document.getElementById('req-input');
  const repairSelect = document.getElementById('repair-select');
  const statusPill = document.getElementById('sim-status');
  const metricStatus = document.getElementById('metric-status');
  const metricFixes = document.getElementById('metric-fixes');
  const metricQa = document.getElementById('metric-qa');
  const metricReview = document.getElementById('metric-review');
  const stageList = document.getElementById('stage-list');
  const simLog = document.getElementById('sim-log');

  function renderStages(stages, completedCount, repairedLabel) {
    stageList.innerHTML = '';
    stages.forEach(function (name, idx) {
      const li = document.createElement('li');
      li.className = 'stage-item' + (idx < completedCount ? ' done' : '');
      const label = document.createElement('span');
      label.textContent = name;
      const tag = document.createElement('small');
      tag.textContent = idx < completedCount ? 'PASS' : 'PENDING';
      li.appendChild(label);
      li.appendChild(tag);
      stageList.appendChild(li);
    });
    if (repairedLabel) {
      const li = document.createElement('li');
      li.className = 'stage-item repaired';
      const label = document.createElement('span');
      label.textContent = repairedLabel;
      const tag = document.createElement('small');
      tag.textContent = 'RECOVERED';
      li.appendChild(label);
      li.appendChild(tag);
      stageList.appendChild(li);
    }
  }

  function runSimulation(event) {
    if (event) event.preventDefault();
    const requirement = (reqInput.value || '').trim() || 'Build an interactive web app';
    const platformInput = form.querySelector('input[name="platform"]:checked');
    const platform = platformInput ? platformInput.value : 'web';
    const scenario = repairSelect.value;

    const logs = [];
    logs.push('[Supervisor] Starting deterministic AI DevFlow 2.0 simulation (' + platform + ')');
    logs.push('[Requirement] "' + requirement + '"');

    if (platform === 'mobile') {
      MOBILE_STAGES.forEach(function (stage, index) {
        logs.push('[' + (index + 1) + '/4] ' + stage + ': PASS');
      });
      logs.push('[Mobile QA] React Native / Expo syntax & storage checks passed (store deployment excluded).');
      statusPill.className = 'pill pass';
      statusPill.textContent = 'PASS';
      metricStatus.textContent = 'PASS';
      metricFixes.textContent = '0';
      metricQa.textContent = 'PASS (3/3)';
      metricReview.textContent = 'N/A (Mobile)';
      renderStages(MOBILE_STAGES, MOBILE_STAGES.length, null);
      simLog.textContent = logs.join('\n');
      return;
    }

    const fixCount = scenario === 'fix-2' ? 2 : scenario === 'fix-1' ? 1 : 0;
    logs.push('[1/7] Requirement Agent: PASS (deliverables: index.html, styles.css, script.js)');
    logs.push('[2/7] Architecture Agent: PASS (UI Layer, Client Logic, Styles)');
    logs.push('[3/7] Developer Agent: PASS (3/3 non-empty files verified)');
    logs.push('[4/7] Execution Manager: PASS (local static server verified)');

    if (fixCount === 0) {
      logs.push('[5/7] Browser QA Validator: PASS (HTTP 200, asset integrity, Node DOM VM clean)');
    } else {
      for (let i = 1; i <= fixCount; i += 1) {
        logs.push('[5/7] Browser QA Validator (attempt ' + i + '): FAIL (DOM binding defect detected)');
        logs.push('[Repair ' + i + '/3] Bug Fix Agent: patched script.js event handler');
      }
      logs.push('[5/7] Browser QA Validator (retest): PASS (all checks passing)');
    }

    logs.push('[6/7] Code Review Agent: PASS (verdict=PASS, 0 security findings)');
    logs.push('[7/7] Deployment Adapter: PASS (static artifact validated)');

    statusPill.className = 'pill pass';
    statusPill.textContent = 'PASS';
    metricStatus.textContent = 'PASS';
    metricFixes.textContent = String(fixCount);
    metricQa.textContent = 'PASS (6/6)';
    metricReview.textContent = 'PASS';
    renderStages(
      WEB_STAGES,
      WEB_STAGES.length,
      fixCount > 0 ? 'Bug Fix Loop (' + fixCount + ' repair' + (fixCount > 1 ? 's' : '') + ')' : null
    );
    simLog.textContent = logs.join('\n');
  }

  const tabs = document.querySelectorAll('.tab');
  const demoFrame = document.getElementById('demo-frame');
  const previewTitle = document.getElementById('preview-title');
  const previewLink = document.getElementById('preview-link');

  tabs.forEach(function (tab) {
    tab.addEventListener('click', function () {
      tabs.forEach(function (btn) { btn.classList.remove('active'); });
      tab.classList.add('active');
      const target = tab.getAttribute('data-demo');
      const title = tab.getAttribute('data-title');
      demoFrame.src = target;
      previewTitle.textContent = title;
      previewLink.href = target;
    });
  });

  form.addEventListener('submit', runSimulation);
  renderStages(WEB_STAGES, 0, null);
})();
