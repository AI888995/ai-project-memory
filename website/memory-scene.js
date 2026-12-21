import * as THREE from "./vendor/three/three.module.min.js";

// The artwork stays visible even when WebGL is unavailable.
const canvas = document.getElementById("memory-scene");
const stage = canvas && canvas.closest(".hero-stage");

if (canvas && stage) {
  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({
      canvas, alpha: true, antialias: true, powerPreference: "low-power"
    });
  } catch (_) {
    renderer = null;
  }

  if (renderer) {
    renderer.setClearColor(0x000000, 0);
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(38, 1, 0.1, 40);
    camera.position.set(0, 0, 9.2);
    const field = new THREE.Group();
    scene.add(field);

    let seed = 12492;
    function random() {
      seed = (seed * 16807) % 2147483647;
      return (seed - 1) / 2147483646;
    }

    function glowTexture() {
      const image = document.createElement("canvas");
      image.width = image.height = 64;
      const ctx = image.getContext("2d");
      const gradient = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
      gradient.addColorStop(0, "rgba(255,255,255,1)");
      gradient.addColorStop(0.18, "rgba(255,255,255,.8)");
      gradient.addColorStop(0.5, "rgba(255,255,255,.18)");
      gradient.addColorStop(1, "rgba(255,255,255,0)");
      ctx.fillStyle = gradient;
      ctx.fillRect(0, 0, 64, 64);
      return new THREE.CanvasTexture(image);
    }

    const glow = glowTexture();
    const positions = [];
    const colors = [];
    const palette = [new THREE.Color(0x68dfff), new THREE.Color(0x819aff), new THREE.Color(0xb283ff)];
    for (let i = 0; i < 260; i++) {
      const x = (random() - 0.5) * 8.8;
      const y = (random() - 0.5) * 7.1;
      const z = -1.8 - random() * 3.5;
      positions.push(x, y, z);
      const color = palette[Math.floor(random() * palette.length)];
      colors.push(color.r, color.g, color.b);
    }
    const starsGeometry = new THREE.BufferGeometry();
    starsGeometry.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
    starsGeometry.setAttribute("color", new THREE.Float32BufferAttribute(colors, 3));
    const stars = new THREE.Points(starsGeometry, new THREE.PointsMaterial({
      size: 0.055, map: glow, vertexColors: true, transparent: true,
      opacity: 0.8, blending: THREE.AdditiveBlending, depthWrite: false
    }));
    field.add(stars);

    const orbit = new THREE.Group();
    orbit.position.z = -1.2;
    field.add(orbit);
    function addOrbit(radius, angle, color) {
      const vertices = [];
      for (let i = 0; i < 200; i++) {
        const t = i * Math.PI * 2 / 200;
        vertices.push(new THREE.Vector3(Math.cos(t) * radius, Math.sin(t) * radius, 0));
      }
      const geometry = new THREE.BufferGeometry().setFromPoints(vertices);
      const line = new THREE.LineLoop(geometry, new THREE.LineBasicMaterial({
        color, transparent: true, opacity: 0.25,
        blending: THREE.AdditiveBlending, depthWrite: false
      }));
      line.rotation.set(0.95, -0.12, angle);
      orbit.add(line);
    }
    addOrbit(3.0, -0.25, 0x7590ff);
    addOrbit(2.65, 0.38, 0x68e6ff);

    const motes = [];
    const diamondGeometry = new THREE.OctahedronGeometry(0.055, 0);
    const diamondMaterial = new THREE.MeshBasicMaterial({ color: 0x96daff, transparent: true, opacity: 0.9 });
    for (let i = 0; i < 3; i++) {
      const node = new THREE.Group();
      const diamond = new THREE.Mesh(diamondGeometry, diamondMaterial);
      node.add(diamond);
      const sprite = new THREE.Sprite(new THREE.SpriteMaterial({
        map: glow, color: i === 1 ? 0xab81ff : 0x5fe8ff,
        transparent: true, opacity: 0.8, blending: THREE.AdditiveBlending, depthWrite: false
      }));
      sprite.scale.set(0.34, 0.34, 1);
      node.add(sprite);
      orbit.add(node);
      motes.push(node);
    }

    let visible = true;
    let contextLost = false;
    let frame = 0;
    let lastTime = 0;
    let elapsed = 0;
    let targetX = 0, targetY = 0, tiltX = 0, tiltY = 0;
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
    function motionEnabled() {
      return !reduced.matches && document.documentElement.dataset.motion !== "off";
    }
    function resize() {
      const width = stage.clientWidth;
      const height = stage.clientHeight;
      if (!width || !height) return;
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
      renderer.setSize(width, height, false);
      camera.aspect = width / height;
      camera.updateProjectionMatrix();
      if (!contextLost) render(0);
    }
    function render(time) {
      if (contextLost) return;
      const dt = lastTime && time ? Math.min((time - lastTime) / 1000, 0.06) : 0;
      if (time) lastTime = time;
      if (motionEnabled()) {
        elapsed += dt;
        tiltX += (targetX - tiltX) * 0.045;
        tiltY += (targetY - tiltY) * 0.045;
      } else {
        tiltX = tiltY = 0;
      }
      field.rotation.y = tiltX * 0.045 + Math.sin(elapsed * 0.18) * 0.025;
      field.rotation.x = tiltY * 0.035;
      stars.rotation.z = elapsed * 0.004;
      motes.forEach((node, i) => {
        const t = elapsed * (0.10 + i * 0.012) + i * 2.1;
        node.position.set(2.85 * Math.cos(t), 1.5 * Math.sin(t), -0.1 + 0.6 * Math.sin(t));
        node.rotation.y = elapsed * 0.6 + i;
        node.rotation.z = elapsed * 0.35;
      });
      stage.style.setProperty("--tilt-x", (tiltX * 2.1).toFixed(2) + "deg");
      stage.style.setProperty("--tilt-y", (tiltY * -2.1).toFixed(2) + "deg");
      renderer.render(scene, camera);
    }
    function tick(time) {
      frame = 0;
      if (!visible || document.hidden || contextLost) { lastTime = 0; return; }
      render(time);
      if (motionEnabled()) frame = requestAnimationFrame(tick);
    }
    function sync() {
      if (frame) cancelAnimationFrame(frame);
      frame = 0;
      lastTime = 0;
      if (visible && !document.hidden && !contextLost) frame = requestAnimationFrame(tick);
    }

    stage.addEventListener("pointermove", event => {
      if (!motionEnabled() || event.pointerType === "touch") return;
      const rect = stage.getBoundingClientRect();
      targetX = ((event.clientX - rect.left) / rect.width - 0.5) * 2;
      targetY = ((event.clientY - rect.top) / rect.height - 0.5) * 2;
    }, { passive: true });
    stage.addEventListener("pointerleave", () => { targetX = targetY = 0; });
    canvas.addEventListener("webglcontextlost", event => {
      event.preventDefault();
      contextLost = true;
      sync();
    });
    canvas.addEventListener("webglcontextrestored", () => {
      contextLost = false;
      resize();
      sync();
    });
    if ("ResizeObserver" in window) new ResizeObserver(resize).observe(stage);
    else window.addEventListener("resize", resize);
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(entries => {
        visible = entries[0].isIntersecting;
        sync();
      }, { rootMargin: "100px" }).observe(stage);
    }
    document.addEventListener("visibilitychange", sync);
    document.addEventListener("site-motion-change", sync);
    if (reduced.addEventListener) reduced.addEventListener("change", sync);
    resize();
    sync();
  }
}
