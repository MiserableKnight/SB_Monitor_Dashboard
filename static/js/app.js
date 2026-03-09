// 全局变量
let currentThreshold = 10.0;
let currentType = 'ALL';

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    loadTotalStats();
    loadSBSummary();
    loadCompanySummary();

    // 绑定筛选按钮事件
    document.getElementById('apply-filter').addEventListener('click', function() {
        currentThreshold = parseFloat(document.getElementById('threshold-input').value);
        currentType = document.getElementById('type-select').value;
        loadSoonDue();
    });
});

// 加载总体统计
async function loadTotalStats() {
    try {
        const response = await fetch('/api/stats/total');
        const result = await response.json();

        if (result.success) {
            const stats = result.data;
            document.getElementById('total-sb').textContent = stats['总SB数'];
            document.getElementById('total-aircraft').textContent = stats['监控机型总数'];
            document.getElementById('total-completed').textContent = stats['已完成总数'];
            document.getElementById('total-soon-due').textContent = stats['即将到期总数'];
            document.getElementById('total-overdue').textContent = stats['已过期总数'];
        }
    } catch (error) {
        console.error('加载总体统计失败:', error);
    }
}

// 加载SB汇总
async function loadSBSummary() {
    try {
        const response = await fetch('/api/stats/summary');
        const result = await response.json();

        if (result.success) {
            const sbData = result.data;
            renderSBTable(sbData);
            renderCharts(sbData);
        }
    } catch (error) {
        console.error('加载SB汇总失败:', error);
    }
}

// 渲染SB表格
function renderSBTable(data) {
    const tbody = document.getElementById('sb-table-body');
    tbody.innerHTML = '';

    data.forEach(sb => {
        const row = document.createElement('tr');

        const completionClass = sb['完成率'] >= 80 ? 'completion-high' :
                               sb['完成率'] >= 50 ? 'completion-medium' : 'completion-low';

        row.innerHTML = `
            <td>${sb['SB序号']}</td>
            <td>${sb['SB编号']}</td>
            <td>${sb['SB名称']}</td>
            <td>${sb['类别']}</td>
            <td>${sb['完成期限']}</td>
            <td>${sb['监控机型数']}</td>
            <td>${sb['已完成']}</td>
            <td>${sb['即将到期']}</td>
            <td>${sb['已过期']}</td>
            <td class="${completionClass}">${sb['完成率']}%</td>
        `;

        tbody.appendChild(row);
    });
}

// 渲染图表
function renderCharts(data) {
    // 完成率分布图
    const completionRanges = {
        '0-20%': 0,
        '20-40%': 0,
        '40-60%': 0,
        '60-80%': 0,
        '80-100%': 0
    };

    data.forEach(sb => {
        const rate = sb['完成率'];
        if (rate < 20) completionRanges['0-20%']++;
        else if (rate < 40) completionRanges['20-40%']++;
        else if (rate < 60) completionRanges['40-60%']++;
        else if (rate < 80) completionRanges['60-80%']++;
        else completionRanges['80-100%']++;
    });

    const completionTrace = {
        x: Object.keys(completionRanges),
        y: Object.values(completionRanges),
        type: 'bar',
        marker: {
            color: ['#dc3545', '#fd7e14', '#ffc107', '#20c997', '#28a745']
        }
    };

    const completionLayout = {
        title: 'SB完成率分布',
        xaxis: { title: '完成率区间' },
        yaxis: { title: 'SB数量' },
        margin: { t: 30, b: 50, l: 50, r: 20 }
    };

    Plotly.newPlot('completion-chart', [completionTrace], completionLayout, {responsive: true});

    // 类别分布图
    const categoryCount = {};
    data.forEach(sb => {
        const category = sb['类别'];
        categoryCount[category] = (categoryCount[category] || 0) + 1;
    });

    const categoryTrace = {
        labels: Object.keys(categoryCount),
        values: Object.values(categoryCount),
        type: 'pie',
        textinfo: 'label+percent',
        textposition: 'inside'
    };

    const categoryLayout = {
        title: 'SB类别分布',
        margin: { t: 30, b: 20, l: 20, r: 20 }
    };

    Plotly.newPlot('category-chart', [categoryTrace], categoryLayout, {responsive: true});
}

// 加载即将到期飞机
async function loadSoonDue() {
    try {
        const url = `/api/stats/soon-due?threshold=${currentThreshold}&type=${currentType}`;
        const response = await fetch(url);
        const result = await response.json();

        if (result.success) {
            const soonDueData = result.data;
            renderSoonDueTable(soonDueData);
        }
    } catch (error) {
        console.error('加载即将到期飞机失败:', error);
    }
}

// 渲染即将到期表格
function renderSoonDueTable(data) {
    const tbody = document.getElementById('soon-due-table-body');
    tbody.innerHTML = '';

    if (data.length === 0) {
        tbody.innerHTML = '<tr><td colspan="10" class="text-center">暂无即将到期飞机</td></tr>';
        return;
    }

    data.forEach(item => {
        const row = document.createElement('tr');

        const remainingClass = item['剩余百分比'] <= 5 ? 'badge-overdue' : 'badge-soon-due';

        row.innerHTML = `
            <td>${item['SB序号']}</td>
            <td>${item['SB编号']}</td>
            <td>${item['SB名称']}</td>
            <td>${item['运营人']}</td>
            <td>${item['机号']}</td>
            <td>${item['类型']}</td>
            <td>${item['当前值']}</td>
            <td>${item['限值']}</td>
            <td>${item['剩余']}</td>
            <td><span class="badge ${remainingClass}">${item['剩余百分比']}%</span></td>
        `;

        tbody.appendChild(row);
    });
}

