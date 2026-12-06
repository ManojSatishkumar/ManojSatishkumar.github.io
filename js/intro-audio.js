const AudioContextCtor =
  typeof window !== "undefined" &&
  (window.AudioContext || window.webkitAudioContext);

const MASTER_LEVEL = 0.18;
const STORY_LEAD_IN = 1.3;

const clamp = (value, min, max) => Math.min(Math.max(value, min), max);

class IntroAudio {
  constructor({ reducedMotion = false } = {}) {
    this.reducedMotion = reducedMotion;
    this.supported = Boolean(AudioContextCtor) && !reducedMotion;
    this.ctx = null;
    this.master = null;
    this.compressor = null;
    this.noiseBuffer = null;
    this.sources = new Set();
    this.running = false;
    this.muted = false;
    this.stopTimer = 0;
  }

  createContext() {
    if (!this.supported) return null;
    if (this.ctx) return this.ctx;

    try {
      try {
        this.ctx = new AudioContextCtor({ latencyHint: "interactive" });
      } catch (error) {
        this.ctx = new AudioContextCtor();
      }

      this.master = this.ctx.createGain();
      this.master.gain.value = this.muted ? 0 : MASTER_LEVEL;

      this.compressor = this.ctx.createDynamicsCompressor();
      this.compressor.threshold.value = -24;
      this.compressor.knee.value = 18;
      this.compressor.ratio.value = 8;
      this.compressor.attack.value = 0.003;
      this.compressor.release.value = 0.35;

      this.master.connect(this.compressor);
      this.compressor.connect(this.ctx.destination);
      return this.ctx;
    } catch (error) {
      this.supported = false;
      this.ctx = null;
      this.master = null;
      this.compressor = null;
      return null;
    }
  }

  trackSource(source) {
    this.sources.add(source);
    source.addEventListener("ended", () => this.sources.delete(source), {
      once: true,
    });
    return source;
  }

  stopSources() {
    for (const source of this.sources) {
      try {
        source.stop();
      } catch (error) {
        // A scheduled source may already have ended.
      }
      try {
        source.disconnect();
      } catch (error) {
        // Disconnecting an already-disconnected source is harmless.
      }
    }
    this.sources.clear();
  }

  setOutputLevel(level, at = this.ctx ? this.ctx.currentTime : 0) {
    if (!this.master) return;
    const target = this.muted ? 0 : clamp(level, 0, MASTER_LEVEL);
    this.master.gain.cancelScheduledValues(at);
    this.master.gain.setTargetAtTime(target, at, 0.05);
  }

  connectToMaster(node, pan = 0) {
    if (!this.master) return;
    if (pan && this.ctx.createStereoPanner) {
      const panner = this.ctx.createStereoPanner();
      panner.pan.value = clamp(pan, -1, 1);
      node.connect(panner);
      panner.connect(this.master);
      return;
    }
    node.connect(this.master);
  }

  envelope(start, duration, peak, attack = 0.02, release = 0.2) {
    const gain = this.ctx.createGain();
    const safePeak = Math.max(peak, 0.0001);
    const attackAt = start + Math.max(attack, 0.005);
    const releaseAt = Math.max(attackAt, start + duration - release);
    const endAt = start + duration;

    gain.gain.setValueAtTime(0.0001, start);
    gain.gain.exponentialRampToValueAtTime(safePeak, attackAt);
    gain.gain.setValueAtTime(safePeak, releaseAt);
    gain.gain.exponentialRampToValueAtTime(0.0001, endAt);
    return gain;
  }

