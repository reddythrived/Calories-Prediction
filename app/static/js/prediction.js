document.addEventListener('DOMContentLoaded', () => {
    // Quick helper to estimate distance covered based on steps
    const stepsInput = document.getElementById('steps');
    const distanceInput = document.getElementById('distance');
    
    if (stepsInput && distanceInput) {
        stepsInput.addEventListener('input', (e) => {
            const steps = parseInt(e.target.value) || 0;
            // Average stride length is roughly 0.75 meters
            const estimatedDistanceKm = (steps * 0.762) / 1000.0;
            distanceInput.value = estimatedDistanceKm.toFixed(2);
        });
    }

    // Dynamic warning if heart rate is excessively high
    const heartRateInput = document.getElementById('heart_rate');
    const hrWarning = document.getElementById('hr-warning');
    
    if (heartRateInput && hrWarning) {
        heartRateInput.addEventListener('input', (e) => {
            const hr = parseInt(e.target.value) || 0;
            if (hr > 170) {
                hrWarning.classList.remove('d-none');
                hrWarning.innerText = "Warning: Very high heart rate. Ensure it aligns with your intensive activity limits.";
            } else {
                hrWarning.classList.add('d-none');
            }
        });
    }
});
