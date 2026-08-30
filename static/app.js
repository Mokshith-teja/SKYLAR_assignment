/**
 * Skylark Drones — Monday.com Business Intelligence Agent Frontend Logic
 * Obsidian Glassmorphism Executive Command Center
 */

document.addEventListener('DOMContentLoaded', () => {
    initNavigation();
    initChatCopilot();
    initBIExplorer();
    initLeadershipStudio();
    initMondayConfig();
    fetchSystemHealth();
});

let waterfallChartInstance = null;
let sectorsChartInstance = null;
let chatChartInstances = {};

/* ==========================================================================
   1. NAVIGATION & TAB SWITCHING
   ========================================================================== */

function initNavigation() {
    const navItems = document.querySelectorAll('.nav-item');
    const tabContents = document.querySelectorAll('.tab-content');
    const pageTitle = document.getElementById('page-title');
    const pageSubtitle = document.getElementById('page-subtitle');

    const tabMeta = {
        'tab-copilot': {
            title: 'Executive AI Copilot',
            subtitle: 'Founder-level commercial & operational intelligence across Monday.com boards'
        },
        'tab-explorer': {
            title: 'Monday.com BI Board Explorer',
            subtitle: 'Live synchronized metrics, stage waterfall, and sector financial realization'
        },
        'tab-leadership': {
            title: 'Executive Leadership Studio',
            subtitle: '1-Click C-suite founder updates, QBR presentation decks, and risk pulses'
        },
        'tab-connection': {
            title: 'Monday.com GraphQL Hub & Data Health',
            subtitle: 'Dynamic schema connection manager and data quality resilience scorecard'
        }
    };

    navItems.forEach(item => {
        item.addEventListener('click', () => {
            const targetTab = item.getAttribute('data-tab');

            navItems.forEach(n => n.classList.remove('active'));
            tabContents.forEach(t => t.classList.remove('active'));

            item.classList.add('active');
            const targetEl = document.getElementById(targetTab);
            if (targetEl) {
                targetEl.classList.add('active');
            }

            if (tabMeta[targetTab]) {
                pageTitle.textContent = tabMeta[targetTab].title;
                pageSubtitle.textContent = tabMeta[targetTab].subtitle;
            }

            if (targetTab === 'tab-explorer') {
                loadExplorerData();
            } else if (targetTab === 'tab-leadership') {
                loadFounderReport();
            }
        });
    });

    document.getElementById('btn-quick-briefing')?.addEventListener('click', () => {
        document.getElementById('nav-leadership')?.click();
    });
}

/* ==========================================================================
   2. COPILOT (AI CHAT) ENGINE
   ========================================================================== */

function initChatCopilot() {
    const chatForm = document.getElementById('chat-form');
    const userInput = document.getElementById('user-input');
    const promptChips = document.querySelectorAll('.prompt-chip');

    promptChips.forEach(chip => {
        chip.addEventListener('click', () => {
            const promptText = chip.getAttribute('data-prompt');
            if (promptText) {
                executePrompt(promptText);
            }
        });
    });

    chatForm?.addEventListener('submit', (e) => {
        e.preventDefault();
        const query = userInput.value.trim();
        if (query) {
            executePrompt(query);
            userInput.value = '';
        }
    });

    userInput?.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            chatForm.dispatchEvent(new Event('submit'));
        }
    });
}

window.executePrompt = async function(query) {
    const chatTimeline = document.getElementById('chat-timeline');
    if (!chatTimeline) return;

    // Append User Message
    appendUserMessage(query);

    // Append Loading Assistant Message
    const loadingId = 'loading-' + Date.now();
    appendLoadingMessage(loadingId);
    chatTimeline.scrollTop = chatTimeline.scrollHeight;

    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query: query })
        });

        const data = await response.json();
        removeLoadingMessage(loadingId);
        appendAssistantResponse(data);
    } catch (err) {
        removeLoadingMessage(loadingId);
        appendAssistantError(`Network or server error: ${err.message}`);
    }

    chatTimeline.scrollTop = chatTimeline.scrollHeight;
};