// 加载公司统计
async function loadCompanySummary() {
    try {
        const response = await fetch('/api/stats/company');
        const result = await response.json();

        if (result.success) {
            const companyData = result.data;
            renderCompanyTabs(companyData);
        }
    } catch (error) {
        console.error('加载公司统计失败:', error);
    }
}

// 渲染公司标签页
function renderCompanyTabs(companyData) {
    const tabNav = document.getElementById('company-tab-nav');
    const tabContent = document.getElementById('company-tab-content');

    // 保留"全部公司"标签
    tabNav.innerHTML = `
        <li class="nav-item">
            <a class="nav-link active" data-bs-toggle="tab" href="#company-all">全部公司概览</a>
        </li>
    `;

    tabContent.innerHTML = `
        <div class="tab-pane fade show active" id="company-all">
            <div class="row">
                <div class="col-md-12">
                    <table class="table table-striped">
                        <thead>
                            <tr>
                                <th>公司</th>
                                <th>总任务数</th>
                                <th>已完成</th>
                                <th>未完成</th>
                                <th>完成率</th>
                            </tr>
                        </thead>
                        <tbody id="company-all-table">
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    `;

    // 渲染全部公司概览表
    const allTableBody = document.getElementById('company-all-table');
    Object.keys(companyData).forEach(company => {
        const data = companyData[company];
        const completionRate = ((data.completed / data.total) * 100).toFixed(2);

        const row = document.createElement('tr');
        row.innerHTML = `
            <td><a href="#" class="company-link" data-company="${company}">${company}</a></td>
            <td>${data.total}</td>
            <td>${data.completed}</td>
            <td>${data.pending}</td>
            <td>${completionRate}%</td>
        `;
        allTableBody.appendChild(row);
    });

    // 为每个公司创建详细标签页
    Object.keys(companyData).forEach((company, index) => {
        const data = companyData[company];

        // 添加标签
        const tabItem = document.createElement('li');
        tabItem.className = 'nav-item';
        tabItem.innerHTML = `
            <a class="nav-link" data-bs-toggle="tab" href="#company-${index}">${company}</a>
        `;
        tabNav.appendChild(tabItem);

        // 添加内容
        const tabPane = document.createElement('div');
        tabPane.className = 'tab-pane fade';
        tabPane.id = `company-${index}`;

        const tableHTML = renderCompanyDetailTable(data.data);
        tabPane.innerHTML = tableHTML;
        tabContent.appendChild(tabPane);
    });

    // 绑定公司链接点击事件
    document.querySelectorAll('.company-link').forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const company = this.getAttribute('data-company');
            const companyIndex = Object.keys(companyData).indexOf(company);
            const tabLink = document.querySelector(`[href="#company-${companyIndex}"]`);
            if (tabLink) {
                tabLink.click();
            }
        });
    });
}

// 渲染公司详细表格
function renderCompanyDetailTable(data) {
    const completedData = data.filter(item => item['是否完成'] === '是');
    const pendingData = data.filter(item => item['是否完成'] === '否');

    return `
        <h6>已完成的SB (${completedData.length})</h6>
        <div class="table-responsive mb-3" style="max-height: 200px;">
            <table class="table table-sm table-striped">
                <thead>
                    <tr>
                        <th>SB编号</th>
                        <th>SB名称</th>
                        <th>机号</th>
                        <th>机型</th>
                        <th>类型</th>
                    </tr>
                </thead>
                <tbody>
                    ${completedData.map(item => `
                        <tr>
                            <td>${item['SB编号']}</td>
                            <td>${item['SB名称']}</td>
                            <td>${item['机号']}</td>
                            <td>${item['机型']}</td>
                            <td>${item['类型']}</td>
                        </tr>
                    `).join('')}
                    ${completedData.length === 0 ? '<tr><td colspan="5" class="text-center">无</td></tr>' : ''}
                </tbody>
            </table>
        </div>

        <h6>未完成的SB (${pendingData.length})</h6>
        <div class="table-responsive" style="max-height: 300px;">
            <table class="table table-sm table-striped table-warning">
                <thead>
                    <tr>
                        <th>SB编号</th>
                        <th>SB名称</th>
                        <th>机号</th>
                        <th>机型</th>
                        <th>类型</th>
                        <th>当前值</th>
                        <th>限值</th>
                        <th>剩余</th>
                    </tr>
                </thead>
                <tbody>
                    ${pendingData.map(item => `
                        <tr>
                            <td>${item['SB编号']}</td>
                            <td>${item['SB名称']}</td>
                            <td>${item['机号']}</td>
                            <td>${item['机型']}</td>
                            <td>${item['类型']}</td>
                            <td>${item['当前值']}</td>
                            <td>${item['限值']}</td>
                            <td>${item['剩余']}</td>
                        </tr>
                    `).join('')}
                    ${pendingData.length === 0 ? '<tr><td colspan="8" class="text-center">无</td></tr>' : ''}
                </tbody>
            </table>
        </div>
    `;
}
