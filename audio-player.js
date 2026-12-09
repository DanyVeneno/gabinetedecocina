const audio = document.querySelector('#cabinet-narration');
const toggle = document.querySelector('#audio-toggle');
const progress = document.querySelector('#audio-progress');
const time = document.querySelector('#audio-time');
const playIcon = toggle.querySelector('.audio-icon-play');
const pauseIcon = toggle.querySelector('.audio-icon-pause');

function formatTime(seconds) {
  if (!Number.isFinite(seconds)) return '0:00';
  const total = Math.floor(seconds);
  return `${Math.floor(total / 60)}:${String(total % 60).padStart(2, '0')}`;
}

function updateProgress() {
  const duration = audio.duration;
  const current = audio.currentTime;
  progress.value = Number.isFinite(duration) && duration > 0 ? String(current / duration * 100) : '0';
  progress.style.setProperty('--audio-progress', `${progress.value}%`);
  time.textContent = `${formatTime(current)} / ${formatTime(Number.isFinite(duration) ? duration : 64)}`;
}

function updatePlayback() {
  const playing = !audio.paused;
  playIcon.toggleAttribute('hidden', playing);
  pauseIcon.toggleAttribute('hidden', !playing);
  toggle.setAttribute('aria-label', playing ? 'Pausar narración' : 'Reproducir narración');
  toggle.setAttribute('aria-pressed', String(playing));
}

toggle.addEventListener('click', async () => {
  if (!audio.paused) {
    audio.pause();
    return;
  }
  try {
    await audio.play();
  } catch (error) {
    console.error('No se pudo reproducir la narración', error);
    toggle.setAttribute('aria-label', 'No se pudo reproducir la narración');
  }
});

progress.addEventListener('input', () => {
  if (Number.isFinite(audio.duration) && audio.duration > 0) {
    audio.currentTime = Number(progress.value) / 100 * audio.duration;
  }
});

audio.addEventListener('loadedmetadata', updateProgress);
audio.addEventListener('durationchange', updateProgress);
audio.addEventListener('timeupdate', updateProgress);
audio.addEventListener('play', updatePlayback);
audio.addEventListener('pause', updatePlayback);
audio.addEventListener('ended', updatePlayback);
updateProgress();
updatePlayback();
