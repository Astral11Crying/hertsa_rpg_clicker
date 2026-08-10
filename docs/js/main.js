let tg = window.Telegram?.WebApp;
if (tg) tg.expand();

let userId = tg?.initDataUnsafe?.user?.id || 12345;

let state = {
    gold: 0,
    plat: 0,
    souls: 0,
    potions: 3,
    equippedWeapon: 0,
    unlockedWeapons: [0],
    unlockedEnchants: []
};

const engine = new CanvasEngine('gameCanvas');
engine.render();

function switchTab(tabName) {
    document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
    document.querySelectorAll('.tab-page').forEach(page => page.classList.remove('active'));

    event.target.classList.add('active');
    document.getElementById(`tab-${tabName}`).classList.add('active');
}

function calculateDPC() {
    let baseWeaponDPC = engine.weapons[state.equippedWeapon].dpc;
    let heroesBonus = engine.heroes.reduce((sum, h) => sum + h.dpc, 0);
    
    let enchantMultiplier = 1.0;
    state.unlockedEnchants.forEach(eId => {
        enchantMultiplier *= engine.enchants[eId].mult;
    });

    return Math.floor((baseWeaponDPC + heroesBonus) * enchantMultiplier);
}

function updateUI() {
    document.getElementById('gold-val').innerText = state.gold;
    document.getElementById('plat-val').innerText = state.plat;
    document.getElementById('souls-val').innerText = state.souls;
    document.getElementById('potions-val').innerText = state.potions;

    let monster = engine.getCurrentMonster();
    let hpPercent = Math.max(0, (monster.hp / monster.maxHp) * 100);
    document.getElementById('hp-bar-fill').style.width = `${hpPercent}%`;
    document.getElementById('hp-text').innerText = `${monster.hp} / ${monster.maxHp} HP`;

    renderWeaponsList();
    renderEnchantsList();
    renderHeroesList();
}

function renderWeaponsList() {
    let container = document.getElementById('weapons-list');
    container.innerHTML = '';

    engine.weapons.forEach(w => {
        let isBought = state.unlockedWeapons.includes(w.id);
        let isEquipped = state.equippedWeapon === w.id;

        let card = document.createElement('div');
        card.className = `item-card ${isEquipped ? 'equipped' : ''}`;
        
        let btnText = isEquipped ? 'Экипировано' : (isBought ? 'Надеть' : `Купить (${w.cost} 🪙)`);
        
        card.innerHTML = `
            <div>
                <strong>${w.name}</strong><br>
                <small style="color:#a7f3d0">+${w.dpc} Урона</small>
            </div>
            <button onclick="handleWeaponAction(${w.id})">${btnText}</button>
        `;
        container.appendChild(card);
    });
}

function handleWeaponAction(id) {
    let w = engine.weapons[id];
    if (state.unlockedWeapons.includes(id)) {
        state.equippedWeapon = id;
    } else if (state.gold >= w.cost) {
        state.gold -= w.cost;
        state.unlockedWeapons.push(id);
        state.equippedWeapon = id;
    }
    updateUI();
}

function renderEnchantsList() {
    let container = document.getElementById('enchants-list');
    container.innerHTML = '';

    engine.enchants.forEach(e => {
        let isBought = state.unlockedEnchants.includes(e.id);

        let card = document.createElement('div');
        card.className = `item-card ${isBought ? 'equipped' : ''}`;
        
        let btnText = isBought ? 'Изучено' : `Изучить (${e.cost} 🪙)`;
        
        card.innerHTML = `
            <div>
                <strong>${e.name}</strong><br>
                <small style="color:#fef08a">x${e.mult} к общему урону</small>
            </div>
            <button onclick="handleEnchantAction(${e.id})">${btnText}</button>
        `;
        container.appendChild(card);
    });
}

function handleEnchantAction(id) {
    let e = engine.enchants[id];
    if (!state.unlockedEnchants.includes(id) && state.gold >= e.cost) {
        state.gold -= e.cost;
        state.unlockedEnchants.push(id);
        updateUI();
    }
}

function renderHeroesList() {
    let container = document.getElementById('heroes-list');
    container.innerHTML = '';

    engine.heroes.forEach(h => {
        let card = document.createElement('div');
        card.className = 'item-card equipped';
        card.innerHTML = `
            <div>
                <strong>${h.name}</strong><br>
                <small style="color:#93c5fd">+${h.dpc} Базовый Урон</small>
            </div>
            <span style="color:#10b981; font-weight:bold;">В отряде</span>
        `;
        container.appendChild(card);
    });
}

document.getElementById('attack-btn').addEventListener('click', () => {
    let damage = calculateDPC();
    let monster = engine.getCurrentMonster();
    monster.hp -= damage;
    engine.spawnFireball();
    engine.addDamageText(`-${damage}`);

    if (monster.hp <= 0) {
        state.gold += monster.reward;
        monster.hp = monster.maxHp;
        engine.currentMonsterIdx = (engine.currentMonsterIdx + 1) % engine.monsters.length;
    }

    updateUI();
});

document.getElementById('potion-btn').addEventListener('click', () => {
    if (state.potions > 0) {
        state.potions--;
        let monster = engine.getCurrentMonster();
        monster.hp = monster.maxHp;
        alert("Зелье использовано!");
        updateUI();
    }
});

document.getElementById('save-btn').addEventListener('click', () => {
    savePlayerData({
        user_id: userId,
        gold: state.gold,
        plat: state.plat,
        souls: state.souls,
        weapon_id: state.equippedWeapon,
        potion_qty: state.potions,
        equipped_heroes: "0,1,2,3,4",
        unlocked_enchants: state.unlockedEnchants.join(',')
    });
});

async function init() {
    let saved = await loadPlayerData(userId);
    if (saved) {
        state.gold = saved.gold || 0;
        state.plat = saved.plat || 0;
        state.souls = saved.souls || 0;
        state.equippedWeapon = saved.weapon_id || 0;
        state.potions = saved.potion_qty || 3;
        if (saved.unlocked_enchants) {
            state.unlockedEnchants = saved.unlocked_enchants.split(',').map(Number);
        }
    }
    updateUI();
}

init();
