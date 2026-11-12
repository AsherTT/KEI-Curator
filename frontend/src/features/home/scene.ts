import * as THREE from 'three';

export interface SceneHandle {
  setPhase(value: number): void;
  setPaused(value: boolean): void;
  dispose(): void;
}

// Original model and artwork migrated from the approved homepage proposal.
// Palette: paper #ffffff, frost #edf1f5, ink #252d38, rule #d8dfe7,
// cold light #a6bed5. The three surfaces describe data, rather than a dashboard.
const PHASES = ['资料合拢', '文档、表格与图片分层核对', '核对后汇合为数据包'];
const WIDTH = 1.94;
const HEIGHT = 2.72;
const DEPTH = 0.12;
const FONT = '"PingFang SC", "Microsoft YaHei", system-ui, sans-serif';

function roundedPath(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number | number[]) {
  ctx.beginPath();
  ctx.roundRect(x, y, w, h, r);
}

function text(ctx: CanvasRenderingContext2D, value: string, x: number, y: number, size: number, color = '#252d38', weight = 500) {
  ctx.font = `${weight} ${size}px ${FONT}`;
  ctx.fillStyle = color;
  ctx.fillText(value, x, y);
}

function rule(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, color = '#dbe2e9', height = 5) {
  ctx.fillStyle = color;
  roundedPath(ctx, x, y, w, height, height / 2);
  ctx.fill();
}

function artwork(kind: number) {
  const canvas = document.createElement('canvas');
  canvas.width = 768;
  canvas.height = 1076;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('Canvas 2D unavailable');
  const wash = ctx.createLinearGradient(0, 0, 768, 1076);
  wash.addColorStop(0, '#ffffff');
  wash.addColorStop(1, '#f2f5f8');
  ctx.fillStyle = wash;
  ctx.fillRect(0, 0, 768, 1076);
  ctx.strokeStyle = '#dae1e8';
  ctx.lineWidth = 2;
  roundedPath(ctx, 24, 24, 720, 1028, 34);
  ctx.stroke();

  // Type marks remain readable in the exploded view at 750 × 500.
  ctx.fillStyle = '#e7edf3';
  roundedPath(ctx, 62, 65, 68, 68, 17);
  ctx.fill();
  ctx.strokeStyle = '#60758a';
  ctx.lineWidth = 4;
  if (kind === 0) {
    roundedPath(ctx, 82, 80, 28, 37, 4);
    ctx.stroke();
    rule(ctx, 88, 91, 15, '#60758a', 3);
    rule(ctx, 88, 101, 15, '#60758a', 3);
  } else if (kind === 1) {
    roundedPath(ctx, 78, 82, 36, 33, 3);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(78, 94); ctx.lineTo(114, 94);
    ctx.moveTo(91, 82); ctx.lineTo(91, 115);
    ctx.stroke();
  } else {
    roundedPath(ctx, 78, 82, 37, 33, 4);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(79, 108); ctx.lineTo(91, 96); ctx.lineTo(99, 104);
    ctx.lineTo(106, 98); ctx.lineTo(114, 110);
    ctx.stroke();
  }
  text(ctx, ['文档', '表格', '图片'][kind], 151, 112, 41, '#4b5d70', 600);
  text(ctx, '结构示意', 568, 109, 24, '#7e8b9b', 400);
  text(ctx, ['资料摘录', '指标样表', '图像样本'][kind], 62, 215, 58, '#252d38', 650);
  text(ctx, ['正文 · 段落 · 来源定位', '字段 · 单位 · 有效期间', '标注 · 类别 · 数据划分'][kind], 64, 267, 28, '#718091', 400);
  rule(ctx, 62, 309, 644, '#dbe2e9', 2);

  if (kind === 0) drawDocument(ctx);
  if (kind === 1) drawTable(ctx);
  if (kind === 2) drawImages(ctx);

  rule(ctx, 62, 965, 644, '#dbe2e9', 2);
  text(ctx, '原件保留', 64, 1011, 25, '#657689');
  text(ctx, '来源与版本', 541, 1011, 25, '#657689');
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = 4;
  return texture;
}

