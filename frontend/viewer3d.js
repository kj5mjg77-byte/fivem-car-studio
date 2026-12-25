/**
 * FiveM Car Studio — Zero-dependency offline 3D Car Viewport (HTML5 Canvas)
 * Renders normalized GTA V (+Y forward, +Z up) vehicle meshes with:
 * - Orbit / Zoom / Pan camera controls
 * - Directional + ambient flat shading with painter's depth sorting
 * - GTA V part color-coding vs original material colors
 * - Wireframe toggle & detected bone/wheel markers
 * - GTA V axis gizmo & ground turntable ring
 */

class CarViewer3D {
  constructor(canvas) {
    this.canvas = canvas;
    this.ctx = canvas.getContext("2d");
    this.model = null;
    this.yaw = 2.46;
    this.pitch = 0.30;
    this.distance = 7.5;
    this.targetZ = 0.65;
    this.rotateModelZ = 0;

    this.colorByPart = true;
    this.wireframe = false;
    this.showBones = true;
    this.selectedPart = null;
    this.partOverrides = {};
    this.partColorMap = {};

    this._dragging = false;
    this._lastX = 0;
    this._lastY = 0;
    this._needsRender = true;
    this._bindEvents();
    this.resize();
    this._loop();
  }

  _bindEvents() {
    window.addEventListener("resize", () => this.resize());

    this.canvas.addEventListener("pointerdown", (e) => {
      this._dragging = true;
      this._lastX = e.clientX;
      this._lastY = e.clientY;
      this.canvas.setPointerCapture(e.pointerId);
    });

    this.canvas.addEventListener("pointermove", (e) => {
      if (!this._dragging) return;
      const dx = e.clientX - this._lastX;
      const dy = e.clientY - this._lastY;
      this._lastX = e.clientX;
      this._lastY = e.clientY;
      this.yaw -= dx * 0.008;
      this.pitch = Math.max(-0.08, Math.min(1.48, this.pitch + dy * 0.007));
      this._needsRender = true;
    });

    this.canvas.addEventListener("pointerup", () => {
      this._dragging = false;
    });

    this.canvas.addEventListener("wheel", (e) => {
      e.preventDefault();
      this.distance = Math.max(3.6, Math.min(18.0, this.distance + e.deltaY * 0.006));
      this._needsRender = true;
    }, { passive: false });
  }

  resize() {
    const rect = this.canvas.parentElement.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    this.width = Math.max(100, rect.width);
    this.height = Math.max(100, rect.height);
    this.canvas.width = Math.floor(this.width * dpr);
    this.canvas.height = Math.floor(this.height * dpr);
    this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    this._needsRender = true;
  }

  setModel(previewPayload, partColorMap) {
    this.model = previewPayload;
    this.partColorMap = partColorMap || {};
    this.selectedPart = null;
    this.partOverrides = {};
    if (previewPayload && previewPayload.bounds) {
      this.targetZ = previewPayload.bounds.center[2] || 0.65;
    }
    this.setCameraPreset("iso");
    this._needsRender = true;
  }

  setCameraPreset(preset) {
    switch (preset) {
      case "front": this.yaw = 0; this.pitch = 0.14; this.distance = 7.4; break;
      case "rear": this.yaw = Math.PI; this.pitch = 0.14; this.distance = 7.4; break;
      case "side": this.yaw = Math.PI * 0.5; this.pitch = 0.10; this.distance = 7.6; break;
      case "top": this.yaw = 0; this.pitch = 1.44; this.distance = 8.4; break;
      default: this.yaw = -0.68; this.pitch = 0.34; this.distance = 8.2; break;
    }
    this._needsRender = true;
  }

  requestRender() {
    this._needsRender = true;
  }

  _loop() {
    if (this._needsRender) {
      this.render();
      this._needsRender = false;
    }
    requestAnimationFrame(() => this._loop());
  }

  _hexToRgb(hex) {
    const clean = (hex || "#94a3b8").replace("#", "");
    const num = parseInt(clean, 16);
    return [(num >> 16) & 255, (num >> 8) & 255, num & 255];
  }

  _project(x, y, z, cam) {
    // Model optional Z rotation preview
    if (Math.abs(this.rotateModelZ) > 0.01) {
      const rx = x * cam.mCos - y * cam.mSin;
      const ry = x * cam.mSin + y * cam.mCos;
      x = rx;
      y = ry;
    }
    // Translate relative to target center
    const dz = z - this.targetZ;
    // Rotate around Z (yaw)
    const x1 = x * cam.cosY - y * cam.sinY;
    const y1 = x * cam.sinY + y * cam.cosY;
    // Rotate around X (pitch) so positive pitch elevates camera above horizon looking down
    const z2 = dz * cam.cosP + y1 * cam.sinP;
    const depth = cam.dist + (y1 * cam.cosP - dz * cam.sinP);
    if (depth < 0.4) return null;
    const fov = Math.min(this.width, this.height) * 0.94;
    const scale = fov / depth;
    return {
      sx: this.width * 0.5 + x1 * scale,
      sy: this.height * 0.50 - z2 * scale,
      depth,
      rx: x1,
      ry: y1,
      rz: z2,
    };
  }

