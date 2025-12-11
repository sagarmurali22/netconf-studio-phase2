// State
const state = {
    customers: [],
    reports: [],
    settings: {}
};

// DOM Elements
const views = {
    'run-tests': document.getElementById('run-tests'),
    'single-rpc': document.getElementById('single-rpc'),
    'reports': document.getElementById('reports'),
    'settings': document.getElementById('settings')
};

// --- Navigation ---
document.querySelectorAll('.nav-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        // Switch Layout
        document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        
        const target = btn.dataset.view;
        Object.values(views).forEach(el => el.classList.remove('active'));
        views[target].classList.add('active');

        // Load Data on switch
        if (target === 'reports') loadReports();
        if (target === 'settings') loadSettings();
    });
});

// --- Run Tests Logic ---
async function loadCustomers() {
    const res = await fetch('/api/customers');
    state.customers = await res.json();
    
    const select = document.getElementById('customer-select');
    const singleSelect = document.getElementById('single-customer-select');
    
    select.innerHTML = '';
    singleSelect.innerHTML = '<option value="">Select Suite...</option>';
    
    state.customers.forEach(c => {
        const option = document.createElement('option');
        option.value = c.name;
        option.textContent = c.name;
        select.appendChild(option);
        singleSelect.appendChild(option.cloneNode(true));
    });

    handleCustomerChange(select.value);
}

document.getElementById('customer-select').addEventListener('change', (e) => {
    handleCustomerChange(e.target.value);
});

function handleCustomerChange(val) {
    const customGroup = document.getElementById('custom-file-group');
    if (val === 'Custom') {
        customGroup.style.display = 'block';
    } else {
        customGroup.style.display = 'none';
    }
}

document.getElementById('btn-run-tests').addEventListener('click', async () => {
    const customer = document.getElementById('customer-select').value;
    const btn = document.getElementById('btn-run-tests');
    const consoleOut = document.getElementById('console-output');
    
    // Prep UI
    btn.disabled = true;
    consoleOut.textContent = '';
    
    try {
        // Use fetch with streaming reader? Or just EventSource if GET?
        // Actually, we implemented POST for run-suite. sse-starlette usually works with GET.
        // Let's check app.py. Ideally we use EventSource, but EventSource doesn't support POST body easily.
        // * Correction *: sse-starlette supports POST. But standard JS EventSource does NOT.
        // We will use fetch-based reader for simplicity if POST is required.
        // Alternatively, use a "fetch event source" library.
        // FOR SIMPLICITY: We'll us a trick: Send config in Query Params if small, or use fetch text stream.
        
        // Let's use Microsoft's fetch-event-source approach logic manually:
        const response = await fetch('/api/run-suite', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                customer: customer,
                xml_file: null // TODO implementation for custom file
            })
        });

        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        
        while (true) {
            const { value, done } = await reader.read();
            if (done) break;
            
            const chunk = decoder.decode(value);
            const lines = chunk.split('\n');
            
            lines.forEach(line => {
                if (line.startsWith('data: ')) {
                    try {
                        const data = line.substring(6); // remove 'data: '
                        // Handling raw log or JSON? sse-starlette sends strings usually if simple.
                         // But we yielded dicts in backend? 
                         // "yield {'event': 'log', 'data': ...}" -> SSE format
                        
                         // Raw SSE format in chunk:
                         // event: log
                         // data: Starting...
                         
                         // Writing a robust parser here is complex. 
                         // To keep it simple, let's just dump the raw text for now or simple parse.
                         
                         consoleOut.textContent += line + '\n';
                         consoleOut.scrollTop = consoleOut.scrollHeight;
                    } catch (e) {}
                }
            });
        }
        
    } catch (e) {
        consoleOut.textContent += `Error: ${e.message}`;
    } finally {
        btn.disabled = false;
    }
});


// --- Reports Logic ---
async function loadReports() {
    const res = await fetch('/api/reports');
    const reports = await res.json();
    const tbody = document.getElementById('reports-list');
    tbody.innerHTML = '';
    
    reports.forEach(r => {
        const tr = document.createElement('tr');
        const date = new Date(r.modified * 1000).toLocaleString();
        tr.innerHTML = `
            <td>${r.filename}</td>
            <td>${date}</td>
            <td><a href="/api/reports/${r.filename}" target="_blank" class="action-link">Open</a></td>
        `;
        tbody.appendChild(tr);
    });
}

// --- Settings Logic ---
async function loadSettings() {
    const res = await fetch('/api/config');
    const cfg = await res.json();
    
    document.getElementById('setting-host').value = cfg.host;
    document.getElementById('setting-port').value = cfg.port;
    document.getElementById('setting-username').value = cfg.username;
    document.getElementById('setting-password').value = cfg.password;
}

document.getElementById('btn-save-settings').addEventListener('click', async () => {
    const data = {
        host: document.getElementById('setting-host').value,
        port: parseInt(document.getElementById('setting-port').value),
        username: document.getElementById('setting-username').value,
        password: document.getElementById('setting-password').value
    };
    
    const res = await fetch('/api/config', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data)
    });
    
    if (res.ok) alert('Settings Saved');
    else alert('Error saving settings');
});

// Init
loadCustomers();
loadSettings();