function appendUserMessage(text) {
    const chatTimeline = document.getElementById('chat-timeline');
    const msgDiv = document.createElement('div');
    msgDiv.className = 'message message-user';
    msgDiv.innerHTML = `
        <div class="avatar">👤</div>
        <div class="message-body">
            <div class="message-header">
                <span class="sender-name">Founder / Leadership</span>
                <span class="message-time">Just now</span>
            </div>
            <div class="message-content">
                <p>${escapeHtml(text)}</p>
            </div>
        </div>
    `;
    chatTimeline.appendChild(msgDiv);
}

function appendLoadingMessage(id) {
    const chatTimeline = document.getElementById('chat-timeline');
    const msgDiv = document.createElement('div');
    msgDiv.className = 'message message-assistant';
    msgDiv.id = id;
    msgDiv.innerHTML = `
        <div class="avatar">🦅</div>
        <div class="message-body">
            <div class="message-header">
                <span class="sender-name">Skylark Executive AI</span>
                <span class="message-time">Synthesizing Monday.com boards...</span>
            </div>
            <div class="message-content">
                <p style="color: var(--text-muted);"><em>Analyzing Deals Funnel & Work Orders with dynamic schema resilience...</em></p>
            </div>
        </div>
    `;
    chatTimeline.appendChild(msgDiv);
}

function removeLoadingMessage(id) {
    const el = document.getElementById(id);
    if (el) el.remove();
}

function appendAssistantResponse(data) {
    const chatTimeline = document.getElementById('chat-timeline');
    const msgDiv = document.createElement('div');
    msgDiv.className = 'message message-assistant';

    const renderedMarkdown = marked.parse(data.response || '');
    const chartId = 'chart-' + Date.now();

    let thoughtHtml = '';
    if (data.thought_trace && data.thought_trace.length > 0) {
        thoughtHtml = `
            <div class="thought-trace-box">
                <div class="thought-header" onclick="this.parentElement.classList.toggle('expanded')">
                    <span>🧠 AI Reasoning & Tool Trace (${data.thought_trace.length} steps)</span>
                    <span class="expand-indicator">▼</span>
                </div>
                <div class="thought-content">
                    <ul>
                        ${data.thought_trace.map(t => `<li>${escapeHtml(t)}</li>`).join('')}
                    </ul>
                </div>
            </div>
        `;
    }

    let chartHtml = '';
    if (data.chart) {
        chartHtml = `
            <div class="chat-chart-wrapper">
                <canvas id="${chartId}" style="max-height: 240px;"></canvas>
            </div>
        `;
    }

    let caveatsHtml = '';
    if (data.caveats && data.caveats.length > 0) {
        caveatsHtml = `
            <div class="caveat-banner">
                <strong>🛡️ Data Quality & Resilience Caveats:</strong>
                <ul style="margin: 4px 0 0 16px;">
                    ${data.caveats.map(c => `<li>${marked.parseInline(c)}</li>`).join('')}
                </ul>
            </div>
        `;
    }

    let followUpsHtml = '';
    if (data.follow_up_suggestions && data.follow_up_suggestions.length > 0) {
        followUpsHtml = `
            <div class="follow-up-box">
                <span class="follow-up-title">Recommended Executive Follow-ups:</span>
                <div class="follow-up-chips">
                    ${data.follow_up_suggestions.map(s => `<button class="chip" onclick="executePrompt('${escapeHtml(s)}')">${escapeHtml(s)}</button>`).join('')}
                </div>
            </div>
        `;
    }

    msgDiv.innerHTML = `
        <div class="avatar">🦅</div>
        <div class="message-body">
            <div class="message-header">
                <span class="sender-name">Skylark Executive AI</span>
                <span class="message-time">Just now</span>
                <span class="badge badge-graphql">Dynamic Schema Synced</span>
            </div>
            ${thoughtHtml}
            <div class="message-content">
                ${renderedMarkdown}
            </div>
            ${chartHtml}
            ${caveatsHtml}
            ${followUpsHtml}
        </div>
    `;

    chatTimeline.appendChild(msgDiv);

    // Initialize Chart if present
    if (data.chart) {
        setTimeout(() => {
            renderChatChart(chartId, data.chart);
        }, 100);
    }
}