  _buildCamera() {
    const mRad = (this.rotateModelZ * Math.PI) / 180;
    return {
      cosY: Math.cos(this.yaw),
      sinY: Math.sin(this.yaw),
      cosP: Math.cos(this.pitch),
      sinP: Math.sin(this.pitch),
      mCos: Math.cos(mRad),
      mSin: Math.sin(mRad),
      dist: this.distance,
    };
  }

  render() {
    const ctx = this.ctx;
    ctx.clearRect(0, 0, this.width, this.height);
    if (!this.model || !this.model.parts || this.model.parts.length === 0) {
      return;
    }

    const cam = this._buildCamera();

    // Draw subtle studio floor turntable rings
    this._drawTurntable(ctx, cam);

    // Collect & shade triangles
    const light = { x: 0.42, y: 0.55, z: 0.72 };
    const tris = [];

    for (const part of this.model.parts) {
      const assigned = this.partOverrides[part.name] || part.gtaPart;
      if (assigned === "ignore") continue;

      const isSelected = this.selectedPart === part.name;
      const baseRgb = this.colorByPart
        ? this._hexToRgb(this.partColorMap[assigned] || part.color)
        : [
            Math.round((part.matColor?.[0] ?? 0.76) * 255),
            Math.round((part.matColor?.[1] ?? 0.78) * 255),
            Math.round((part.matColor?.[2] ?? 0.82) * 255),
          ];

      const isGlass = assigned.includes("windscreen") || assigned.includes("window");
      const verts = part.verts;
      const faces = part.faces;
      const mCos = cam.mCos;
      const mSin = cam.mSin;

      for (let i = 0; i < faces.length; i += 3) {
        const i0 = faces[i] * 3;
        const i1 = faces[i + 1] * 3;
        const i2 = faces[i + 2] * 3;

        const ax = verts[i0], ay = verts[i0 + 1], az = verts[i0 + 2];
        const bx = verts[i1], by = verts[i1 + 1], bz = verts[i1 + 2];
        const cx = verts[i2], cy = verts[i2 + 1], cz = verts[i2 + 2];

        const p0 = this._project(ax, ay, az, cam);
        const p1 = this._project(bx, by, bz, cam);
        const p2 = this._project(cx, cy, cz, cam);
        if (!p0 || !p1 || !p2) continue;

        // World normal (with model rotation)
        const rAx = ax * mCos - ay * mSin, rAy = ax * mSin + ay * mCos;
        const rBx = bx * mCos - by * mSin, rBy = bx * mSin + by * mCos;
        const rCx = cx * mCos - cy * mSin, rCy = cx * mSin + cy * mCos;

        const ux = rBx - rAx, uy = rBy - rAy, uz = bz - az;
        const vx = rCx - rAx, vy = rCy - rAy, vz = cz - az;
        let nx = uy * vz - uz * vy;
        let ny = uz * vx - ux * vz;
        let nz = ux * vy - uy * vx;
        const nlen = Math.hypot(nx, ny, nz) || 1;
        nx /= nlen; ny /= nlen; nz /= nlen;

        const ndotl = Math.abs(nx * light.x + ny * light.y + nz * light.z);
        const shade = Math.min(1.22, 0.36 + ndotl * 0.72 + (nz * 0.14));

        const r = Math.max(0, Math.min(255, Math.round(baseRgb[0] * shade + (isSelected ? 42 : 0))));
        const g = Math.max(0, Math.min(255, Math.round(baseRgb[1] * shade + (isSelected ? 36 : 0))));
        const b = Math.max(0, Math.min(255, Math.round(baseRgb[2] * shade + (isSelected ? 8 : 0))));

        tris.push({
          p0, p1, p2,
          depth: (p0.depth + p1.depth + p2.depth) / 3,
          fill: isGlass ? `rgba(${r},${g},${b},0.48)` : `rgb(${r},${g},${b})`,
          stroke: this.wireframe
            ? "rgba(255,255,255,0.28)"
            : isSelected
            ? "rgba(245,158,11,0.65)"
            : `rgba(${r},${g},${b},0.65)`,
          lw: this.wireframe ? 0.65 : isSelected ? 0.8 : 0.35,
        });
      }
    }

    // Painter's algorithm (far to near)
    tris.sort((a, b) => b.depth - a.depth);
    for (let i = 0; i < tris.length; i++) {
      const t = tris[i];
      ctx.beginPath();
      ctx.moveTo(t.p0.sx, t.p0.sy);
      ctx.lineTo(t.p1.sx, t.p1.sy);
      ctx.lineTo(t.p2.sx, t.p2.sy);
      ctx.closePath();
      if (!this.wireframe) {
        ctx.fillStyle = t.fill;
        ctx.fill();
      }
      ctx.strokeStyle = t.stroke;
      ctx.lineWidth = t.lw;
      ctx.stroke();
    }

    // Bone / wheel dummy markers
    if (this.showBones) {
      this._drawBoneMarkers(ctx, cam);
    }

    // GTA V Axis gizmo (corner)
    this._drawAxisGizmo(ctx, cam);
  }