  tone({
    start,
    duration,
    frequency,
    endFrequency = frequency,
    gain = 0.08,
    type = "sine",
    attack = 0.02,
    release = 0.2,
    pan = 0,
    filterType,
    filterFrequency = 2400,
    endFilterFrequency = filterFrequency,
    filterQ = 0.7,
  }) {
    if (!this.ctx || !this.master) return;

    const oscillator = this.trackSource(this.ctx.createOscillator());
    const amp = this.envelope(start, duration, gain, attack, release);
    oscillator.type = type;
    oscillator.frequency.setValueAtTime(Math.max(frequency, 20), start);
    if (endFrequency !== frequency) {
      oscillator.frequency.linearRampToValueAtTime(
        Math.max(endFrequency, 20),
        start + duration,
      );
    }

    let output = oscillator;
    if (filterType) {
      const filter = this.ctx.createBiquadFilter();
      filter.type = filterType;
      filter.Q.value = filterQ;
      filter.frequency.setValueAtTime(Math.max(filterFrequency, 20), start);
      if (endFilterFrequency !== filterFrequency) {
        filter.frequency.linearRampToValueAtTime(
          Math.max(endFilterFrequency, 20),
          start + duration,
        );
      }
      oscillator.connect(filter);
      output = filter;
    }

    output.connect(amp);
    this.connectToMaster(amp, pan);
    oscillator.start(start);
    oscillator.stop(start + duration + 0.04);
  }

  getNoiseBuffer() {
    if (this.noiseBuffer) return this.noiseBuffer;

    const frameCount = Math.max(1, Math.floor(this.ctx.sampleRate * 2));
    this.noiseBuffer = this.ctx.createBuffer(1, frameCount, this.ctx.sampleRate);
    const data = this.noiseBuffer.getChannelData(0);
    for (let i = 0; i < frameCount; i++) {
      data[i] = Math.random() * 2 - 1;
    }
    return this.noiseBuffer;
  }

  noise({
    start,
    duration,
    gain = 0.06,
    type = "bandpass",
    frequency = 900,
    endFrequency = frequency,
    filterQ = 0.7,
    attack = 0.02,
    release = 0.2,
    pan = 0,
  }) {
    if (!this.ctx || !this.master) return;

    const source = this.trackSource(this.ctx.createBufferSource());
    const filter = this.ctx.createBiquadFilter();
    const amp = this.envelope(start, duration, gain, attack, release);
    source.buffer = this.getNoiseBuffer();
    source.loop = true;
    filter.type = type;
    filter.Q.value = filterQ;
    filter.frequency.setValueAtTime(Math.max(frequency, 20), start);
    if (endFrequency !== frequency) {
      filter.frequency.linearRampToValueAtTime(
        Math.max(endFrequency, 20),
        start + duration,
      );
    }

    source.connect(filter);
    filter.connect(amp);
    this.connectToMaster(amp, pan);
    source.start(start);
    source.stop(start + duration + 0.04);
  }

  impact(start, intensity = 1) {
    this.tone({
      start,
      duration: 1.05,
      frequency: 68,
      endFrequency: 24,
      gain: 0.22 * intensity,
      type: "sine",
      attack: 0.004,
      release: 0.72,
      filterType: "lowpass",
      filterFrequency: 900,
      endFilterFrequency: 120,
    });
    this.tone({
      start: start + 0.008,
      duration: 0.55,
      frequency: 160,
      endFrequency: 46,
      gain: 0.1 * intensity,
      type: "triangle",
      attack: 0.003,
      release: 0.42,
      filterType: "lowpass",
      filterFrequency: 1100,
      endFilterFrequency: 220,
    });
    this.noise({
      start,
      duration: 0.32,
      gain: 0.12 * intensity,
      type: "lowpass",
      frequency: 650,
      endFrequency: 95,
      attack: 0.002,
      release: 0.24,
    });
  }

  whoosh(start, duration = 1.4, intensity = 1) {
    this.noise({
      start,
      duration,
      gain: 0.095 * intensity,
      type: "bandpass",
      frequency: 260,
      endFrequency: 4200,
      filterQ: 0.45,
      attack: 0.12,
      release: 0.45,
    });
    this.tone({
      start: start + 0.08,
      duration: duration * 0.9,
      frequency: 72,
      endFrequency: 410,
      gain: 0.055 * intensity,
      type: "triangle",
      attack: 0.08,
      release: 0.35,
      filterType: "lowpass",
      filterFrequency: 900,
      endFilterFrequency: 2400,
    });
  }

