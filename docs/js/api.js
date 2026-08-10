const API_URL = "http://127.0.0.1:8000";

async function loadPlayerData(userId) {
    try {
        let res = await fetch(`${API_URL}/api/load/${userId}`);
        if(res.ok) return await res.json();
    } catch(e) {
        console.warn("БД недоступна, используем локальное сохранение:", e);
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
        alert("Прогресс успешно сохранен в Базу Данных!");
    } catch(e) {
        console.error("Ошибка сохранения:", e);
        alert("Ошибка подключения к бэкенду!");
    }
}