  _drawTurntable(ctx, cam) {
    const radii = [2.6, 3.4];
    const segs = 48;
    for (let rIdx = 0; rIdx < radii.length; rIdx++) {
      const rad = radii[rIdx];
      ctx.beginPath();
      let started = false;
      for (let i = 0; i <= segs; i++) {
        const ang = (Math.PI * 2 * i) / segs;
        const p = this._project(Math.cos(ang) * rad, Math.sin(ang) * rad, 0, cam);
        if (!p) continue;
        if (!started) {
          ctx.moveTo(p.sx, p.sy);
          started = true;
        } else {
          ctx.lineTo(p.sx, p.sy);
        }
      }
      ctx.strokeStyle = rIdx === 0 ? "rgba(245,158,11,0.22)" : "rgba(255,255,255,0.06)";
      ctx.lineWidth = 1;
      ctx.stroke();
    }

    // Forward direction arrow (+Y on floor)
    const a0 = this._project(0, 2.35, 0.01, cam);
    const a1 = this._project(0, 3.2, 0.01, cam);
    if (a0 && a1) {
      ctx.beginPath();
      ctx.moveTo(a0.sx, a0.sy);
      ctx.lineTo(a1.sx, a1.sy);
      ctx.strokeStyle = "rgba(16,185,129,0.55)";
      ctx.lineWidth = 2;
      ctx.stroke();
      ctx.font = "600 10px JetBrains Mono, monospace";
      ctx.fillStyle = "rgba(16,185,129,0.85)";
      ctx.fillText("FRONT (+Y)", a1.sx + 5, a1.sy + 3);
    }
  }

  _drawBoneMarkers(ctx, cam) {
    for (const part of this.model.parts) {
      const assigned = this.partOverrides[part.name] || part.gtaPart;
      if (assigned === "ignore" || assigned === "chassis" || assigned === "bodyshell") continue;
      if (!part.center) continue;
      const p = this._project(part.center[0], part.center[1], part.center[2], cam);
      if (!p) continue;
      const col = this.partColorMap[assigned] || "#f59e0b";
      const isSel = this.selectedPart === part.name;
      ctx.beginPath();
      ctx.arc(p.sx, p.sy, isSel ? 5.5 : 3.4, 0, Math.PI * 2);
      ctx.fillStyle = col;
      ctx.fill();
      ctx.strokeStyle = "#0b0e14";
      ctx.lineWidth = 1.4;
      ctx.stroke();
      if (isSel || assigned.startsWith("wheel_")) {
        ctx.font = "600 10px JetBrains Mono, monospace";
        ctx.fillStyle = "#e6ebf2";
        ctx.fillText(assigned, p.sx + 7, p.sy + 3);
      }
    }
  }

  _drawAxisGizmo(ctx, cam) {
    const ox = 46;
    const oy = this.height - 102;
    const len = 24;
    const axes = [
      { label: "X", v: [1, 0, 0], color: "#ef4444" },
      { label: "Y", v: [0, 1, 0], color: "#10b981" },
      { label: "Z", v: [0, 0, 1], color: "#38bdf8" },
    ];
    for (const ax of axes) {
      const x1 = ax.v[0] * cam.cosY - ax.v[1] * cam.sinY;
      const y1 = ax.v[0] * cam.sinY + ax.v[1] * cam.cosY;
      const z2 = ax.v[2] * cam.cosP + y1 * cam.sinP;
      const ex = ox + x1 * len;
      const ey = oy - z2 * len;
      ctx.beginPath();
      ctx.moveTo(ox, oy);
      ctx.lineTo(ex, ey);
      ctx.strokeStyle = ax.color;
      ctx.lineWidth = 2;
      ctx.stroke();
      ctx.font = "700 10px JetBrains Mono, monospace";
      ctx.fillStyle = ax.color;
      ctx.fillText(ax.label, ex + 4, ey + 3);
    }
  }
}

window.CarViewer3D = CarViewer3D;
