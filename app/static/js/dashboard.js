document.addEventListener('DOMContentLoaded', () => {
    // 1. Calories Trend Line Chart
    const trendCtx = document.getElementById('caloriesTrendChart');
    if (trendCtx) {
        fetch('/api/charts/calories-trend')
            .then(res => res.json())
            .then(data => {
                new Chart(trendCtx, {
                    type: 'line',
                    data: {
                        labels: data.labels,
                        datasets: [
                            {
                                label: 'Calories Consumed',
                                data: data.consumed,
                                borderColor: '#319795',
                                backgroundColor: 'rgba(49, 151, 149, 0.1)',
                                borderWidth: 3,
                                fill: true,
                                tension: 0.4
                            },
                            {
                                label: 'Calories Burned',
                                data: data.burned,
                                borderColor: '#ed8936',
                                backgroundColor: 'rgba(237, 137, 54, 0.1)',
                                borderWidth: 3,
                                fill: true,
                                tension: 0.4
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
                                grid: { color: 'rgba(255,255,255,0.05)' },
                                ticks: { color: document.body.classList.contains('light-theme') ? '#2d3748' : '#94a3b8' }
                            },
                            y: {
                                grid: { color: 'rgba(255,255,255,0.05)' },
                                ticks: { color: document.body.classList.contains('light-theme') ? '#2d3748' : '#94a3b8' }
                            }
                        }
                    }
                });
            })
            .catch(err => console.error("Error drawing trend chart:", err));
    }

    // 2. Macronutrient Pie/Doughnut Chart
    const macrosCtx = document.getElementById('macrosChart');
    if (macrosCtx) {
        fetch('/api/charts/macros')
            .then(res => res.json())
            .then(data => {
                new Chart(macrosCtx, {
                    type: 'doughnut',
                    data: {
                        labels: data.labels,
                        datasets: [{
                            data: data.percentages,
                            backgroundColor: ['#4fd1c5', '#ed8936', '#4299e1'],
                            borderWidth: 0
                        }]
                    },
                    options: {
                        responsive: true,
                        plugins: {
                            legend: {
                                position: 'right',
                                labels: {
                                    color: document.body.classList.contains('light-theme') ? '#2d3748' : '#f8fafc',
                                    font: { family: 'Outfit' }
                                }
                            }
                        }
                    }
                });
            })
            .catch(err => console.error("Error drawing macros chart:", err));
    }
});