function renderChatChart(canvasId, config) {
    const ctx = document.getElementById(canvasId)?.getContext('2d');
    if (!ctx) return;

    if (chatChartInstances[canvasId]) {
        chatChartInstances[canvasId].destroy();
    }

    chatChartInstances[canvasId] = new Chart(ctx, {
        type: config.type || 'bar',
        data: {
            labels: config.labels || [],
            datasets: config.datasets || []
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: !!config.title,
                    text: config.title || '',
                    color: '#f8fafc',
                    font: { family: 'Plus Jakarta Sans', size: 13, weight: '700' }
                },
                legend: {
                    labels: { color: '#94a3b8', font: { family: 'Plus Jakarta Sans', size: 11 } }
                }
            },
            scales: config.type === 'doughnut' ? {} : {
                x: { ticks: { color: '#94a3b8', font: { family: 'Plus Jakarta Sans', size: 10 } }, grid: { color: 'rgba(255, 255, 255, 0.05)' } },
                y: { ticks: { color: '#94a3b8', font: { family: 'Plus Jakarta Sans', size: 10 } }, grid: { color: 'rgba(255, 255, 255, 0.05)' } }
            }
        }
    });
}

function appendAssistantError(msg) {
    const chatTimeline = document.getElementById('chat-timeline');
    const msgDiv = document.createElement('div');
    msgDiv.className = 'message message-assistant';
    msgDiv.innerHTML = `
        <div class="avatar">⚠️</div>
        <div class="message-body">
            <div class="message-header">
                <span class="sender-name">System Alert</span>
                <span class="message-time">Just now</span>
            </div>
            <div class="message-content">
                <p style="color: var(--danger-rose);">${escapeHtml(msg)}</p>
            </div>
        </div>
    `;
    chatTimeline.appendChild(msgDiv);
}

/* ==========================================================================
   3. BI EXPLORER DASHBOARD
   ========================================================================== */

async function initBIExplorer() {
    await loadExplorerData();
}

async function loadExplorerData() {
    try {
        const [sumRes, secRes, watRes, arRes] = await Promise.all([
            fetch('/api/metrics/summary').then(r => r.json()),
            fetch('/api/metrics/sectors').then(r => r.json()),
            fetch('/api/metrics/waterfall').then(r => r.json()),
            fetch('/api/metrics/ar-exposure?top_n=10').then(r => r.json())
        ]);

        updateKPICards(sumRes);
        renderWaterfallChart(watRes);
        renderSectorsChart(secRes);
        populateSectorsTable(secRes);
        populateARTable(arRes);
    } catch (err) {
        console.error('Error loading BI explorer data:', err);
    }
}

function updateKPICards(data) {
    if (!data || !data.commercial) return;

    const comm = data.commercial;
    const ops = data.operational;
    const fin = data.financial;

    // Top Header Mini Cards
    document.getElementById('top-kpi-pipeline').textContent = `₹${comm.total_pipeline_cr} Cr`;
    document.getElementById('top-kpi-won').textContent = `₹${comm.won_revenue_cr} Cr`;
    document.getElementById('top-kpi-ar').textContent = `₹${fin.accounts_receivable_cr} Cr`;

    // Explorer KPI Cards
    document.getElementById('exp-total-pipeline').textContent = `₹${comm.total_pipeline_cr} Cr`;
    document.getElementById('exp-weighted-pipeline').textContent = `₹${comm.weighted_pipeline_cr} Cr`;
    document.getElementById('exp-won-revenue').textContent = `₹${comm.won_revenue_cr} Cr`;
    document.getElementById('exp-win-rate').textContent = `${comm.win_rate_pct}%`;
    document.getElementById('exp-contract-value').textContent = `₹${fin.total_executed_contract_cr} Cr`;
    document.getElementById('exp-total-wo').textContent = `${ops.total_work_orders}`;
    document.getElementById('exp-unbilled-backlog').textContent = `₹${fin.unbilled_backlog_cr} Cr`;
    document.getElementById('exp-ar-exposure').textContent = `₹${fin.accounts_receivable_cr} Cr`;
}

