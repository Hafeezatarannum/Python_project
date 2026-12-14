/**
 * Chart rendering module using Chart.js
 */

window.DNACharts = {
    nucleotideChart: null,
    benchmarkChart: null,

    renderNucleotideChart(canvasId, counts) {
        const ctx = document.getElementById(canvasId);
        if (!ctx) return;

        if (this.nucleotideChart) {
            this.nucleotideChart.destroy();
        }

        this.nucleotideChart = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: ['Adenine (A)', 'Thymine (T)', 'Guanine (G)', 'Cytosine (C)'],
                datasets: [{
                    data: [counts.A || 0, counts.T || 0, counts.G || 0, counts.C || 0],
                    backgroundColor: ['#3b82f6', '#ef4444', '#10b981', '#f59e0b'],
                    borderWidth: 2,
                    borderColor: '#111827'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: { color: '#94a3b8', font: { family: 'Inter', size: 12 } }
                    }
                }
            }
        });
    },

    renderBenchmarkChart(canvasId, dfaTime, nfaTime) {
        const ctx = document.getElementById(canvasId);
        if (!ctx) return;

        if (this.benchmarkChart) {
            this.benchmarkChart.destroy();
        }

        this.benchmarkChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: ['DFA (Deterministic)', 'NFA (Nondeterministic)'],
                datasets: [{
                    label: 'Execution Time (ms)',
                    data: [dfaTime, nfaTime],
                    backgroundColor: ['#0284c7', '#14b8a6'],
                    borderRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        grid: { color: '#1f293d' },
                        ticks: { color: '#94a3b8' },
                        title: { display: true, text: 'Time (milliseconds)', color: '#94a3b8' }
                    },
                    x: {
                        grid: { display: false },
                        ticks: { color: '#94a3b8' }
                    }
                },
                plugins: {
                    legend: { display: false }
                }
            }
        });
    }
};
