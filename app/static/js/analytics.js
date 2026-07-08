document.addEventListener('DOMContentLoaded', () => {
    // Model comparison chart (R2 and CV R2)
    const modelCtx = document.getElementById('modelComparisonChart');
    if (modelCtx) {
        // Read data attributes injected by the template
        const modelNames = JSON.parse(modelCtx.getAttribute('data-models') || '[]');
        const r2Scores = JSON.parse(modelCtx.getAttribute('data-r2') || '[]');
        const cvScores = JSON.parse(modelCtx.getAttribute('data-cv') || '[]');

        new Chart(modelCtx, {
            type: 'bar',
            data: {
                labels: modelNames,
                datasets: [
                    {
                        label: 'R² Score (Test Split)',
                        data: r2Scores,
                        backgroundColor: '#319795',
                        borderRadius: 8
                    },
                    {
                        label: 'Cross Validation R² Score',
                        data: cvScores,
                        backgroundColor: '#3182ce',
                        borderRadius: 8
                    }
                ]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        labels: {
                            color: document.body.classList.contains('light-theme') ? '#2d3748' : '#f8fafc',
                            font: { family: 'Outfit' }
                        }
                    }
                },
                scales: {
                    x: {
                        ticks: { color: document.body.classList.contains('light-theme') ? '#2d3748' : '#94a3b8' }
                    },
                    y: {
                        min: 0,
                        max: 1.0,
                        ticks: { color: document.body.classList.contains('light-theme') ? '#2d3748' : '#94a3b8' }
                    }
                }
            }
        });
    }
});
