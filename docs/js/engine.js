class CanvasEngine {
    constructor(canvasId) {
        this.canvas = document.getElementById(canvasId);
        this.ctx = this.canvas.getContext('2d');
        this.ctx.imageSmoothingEnabled = false;

        this.images = {};
        this.loadAssets({
            hero: 'assets/hero.png',
            monster: 'assets/monster.png'
        });

        this.projectiles = [];
        this.damageTexts = [];
        this.shake = 0;
        this.frame = 0;
    }

    loadAssets(sources) {
        for (let key in sources) {
            this.images[key] = new Image();
            this.images[key].src = sources[key];
        }
    }

    spawnFireball() {
        this.projectiles.push({ x: 120, y: 110, vx: 10 });
    }

    addDamageText(text, x = 260, y = 90) {
        this.damageTexts.push({
            text: text,
            x: x + (Math.random() * 20 - 10),
            y: y,
            alpha: 1.0
        });
    }

    render() {
        this.frame++;
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);

        this.ctx.save();
        if (this.shake > 0) {
            this.ctx.translate((Math.random() - 0.5) * this.shake, (Math.random() - 0.5) * this.shake);
            this.shake *= 0.85;
        }

        // Задний фон арены
        this.ctx.fillStyle = '#121726';
        this.ctx.fillRect(0, 150, this.canvas.width, 90);

        // Герой (128x128)
        if (this.images.hero && this.images.hero.complete && this.images.hero.naturalWidth !== 0) {
            this.ctx.drawImage(this.images.hero, 10, 45, 128, 128);
        } else {
            // Фолбэк синий квадрат, если спрайт еще не закинут
            this.ctx.fillStyle = '#3b82f6';
            this.ctx.fillRect(30, 80, 64, 80);
        }

        // Моб / Монстр (128x128)
        if (this.images.monster && this.images.monster.complete && this.images.monster.naturalWidth !== 0) {
            this.ctx.drawImage(this.images.monster, 220, 45, 128, 128);
        } else {
            // Фолбэк красный квадрат
            this.ctx.fillStyle = '#ef4444';
            this.ctx.fillRect(240, 80, 64, 80);
        }

        // Отрисовка Фаерболов
        this.projectiles.forEach((p, index) => {
            this.ctx.fillStyle = '#f97316';
            this.ctx.beginPath();
            this.ctx.arc(p.x, p.y, 8, 0, Math.PI * 2);
            this.ctx.fill();

            p.x += p.vx;
            if (p.x >= 240) {
                this.projectiles.splice(index, 1);
                this.shake = 6;
            }
        });

        // Отрисовка урона
        this.damageTexts.forEach((d, index) => {
            this.ctx.fillStyle = `rgba(250, 204, 21, ${d.alpha})`;
            this.ctx.font = 'bold 20px sans-serif';
            this.ctx.fillText(d.text, d.x, d.y);
            d.y -= 1.2;
            d.alpha -= 0.02;
            if (d.alpha <= 0) this.damageTexts.splice(index, 1);
        });

        this.ctx.restore();
        requestAnimationFrame(() => this.render());
    }
}
