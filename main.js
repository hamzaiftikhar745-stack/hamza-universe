const modeToggle = document.getElementById('mode-toggle');
const creatorView = document.getElementById('creator-view');
const devView = document.getElementById('dev-view');
const termInput = document.getElementById('terminal-input');
const termOutput = document.getElementById('terminal-output');
let isDevMode = false;

setInterval(() => {
    const now = new Date().toLocaleTimeString('en-US', { timeZone: 'Asia/Karachi', hour: '2-digit', minute: '2-digit' });
    document.getElementById('lahore-clock').textContent = `${now} PKT`;
}, 1000);

modeToggle.addEventListener('click', () => {
    isDevMode = !isDevMode;
    creatorView.classList.toggle('hidden', isDevMode);
    devView.classList.toggle('hidden', !isDevMode);
    modeToggle.textContent = isDevMode ? '🎨 Creator Vibe' : '⚡ Dev Terminal';
    if (isDevMode) termInput.focus();
});

async function loadUniverse() {
    const res = await fetch('/api/universe');
    const data = await res.json();

    document.getElementById('status-text').textContent = data.status;

    document.getElementById('dynamic-projects').innerHTML = data.projects.map(p => `
        <div class="work-card">
            <div class="tag">${p.tag}</div>
            <h3>${p.title}</h3>
            <p>${p.description}</p>
            ${p.link && p.link !== '#' ? `<a href="${p.link}" target="_blank" style="color:var(--accent); font-size:0.85rem; display:inline-block; margin-top:10px;">View Project →</a>` : ''}
        </div>
    `).join('');

    const total = data.goals.length;
    const done = data.goals.filter(g => g.completed === 1).length;
    const pct = total ? Math.round((done / total) * 100) : 0;
    document.getElementById('goal-percent').textContent = `${pct}% (${done}/${total})`;
    document.getElementById('goal-fill').style.width = `${pct}%`;

    document.getElementById('dynamic-goals').innerHTML = data.goals.map(g => `
        <div class="goal-item ${g.completed ? 'goal-done' : ''}">
            ${g.completed ? '✅' : '⏳'} ${g.title}
        </div>
    `).join('');

    document.getElementById('dynamic-gallery').innerHTML = data.photos.map(p => `
        <div class="polaroid">
            <img src="${p.filename}" alt="${p.caption}" onerror="this.src='https://via.placeholder.com/250x250/2a2a40/00f5d4?text=Hamza+Memory'">
            <div class="polaroid-footer">
                <span>${p.caption}</span>
                <button class="like-btn" onclick="likePhoto(${p.id})">❤️ <span id="likes-${p.id}">${p.likes}</span></button>
            </div>
        </div>
    `).join('');

    const nglList = document.getElementById('ngl-list');
    nglList.innerHTML = data.ngl_public.length ? data.ngl_public.map(n => `
        <div class="guest-note">
            <h4>🕵️ Anonymous Asked: "${n.question}"</h4>
            <p><strong>Hamza:</strong> ${n.answer}</p>
        </div>
    `).join('') : '<p style="color:#adb5bd;">Pehla anonymous sawal tum poocho!</p>';

    const gbList = document.getElementById('guestbook-list');
    gbList.innerHTML = data.messages.length ? data.messages.map(m => `
        <div class="guest-note">
            <h4>${m.name}</h4>
            <p>${m.message}</p>
        </div>
    `).join('') : '<p style="color:#adb5bd;">Abhi tak koi note nahi hai. Pehla note tum likho!</p>';
}

async function likePhoto(id) {
    const res = await fetch(`/api/like/${id}`, { method: 'POST' });
    const data = await res.json();
    document.getElementById(`likes-${id}`).textContent = data.likes;
}

document.getElementById('ngl-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const question = document.getElementById('ngl-question').value;
    const res = await fetch('/api/ngl', {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ question })
    });
    if (res.ok) {
        document.getElementById('ngl-question').value = '';
        alert('🤫 Sent anonymously! Hamza ke reply karne par yahan show hoga.');
    }
});

document.getElementById('guestbook-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const name = document.getElementById('guest-name').value;
    const message = document.getElementById('guest-msg').value;
    const res = await fetch('/api/guestbook', {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name, message })
    });
    if (res.ok) {
        document.getElementById('guest-name').value = '';
        document.getElementById('guest-msg').value = '';
        loadUniverse();
    }
});