function renderWaterfallChart(stages) {
    const ctx = document.getElementById('chart-waterfall')?.getContext('2d');
    if (!ctx) return;

    if (waterfallChartInstance) waterfallChartInstance.destroy();

    const topStages = stages.slice(0, 7);
    waterfallChartInstance = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: topStages.map(s => s.stage.replace(/^[A-O]\.\s*/, '')),
            datasets: [{
                label: 'Pipeline Value (₹ Cr)',
                data: topStages.map(s => s.deal_value_cr),
                backgroundColor: '#3b82f6',
                borderRadius: 6
            }, {
                label: 'Weighted Forecast (₹ Cr)',
                data: topStages.map(s => s.weighted_value_cr),
                backgroundColor: '#06b6d4',
                borderRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { labels: { color: '#94a3b8', font: { family: 'Plus Jakarta Sans', size: 11 } } }
            },
            scales: {
                x: { ticks: { color: '#94a3b8', font: { family: 'Plus Jakarta Sans', size: 10 } }, grid: { display: false } },
                y: { ticks: { color: '#94a3b8', font: { family: 'Plus Jakarta Sans', size: 10 } }, grid: { color: 'rgba(255, 255, 255, 0.05)' } }
            }
        }
    });
}

function renderSectorsChart(sectors) {
    const ctx = document.getElementById('chart-sectors')?.getContext('2d');
    if (!ctx) return;

    if (sectorsChartInstance) sectorsChartInstance.destroy();

    const topSectors = sectors.slice(0, 5);
    sectorsChartInstance = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: topSectors.map(s => s.sector),
            datasets: [{
                label: 'Pipeline (₹ Cr)',
                data: topSectors.map(s => s.deal_value_cr),
                backgroundColor: '#8b5cf6',
                borderRadius: 6
            }, {
                label: 'Billed Revenue (₹ Cr)',
                data: topSectors.map(s => s.billed_value_cr),
                backgroundColor: '#10b981',
                borderRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { labels: { color: '#94a3b8', font: { family: 'Plus Jakarta Sans', size: 11 } } }
            },
            scales: {
                x: { ticks: { color: '#94a3b8', font: { family: 'Plus Jakarta Sans', size: 10 } }, grid: { display: false } },
                y: { ticks: { color: '#94a3b8', font: { family: 'Plus Jakarta Sans', size: 10 } }, grid: { color: 'rgba(255, 255, 255, 0.05)' } }
            }
        }
    });
}

function populateSectorsTable(sectors) {
    const tbody = document.getElementById('tbody-sectors');
    if (!tbody) return;

    tbody.innerHTML = sectors.map(s => `
        <tr>
            <td><strong>${s.sector}</strong></td>
            <td>₹${s.deal_value_cr} Cr</td>
            <td>${s.win_rate_pct}%</td>
            <td>${s.work_orders_count}</td>
            <td><span class="text-success">₹${s.billed_value_cr} Cr</span></td>
            <td><span class="text-danger">₹${s.ar_exposure_cr} Cr</span></td>
            <td>${s.execution_completion_pct}%</td>
        </tr>
    `).join('');
}

function populateARTable(arList) {
    const tbody = document.getElementById('tbody-ar');
    if (!tbody) return;

    tbody.innerHTML = arList.map(r => `
        <tr>
            <td><code>${r.customer_code}</code></td>
            <td>${r.deal_name}</td>
            <td>${r.sector}</td>
            <td><strong class="text-danger">₹${r.accounts_receivable_cr} Cr</strong></td>
            <td><span class="badge ${r.execution_status === 'Completed' ? 'badge-graphql' : ''}">${r.execution_status}</span></td>
            <td><code>${r.kam_code}</code></td>
        </tr>
    `).join('');
}

/* ==========================================================================
   4. LEADERSHIP STUDIO
   ========================================================================== */

let currentLeadershipMarkdown = '';

function initLeadershipStudio() {
    document.getElementById('btn-generate-founder-report')?.addEventListener('click', () => {
        const period = document.getElementById('select-report-period')?.value || 'Current Quarter';
        loadFounderReport(period);
    });

    document.getElementById('btn-generate-qbr')?.addEventListener('click', loadQBRReport);

    document.getElementById('btn-copy-markdown')?.addEventListener('click', () => {
        if (currentLeadershipMarkdown) {
            navigator.clipboard.writeText(currentLeadershipMarkdown);
            alert('Leadership report copied to clipboard in Markdown format!');
        }
    });

    document.getElementById('btn-print-report')?.addEventListener('click', () => {
        window.print();
    });
}