function drawDocument(ctx: CanvasRenderingContext2D) {
  text(ctx, '内容摘要', 64, 378, 34, '#344152', 600);
  const lengths = [590, 636, 609, 476, 624, 594, 631, 384];
  lengths.forEach((length, i) => rule(ctx, 64, 417 + i * 38, length, i === 3 ? '#c0cedc' : '#cdd6df', 11));
  ctx.fillStyle = '#e8eef4';
  roundedPath(ctx, 62, 763, 644, 139, 18);
  ctx.fill();
  rule(ctx, 86, 789, 5, '#90a7bf', 88);
  text(ctx, '正文与来源位置', 111, 813, 31, '#4d6278', 600);
  text(ctx, '保留原文与定位信息', 111, 858, 26, '#748498', 400);
}

function drawTable(ctx: CanvasRenderingContext2D) {
  const left = 63;
  const top = 359;
  const column = [left, 300, 515, 705];
  const rowHeight = 82;
  ctx.fillStyle = '#e4ebf2';
  roundedPath(ctx, left, top, 642, rowHeight, [12, 12, 0, 0]);
  ctx.fill();
  ['字段', '期间', '单位'].forEach((label, i) => text(ctx, label, column[i] + 20, top + 51, 30, '#4d6075', 600));
  const rows = [ ['样本 A', '第一季', '项'], ['样本 B', '第二季', '万元'], ['样本 C', '第三季', '%'], ['原始值', '原始期间', '原始单位'] ];
  rows.forEach((row, i) => {
    const y = top + (i + 1) * rowHeight;
    ctx.fillStyle = i % 2 ? '#edf2f6' : '#fafcfd';
    ctx.fillRect(left, y, 642, rowHeight);
    row.forEach((value, j) => text(ctx, value, column[j] + 20, y + 51, 28, '#5c6d80', i === 3 ? 500 : 400));
    rule(ctx, left, y + rowHeight - 1, 642, '#d7dfe8', 1);
  });
  [300, 515].forEach(x => rule(ctx, x, top, 1, '#d2dce6', rowHeight * 5));
  text(ctx, '数值之外，也核对含义', 65, 843, 32, '#4a5f76', 600);
  text(ctx, '样本数据，仅作结构展示', 65, 887, 25, '#7d8a9a', 400);
}

