// Shared logic to manage API key in localStorage

export function getApiKey() {
    return localStorage.getItem('gemini_api_key') || '';
}

export function setApiKey(key) {
    localStorage.setItem('gemini_api_key', key.trim());
}

export function hasApiKey() {
    return !!getApiKey();
}

// UI Initialization
document.addEventListener('DOMContentLoaded', () => {
    const keyInput = document.getElementById('api-key-input');
    const saveBtn = document.getElementById('save-key-btn');
    const msgDiv = document.getElementById('api-key-msg');
    const warningDiv = document.getElementById('api-key-warning');

    // Load existing key
    if (keyInput) {
        keyInput.value = getApiKey();
    }

    // Toggle warning visibility
    function updateWarning() {
        if (warningDiv) {
            if (hasApiKey()) {
                warningDiv.classList.add('hidden');
            } else {
                warningDiv.classList.remove('hidden');
            }
        }
    }

    updateWarning();

    // Save button logic
    if (saveBtn) {
        saveBtn.addEventListener('click', () => {
            setApiKey(keyInput.value);
            updateWarning();
            
            msgDiv.innerText = '✅ Saved securely.';
            msgDiv.style.color = '#4ade80';
            
            setTimeout(() => {
                msgDiv.innerText = '';
            }, 3000);
        });
    }

});
