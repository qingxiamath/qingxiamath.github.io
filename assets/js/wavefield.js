/* Home-page figure: a beam passing through a kite-shaped lens, animated.

   The page ships a still image (images/wave-light.webp, wave-dark.webp) and two textures with
   the real and imaginary parts of the computed field u (images/wave-re.webp, wave-im.webp;
   8 bits each, scaled by data-amp), all made by tools/make_wave.py. The field is time-harmonic:
   every frame shows Re(u e^{-i phi}) for a growing phase phi, so the waves travel while nothing
   is recomputed, and one period loops seamlessly.

   Without WebGL the still image stays. The animation pauses when the figure is off screen,
   starts paused when the reader's system asks for reduced motion, and the round button in the
   corner pauses or plays it. */
(function () {
  "use strict";

  var fig = document.querySelector(".wavefig[data-re]");
  if (!fig || !window.requestAnimationFrame || !window.Promise) return;
  var canvas = fig.querySelector("canvas");
  var button = fig.querySelector(".wavefig__toggle");
  var gl = null;
  try {
    gl = canvas.getContext("webgl", { alpha: false, antialias: false, depth: false, stencil: false });
  } catch (e) { gl = null; }
  if (!gl) return;

  var PERIOD = 2800;   // milliseconds per wave period
  var SCALE = 1.1;     // colour = tanh(value / SCALE) ...
  // ... mixed from the background towards pos (value > 0) or neg (value < 0).
  // The still images use the same rule (tools/make_wave.py): change both together.
  var SCHEMES = {
    light: { bg: [255, 255, 255], pos: [139, 30, 47], neg: [43, 91, 140], gain: 0.9, ex: 1.0 },
    dark: { bg: [22, 21, 19], pos: [240, 135, 146], neg: [115, 168, 245], gain: 1.0, ex: 1.5 }
  };

  var VS = "attribute vec2 p; void main() { gl_Position = vec4(p, 0.0, 1.0); }";
  var FS = [
    "precision mediump float;",
    "uniform sampler2D uRe, uIm;",
    "uniform vec2 uSize, uCS;",
    "uniform float uAmp, uScale, uGain, uExp;",
    "uniform vec3 uBg, uPos, uNeg;",
    "float ss(float a, float b, float x) { float t = clamp((x - a) / (b - a), 0.0, 1.0); return t * t * (3.0 - 2.0 * t); }",
    "float th(float x) { float e = exp(2.0 * clamp(x, -4.0, 4.0)); return (e - 1.0) / (e + 1.0); }",
    "void main() {",
    "  vec2 q = gl_FragCoord.xy / uSize;",
    "  vec2 st = vec2(q.x, 1.0 - q.y);",
    "  float re = (texture2D(uRe, st).r * 2.0 - 1.0) * uAmp;",
    "  float im = (texture2D(uIm, st).r * 2.0 - 1.0) * uAmp;",
    "  float f = ss(0.0, 0.10, st.x) * ss(0.0, 0.10, 1.0 - st.x) * ss(0.0, 0.12, st.y) * ss(0.0, 0.12, 1.0 - st.y);",
    "  float t = th((re * uCS.x + im * uCS.y) / uScale) * uGain * f;",
    "  float a = pow(abs(t), uExp);",
    "  vec3 c = t > 0.0 ? mix(uBg, uPos, a) : mix(uBg, uNeg, a);",
    "  gl_FragColor = vec4(c / 255.0, 1.0);",
    "}"
  ].join("\n");

  function compile(type, src) {
    var s = gl.createShader(type);
    gl.shaderSource(s, src);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
    return s;
  }
  var prog = gl.createProgram();
  try {
    gl.attachShader(prog, compile(gl.VERTEX_SHADER, VS));
    gl.attachShader(prog, compile(gl.FRAGMENT_SHADER, FS));
    gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(prog));
  } catch (e) { return; }
  gl.useProgram(prog);

  var loc = {};
  ["uRe", "uIm", "uSize", "uCS", "uAmp", "uScale", "uGain", "uExp", "uBg", "uPos", "uNeg"].forEach(function (n) {
    loc[n] = gl.getUniformLocation(prog, n);
  });
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  var p = gl.getAttribLocation(prog, "p");
  gl.enableVertexAttribArray(p);
  gl.vertexAttribPointer(p, 2, gl.FLOAT, false, 0, 0);
  gl.uniform1i(loc.uRe, 0);
  gl.uniform1i(loc.uIm, 1);
  gl.uniform1f(loc.uAmp, parseFloat(fig.getAttribute("data-amp")));
  gl.uniform1f(loc.uScale, SCALE);

  function query(q) { return window.matchMedia ? window.matchMedia(q) : null; }
  function listen(mq, fn) {
    if (!mq) return;
    if (mq.addEventListener) mq.addEventListener("change", fn); else if (mq.addListener) mq.addListener(fn);
  }
  var darkMode = query("(prefers-color-scheme: dark)");
  var reduceMotion = query("(prefers-reduced-motion: reduce)");

  function setScheme() {
    var s = SCHEMES[darkMode && darkMode.matches ? "dark" : "light"];
    gl.uniform3fv(loc.uBg, s.bg);
    gl.uniform3fv(loc.uPos, s.pos);
    gl.uniform3fv(loc.uNeg, s.neg);
    gl.uniform1f(loc.uGain, s.gain);
    gl.uniform1f(loc.uExp, s.ex);
  }

  function resize() {
    var r = canvas.getBoundingClientRect();
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var w = Math.max(1, Math.round(r.width * dpr)), h = Math.max(1, Math.round(r.height * dpr));
    if (canvas.width !== w || canvas.height !== h) {
      canvas.width = w;
      canvas.height = h;
      gl.viewport(0, 0, w, h);
      gl.uniform2f(loc.uSize, w, h);
    }
  }

  var phase = 0, last = 0, raf = 0, ready = false, onScreen = true;
  var playing = !(reduceMotion && reduceMotion.matches);

  function draw() {
    resize();
    gl.uniform2f(loc.uCS, Math.cos(phase), Math.sin(phase));
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  function frame(now) {
    raf = 0;
    if (last) phase = (phase + Math.min(now - last, 100) * 2 * Math.PI / PERIOD) % (2 * Math.PI);
    last = now;
    draw();
    run();
  }
  function run() { if (ready && playing && onScreen && !raf) raf = requestAnimationFrame(frame); }
  function halt() { if (raf) cancelAnimationFrame(raf); raf = 0; last = 0; }

  function sync() {
    button.setAttribute("aria-label", playing ? "Pause animation" : "Play animation");
    button.setAttribute("data-state", playing ? "playing" : "paused");
  }
  button.addEventListener("click", function () {
    playing = !playing;
    sync();
    if (playing) run(); else halt();
  });

  listen(darkMode, function () { setScheme(); if (ready) draw(); });
  window.addEventListener("resize", function () { if (ready && !raf) draw(); });
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(function (entries) {
      onScreen = entries[0].isIntersecting;
      if (onScreen) run(); else halt();
    }).observe(fig);
  }
  canvas.addEventListener("webglcontextlost", function (e) {
    e.preventDefault();
    halt();
    ready = false;
    fig.classList.remove("is-live");
    button.hidden = true;
  });

  function load(src) {
    return new Promise(function (resolve, reject) {
      var im = new Image();
      im.onload = function () { resolve(im); };
      im.onerror = reject;
      im.src = src;
    });
  }
  function texture(unit, img) {
    gl.activeTexture(gl.TEXTURE0 + unit);
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
    gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.LUMINANCE, gl.LUMINANCE, gl.UNSIGNED_BYTE, img);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  }
  function start() {
    Promise.all([load(fig.getAttribute("data-re")), load(fig.getAttribute("data-im"))]).then(function (ims) {
      texture(0, ims[0]);
      texture(1, ims[1]);
      setScheme();
      ready = true;
      draw();
      fig.classList.add("is-live");
      button.hidden = false;
      sync();
      run();
    }).catch(function () { /* keep the still image */ });
  }
  if (document.readyState === "complete") start(); else window.addEventListener("load", start);
})();
