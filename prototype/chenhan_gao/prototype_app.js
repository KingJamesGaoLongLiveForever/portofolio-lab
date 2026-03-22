function parsePoints(value) {
  return value
    .split(",")
    .map((item) => Number(item.trim()))
    .filter((item) => !Number.isNaN(item));
}

function mountAmbientScene() {
  if (document.querySelector(".ambient-scene")) {
    return;
  }

  const scene = document.createElement("div");
  scene.className = "ambient-scene";
  scene.innerHTML = `
    <div class="ambient-orb orb-a"></div>
    <div class="ambient-orb orb-b"></div>
    <div class="ambient-orb orb-c"></div>
    <canvas class="ambient-canvas" aria-hidden="true"></canvas>
  `;
  document.body.prepend(scene);

  const canvas = scene.querySelector(".ambient-canvas");
  const ctx = canvas.getContext("2d");
  const particles = [];
  const particleCount = window.innerWidth < 900 ? 18 : 30;

  function resize() {
    const ratio = window.devicePixelRatio || 1;
    canvas.width = Math.floor(window.innerWidth * ratio);
    canvas.height = Math.floor(window.innerHeight * ratio);
    canvas.style.width = `${window.innerWidth}px`;
    canvas.style.height = `${window.innerHeight}px`;
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
  }

  function createParticle() {
    return {
      x: Math.random() * window.innerWidth,
      y: Math.random() * window.innerHeight,
      radius: 1 + Math.random() * 2.4,
      speedX: (Math.random() - 0.5) * 0.18,
      speedY: (Math.random() - 0.5) * 0.18,
      alpha: 0.18 + Math.random() * 0.28,
    };
  }

  function seedParticles() {
    particles.length = 0;
    for (let i = 0; i < particleCount; i += 1) {
      particles.push(createParticle());
    }
  }

  function drawAurora(time) {
    const width = window.innerWidth;
    const height = window.innerHeight;

    ctx.clearRect(0, 0, width, height);

    const centerX = width * 0.56 + Math.sin(time * 0.0003) * 70;
    const centerY = height * 0.32 + Math.cos(time * 0.00022) * 45;
    const gradientA = ctx.createRadialGradient(centerX, centerY, 0, centerX, centerY, width * 0.34);
    gradientA.addColorStop(0, "rgba(0, 200, 5, 0.12)");
    gradientA.addColorStop(0.42, "rgba(0, 200, 5, 0.05)");
    gradientA.addColorStop(1, "rgba(0, 200, 5, 0)");
    ctx.fillStyle = gradientA;
    ctx.fillRect(0, 0, width, height);

    const gradientB = ctx.createRadialGradient(width * 0.2, height * 0.72, 0, width * 0.2, height * 0.72, width * 0.28);
    gradientB.addColorStop(0, "rgba(44, 224, 74, 0.08)");
    gradientB.addColorStop(0.55, "rgba(44, 224, 74, 0.03)");
    gradientB.addColorStop(1, "rgba(44, 224, 74, 0)");
    ctx.fillStyle = gradientB;
    ctx.fillRect(0, 0, width, height);

    particles.forEach((particle) => {
      particle.x += particle.speedX;
      particle.y += particle.speedY;

      if (particle.x < -20) particle.x = width + 20;
      if (particle.x > width + 20) particle.x = -20;
      if (particle.y < -20) particle.y = height + 20;
      if (particle.y > height + 20) particle.y = -20;

      ctx.beginPath();
      ctx.arc(particle.x, particle.y, particle.radius, 0, Math.PI * 2);
      ctx.fillStyle = `rgba(255, 255, 255, ${particle.alpha})`;
      ctx.fill();
    });

    requestAnimationFrame(drawAurora);
  }

  resize();
  seedParticles();
  window.addEventListener("resize", () => {
    resize();
    seedParticles();
  });
  requestAnimationFrame(drawAurora);
}

