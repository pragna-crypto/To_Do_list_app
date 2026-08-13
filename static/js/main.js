/**
 * Smart Task Manager — Main JavaScript
 * Handles: AJAX actions, live search, dark mode, toasts,
 * back-to-top, sidebar toggle, countdown timers, loading spinner.
 */

'use strict';

// ── CSRF Token helper ──────────────────────────────────────────────
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}
const csrfToken = getCookie('csrftoken');

// ── Toast Notification System ──────────────────────────────────────
const Toast = {
    container: null,

    init() {
        this.container = document.getElementById('toastContainer');
        if (!this.container) {
            this.container = document.createElement('div');
            this.container.id = 'toastContainer';
            this.container.className = 'toast-container';
            document.body.appendChild(this.container);
        }
    },

    show(message, type = 'info', duration = 4000) {
        const icons = { success: 'bi-check-circle-fill', error: 'bi-x-circle-fill', warning: 'bi-exclamation-triangle-fill', info: 'bi-info-circle-fill' };
        const toast = document.createElement('div');
        toast.className = `toast-item ${type}`;
        toast.innerHTML = `
            <i class="bi ${icons[type] || icons.info}"></i>
            <span>${message}</span>
            <i class="bi bi-x toast-close" onclick="this.closest('.toast-item').remove()"></i>
        `;
        this.container.appendChild(toast);
        setTimeout(() => {
            toast.style.animation = 'slideInRight 0.3s ease reverse';
            setTimeout(() => toast.remove(), 300);
        }, duration);
    }
};

