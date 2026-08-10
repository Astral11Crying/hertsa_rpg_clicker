class CanvasEngine {
    constructor(canvasId) {
        this.canvas = document.getElementById(canvasId);
        this.ctx = this.canvas.getContext('2d');
        this.ctx.imageSmoothingEnabled = false;

        this.projectiles = [];
        this.damageTexts = [];
        this.shake = 0;

        // 5 ГЕРОЕВ
        this.heroes = [
            { id: 0, name: "Андрей", color: "#ec4899", dpc: 10, imgUrl: "assets/andrey.png" },
            { id: 1, name: "Влад", color: "#3b82f6", dpc: 15, imgUrl: "assets/friend2.png" },
            { id: 2, name: "Саня", color: "#f59e0b", dpc: 25, imgUrl: "assets/friend3.png" },
            { id: 3, name: "Денчик", color: "#10b981", dpc: 40, imgUrl: "" },
            { id: 4, name: "Максон", color: "#8b5cf6", dpc: 70, imgUrl: "" }
        ];

        // 27 ВИДОВ ОРУЖИЯ
        this.weapons = [
            { id: 0, name: "Ржавый Клинок", dpc: 5, cost: 0 },
            { id: 1, name: "Железный Меч", dpc: 12, cost: 50 },
            { id: 2, name: "Стальной Серп", dpc: 25, cost: 150 },
            { id: 3, name: "Боевой Молот", dpc: 45, cost: 350 },
            { id: 4, name: "Топор Викинга", dpc: 70, cost: 700 },
            { id: 5, name: "Копьё Бездны", dpc: 100, cost: 1200 },
            { id: 6, name: "Катана Тень", dpc: 140, cost: 2000 },
            { id: 7, name: "Пламенный Клинок", dpc: 200, cost: 3200 },
            { id: 8, name: "Молот Грома", dpc: 280, cost: 5000 },
            { id: 9, name: "Ледяной Пик", dpc: 380, cost: 8000 },
            { id: 10, name: "Арбалет Смерти", dpc: 500, cost: 12000 },
            { id: 11, name: "Меч Дракона", dpc: 700, cost: 18000 },
            { id: 12, name: "Коса Жнеца", dpc: 1000, cost: 25000 },
            { id: 13, name: "Световой Клинок", dpc: 1400, cost: 35000 },
            { id: 14, name: "Шест Монаха", dpc: 1900, cost: 50000 },
            { id: 15, name: "Кинжал Тени", dpc: 2500, cost: 70000 },
            { id: 16, name: "Трезубец Океана", dpc: 3300, cost: 100000 },
            { id: 17, name: "Клинок Хаоса", dpc: 4200, cost: 140000 },
            { id: 18, name: "Топор Палача", dpc: 5500, cost: 200000 },
            { id: 19, name: "Меч Святого", dpc: 7000, cost: 280000 },
            { id: 20, name: "Сфера Демона", dpc: 9000, cost: 400000 },
            { id: 21, name: "Лук Астрала", dpc: 12000, cost: 600000 },
            { id: 22, name: "Посох Творца", dpc: 16000, cost: 900000 },
            { id: 23, name: "Меч Бездны", dpc: 22000, cost: 1300000 },
            { id: 24, name: "Молот Титана", dpc: 30000, cost: 2000000 },
            { id: 25, name: "Ангельский Клинок", dpc: 45000, cost: 3000000 },
            { id: 26, name: "Божественный Разрушитель", dpc: 70000, cost: 5000000 }
        ];

        // 10 ЗАЧАРОВАНИЙ
        this.enchants = [
            { id: 0, name: "Огненное Касание", mult: 1.15, cost: 200 },
            { id: 1, name: "Ядовитый Всплеск", mult: 1.25, cost: 600 },
            { id: 2, name: "Молниеносный Удар", mult: 1.40, cost: 1500 },
            { id: 3, name: "Вампиризм", mult: 1.60, cost: 3500 },
            { id: 4, name: "Смертельный Крит", mult: 1.85, cost: 8000 },
            { id: 5, name: "Проклятие Тьмы", mult: 2.20, cost: 18000 },
            { id: 6, name: "Святая Аура", mult: 2.70, cost: 40000 },
            { id: 7, name: "Драконий Яд", mult: 3.50, cost: 90000 },
            { id: 8, name: "Астральный Разрыв", mult: 4.50, cost: 200000 },
            { id: 9, name: "Божественное Благословение", mult: 6.00, cost: 500000 }
        ];

        // Монстры
        this.monsters = [
            { name: "Лесной Гоблин", color: "#ef4444", hp: 100, maxHp: 100, reward: 25 },
            { name: "Скелет-Воин", color: "#e5e7eb", hp: 350, maxHp: 350, reward: 80 },
            { name: "Болотный Огр", color: "#15803d", hp: 1000, maxHp: 1000, reward: 250 },
            { name: "Древний Дракон", color: "#b91c1c", hp: 3500, maxHp: 3500, reward: 900 },
            { name: "Лорд Бездны", color: "#6b21a8", hp: 12000, maxHp: 12000, reward: 3000 }
        ];

        this.currentMonsterIdx = 0;
        this.loadedImages = {};
        this.initImages();
    }

    initImages() {
        this.heroes.forEach((h, idx) => {
            if (h.imgUrl) {
                let img = new Image();
                img.src = h.imgUrl;
                this.loadedImages[`hero_${idx}`] = img;
            }
        });
    }

    getCurrentMonster() {
        return this.monsters[this.currentMonsterIdx];
    }

    spawnFireball() {
        this.projectiles.push({ x: 130, y: 110, vx: 12 });
    }

    addDamageText(text, x = 250, y = 80) {
        this.damageTexts.push({
            text: text,
            x: x + (Math.random() * 30 - 15),
            y: y,
            alpha: 1.0
        });
    }

    render() {
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);

        this.ctx.save();
        if (this.shake > 0) {
            this.ctx.translate((Math.random() - 0.5) * this.shake, (Math.random() - 0.5) * this.shake);
            this.shake *= 0.85;
        }

        this.ctx.fillStyle = '#0f172a';
        this.ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);
        this.ctx.fillStyle = '#1e293b';
        this.ctx.fillRect(0, 150, this.canvas.width, 80);

        this.heroes.forEach((hero, idx) => {
            let x = 10 + (idx * 38);
            let y = 100 + (idx % 2 * 12);
            let img = this.loadedImages[`hero_${idx}`];

            if (img && img.complete && img.naturalWidth !== 0) {
                this.ctx.drawImage(img, x, y, 36, 36);
            } else {
                this.ctx.fillStyle = hero.color;
                this.ctx.fillRect(x, y, 26, 36);
            }

            this.ctx.fillStyle = '#ffffff';
            this.ctx.font = '9px sans-serif';
            this.ctx.fillText(hero.name.split(' ')[0], x, y - 4);
        });

        let monster = this.getCurrentMonster();
        this.ctx.fillStyle = monster.color;
        this.ctx.fillRect(250, 75, 75, 95);

        this.ctx.fillStyle = '#fca5a5';
        this.ctx.font = 'bold 11px sans-serif';
        this.ctx.fillText(monster.name, 235, 65);

        this.projectiles.forEach((p, index) => {
            this.ctx.fillStyle = '#f97316';
            this.ctx.beginPath();
            this.ctx.arc(p.x, p.y, 5, 0, Math.PI * 2);
            this.ctx.fill();

            p.x += p.vx;
            if (p.x >= 250) {
                this.projectiles.splice(index, 1);
                this.shake = 5;
            }
        });

        this.damageTexts.forEach((d, index) => {
            this.ctx.fillStyle = `rgba(253, 224, 71, ${d.alpha})`;
            this.ctx.font = 'bold 16px sans-serif';
            this.ctx.fillText(d.text, d.x, d.y);
            d.y -= 1;
            d.alpha -= 0.025;
            if (d.alpha <= 0) this.damageTexts.splice(index, 1);
        });

        this.ctx.restore();
        requestAnimationFrame(() => this.render());
    }
}
