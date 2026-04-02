(function () {
    function animateLiveNumbers() {
        const elements = document.querySelectorAll("[data-live-number]");
        elements.forEach((element) => {
            const target = Number(element.dataset.liveNumber || 0);
            const prefix = element.dataset.prefix || "";
            const suffix = element.dataset.suffix || "";
            const decimals = Number(element.dataset.decimals || 0);
            let frame = 0;
            const totalFrames = 36;

            function tick() {
                frame += 1;
                const value = (target / totalFrames) * frame;
                element.textContent = prefix + value.toFixed(decimals) + suffix;
                if (frame < totalFrames) {
                    requestAnimationFrame(tick);
                }
            }

            tick();
        });
    }

    function drawChart() {
        const canvas = document.getElementById("portfolioChart");
        if (!canvas) {
            return;
        }

        const ctx = canvas.getContext("2d");
        const width = canvas.width;
        const height = canvas.height;
        const padding = 18;
        const points = [82, 85, 84, 90, 96, 100, 108, 118, 126, 133];
        const min = Math.min(...points);
        const max = Math.max(...points);
        const range = Math.max(1, max - min);

        function coords(progress) {
            return points.map((point, index) => {
                const x = padding + ((width - padding * 2) * index) / (points.length - 1);
                const y = padding + (height - padding * 2) - (((point - min) / range) * (height - padding * 2) * progress);
                return { x, y };
            });
        }

        function render(progress) {
            ctx.clearRect(0, 0, width, height);

            ctx.strokeStyle = "rgba(255,255,255,0.06)";
            ctx.lineWidth = 1;
            for (let i = 0; i < 5; i += 1) {
                const y = padding + ((height - padding * 2) / 4) * i;
                ctx.beginPath();
                ctx.moveTo(padding, y);
                ctx.lineTo(width - padding, y);
                ctx.stroke();
            }

            const lineCoords = coords(progress);
            const gradient = ctx.createLinearGradient(0, padding, 0, height - padding);
            gradient.addColorStop(0, "rgba(30, 215, 96, 0.22)");
            gradient.addColorStop(1, "rgba(30, 215, 96, 0.01)");

            ctx.beginPath();
            ctx.moveTo(lineCoords[0].x, height - padding);
            lineCoords.forEach((coord) => ctx.lineTo(coord.x, coord.y));
            ctx.lineTo(lineCoords[lineCoords.length - 1].x, height - padding);
            ctx.closePath();
            ctx.fillStyle = gradient;
            ctx.fill();

            ctx.beginPath();
            lineCoords.forEach((coord, index) => {
                if (index === 0) {
                    ctx.moveTo(coord.x, coord.y);
                } else {
                    ctx.lineTo(coord.x, coord.y);
                }
            });
            ctx.strokeStyle = "#1ed760";
            ctx.lineWidth = 3;
            ctx.lineJoin = "round";
            ctx.lineCap = "round";
            ctx.stroke();

            const last = lineCoords[lineCoords.length - 1];
            ctx.beginPath();
            ctx.arc(last.x, last.y, 5, 0, Math.PI * 2);
            ctx.fillStyle = "#1ed760";
            ctx.fill();
            ctx.beginPath();
            ctx.arc(last.x, last.y, 10, 0, Math.PI * 2);
            ctx.fillStyle = "rgba(30, 215, 96, 0.18)";
            ctx.fill();
        }

        let progress = 0;
        function animate() {
            progress += 0.05;
            render(Math.min(progress, 1));
            if (progress < 1) {
                requestAnimationFrame(animate);
            }
        }

        animate();
    }

    document.addEventListener("DOMContentLoaded", function () {
        animateLiveNumbers();
        drawChart();
    });
})();