function drawImages(ctx: CanvasRenderingContext2D) {
  const x = 63;
  const y = 357;
  const width = 642;
  const height = 342;
  ctx.save();
  roundedPath(ctx, x, y, width, height, 20);
  ctx.clip();
  const sky = ctx.createLinearGradient(0, y, 0, y + height);
  sky.addColorStop(0, '#d6e0e9');
  sky.addColorStop(1, '#edf2f6');
  ctx.fillStyle = sky;
  ctx.fillRect(x, y, width, height);
  ctx.fillStyle = '#f7fafc';
  ctx.beginPath(); ctx.arc(594, 421, 37, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#b9c9d6';
  ctx.beginPath();
  ctx.moveTo(x, 657); ctx.lineTo(219, 430); ctx.lineTo(433, 699);
  ctx.lineTo(x, 699); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#93aabd';
  ctx.beginPath();
  ctx.moveTo(233, 699); ctx.lineTo(452, 455); ctx.lineTo(705, 699);
  ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#c7d4df';
  ctx.beginPath();
  ctx.moveTo(x, 654); ctx.quadraticCurveTo(349, 590, 705, 662);
  ctx.lineTo(705, 699); ctx.lineTo(x, 699); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = '#5c7e9c';
  ctx.lineWidth = 4;
  roundedPath(ctx, 142, 422, 241, 223, 6);
  ctx.stroke();
  roundedPath(ctx, 370, 447, 234, 208, 6);
  ctx.stroke();
  ctx.fillStyle = '#f1f5f9';
  roundedPath(ctx, 143, 422, 100, 38, [5, 0, 5, 0]); ctx.fill();
  text(ctx, '示例框', 153, 449, 21, '#5d7690', 500);
  ctx.restore();
  text(ctx, '图片和标注，相互对应', 65, 767, 33, '#4a5f76', 600);
  const chips: [string, number, number][] = [ ['类别', 64, 157], ['坐标', 242, 157], ['划分', 420, 157] ];
  chips.forEach(([label, left, w]) => {
    ctx.fillStyle = '#e5ecf3';
    roundedPath(ctx, left, 806, w, 63, 13); ctx.fill();
    text(ctx, label, left + 36, 848, 29, '#5f748b', 500);
  });
  text(ctx, '图像与标签均为原创示意', 65, 917, 24, '#8190a0', 400);
}

function roundedShape(width: number, height: number, radius: number) {
  const x = -width / 2;
  const y = -height / 2;
  const shape = new THREE.Shape();
  shape.moveTo(x + radius, y);
  shape.lineTo(x + width - radius, y);
  shape.quadraticCurveTo(x + width, y, x + width, y + radius);
  shape.lineTo(x + width, y + height - radius);
  shape.quadraticCurveTo(x + width, y + height, x + width - radius, y + height);
  shape.lineTo(x + radius, y + height);
  shape.quadraticCurveTo(x, y + height, x, y + height - radius);
  shape.lineTo(x, y + radius);
  shape.quadraticCurveTo(x, y, x + radius, y);
  return shape;
}

function faceGeometry(width: number, height: number, radius: number) {
  const geometry = new THREE.ShapeGeometry(roundedShape(width, height, radius), 12);
  const positions = geometry.attributes.position;
  const uv = geometry.attributes.uv;
  for (let i = 0; i < positions.count; i += 1) {
    uv.setXY(i, (positions.getX(i) + width / 2) / width, (positions.getY(i) + height / 2) / height);
  }
  return geometry;
}

function panel(kind: number) {
  const group = new THREE.Group();
  const shellGeometry = new THREE.ExtrudeGeometry(roundedShape(WIDTH, HEIGHT, 0.14), {
    depth: DEPTH, bevelEnabled: true, bevelSegments: 3,
    steps: 1, bevelSize: 0.035, bevelThickness: 0.028, curveSegments: 14,
  });
  shellGeometry.translate(0, 0, -DEPTH / 2);
  const shell = new THREE.Mesh(shellGeometry, new THREE.MeshPhysicalMaterial({
    color: 0xe6ebf0, metalness: 0.21, roughness: 0.4,
    clearcoat: 0.7, clearcoatRoughness: 0.32, transmission: 0.055,
    thickness: DEPTH, ior: 1.4,
  }));
  shell.castShadow = true;
  shell.receiveShadow = true;
  group.add(shell);

  const face = new THREE.Mesh(faceGeometry(WIDTH - 0.045, HEIGHT - 0.045, 0.13),
    new THREE.MeshBasicMaterial({map: artwork(kind), toneMapped: false}));
  face.position.z = DEPTH / 2 + 0.029;
  group.add(face);

  // A thin silver rear skin makes the layers visible in the closed packet.
  const back = new THREE.Mesh(faceGeometry(WIDTH - 0.035, HEIGHT - 0.035, 0.13),
    new THREE.MeshStandardMaterial({color: 0xe9eef3, roughness: 0.35, metalness: 0.22}));
  back.rotation.y = Math.PI;
  back.position.z = -DEPTH / 2 - 0.029;
  group.add(back);
  return group;
}

function packetBadge() {
  const canvas = document.createElement('canvas');
  canvas.width = 768;
  canvas.height = 148;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('Canvas 2D unavailable');
  ctx.fillStyle = '#f8fafc';
  roundedPath(ctx, 4, 4, 760, 140, 40); ctx.fill();
  ctx.strokeStyle = '#b9c9d8'; ctx.lineWidth = 3; ctx.stroke();
  ctx.strokeStyle = '#617e99'; ctx.lineWidth = 5;
  ctx.beginPath(); ctx.arc(80, 74, 26, 0, Math.PI * 2); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(68, 74); ctx.lineTo(77, 83); ctx.lineTo(94, 64); ctx.stroke();
  text(ctx, '固定版本 v2', 130, 91, 42, '#42586e', 600);
  text(ctx, '数据包·示意', 492, 88, 32, '#718397', 400);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  const material = new THREE.MeshBasicMaterial({map: texture, transparent: true, opacity: 0, depthWrite: false, toneMapped: false});
  const badge = new THREE.Mesh(new THREE.PlaneGeometry(2.85, 0.55), material);
  badge.position.set(0, -1.76, 0.67);
  badge.renderOrder = 10;
  return badge;
}

function fallback(container: HTMLElement) {
  const element = document.createElement('div');
  element.setAttribute('role', 'img');
  element.style.cssText = 'display:grid;place-content:center;gap:16px;box-sizing:border-box;width:100%;height:100%;padding:24px;color:#46576b;text-align:center;font-family:system-ui,sans-serif;';
  const title = document.createElement('strong');
  const summary = document.createElement('p');
  summary.style.cssText = 'max-width:32em;margin:0;color:#758396;line-height:1.8;font-size:14px;';
  summary.textContent = '文档、表格、图片 → 分层核对 → 保留来源与版本的数据包。本设备暂不显示 3D 效果，文字内容可继续浏览。';
  element.append(title, summary);
  container.append(element);
  return {
    element,
    setPhase(value: number) {
      title.textContent = PHASES[Math.round(value)];
      element.setAttribute('aria-label', `${title.textContent}。数据分层模型示意。`);
    },
    dispose() { element.remove(); },
  };
}

/**
 * Mount an independent, transparent Three.js illustration.
 * setPhase accepts a continuous value from 0 to 2 for scroll-driven transitions.
 * Pausing stops animation; explicit phase changes still render a static pose.
 */
export function mountScene(container: HTMLElement): SceneHandle {
  if (!(container instanceof HTMLElement)) throw new TypeError('mountScene 需要传入 HTML 容器');
  container.dataset.sceneReady = 'false';
  let disposed = false;
  let rendererReleased = false;
  let paused = false;
  let lost = false;
  let renderer: THREE.WebGLRenderer | undefined;
  let frame = 0;
  let lastTime = 0;
  let phase = 0;
  let requestedPhase = 0;
  let aspect = 1.5;
  let visible = !document.hidden;
  let inViewport = true;
  let staticFallback: ReturnType<typeof fallback> | undefined;
  let resizeObserver: ResizeObserver | undefined;
  let intersectionObserver: IntersectionObserver | undefined;
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  const pointer = new THREE.Vector2();
  const desiredPointer = new THREE.Vector2();
  const scene = new THREE.Scene();
  const root = new THREE.Group();
  scene.add(root);
  const camera = new THREE.OrthographicCamera(-4.2, 4.2, 2.8, -2.8, 0.1, 60);
  camera.position.set(0, 2.0, 12);
  camera.lookAt(0, 0, 0);
  const panels: THREE.Group[] = [];
  let badge: THREE.Mesh<THREE.PlaneGeometry, THREE.MeshBasicMaterial> | undefined;
  let floor: THREE.Mesh<THREE.PlaneGeometry, THREE.ShadowMaterial> | undefined;

  function stopFrame() {
    if (frame) cancelAnimationFrame(frame);
    frame = 0;
    lastTime = 0;
  }

  function releaseScene() {
    const geometries = new Set<THREE.BufferGeometry>();
    const materials = new Set<THREE.Material>();
    const textures = new Set<THREE.Texture>();
    scene.traverse(object => {
      if (object instanceof THREE.Mesh) {
        geometries.add(object.geometry);
        const list: THREE.Material[] = Array.isArray(object.material) ? object.material : [object.material];
        list.forEach(material => {
          materials.add(material);
          if ('map' in material && material.map instanceof THREE.Texture) textures.add(material.map);
        });
      }
      if (object instanceof THREE.DirectionalLight) object.shadow.map?.dispose();
    });
    geometries.forEach(geometry => geometry.dispose());
    materials.forEach(material => material.dispose());
    textures.forEach(texture => texture.dispose());
  }

  // 初始化回滚和永久卸载共用清理；可恢复的 contextlost 不走这里。
  function releaseRenderer() {
    if (rendererReleased) return;
    rendererReleased = true;
    stopFrame();
    resizeObserver?.disconnect();
    intersectionObserver?.disconnect();
    resizeObserver = undefined;
    intersectionObserver = undefined;
    container.removeEventListener('pointermove', onPointer);
    container.removeEventListener('pointerleave', resetPointer);
    document.removeEventListener('visibilitychange', onVisibility);
    reduced.removeEventListener('change', onMotionPreference);
    const canvas = renderer?.domElement;
    canvas?.removeEventListener('webglcontextlost', onContextLost);
    canvas?.removeEventListener('webglcontextrestored', onContextRestored);
    releaseScene();
    renderer?.dispose();
    // 本组件独占此上下文，永久退出时主动归还，而非等待浏览器回收。
    if (renderer && !renderer.getContext().isContextLost()) renderer.forceContextLoss();
    canvas?.remove();
    renderer = undefined;
    scene.clear();
    root.clear();
    panels.length = 0;
    badge = undefined;
    floor = undefined;
  }

  function showFallback() {
    container.dataset.sceneReady = 'false';
    if (!staticFallback) staticFallback = fallback(container);
    staticFallback.setPhase(requestedPhase);
    if (renderer) {
      renderer.domElement.hidden = true;
      renderer.domElement.style.display = 'none';
    }
  }

  function updatePose() {
    const segment = phase <= 1 ? 0 : 1;
    let blend = segment === 0 ? phase : phase - 1;
    blend = THREE.MathUtils.smoothstep(blend, 0, 1);
    const narrow = aspect < 0.95;
    const closed = [ [-0.23, 0.19, 0.30], [0.06, -0.02, 0.06], [0.35, -0.22, -0.18] ];
    const opened = narrow
      ? [ [-0.12, 2.98, 0.10], [0.12, 0, 0.04], [-0.12, -2.98, 0] ]
      : [ [-2.39, 0.09, 0.08], [0, 0.02, 0.05], [2.39, -0.05, 0.02] ];
    const packed = [ [-0.1, 0.09, 0.30], [0.06, -0.04, 0.06], [0.22, -0.17, -0.18] ];
    const layouts = [closed, opened, packed];
    panels.forEach((object, i) => {
      const from = layouts[segment][i];
      const to = layouts[segment + 1][i];
      object.position.set(
        THREE.MathUtils.lerp(from[0], to[0], blend),
        THREE.MathUtils.lerp(from[1], to[1], blend),
        THREE.MathUtils.lerp(from[2], to[2], blend),
      );
      const fromAngle = segment === 0 ? (i - 1) * 0.045 : (i - 1) * -0.018;
      const toAngle = segment === 0 ? (i - 1) * -0.018 : (i - 1) * 0.015;
      object.rotation.z = THREE.MathUtils.lerp(fromAngle, toAngle, blend);
      object.rotation.y = phase < 1 ? (1 - blend) * (i - 1) * -0.035 : blend * (i - 1) * -0.018;
    });
    const openness = 1 - Math.abs(phase - 1);
    root.rotation.set(0.025 + pointer.y * 0.045, -0.24 * (1 - openness) + pointer.x * 0.065, -0.075 * (1 - openness));
    root.position.y = narrow ? 0.14 * (1 - openness) : 0.14;
    if (floor) floor.position.y = narrow ? -1.98 - openness * 2.8 : -1.98;
    // On narrow screens the open layers form a column. Keep the closed packet
    // large, widening the view only as the layers actually spread apart.
    const viewHeight = narrow
      ? THREE.MathUtils.lerp(Math.max(5.4, 3.6 / aspect), 10.4, openness)
      : Math.max(5.35, 7.8 / aspect);
    if (camera.top !== viewHeight / 2) {
      camera.top = viewHeight / 2;
      camera.bottom = -viewHeight / 2;
      camera.left = -viewHeight * aspect / 2;
      camera.right = viewHeight * aspect / 2;
      camera.updateProjectionMatrix();
    }
    if (badge) {
      badge.material.opacity = THREE.MathUtils.smoothstep(phase, 1.5, 1.96);
      badge.visible = phase > 1.5;
    }
  }

  function render() {
    if (disposed || lost || !renderer) return;
    updatePose();
    renderer.render(scene, camera);
    container.dataset.sceneReady = 'true';
  }

  function animate(time: number) {
    frame = 0;
    if (disposed || paused || lost || !visible) { lastTime = 0; return; }
    const dt = lastTime ? Math.min((time - lastTime) / 1000, 0.05) : 1 / 60;
    lastTime = time;
    const factor = reduced.matches ? 1 : 1 - Math.exp(-10 * dt);
    phase = THREE.MathUtils.lerp(phase, requestedPhase, factor);
    pointer.lerp(desiredPointer, factor);
    const unsettled = Math.abs(phase - requestedPhase) > 0.00015 || pointer.distanceToSquared(desiredPointer) > 0.000001;
    if (!unsettled) { phase = requestedPhase; pointer.copy(desiredPointer); lastTime = 0; }
    render();
    if (unsettled) frame = requestAnimationFrame(animate);
  }

  function requestRender() {
    if (disposed || paused || lost || !visible || !renderer || frame) return;
    frame = requestAnimationFrame(animate);
  }

  function resize() {
    if (!renderer || disposed) return;
    const width = container.clientWidth;
    const height = container.clientHeight;
    if (!width || !height) return;
    aspect = width / height;
    // A changed aspect also needs projection updates when view height is equal.
    camera.left = -camera.top * aspect;
    camera.right = camera.top * aspect;
    camera.updateProjectionMatrix();
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(width, height, false);
    render();
  }

  function onPointer(event: PointerEvent) {
    if (paused || reduced.matches || event.pointerType === 'touch') return;
    const rect = container.getBoundingClientRect();
    desiredPointer.set(
      THREE.MathUtils.clamp(((event.clientX - rect.left) / rect.width - 0.5) * 2, -1, 1),
      THREE.MathUtils.clamp(((event.clientY - rect.top) / rect.height - 0.5) * 2, -1, 1),
    );
    requestRender();
  }

  function resetPointer() { desiredPointer.set(0, 0); requestRender(); }
  function onVisibility() { visible = inViewport && !document.hidden; if (visible) requestRender(); else stopFrame(); }
  function onMotionPreference() { desiredPointer.set(0, 0); requestRender(); }
  function onContextLost(event: Event) { event.preventDefault(); lost = true; stopFrame(); showFallback(); }
  function onContextRestored() {
    lost = false;
    staticFallback?.dispose();
    staticFallback = undefined;
    if (!renderer) return;
    renderer.domElement.hidden = false;
    renderer.domElement.style.display = 'block';
    resize();
    requestRender();
  }

  try {
    renderer = new THREE.WebGLRenderer({alpha: true, antialias: true, powerPreference: 'low-power'});
    renderer.setClearColor(0xffffff, 0);
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.25;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFShadowMap;
    const canvas = renderer.domElement;
    canvas.style.cssText = 'display:block;width:100%;height:100%;touch-action:pan-y;';
    canvas.setAttribute('role', 'img');
    canvas.setAttribute('aria-label', '文档、表格与图片的三维分层模型，结构示意，不代表实际运行状态。');
    container.append(canvas);
    scene.add(new THREE.HemisphereLight(0xf4f8ff, 0xcbd2dc, 2.8));
    const key = new THREE.DirectionalLight(0xffffff, 4.2);
    key.position.set(-3, 7, 6);
    key.castShadow = true;
    key.shadow.mapSize.set(1024, 1024);
    key.shadow.camera.left = -6; key.shadow.camera.right = 6;
    key.shadow.camera.top = 6; key.shadow.camera.bottom = -6;
    key.shadow.normalBias = 0.025;
    key.shadow.bias = -0.0002;
    key.shadow.radius = 5;
    scene.add(key);
    const fill = new THREE.DirectionalLight(0xc4d6e8, 2.2);
    fill.position.set(5, 1, 3); scene.add(fill);
    const rim = new THREE.DirectionalLight(0xffffff, 2.8);
    rim.position.set(-4, 1, -3); scene.add(rim);
    for (let i = 2; i >= 0; i -= 1) {
      panels[i] = panel(i);
      root.add(panels[i]);
    }
    badge = packetBadge();
    root.add(badge);
    floor = new THREE.Mesh(new THREE.PlaneGeometry(35, 35), new THREE.ShadowMaterial({color: 0x7c8fa5, opacity: 0.10, depthWrite: false}));
    floor.rotation.x = -Math.PI / 2;
    floor.position.y = -1.98;
    floor.receiveShadow = true;
    scene.add(floor);

    canvas.addEventListener('webglcontextlost', onContextLost);
    canvas.addEventListener('webglcontextrestored', onContextRestored);
    container.addEventListener('pointermove', onPointer, {passive: true});
    container.addEventListener('pointerleave', resetPointer);
    document.addEventListener('visibilitychange', onVisibility);
    reduced.addEventListener('change', onMotionPreference);
    resizeObserver = new ResizeObserver(resize);
    resizeObserver.observe(container);
    if ('IntersectionObserver' in window) {
      intersectionObserver = new IntersectionObserver(entries => {
        inViewport = entries[0].isIntersecting;
        visible = inViewport && !document.hidden;
        if (visible) requestRender(); else stopFrame();
      });
      intersectionObserver.observe(container);
    }
    resize();
  } catch (error) {
    releaseRenderer();
    showFallback();
    console.info('KEI 3D 示意已切换为文字呈现。', error instanceof Error ? error.message : 'WebGL unavailable');
  }

  return {
    setPhase(value: number) {
      if (disposed || !Number.isFinite(value)) return;
      requestedPhase = THREE.MathUtils.clamp(value, 0, 2);
      staticFallback?.setPhase(requestedPhase);
      if (renderer) renderer.domElement.dataset.phase = String(requestedPhase);
      if (paused || reduced.matches) {
        stopFrame();
        phase = requestedPhase;
        if (reduced.matches) { pointer.set(0, 0); desiredPointer.set(0, 0); }
        render();
      } else {
        requestRender();
      }
    },
    setPaused(value: boolean) {
      if (disposed) return;
      paused = Boolean(value);
      if (paused) stopFrame(); else requestRender();
    },
    dispose() {
      if (disposed) return;
      disposed = true;
      releaseRenderer();
      staticFallback?.dispose();
      delete container.dataset.sceneReady;
    },
  };
}
