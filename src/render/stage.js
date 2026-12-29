import * as THREE from 'three';

// Draws the world small, then blows it up with hard pixels, 15-bit color and an ordered dither.
const POST = {
  vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
  fragmentShader: `
    uniform sampler2D tex; uniform vec2 res; uniform float levels; uniform float fade; varying vec2 vUv;
    float bayer(vec2 p){ ivec2 i = ivec2(mod(p, 4.0)); int k = i.x + i.y * 4;
      const int m[16] = int[16](0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5); return (float(m[k]) + 0.5) / 16.0 - 0.5; }
    void main(){
      vec2 cell = floor(vUv * res); vec3 c = texture2D(tex, (cell + 0.5) / res).rgb;
      c = pow(max(c, 0.0), vec3(1.0 / 2.2));
      c = floor(c * levels + 0.5 + bayer(cell) * 0.85) / levels;
      gl_FragColor = vec4(mix(c, vec3(0.13, 0.055, 0.045), fade), 1.0);
    }`,
};

export class Stage {
  constructor(canvas) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' });
    this.renderer.shadowMap.enabled = true; this.renderer.shadowMap.type = THREE.PCFShadowMap;
    this.renderer.setPixelRatio(1); this.renderer.autoClear = true;
    this.scene = new THREE.Scene(); this.scene.background = new THREE.Color('#9fd0dc');
    this.camera = new THREE.PerspectiveCamera(38, 1, 0.08, 140);
    this.rt = new THREE.WebGLRenderTarget(4, 4, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, samples: 4, type: THREE.HalfFloatType });
    this.post = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ ...POST, uniforms: { tex: { value: this.rt.texture }, res: { value: new THREE.Vector2() }, levels: { value: 31 }, fade: { value: 0 } }, depthTest: false }));
    this.postScene = new THREE.Scene(); this.postScene.add(this.post); this.postCam = new THREE.Camera();
    this.lines = 540; this.updaters = new Set(); this.clock = new THREE.Clock(); this.time = 0;
    this.lights(); this.sky(); this.resize(); addEventListener('resize', () => this.resize());
  }
  lights() {
    this.hemi = new THREE.HemisphereLight('#cfeaf2', '#6f7f80', 1.7);
    this.sun = new THREE.DirectionalLight('#fff1d8', 2.5); this.sun.castShadow = true; this.sun.shadow.mapSize.set(1024, 1024);
    const c = this.sun.shadow.camera; c.left = c.bottom = -4; c.right = c.top = 4; c.near = 1; c.far = 24; this.sun.shadow.bias = -0.0006; this.sun.shadow.normalBias = 0.02;
    this.lamp = new THREE.PointLight('#dff6ff', 0, 9, 1.4);
    this.scene.add(this.hemi, this.sun, this.sun.target, this.lamp);
    this.catcher = new THREE.Mesh(new THREE.PlaneGeometry(60, 60).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ opacity: 0.38, color: '#10262e' })); this.catcher.position.y = 0.022; this.catcher.receiveShadow = true; this.scene.add(this.catcher);
  }
  // A cheap painted sky. Also what the paintwork reflects.
  sky() {
    const mat = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: { top: { value: new THREE.Color('#5fa9c6') }, mid: { value: new THREE.Color('#a9d9e2') }, low: { value: new THREE.Color('#dfeee9') }, sea: { value: new THREE.Color('#3f8c9e') }, t: { value: 0 } },
      vertexShader: 'varying vec3 p; void main(){ p = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
      fragmentShader: `varying vec3 p; uniform vec3 top, mid, low, sea; uniform float t;
        float h(vec2 q){ return fract(sin(dot(q, vec2(12.9,78.2))) * 43758.5); }
        float n(vec2 q){ vec2 i=floor(q), f=fract(q); f=f*f*(3.0-2.0*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
        void main(){ vec3 d = normalize(p); vec3 c = mix(low, mid, smoothstep(0.0, 0.16, d.y)); c = mix(c, top, smoothstep(0.12, 0.7, d.y));
          vec2 q = d.xz / max(d.y + 0.12, 0.05); float cl = n(q * 1.4 + t * 0.01) * 0.6 + n(q * 3.1 - t * 0.013) * 0.4; c = mix(c, vec3(0.93, 0.98, 0.97), smoothstep(0.56, 0.64, cl) * smoothstep(0.02, 0.2, d.y) * 0.75);
          if (d.y < 0.0) { float w = n(vec2(d.x / -d.y * 1.6, d.z / -d.y * 5.0 + t * 0.25)); c = mix(sea, vec3(0.62, 0.86, 0.88), step(0.66, w) * 0.5 + smoothstep(-0.05, 0.0, d.y) * 0.45); }
          // far shore and a long bridge
          float a = atan(d.x, -d.z); float hill = 0.012 + 0.012 * n(vec2(a * 7.0, 1.0)) + 0.01 * n(vec2(a * 23.0, 2.0)); if (d.y > 0.0 && d.y < hill) c = vec3(0.42, 0.62, 0.68);
          gl_FragColor = vec4(c, 1.0); }` });
    this.skyMesh = new THREE.Mesh(new THREE.SphereGeometry(100, 24, 16), mat); this.skyMesh.frustumCulled = false; this.scene.add(this.skyMesh);
    const env = new THREE.Scene(), room = (hex, y, s) => { const m = new THREE.Mesh(new THREE.BoxGeometry(...s), new THREE.MeshBasicMaterial({ color: hex, side: THREE.DoubleSide })); m.position.set(...y); env.add(m); };
    env.background = new THREE.Color('#8fb9c4'); room('#e9f6f6', [0, 9, 0], [40, 0.5, 40]); room('#4d6267', [0, -3, 0], [40, 0.5, 40]); room('#ffffff', [6, 5, 6], [2, 6, 8]); room('#294149', [-9, 0, 0], [0.5, 5, 30]); room('#dcefef', [-9, 5, 0], [0.5, 5, 30]); room('#2d474e', [0, 0.5, -10], [30, 4, 0.5]);
    const pm = new THREE.PMREMGenerator(this.renderer); this.scene.environment = pm.fromScene(env, 0.02).texture; this.scene.environmentIntensity = 0.55; pm.dispose();
  }
  // Each place has its own light. `inside` is for cars in a bay.
  mood({ sun = [6, 9, 7], power = 2.5, hemi = 1.7, lamp = 0, at = [0, 0, 0], sky = true, shade = 0.38 } = {}) {
    const p = new THREE.Vector3(...at); this.sun.target.position.copy(p); this.sun.position.copy(p).add(new THREE.Vector3(...sun).setLength(12)); this.sun.intensity = power; this.hemi.intensity = hemi;
    this.lamp.intensity = lamp; this.lamp.position.copy(p).add(new THREE.Vector3(0, 3.2, 0.4)); this.skyMesh.visible = sky; this.catcher.material.opacity = shade; this.catcher.position.x = p.x; this.catcher.position.z = p.z;
  }
  resize() {
    const w = innerWidth, h = innerHeight; this.renderer.setSize(w, h, false);
    const px = Math.max(1, Math.round(w < h ? w / 480 : h / this.lines)) || 1, rw = Math.max(1, Math.ceil(w / px)), rh = Math.max(1, Math.ceil(h / px));
    this.rt.setSize(rw, rh); this.post.material.uniforms.res.value.set(rw, rh); this.camera.aspect = w / h; this.camera.updateProjectionMatrix(); this.px = px;
  }
  frame() {
    const dt = Math.min(0.05, this.clock.getDelta()); this.time += dt; this.skyMesh.material.uniforms.t.value = this.time;
    for (const u of this.updaters) u(dt, this.time);
    this.skyMesh.position.copy(this.camera.position);
    const r = this.renderer; r.setRenderTarget(this.rt); r.render(this.scene, this.camera); r.setRenderTarget(null); r.render(this.postScene, this.postCam);
  }
  start() { this.renderer.setAnimationLoop(() => this.frame()); }
}