  shimmer(start, intensity = 1) {
    const notes = [880, 1174.66, 1318.51, 1760, 2349.32];
    notes.forEach((frequency, index) => {
      this.tone({
        start: start + index * 0.075,
        duration: 0.95 - index * 0.06,
        frequency,
        endFrequency: frequency * 1.015,
        gain: 0.035 * intensity,
        type: index % 2 ? "sine" : "triangle",
        attack: 0.008,
        release: 0.5,
        pan: (index - 2) * 0.18,
        filterType: "lowpass",
        filterFrequency: 4200,
      });
    });
  }

  chord(start, frequencies, duration = 1.2, intensity = 1) {
    frequencies.forEach((frequency, index) => {
      this.tone({
        start: start + index * 0.035,
        duration,
        frequency,
        endFrequency: frequency * 1.006,
        gain: 0.045 * intensity,
        type: index % 2 ? "triangle" : "sine",
        attack: 0.06,
        release: Math.min(0.8, duration * 0.6),
        pan: (index - (frequencies.length - 1) / 2) * 0.2,
        filterType: "lowpass",
        filterFrequency: 2800,
      });
    });
  }

  startButtonAccent(at) {
    this.tone({
      start: at,
      duration: 0.7,
      frequency: 92,
      endFrequency: 196,
      gain: 0.075,
      type: "sine",
      attack: 0.006,
      release: 0.36,
      filterType: "lowpass",
      filterFrequency: 650,
      endFilterFrequency: 1500,
    });
    this.whoosh(at + 0.04, 1.15, 0.8);
    this.shimmer(at + 0.38, 0.45);
  }

  startAmbient(at) {
    this.tone({
      start: at,
      duration: 36,
      frequency: 44,
      endFrequency: 49,
      gain: 0.045,
      type: "sine",
      attack: 2.2,
      release: 3.5,
      filterType: "lowpass",
      filterFrequency: 180,
      endFilterFrequency: 260,
    });
    this.tone({
      start: at + 0.2,
      duration: 34,
      frequency: 65.41,
      endFrequency: 73.42,
      gain: 0.018,
      type: "triangle",
      attack: 3,
      release: 3,
      filterType: "lowpass",
      filterFrequency: 420,
      endFilterFrequency: 620,
    });
    this.noise({
      start: at + 0.1,
      duration: 32,
      gain: 0.012,
      type: "highpass",
      frequency: 900,
      endFrequency: 1800,
      filterQ: 0.35,
      attack: 2,
      release: 3,
    });
  }