// ── AJAX Helper ────────────────────────────────────────────────────
async function ajaxPost(url, data = {}) {
    const response = await fetch(url, {
        method: 'POST',
        headers: {
            'X-CSRFToken': csrfToken,
            'X-Requested-With': 'XMLHttpRequest',
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(data),
    });
    return response.json();
}

// ── Toggle Task Status (Complete/Pending) ──────────────────────────
document.addEventListener('click', async (e) => {
    const btn = e.target.closest('[data-action="toggle-status"]');
    if (!btn) return;
    e.preventDefault();

    const taskId = btn.dataset.taskId;
    const url = `/tasks/${taskId}/toggle-status/`;

    try {
        btn.disabled = true;
        btn.style.opacity = '0.6';
        const data = await ajaxPost(url);
        if (data.success) {
            Toast.show(data.message, 'success');
            // Update UI
            updateTaskStatusUI(taskId, data);
        }
    } catch (err) {
        Toast.show('Failed to update task status.', 'error');
    } finally {
        btn.disabled = false;
        btn.style.opacity = '1';
    }
});

function updateTaskStatusUI(taskId, data) {
    // Update badge
    const badge = document.querySelector(`[data-task-id="${taskId}"].status-badge`);
    if (badge) {
        badge.textContent = data.status_display;
        badge.className = `badge-status badge-${data.status}`;
    }
    // Update progress bar
    const bar = document.querySelector(`[data-task-id="${taskId}"].task-progress`);
    if (bar) bar.style.width = `${data.completion_pct}%`;
    // Update toggle button icon
    const toggleBtn = document.querySelector(`[data-action="toggle-status"][data-task-id="${taskId}"]`);
    if (toggleBtn) {
        const icon = toggleBtn.querySelector('i');
        if (data.status === 'completed') {
            if (icon) icon.className = 'bi bi-check-circle-fill';
            toggleBtn.title = 'Mark as Pending';
        } else {
            if (icon) icon.className = 'bi bi-circle';
            toggleBtn.title = 'Mark as Complete';
        }
    }
    // Dim card if completed
    const card = document.querySelector(`[data-card-id="${taskId}"]`);
    if (card) {
        card.classList.toggle('status-completed', data.status === 'completed');
    }
}

// ── Toggle Favourite ───────────────────────────────────────────────
document.addEventListener('click', async (e) => {
    const btn = e.target.closest('[data-action="toggle-favourite"]');
    if (!btn) return;
    e.preventDefault();

    const taskId = btn.dataset.taskId;
    const url = `/tasks/${taskId}/toggle-favourite/`;

    try {
        const data = await ajaxPost(url);
        if (data.success) {
            Toast.show(data.message, data.is_favourite ? 'success' : 'info');
            btn.classList.toggle('active', data.is_favourite);
            const icon = btn.querySelector('i');
            if (icon) icon.className = data.is_favourite ? 'bi bi-star-fill' : 'bi bi-star';
        }
    } catch (err) {
        Toast.show('Failed to update favourite.', 'error');
    }
});

// ── Archive Task ───────────────────────────────────────────────────
document.addEventListener('click', async (e) => {
    const btn = e.target.closest('[data-action="archive"]');
    if (!btn) return;
    e.preventDefault();

    if (!confirm('Archive this task? You can restore it later.')) return;

    const taskId = btn.dataset.taskId;
    const url = `/tasks/${taskId}/archive/`;

    try {
        const data = await ajaxPost(url);
        if (data.success) {
            Toast.show(data.message, 'info');
            const card = document.querySelector(`[data-card-id="${taskId}"]`);
            if (card) {
                card.style.animation = 'fadeIn 0.3s ease reverse';
                setTimeout(() => card.remove(), 300);
            }
        }
    } catch (err) {
        Toast.show('Failed to archive task.', 'error');
    }
});

// ── Restore Task ───────────────────────────────────────────────────
document.addEventListener('click', async (e) => {
    const btn = e.target.closest('[data-action="restore"]');
    if (!btn) return;
    e.preventDefault();

    const taskId = btn.dataset.taskId;
    const url = `/tasks/${taskId}/restore/`;

    try {
        const data = await ajaxPost(url);
        if (data.success) {
            Toast.show(data.message, 'success');
            const card = document.querySelector(`[data-card-id="${taskId}"]`);
            if (card) {
                card.style.animation = 'fadeIn 0.3s ease reverse';
                setTimeout(() => card.remove(), 300);
            }
        }
    } catch (err) {
        Toast.show('Failed to restore task.', 'error');
    }
});

// ── Live Search ────────────────────────────────────────────────────
const searchInput = document.getElementById('searchInput');
if (searchInput) {
    let debounceTimer;
    searchInput.addEventListener('input', (e) => {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(() => {
            const form = searchInput.closest('form');
            if (form) {
                const formData = new FormData(form);
                const params = new URLSearchParams(formData);
                window.history.replaceState({}, '', `?${params.toString()}`);
                form.submit();
            }
        }, 500);
    });
}

// ── Sidebar Toggle (Mobile) ────────────────────────────────────────
const hamburger = document.getElementById('hamburger');
const sidebar = document.getElementById('sidebar');
const sidebarOverlay = document.getElementById('sidebarOverlay');

if (hamburger && sidebar) {
    hamburger.addEventListener('click', () => {
        sidebar.classList.toggle('open');
        sidebarOverlay?.classList.toggle('open');
    });
    sidebarOverlay?.addEventListener('click', () => {
        sidebar.classList.remove('open');
        sidebarOverlay.classList.remove('open');
    });
}

// ── Back to Top ────────────────────────────────────────────────────
const backToTop = document.getElementById('backToTop');
if (backToTop) {
    window.addEventListener('scroll', () => {
        backToTop.classList.toggle('visible', window.scrollY > 300);
    });
    backToTop.addEventListener('click', () => {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });
}

// ── Dark Mode Toggle ───────────────────────────────────────────────
const darkToggle = document.getElementById('darkModeToggle');
if (darkToggle) {
    // Load preference
    const isDark = localStorage.getItem('darkMode') !== 'false';
    document.body.classList.toggle('light-mode', !isDark);
    darkToggle.checked = isDark;

    darkToggle.addEventListener('change', () => {
        const isLight = !darkToggle.checked;
        document.body.classList.toggle('light-mode', isLight);
        localStorage.setItem('darkMode', darkToggle.checked ? 'true' : 'false');
    });
}

// ── Countdown Timer ────────────────────────────────────────────────
document.querySelectorAll('[data-due-date]').forEach(el => {
    const due = new Date(el.dataset.dueDate);
    if (isNaN(due)) return;

    function updateCountdown() {
        const now = new Date();
        const diff = due - now;
        if (diff <= 0) {
            el.innerHTML = `<span class="countdown-badge countdown-overdue"><i class="bi bi-exclamation-triangle"></i> Overdue</span>`;
            return;
        }
        const days = Math.floor(diff / (1000 * 60 * 60 * 24));
        const hours = Math.floor((diff % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
        const mins = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));
        const cls = days < 1 ? 'countdown-soon' : 'countdown-ok';
        let text = days > 0 ? `${days}d ${hours}h left` : `${hours}h ${mins}m left`;
        el.innerHTML = `<span class="countdown-badge ${cls}"><i class="bi bi-clock"></i> ${text}</span>`;
    }
    updateCountdown();
    setInterval(updateCountdown, 60000);
});

// ── Delete Confirmation Modal ──────────────────────────────────────
document.querySelectorAll('[data-confirm-delete]').forEach(btn => {
    btn.addEventListener('click', (e) => {
        if (!confirm(`Delete "${btn.dataset.confirmDelete}"? This cannot be undone.`)) {
            e.preventDefault();
        }
    });
});

// ── Loading Spinner ────────────────────────────────────────────────
const loadingOverlay = document.getElementById('loadingOverlay');
document.querySelectorAll('form[data-loading]').forEach(form => {
    form.addEventListener('submit', () => {
        if (loadingOverlay) loadingOverlay.style.display = 'flex';
    });
});

// ── Auto-dismiss Django messages ───────────────────────────────────
document.querySelectorAll('.auto-dismiss').forEach(msg => {
    setTimeout(() => {
        msg.style.animation = 'slideInRight 0.3s ease reverse';
        setTimeout(() => msg.remove(), 300);
    }, 5000);
});

// ── Animate stat numbers (counter effect) ─────────────────────────
document.querySelectorAll('[data-counter]').forEach(el => {
    const target = parseInt(el.dataset.counter);
    if (isNaN(target)) return;
    let current = 0;
    const step = Math.max(1, Math.ceil(target / 40));
    const timer = setInterval(() => {
        current = Math.min(current + step, target);
        el.textContent = current;
        if (current >= target) clearInterval(timer);
    }, 30);
});

// ── Apply Data-based Dynamic Styles ───────────────────────────────
function applyDynamicStyles() {
    document.querySelectorAll('[data-progress]').forEach(el => {
        el.style.width = el.dataset.progress + '%';
    });
    document.querySelectorAll('[data-bg]').forEach(el => {
        el.style.backgroundColor = el.dataset.bg;
    });
    document.querySelectorAll('[data-border-left]').forEach(el => {
        el.style.borderLeftColor = el.dataset.borderLeft;
    });
}

// ── Initialize on DOM ready ────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
    Toast.init();
    applyDynamicStyles();

    // Load dark mode preference
    if (localStorage.getItem('darkMode') === 'false') {
        document.body.classList.add('light-mode');
    }
});

