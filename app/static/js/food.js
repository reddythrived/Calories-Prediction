document.addEventListener('DOMContentLoaded', () => {
    const container = document.getElementById('food-items-container');
    const addItemBtn = document.getElementById('add-item-btn');

    if (!container || !addItemBtn) return;

    // Initialize autocomplete event listeners for a specific row element
    function initRowAutocomplete(row) {
        const foodInput = row.querySelector('.food-name-input');
        const searchResults = row.querySelector('.search-results-container');
        if (!foodInput || !searchResults) return;

        let debounceTimer;

        foodInput.addEventListener('input', (e) => {
            const query = e.target.value.trim();
            clearTimeout(debounceTimer);
            
            if (query.length < 2) {
                searchResults.innerHTML = '';
                searchResults.style.display = 'none';
                return;
            }

            debounceTimer = setTimeout(() => {
                fetch(`/food/search?q=${encodeURIComponent(query)}`)
                    .then(res => res.json())
                    .then(data => {
                        searchResults.innerHTML = '';
                        if (data.length === 0) {
                            searchResults.style.display = 'none';
                            return;
                        }
                        
                        searchResults.style.display = 'block';
                        data.forEach(item => {
                            const div = document.createElement('div');
                            div.className = 'autocomplete-item';
                            div.innerHTML = `<strong>${item.name}</strong> <span class="text-muted">(${item.category}) - ${item.calories} kcal/100g</span>`;
                            
                            div.addEventListener('click', () => {
                                foodInput.value = item.name;
                                searchResults.innerHTML = '';
                                searchResults.style.display = 'none';
                            });
                            
                            searchResults.appendChild(div);
                        });
                    })
                    .catch(err => console.error("Error searching food database:", err));
            }, 300);
        });

        // Close search results when clicking outside
        document.addEventListener('click', (e) => {
            if (searchResults && e.target !== foodInput && e.target !== searchResults) {
                searchResults.style.display = 'none';
            }
        });
    }

    // Initialize the default first row
    const firstRow = container.querySelector('.food-item-row');
    if (firstRow) {
        initRowAutocomplete(firstRow);
    }

    // Add another row
    addItemBtn.addEventListener('click', () => {
        const rows = container.querySelectorAll('.food-item-row');
        if (rows.length === 0) return;
        
        const newRow = rows[0].cloneNode(true);

        // Reset values and autocomplete state
        const foodInput = newRow.querySelector('.food-name-input');
        foodInput.value = '';
        const qtyInput = newRow.querySelector('input[name="quantities[]"]');
        qtyInput.value = '1.0';
        const searchResults = newRow.querySelector('.search-results-container');
        searchResults.innerHTML = '';
        searchResults.style.display = 'none';

        // Enable remove button
        const removeBtn = newRow.querySelector('.remove-item-btn');
        removeBtn.disabled = false;

        // Attach remove action
        removeBtn.addEventListener('click', () => {
            newRow.remove();
            updateRemoveButtons();
        });

        container.appendChild(newRow);
        initRowAutocomplete(newRow);
        updateRemoveButtons();
    });

    function updateRemoveButtons() {
        const rows = container.querySelectorAll('.food-item-row');
        if (rows.length === 0) return;
        
        const firstRemoveBtn = rows[0].querySelector('.remove-item-btn');
        if (rows.length === 1) {
            firstRemoveBtn.disabled = true;
            firstRemoveBtn.onclick = null;
        } else {
            firstRemoveBtn.disabled = false;
            firstRemoveBtn.onclick = () => {
                const currentRows = container.querySelectorAll('.food-item-row');
                if (currentRows.length > 1) {
                    currentRows[0].remove();
                    updateRemoveButtons();
                }
            };
        }
    }
    
    // Check initial state
    updateRemoveButtons();
});
