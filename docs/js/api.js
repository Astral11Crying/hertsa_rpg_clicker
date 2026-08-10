const API_URL = "http://127.0.0.1:8000"; // Заменишь на адрес своего сервера / ngrok

async function loadPlayerData(userId) {
    try {
        let res = await fetch(`${API_URL}/api/load/${userId}`);
        if(res.ok) return await res.json();
    } catch(e) {
        console.warn("БД недоступна, используем локальные данные:", e);
    }
    return null;
}

async function savePlayerData(data) {
    try {
        await fetch(`${API_URL}/api/save`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        console.log("Успешно сохранено в БД!");
    } catch(e) {
        console.error("Ошибка сохранения в БД:", e);
    }
}
