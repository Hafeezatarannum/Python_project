/**
 * Main Application Logic for DNA Automata Capstone
 */

document.addEventListener('DOMContentLoaded', () => {
    initNavigation();
    initSampleLoaders();
});

function initNavigation() {
    const currentPath = window.location.pathname;
    const navItems = document.querySelectorAll('.nav-item');
    navItems.forEach(item => {
        const href = item.getAttribute('href');
        if (href === currentPath || (currentPath === '/' && href === '/')) {
            item.classList.add('active');
        } else {
            item.classList.remove('active');
        }
    });
}

function initSampleLoaders() {
    const sampleBtns = document.querySelectorAll('[data-sample]');
    sampleBtns.forEach(btn => {
        btn.addEventListener('click', async (e) => {
            e.preventDefault();
            const sampleKey = btn.getAttribute('data-sample');
            const targetId = btn.getAttribute('data-target') || 'sequence-input';
            
            try {
                const response = await fetch(`/api/sample/${sampleKey}`);
                const data = await response.json();
                
                if (data.content) {
                    const targetEl = document.getElementById(targetId);
                    if (targetEl) {
                        targetEl.value = data.content;
                        showToast(`Loaded sample dataset: ${data.filename}`, 'info');
                    }
                } else if (data.error) {
                    showToast(data.error, 'error');
                }
            } catch (err) {
                showToast('Failed to load sample dataset.', 'error');
            }
        });
    });
}

function showToast(message, type = 'info') {
    let toastContainer = document.getElementById('toast-container');
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.id = 'toast-container';
        toastContainer.style.cssText = 'position: fixed; bottom: 20px; right: 20px; z-index: 9999; display: flex; flex-direction: column; gap: 10px;';
        document.body.appendChild(toastContainer);
    }

    const toast = document.createElement('div');
    const bgColors = {
        info: '#0284c7',
        success: '#10b981',
        error: '#f43f5e',
        warning: '#f59e0b'
    };

    toast.style.cssText = `background: ${bgColors[type] || '#0284c7'}; color: #fff; padding: 12px 20px; border-radius: 8px; font-size: 0.9rem; font-weight: 500; box-shadow: 0 4px 14px rgba(0,0,0,0.3); transition: opacity 0.3s ease; opacity: 0;`;
    toast.innerText = message;

    toastContainer.appendChild(toast);

    setTimeout(() => { toast.style.opacity = '1'; }, 10);
    setTimeout(() => {
        toast.style.opacity = '0';
        setTimeout(() => { toast.remove(); }, 300);
    }, 4000);
}

function formatSequenceHTML(sequence, matches = []) {
    if (!sequence) return '';

    // Create boolean array for match highlights
    const isMatched = new Array(sequence.length).fill(false);
    matches.forEach(m => {
        const start = m.start_pos !== undefined ? m.start_pos : m.start;
        const end = m.end_pos !== undefined ? m.end_pos : m.end;
        for (let i = start; i <= end; i++) {
            if (i >= 0 && i < sequence.length) {
                isMatched[i] = true;
            }
        }
    });

    let html = '';
    let inSpan = false;

    for (let i = 0; i < sequence.length; i++) {
        const char = sequence[i];
        const highlight = isMatched[i];

        if (highlight && !inSpan) {
            html += `<span class="match-highlight">`;
            inSpan = true;
        } else if (!highlight && inSpan) {
            html += `</span>`;
            inSpan = false;
        }

        html += `<span class="base-${char}">${char}</span>`;
    }

    if (inSpan) {
        html += `</span>`;
    }

    return html;
}
