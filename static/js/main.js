/**
 * Sports Management System - Interactive Frontend Controller
 */

document.addEventListener('DOMContentLoaded', function () {
    // 1. Auto-dismiss alerts smoothly after 5 seconds
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(function (alert) {
        setTimeout(function () {
            try {
                const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
                bsAlert.close();
            } catch (e) {}
        }, 5000);
    });

    // 2. Highlight active sidebar link based on current pathname
    const currentPath = window.location.pathname;
    const sidebarLinks = document.querySelectorAll('.dashboard-sidebar .nav-link');
    sidebarLinks.forEach(function (link) {
        const href = link.getAttribute('href');
        if (href && href !== '/' && (currentPath === href || (href.length > 1 && currentPath.startsWith(href)))) {
            link.classList.add('active');
        }
    });

    // 3. Show/Hide Password Toggle (Login & User Forms)
    document.querySelectorAll('[data-toggle-password]').forEach(function (btn) {
        btn.addEventListener('click', function () {
            const targetId = btn.getAttribute('data-toggle-password');
            const input = document.getElementById(targetId);
            const icon = btn.querySelector('i');
            if (!input) return;

            if (input.type === 'password') {
                input.type = 'text';
                if (icon) {
                    icon.classList.remove('bi-eye');
                    icon.classList.add('bi-eye-slash');
                }
                btn.setAttribute('aria-label', 'Hide password');
            } else {
                input.type = 'password';
                if (icon) {
                    icon.classList.remove('bi-eye-slash');
                    icon.classList.add('bi-eye');
                }
                btn.setAttribute('aria-label', 'Show password');
            }
        });
    });

    // 4. Animated KPI Counters (triggered when visible)
    const counters = document.querySelectorAll('.counter-animate');
    if (counters.length > 0) {
        const animateCounter = (el) => {
            if (el.dataset.animated === 'true') return;
            el.dataset.animated = 'true';
            const rawTarget = el.getAttribute('data-target') || el.textContent.trim();
            const target = parseFloat(rawTarget);
            if (isNaN(target) || target === 0) {
                el.textContent = rawTarget;
                return;
            }
            const isDecimal = rawTarget.includes('.');
            const duration = 900;
            const startTime = performance.now();

            function step(now) {
                const progress = Math.min((now - startTime) / duration, 1);
                const eased = 1 - Math.pow(1 - progress, 3);
                const value = target * eased;
                el.textContent = isDecimal ? value.toFixed(1) : Math.round(value);
                if (progress < 1) {
                    requestAnimationFrame(step);
                } else {
                    el.textContent = rawTarget;
                }
            }
            requestAnimationFrame(step);
        };

        if ('IntersectionObserver' in window) {
            const observer = new IntersectionObserver((entries) => {
                entries.forEach(entry => {
                    if (entry.isIntersecting) {
                        animateCounter(entry.target);
                        observer.unobserve(entry.target);
                    }
                });
            }, { threshold: 0.25 });
            counters.forEach(c => observer.observe(c));
        } else {
            counters.forEach(animateCounter);
        }
    }

    // 5. Client-side quick filter for tables (supports multiple tables via data-target-table or default .searchable-table)
    function bindTableSearch(inputEl, tableSelector) {
        if (!inputEl) return;
        inputEl.addEventListener('input', function () {
            const filterValue = this.value.toLowerCase().trim();
            const tables = document.querySelectorAll(tableSelector);
            tables.forEach(function (table) {
                const rows = table.querySelectorAll('tbody tr:not(.empty-row)');
                rows.forEach(function (row) {
                    const text = row.textContent.toLowerCase();
                    row.style.display = text.includes(filterValue) ? '' : 'none';
                });
            });
        });
    }

    bindTableSearch(document.getElementById('tableSearchInput'), '.searchable-table');
    document.querySelectorAll('[data-table-filter]').forEach(function (input) {
        bindTableSearch(input, input.getAttribute('data-table-filter'));
    });

    // 6. Performance Score Auto-Calculator
    const fitInput = document.getElementById('id_fitness_score');
    const skillInput = document.getElementById('id_skill_score');
    const tactInput = document.getElementById('id_tactical_score');
    const overallInput = document.getElementById('id_overall_rating');

    function calculateOverall() {
        if (fitInput && skillInput && tactInput && overallInput) {
            const f = parseFloat(fitInput.value) || 0;
            const s = parseFloat(skillInput.value) || 0;
            const t = parseFloat(tactInput.value) || 0;
            if (f > 0 || s > 0 || t > 0) {
                overallInput.value = ((f + s + t) / 3).toFixed(1);
            }
        }
    }

    if (fitInput && skillInput && tactInput) {
        fitInput.addEventListener('input', calculateOverall);
        skillInput.addEventListener('input', calculateOverall);
        tactInput.addEventListener('input', calculateOverall);
    }

    // 7. Attendance "Mark All Present" shortcut
    const markAllPresentBtn = document.getElementById('btnMarkAllPresent');
    if (markAllPresentBtn) {
        markAllPresentBtn.addEventListener('click', function () {
            document.querySelectorAll('.attendance-status-select').forEach(function (select) {
                select.value = 'PRESENT';
            });
        });
    }

    // 8. Form submission loading state
    document.querySelectorAll('form[data-loading-form]').forEach(function (form) {
        form.addEventListener('submit', function () {
            const submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn && !submitBtn.disabled) {
                submitBtn.disabled = true;
                const loadingLabel = submitBtn.getAttribute('data-loading-text') || 'Processing...';
                submitBtn.innerHTML = `<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>${loadingLabel}`;
            }
        });
    });

    // 9. Bootstrap Delete Confirmation Modal for inline delete links/buttons
    const confirmModalEl = document.getElementById('globalConfirmDeleteModal');
    if (confirmModalEl) {
        const confirmModal = new bootstrap.Modal(confirmModalEl);
        const modalItemName = confirmModalEl.querySelector('#deleteModalItemName');
        const modalConfirmForm = confirmModalEl.querySelector('#deleteModalForm');
        const modalConfirmLink = confirmModalEl.querySelector('#deleteModalConfirmLink');

        document.querySelectorAll('[data-confirm-delete]').forEach(function (trigger) {
            trigger.addEventListener('click', function (e) {
                e.preventDefault();
                const name = trigger.getAttribute('data-item-name') || 'this record';
                const targetUrl = trigger.getAttribute('href') || trigger.getAttribute('data-delete-url');
                const method = (trigger.getAttribute('data-delete-method') || 'GET').toUpperCase();

                if (modalItemName) modalItemName.textContent = name;

                if (method === 'POST' && modalConfirmForm) {
                    modalConfirmForm.action = targetUrl;
                    modalConfirmForm.classList.remove('d-none');
                    if (modalConfirmLink) modalConfirmLink.classList.add('d-none');
                } else if (modalConfirmLink) {
                    modalConfirmLink.href = targetUrl;
                    modalConfirmLink.classList.remove('d-none');
                    if (modalConfirmForm) modalConfirmForm.classList.add('d-none');
                }
                confirmModal.show();
            });
        });
    }
});