async function loadFounderReport(period = 'Current Quarter (Q3-Q4)') {
    const container = document.getElementById('leadership-rendered-content');
    if (!container) return;

    container.innerHTML = '<p style="color: var(--text-muted);"><em>Synthesizing C-suite leadership update from Monday.com boards...</em></p>';

    try {
        const res = await fetch(`/api/leadership/founder-update?period=${encodeURIComponent(period)}`);
        const data = await res.json();
        currentLeadershipMarkdown = data.markdown;
        container.innerHTML = marked.parse(data.markdown);
    } catch (err) {
        container.innerHTML = `<p style="color: var(--danger-rose);">Failed to generate leadership report: ${err.message}</p>`;
    }
}

async function loadQBRReport() {
    const container = document.getElementById('leadership-rendered-content');
    if (!container) return;

    container.innerHTML = '<p style="color: var(--text-muted);"><em>Generating Quarterly Business Review (QBR) deck outline...</em></p>';

    try {
        const res = await fetch('/api/leadership/qbr-deck');
        const data = await res.json();

        let md = `# 📊 ${data.title}\n\n`;
        data.slides.forEach(s => {
            md += `### Slide ${s.slide_number}: **${s.title}**\n*${s.subtitle}*\n\n`;
            s.bullets.forEach(b => {
                md += `* ${b}\n`;
            });
            md += `\n---\n\n`;
        });

        currentLeadershipMarkdown = md;
        container.innerHTML = marked.parse(md);
    } catch (err) {
        container.innerHTML = `<p style="color: var(--danger-rose);">Failed to load QBR slides: ${err.message}</p>`;
    }
}

/* ==========================================================================
   5. MONDAY.COM CONFIG & HEALTH
   ========================================================================== */

function initMondayConfig() {
    const configForm = document.getElementById('monday-config-form');
    const btnTest = document.getElementById('btn-test-conn');

    btnTest?.addEventListener('click', async () => {
        const testBox = document.getElementById('conn-test-box');
        const testLog = document.getElementById('conn-test-log');
        testBox.style.display = 'block';
        testLog.textContent = 'Testing Monday.com GraphQL API connection and querying schema...';

        try {
            const res = await fetch('/api/health');
            const data = await res.json();
            testLog.textContent = JSON.stringify(data.connection, null, 2);
        } catch (err) {
            testLog.textContent = `Connection Test Failed: ${err.message}`;
        }
    });

    configForm?.addEventListener('submit', async (e) => {
        e.preventDefault();
        const token = document.getElementById('monday-token').value.trim();
        const dealsId = document.getElementById('deals-board-id').value.trim();
        const woId = document.getElementById('wo-board-id').value.trim();

        try {
            const res = await fetch('/api/monday/configure', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    api_token: token,
                    deals_board_id: dealsId,
                    work_orders_board_id: woId
                })
            });
            const result = await res.json();
            alert(`Monday.com Configuration Updated!\nMode: ${result.connection.mode}\nStatus: ${result.connection.message}`);
            fetchSystemHealth();
            loadExplorerData();
        } catch (err) {
            alert(`Error updating configuration: ${err.message}`);
        }
    });
}

async function fetchSystemHealth() {
    try {
        const res = await fetch('/api/health');
        const data = await res.json();
        const audit = data.data_health;

        // Mini status in sidebar
        const score = audit.overall_health_score || 92;
        document.getElementById('mini-health-pct').textContent = `${score}%`;
        document.getElementById('mini-health-bar').style.width = `${score}%`;
        document.getElementById('audit-score-val').textContent = score;

        document.getElementById('audit-deals-health').textContent = `${audit.deals_audit.health_score}%`;
        document.getElementById('audit-wo-health').textContent = `${audit.work_audit.health_score}%`;
        document.getElementById('audit-link-health').textContent = `${audit.cross_audit.linkage_rate_pct}%`;

        const caveatsList = document.getElementById('audit-caveats-list');
        if (caveatsList && audit.executive_caveats) {
            caveatsList.innerHTML = audit.executive_caveats.map(c => `<li>${marked.parseInline(c)}</li>`).join('');
        }

        if (data.connection && data.connection.authenticated) {
            document.getElementById('conn-status-text').textContent = data.connection.mode;
        }
    } catch (err) {
        console.error('Failed to fetch system health:', err);
    }
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
