document.addEventListener('DOMContentLoaded', () => {
    // Initialize Lottie Animation
    const lockAnimation = lottie.loadAnimation({
        container: document.getElementById('lottie-lock'),
        renderer: 'svg',
        loop: false,
        autoplay: false,
        path: 'https://assets2.lottiefiles.com/packages/lf20_swoiizyt.json' // Open Lock
    });

    // Initial Status Check
    updateStatus();
    setInterval(updateStatus, 2000); // Poll every 2 seconds

    // Reset Button
    document.getElementById('resetBtn').addEventListener('click', async (e) => {
        e.preventDefault();
        await fetch('/api/reset', { method: 'POST' });
        alert('System Reset!');
        updateStatus();
    });
});

async function updateStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();
        const state = data.state;
        const logs = data.logs;

        // Update Stats
        const levelBadge = document.getElementById('enc-level-badge');
        const threatBadge = document.getElementById('threat-badge');
        const algoDisplay = document.getElementById('current-algo');
        const threatsDisplay = document.getElementById('active-threats');

        // Level Badge
        levelBadge.className = `badge level-${state.encryption_level}`;
        levelBadge.textContent = `Level ${state.encryption_level}`;

        // Algo Text
        if (state.encryption_level === 1) algoDisplay.textContent = "AES-128 + SHA-256";
        else if (state.encryption_level === 2) algoDisplay.textContent = "AES-256 + HMAC";
        else algoDisplay.textContent = "Hybrid (RSA+AES) + SHA-512";

        // Threat Badge
        if (state.threat_detected) {
            threatBadge.className = "badge level-3"; // Red
            threatBadge.textContent = "THREAT DETECTED";
            document.querySelector('.app-container').style.boxShadow = "0 0 20px rgba(231, 76, 60, 0.5)"; // Red Glow
        } else {
            threatBadge.className = "badge secure";
            threatBadge.textContent = "None";
            document.querySelector('.app-container').style.boxShadow = "0 10px 30px rgba(0,0,0,0.1)"; // Normal
        }

        threatsDisplay.textContent = state.active_attacks.length;

        // Update Logs
        const logsContainer = document.getElementById('logs-container');
        logsContainer.innerHTML = '';
        logs.forEach(log => {
            const div = document.createElement('div');
            div.className = 'log-entry';
            // log format: [id, timestamp, type, desc, level, details]
            div.innerHTML = `<span class="log-time">[${log[1]}]</span><span class="log-type">${log[2]}</span><span class="log-msg">${log[3]} - ${log[4]}</span>`;
            logsContainer.appendChild(div);
        });

    } catch (e) {
        console.error("Status update failed:", e);
    }
}

async function sendMessage() {
    const input = document.getElementById('message-input');
    const msg = input.value;
    const sensitivity = document.getElementById('msg-sensitivity').value;

    if (!msg) return;

    // Clear input
    input.value = '';

    // Simulate sending message
    addMessageToChat('Me', msg, 'sent');

    // Animate Packet
    const packet = document.querySelector('.packet');
    packet.classList.add('animate');
    setTimeout(() => packet.classList.remove('animate'), 1000);

    // Animate Lock (Unlock)
    const lock = document.getElementById('lock-anim');
    lock.classList.remove('locked');
    lock.classList.add('unlocked');

    // Call API
    try {
        const response = await fetch('/api/send_message', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                message: msg,
                sender: 'UserA',
                receiver: 'UserB',
                sensitivity: sensitivity
            })
        });

        const data = await response.json();

        // Show details in UI
        const detailsDiv = document.getElementById('enc-details');
        detailsDiv.innerHTML = `
            <strong>Encryption used:</strong> ${data.method}<br>
            <strong>Time:</strong> ${data.processing_time}<br>
            <strong>Hash:</strong> ${data.hash.substring(0, 10)}...<br>
            <strong>Keys:</strong> ${data.keys_used}
        `;

        // Simulate Receive
        setTimeout(() => {
            addMessageToChat('User B', `(Decrypted): ${msg}`, 'received');
            // Animate Lock (dLock)
            lock.classList.remove('unlocked');
            lock.classList.add('locked');
        }, 1000);

    } catch (e) {
        console.error(e);
        // Reset lock on error
        lock.classList.remove('unlocked');
        lock.classList.add('locked');
    }
}

function addMessageToChat(sender, text, type) {
    const chat = document.getElementById('messages-area');
    const div = document.createElement('div');
    div.className = `msg-bubble ${type}`;
    div.innerHTML = `<strong>${sender}</strong><br>${text}`;
    chat.appendChild(div);
    chat.scrollTop = chat.scrollHeight;
}

async function simulateAttack(type) {
    try {
        const response = await fetch('/api/simulate_attack', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ type: type })
        });
        const data = await response.json();
        alert(`${type.toUpperCase()} Attack Simulated: ${data.msg}`);
        updateStatus(); // Update immediately
    } catch (e) {
        console.error(e);
    }
}