document.getElementById('contact-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const sender = document.getElementById('contact-name').value;
    const email = document.getElementById('contact-email').value;
    const message = document.getElementById('contact-msg').value;
    const res = await fetch('/api/contact', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ sender, email, message })
    });
    if (res.ok) {
        document.getElementById('contact-form').reset();
        alert('🔒 Private message sent directly to Hamza!');
    }
});

const musicBtn = document.getElementById('music-toggle');
const bgMusic = document.getElementById('bg-music');
let isPlaying = false;

musicBtn.addEventListener('click', () => {
    if (isPlaying) {
        bgMusic.pause();
        musicBtn.textContent = '🎵 Vibe: OFF';
    } else {
        bgMusic.volume = 0.35;
        bgMusic.play();
        musicBtn.textContent = '🎶 Vibe: ON';
    }
    isPlaying = !isPlaying;
});

const commands = {
    help: "Commands: <span class='cmd'>whoami</span>, <span class='cmd'>study</span>, <span class='cmd'>skills</span>, <span class='cmd'>admin</span>, <span class='cmd'>clear</span>",
    whoami: "Muhammad Hamza — BS IT Graduate from Lahore, Pakistan. Full-Stack Developer & Designer.",
    study: "1. BS IT — University of Education (2026)<br>2. ADP CS — UMT Lahore<br>3. ICS — Computer Science",
    skills: "Python (Flask), HTML5, CSS3, JavaScript, Node.js, Express, SQLite, MongoDB, Ubuntu Linux, Git, Canva"
};

termInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
        const input = termInput.value.trim().toLowerCase();
        if (!input) return;
        termOutput.innerHTML += `<p><span class="prompt">hamza@universe:~$</span> ${input}</p>`;
        if (input === 'clear') termOutput.innerHTML = '';
        else if (input === 'admin') window.location.href = '/admin';
        else if (commands[input]) termOutput.innerHTML += `<p style="margin-bottom:10px;">${commands[input]}</p>`;
        else termOutput.innerHTML += `<p style="color:#ff5f56; margin-bottom:10px;">Command not found: ${input}</p>`;
        termInput.value = '';
        termOutput.scrollTop = termOutput.scrollHeight;
    }
});

const aiToggle = document.getElementById('ai-toggle-btn');
const aiBox = document.getElementById('ai-box');
const aiClose = document.getElementById('ai-close');
const aiInput = document.getElementById('ai-input');
const aiSend = document.getElementById('ai-send');
const aiMessages = document.getElementById('ai-messages');

aiToggle.addEventListener('click', () => { aiBox.classList.remove('hidden'); aiToggle.classList.add('hidden'); });
aiClose.addEventListener('click', () => { aiBox.classList.add('hidden'); aiToggle.classList.remove('hidden'); });

function replyVirtualHamza(q) {
    q = q.toLowerCase();
    if (q.includes('study') || q.includes('degree')) return "Maine BS Information Technology (BS IT) University of Education Lahore se 2026 mein complete kiya hai, aur pehle UMT se ADP CS kiya tha!";
    if (q.includes('skill') || q.includes('tech')) return "Python Flask, HTML/CSS/JS, Node.js, Express, SQLite/MongoDB, Ubuntu Linux aur Canva graphic design!";
    if (q.includes('goal') || q.includes('future')) return "Mera focus ab global remote US/UK tech roles aur naye full-stack products launch karne pe hai!";
    return "Mujhse meri 'study', 'skills', ya 'goals' ke baare mein poocho—ya neeche Anonymous NGL box mein apna sawal chhor do!";
}

function handleAiSend() {
    const text = aiInput.value.trim();
    if (!text) return;
    aiMessages.innerHTML += `<p class="user-msg">${text}</p>`;
    aiInput.value = '';
    setTimeout(() => {
        aiMessages.innerHTML += `<p class="bot-msg">${replyVirtualHamza(text)}</p>`;
        aiMessages.scrollTop = aiMessages.scrollHeight;
    }, 350);
}

aiSend.addEventListener('click', handleAiSend);
aiInput.addEventListener('keydown', (e) => { if (e.key === 'Enter') handleAiSend(); });

loadUniverse();