  cue(name, detail = {}) {
    if (!this.running || this.muted || !this.ctx) return;
    const at = this.ctx.currentTime;

    if (name === "name-transition") {
      this.whoosh(at, 1.6, 1.05);
      this.tone({
        start: at + 0.15,
        duration: 1.7,
        frequency: 196,
        endFrequency: 523.25,
        gain: 0.06,
        type: "sawtooth",
        attack: 0.12,
        release: 0.45,
        filterType: "lowpass",
        filterFrequency: 900,
        endFilterFrequency: 3000,
      });
      return;
    }

    if (name === "name") {
      this.impact(at, 0.52);
      this.chord(at + 0.08, [261.63, 329.63, 392, 523.25], 2.2, 0.9);
      this.shimmer(at + 0.22, 0.9);
      return;
    }

    if (name === "company") {
      const roots = [196, 220, 246.94, 293.66, 329.63];
      const root = roots[detail.index] || roots[0];
      this.impact(at, detail.index === 4 ? 1 : 0.68);
      this.chord(at + 0.07, [root, root * 1.25, root * 1.5], 1.35, 0.8);
      this.shimmer(at + 0.16, detail.index === 4 ? 0.8 : 0.48);
      return;
    }

    if (name === "globe") {
      this.whoosh(at, 2.1, 1.1);
      this.impact(at + 0.32, 0.95);
      this.chord(at + 0.4, [130.81, 196, 261.63, 392], 2.7, 0.8);
      return;
    }

    if (name === "globe-land") {
      this.shimmer(at, 1);
      this.chord(at + 0.08, [196, 246.94, 329.63, 493.88], 1.8, 0.7);
      return;
    }

    if (name === "roles") {
      [392, 493.88, 587.33, 659.25, 783.99].forEach((frequency, index) => {
        this.tone({
          start: at + index * 0.16,
          duration: 0.9,
          frequency,
          endFrequency: frequency * 1.01,
          gain: 0.038,
          type: "sine",
          attack: 0.025,
          release: 0.5,
          pan: (index - 2) * 0.2,
        });
      });
      return;
    }

    if (name === "reveal") {
      this.impact(at, 0.82);
      this.whoosh(at + 0.06, 1.3, 0.9);
      this.chord(at + 0.18, [261.63, 329.63, 392, 523.25, 659.25], 2.5, 0.95);
      return;
    }

    if (name === "cards") {
      this.shimmer(at, 0.7);
      this.chord(at + 0.2, [329.63, 415.3, 523.25, 659.25], 1.8, 0.55);
      return;
    }

    if (name === "finish") {
      this.chord(at, [196, 261.63, 329.63, 392], 2.6, 0.72);
    }
  }

  start() {
    if (!this.supported) return false;
    const ctx = this.createContext();
    if (!ctx) return false;

    clearTimeout(this.stopTimer);
    this.stopSources();
    this.running = true;
    const now = ctx.currentTime;
    this.setOutputLevel(MASTER_LEVEL, now);
    this.startButtonAccent(now);
    this.startAmbient(now + STORY_LEAD_IN);

    try {
      const resume = ctx.resume();
      if (resume && typeof resume.catch === "function") {
        resume.catch(() => {
          this.running = false;
        });
      }
    } catch (error) {
      this.running = false;
    }
    return true;
  }

  setMuted(muted) {
    this.muted = Boolean(muted);
    if (this.ctx) {
      this.setOutputLevel(MASTER_LEVEL, this.ctx.currentTime);
    }
    return this.muted;
  }

  toggle() {
    return this.setMuted(!this.muted);
  }

  stop() {
    if (!this.ctx) return;
    clearTimeout(this.stopTimer);
    this.running = false;
    const now = this.ctx.currentTime;
    if (this.master) {
      this.master.gain.cancelScheduledValues(now);
      this.master.gain.setTargetAtTime(0, now, 0.06);
    }
    this.stopTimer = window.setTimeout(() => {
      this.stopSources();
      if (this.master && !this.running) {
        this.master.gain.value = this.muted ? 0 : MASTER_LEVEL;
      }
    }, 240);
  }

  finish() {
    if (!this.running) return;
    this.cue("finish");
    this.running = false;
    if (!this.ctx || !this.master) return;

    clearTimeout(this.stopTimer);
    const now = this.ctx.currentTime;
    this.master.gain.cancelScheduledValues(now);
    this.master.gain.setTargetAtTime(0, now, 1.8);
    this.stopTimer = window.setTimeout(() => this.stopSources(), 6500);
  }

  dispose() {
    clearTimeout(this.stopTimer);
    this.running = false;
    this.stopSources();
    if (this.ctx && this.ctx.state !== "closed") {
      const closing = this.ctx.close();
      if (closing && typeof closing.catch === "function") {
        closing.catch(() => {});
      }
    }
    this.ctx = null;
    this.master = null;
    this.compressor = null;
  }
}

export function createIntroAudio(options) {
  return new IntroAudio(options);
}
