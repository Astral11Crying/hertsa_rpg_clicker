let tg = window.Telegram?.WebApp;
if (tg) tg.expand();

let userId = tg?.initDataUnsafe?.user?.id || 12345;

let state = {
    gold: 0,
    plat: 0,
    souls: 0,
    zone: 1,
    stage: 1,
    dpc_lvl: 1,
    hp: 100,
    maxHp: 100
};

const engine = new CanvasEngine('gameCanvas');
engine.render();

function updateUI() {
    document.getElementById('gold-val').innerText = state.gold;
    document.getElementById('plat-val').innerText = state.plat;
    document.getElementById('souls-val').innerText = state.souls;
    document.getElementById('dpc-cost').innerText = state.dpc_lvl * 10;
    
    let hpPercent = Math.max(0, (state.hp / state.maxHp) * 100);
    document.getElementById('hp-bar-fill').style.width = `${hpPercent}%`;
    document.getElementById('hp-text').innerText = `${state.hp} / ${state.maxHp} HP`;
}

document.getElementById('attack-btn').addEventListener('click', () => {
    let damage = state.dpc_lvl;
    state.hp -= damage;
    engine.spawnFireball();
    engine.addDamageText(`-${damage}`);

    if (state.hp <= 0) {
        state.gold += 15;
        state.hp = state.maxHp;
    }

    updateUI();
});

document.getElementById('buy-dpc-btn').addEventListener('click', () => {
    let cost = state.dpc_lvl * 10;
    if (state.gold >= cost) {
        state.gold -= cost;
        state.dpc_lvl += 1;
        updateUI();
    }
});

document.getElementById('save-btn').addEventListener('click', () => {
    savePlayerData({
        user_id: userId,
        gold: state.gold,
        plat: state.plat,
        souls: state.souls,
        zone: state.zone,
        stage: state.stage,
        dpc_lvl: state.dpc_lvl,
        hp: state.hp
    });
});

async function init() {
    let saved = await loadPlayerData(userId);
    if (saved) {
        state = { ...state, ...saved };
    }
    updateUI();
}

init();