function drawLineChart(canvas, points, colors) {
  const ctx = canvas.getContext("2d");
  const width = canvas.width;
  const height = canvas.height;
  const padding = 18;
  const min = Math.min(...points);
  const max = Math.max(...points);
  const range = Math.max(1, max - min);

  const chartWidth = width - padding * 2;
  const chartHeight = height - padding * 2;

  function getCoords(progress) {
    return points.map((point, index) => {
      const x = padding + (chartWidth * index) / (points.length - 1);
      const normalized = (point - min) / range;
      const y = padding + chartHeight - normalized * chartHeight * progress;
      return { x, y };
    });
  }

  function render(progress) {
    ctx.clearRect(0, 0, width, height);

    ctx.strokeStyle = "rgba(255,255,255,0.07)";
    ctx.lineWidth = 1;
    for (let i = 0; i < 5; i += 1) {
      const y = padding + (chartHeight / 4) * i;
      ctx.beginPath();
      ctx.moveTo(padding, y);
      ctx.lineTo(width - padding, y);
      ctx.stroke();
    }

    const coords = getCoords(progress);

    const gradient = ctx.createLinearGradient(0, padding, 0, height - padding);
    gradient.addColorStop(0, colors.fillTop);
    gradient.addColorStop(1, colors.fillBottom);

    ctx.beginPath();
    ctx.moveTo(coords[0].x, height - padding);
    coords.forEach((coord) => ctx.lineTo(coord.x, coord.y));
    ctx.lineTo(coords[coords.length - 1].x, height - padding);
    ctx.closePath();
    ctx.fillStyle = gradient;
    ctx.fill();

    ctx.beginPath();
    coords.forEach((coord, index) => {
      if (index === 0) {
        ctx.moveTo(coord.x, coord.y);
      } else {
        ctx.lineTo(coord.x, coord.y);
      }
    });
    ctx.strokeStyle = colors.line;
    ctx.lineWidth = 3;
    ctx.lineJoin = "round";
    ctx.lineCap = "round";
    ctx.stroke();

    coords.forEach((coord, index) => {
      if (index === coords.length - 1) {
        ctx.beginPath();
        ctx.arc(coord.x, coord.y, 5, 0, Math.PI * 2);
        ctx.fillStyle = colors.line;
        ctx.fill();
        ctx.beginPath();
        ctx.arc(coord.x, coord.y, 10, 0, Math.PI * 2);
        ctx.fillStyle = colors.glow;
        ctx.fill();
      }
    });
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

function attachMiniTickerAnimation() {
  const elements = document.querySelectorAll("[data-live-number]");
  elements.forEach((element) => {
    const target = Number(element.dataset.liveNumber);
    const prefix = element.dataset.prefix || "";
    const suffix = element.dataset.suffix || "";
    const decimals = Number(element.dataset.decimals || 0);
    let frame = 0;
    const totalFrames = 36;

    function update() {
      frame += 1;
      const value = (target / totalFrames) * frame;
      element.textContent = `${prefix}${value.toFixed(decimals)}${suffix}`;
      if (frame < totalFrames) {
        requestAnimationFrame(update);
      }
    }

    update();
  });
}

function initRevealObserver() {
  const elements = document.querySelectorAll("[data-reveal]");
  if (!elements.length) {
    return;
  }

  elements.forEach((element) => {
    const rect = element.getBoundingClientRect();
    if (rect.top < window.innerHeight * 0.92 && rect.bottom > 0) {
      element.classList.add("is-visible");
    }
  });

  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
        }
      });
    },
    {
      threshold: 0.18,
      rootMargin: "0px 0px -10% 0px",
    }
  );

  elements.forEach((element) => observer.observe(element));
}

function initStoryScroll() {
  const steps = Array.from(document.querySelectorAll("[data-story-step]"));
  const screens = Array.from(document.querySelectorAll("[data-story-screen]"));

  if (!steps.length || !screens.length) {
    return;
  }

  function activateStep(index) {
    steps.forEach((step, stepIndex) => {
      step.classList.toggle("is-active", stepIndex === index);
    });

    screens.forEach((screen, screenIndex) => {
      screen.classList.toggle("is-active", screenIndex === index);
    });
  }

  const observer = new IntersectionObserver(
    (entries) => {
      let activeIndex = null;

      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          activeIndex = Number(entry.target.dataset.storyStep);
        }
      });

      if (activeIndex !== null) {
        activateStep(activeIndex);
      }
    },
    {
      threshold: 0.55,
      rootMargin: "-10% 0px -20% 0px",
    }
  );

  steps.forEach((step) => observer.observe(step));
  activateStep(0);
}

document.addEventListener("DOMContentLoaded", () => {
  document.body.classList.add("js-motion");

  mountAmbientScene();

  document.querySelectorAll("canvas[data-points]").forEach((canvas) => {
    const points = parsePoints(canvas.dataset.points);
    const palette = canvas.dataset.palette === "green"
      ? {
          line: "#00c805",
          glow: "rgba(0, 200, 5, 0.16)",
          fillTop: "rgba(0, 200, 5, 0.18)",
          fillBottom: "rgba(255, 255, 255, 0.01)",
        }
      : {
          line: "#8ef18f",
          glow: "rgba(0, 200, 5, 0.12)",
          fillTop: "rgba(0, 200, 5, 0.12)",
          fillBottom: "rgba(255, 255, 255, 0.01)",
        };

    drawLineChart(canvas, points, palette);
  });

  attachMiniTickerAnimation();
  initRevealObserver();
  initStoryScroll();
});
