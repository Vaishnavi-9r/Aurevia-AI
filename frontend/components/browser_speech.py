"""Browser-native speech recognition and synthesis controls."""

import streamlit as st

_INPUT_HTML = """
<section class="voice-card" data-voice-root>
  <div class="voice-row">
    <button class="voice-primary" data-action="start" type="button">Start listening</button>
    <button class="voice-secondary" data-action="stop" type="button" hidden>Stop</button>
    <span class="voice-status" aria-live="polite">Ready</span>
  </div>
  <textarea data-transcript aria-label="Recognized speech" placeholder="Your recognized words will appear here for review." hidden></textarea>
  <button class="voice-secondary use-text" data-action="use" type="button" hidden>Use this text</button>
</section>
"""

_OUTPUT_HTML = """
<section class="voice-card speech-card" data-voice-root>
  <button class="voice-secondary" data-action="speak" type="button">Speak</button>
  <button class="voice-secondary" data-action="stop" type="button" hidden>Stop speaking</button>
  <span class="voice-status" aria-live="polite"></span>
</section>
"""

_CSS = """
.voice-card { display:flex; flex-direction:column; gap:.55rem; padding:.65rem .75rem; border:1px solid #334155; border-radius:12px; background:#172235; color:#F8FAFC; font:inherit; }
.voice-row { display:flex; align-items:center; flex-wrap:wrap; gap:.55rem; }
.voice-card button { min-height:40px; border-radius:9px; padding:.45rem .8rem; font:inherit; font-weight:600; font-size:14px; line-height:1.2; cursor:pointer; touch-action:manipulation; }
.voice-primary { border:1px solid #E8BE65; color:#111827; background:#E8BE65; }
.voice-secondary { border:1px solid #475569; color:#F8FAFC; background:#1E293B; }
.voice-card button:hover { filter:brightness(1.12); }
.voice-card button:focus-visible, .voice-card textarea:focus-visible { outline:2px solid #E8BE65; outline-offset:2px; }
.voice-status { color:#A8B3C7; font-size:13px; }
.voice-status[data-kind="error"] { color:#FCA5A5; }
.voice-status[data-kind="success"] { color:#86EFAC; }
.voice-card textarea { box-sizing:border-box; width:100%; min-height:72px; resize:vertical; padding:.65rem; border:1px solid #475569; border-radius:9px; background:#0B1220; color:#F8FAFC; font:inherit; }
.speech-card { flex-direction:row; align-items:center; margin:.25rem 0; padding:.4rem; }
@media (max-width:520px) { .voice-card button { flex:1 1 auto; } .voice-status { flex-basis:100%; } }
"""

_JS = r"""
export default function(component) {
  const { data = {}, parentElement, setStateValue } = component;
  const root = parentElement && parentElement.querySelector
    ? parentElement.querySelector('[data-voice-root]')
    : null;
  if (!root || !root.querySelector) return;

  const status = root.querySelector('.voice-status');
  if (!status) return;
  const setStatus = (message, kind = '') => {
    status.textContent = message;
    if (status.dataset) status.dataset.kind = kind;
  };
  const listen = (element, eventName, handler) => {
    if (!element || !element.addEventListener) return false;
    element.addEventListener(eventName, handler);
    cleanups.push(() => element.removeEventListener(eventName, handler));
    return true;
  };
  const cleanups = [];
  let recognition = null;
  let utterance = null;
  let disposed = false;
  const cleanup = () => {
    if (disposed) return;
    disposed = true;
    if (recognition) {
      recognition.onresult = null;
      recognition.onerror = null;
      recognition.onend = null;
      try { recognition.abort(); } catch (error) { /* recognition already stopped */ }
    }
    if (utterance && window.speechSynthesis) {
      utterance.onstart = null;
      utterance.onend = null;
      utterance.onerror = null;
      window.speechSynthesis.cancel();
    }
    cleanups.forEach(remove => remove());
  };

  if (data.mode === 'input') {
    const start = root.querySelector('[data-action="start"]');
    const stop = root.querySelector('[data-action="stop"]');
    const use = root.querySelector('[data-action="use"]');
    const transcriptBox = root.querySelector('[data-transcript]');
    if (!start || !stop || !use || !transcriptBox) {
      setStatus('Voice input controls could not be initialized. You can type your question instead.', 'error');
      return cleanup;
    }

    const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!Recognition) {
      start.disabled = true;
      setStatus('Speech recognition is not supported in this browser. You can type your question below.', 'error');
      return cleanup;
    }

    let finalTranscript = '';
    const onStart = () => {
      try {
        recognition = new Recognition();
        recognition.lang = data.langCode;
        recognition.interimResults = true;
        recognition.continuous = false;
        recognition.maxAlternatives = 1;
        finalTranscript = '';
        transcriptBox.value = '';
        transcriptBox.hidden = false;
        use.hidden = true;
        start.hidden = true;
        stop.hidden = false;
        setStatus('Listening… allow microphone access and speak.', 'success');
        recognition.onresult = (event) => {
          if (disposed) return;
          setStatus('Processing speech…');
          let interim = '';
          for (let i = event.resultIndex; i < event.results.length; i++) {
            const part = event.results[i][0].transcript;
            if (event.results[i].isFinal) finalTranscript += part;
            else interim += part;
          }
          transcriptBox.value = (finalTranscript + interim).trim();
          if (finalTranscript.trim()) {
            use.hidden = false;
            setStatus('Speech recognized. Review or edit the text before using it.', 'success');
          }
        };
        recognition.onerror = (event) => {
          if (disposed) return;
          const errors = {
            'not-allowed': 'Microphone permission was denied. Allow microphone access in your browser settings.',
            'service-not-allowed': 'The browser speech service is unavailable or blocked.',
            'no-speech': 'No speech was heard. Try again in a quiet place.',
            'audio-capture': 'No microphone was found or it is already in use.',
            'language-not-supported': 'Speech recognition does not support this language in this browser.',
            'network': 'The browser speech recognition service could not connect.'
          };
          setStatus(errors[event.error] || 'Speech recognition failed. You can type your question instead.', 'error');
          start.hidden = false;
          stop.hidden = true;
        };
        recognition.onend = () => {
          if (disposed) return;
          start.hidden = false;
          stop.hidden = true;
          if (finalTranscript.trim()) {
            transcriptBox.value = finalTranscript.trim();
            use.hidden = false;
            setStatus('Recognition complete. Review or edit the text, then use it.', 'success');
          } else if (!status.dataset || status.dataset.kind !== 'error') {
            setStatus('No speech was recognized. Try again or type your question.');
          }
        };
        recognition.start();
      } catch (error) {
        start.hidden = false;
        stop.hidden = true;
        setStatus('Could not start the microphone. Check browser permission and try again.', 'error');
      }
    };
    const onStop = () => {
      if (recognition) {
        try { recognition.stop(); } catch (error) { setStatus('Recognition has already stopped.'); }
      }
    };
    const onUse = () => {
      const text = transcriptBox.value.trim();
      if (!text || typeof setStateValue !== 'function') return;
      setStateValue('transcript_event', { id: `${Date.now()}-${Math.random()}`, text });
      setStatus('Text added to the message composer for final review.', 'success');
    };
    listen(start, 'click', onStart);
    listen(stop, 'click', onStop);
    listen(use, 'click', onUse);
    return cleanup;
  }

  if (data.mode === 'output') {
    const speak = root.querySelector('[data-action="speak"]');
    const stop = root.querySelector('[data-action="stop"]');
    if (!speak || !stop) {
      setStatus('Speech playback controls could not be initialized.', 'error');
      return cleanup;
    }
    const speech = window.speechSynthesis;
    const Utterance = window.SpeechSynthesisUtterance;
    if (!speech || !Utterance) {
      speak.disabled = true;
      setStatus('Speech playback is not supported in this browser.', 'error');
      return cleanup;
    }

    const voices = () => speech.getVoices();
    const speakText = () => {
      const langPrefix = data.langCode.toLowerCase().split('-')[0];
      const available = voices();
      const voice = available.find(v => v.lang.toLowerCase() === data.langCode.toLowerCase())
        || available.find(v => v.lang.toLowerCase().startsWith(langPrefix + '-'));
      if (!voice) {
        setStatus(langPrefix === 'te' ? 'No Telugu voice is installed or available in this browser.' : 'No matching English voice is available in this browser.', 'error');
        return;
      }
      speech.cancel();
      utterance = new Utterance(data.text || '');
      utterance.lang = data.langCode;
      utterance.voice = voice;
      utterance.onstart = () => {
        if (disposed) return;
        speak.hidden = true;
        stop.hidden = false;
        setStatus('Speaking…', 'success');
      };
      utterance.onend = () => {
        if (disposed) return;
        speak.hidden = false;
        stop.hidden = true;
        setStatus('Playback complete.');
      };
      utterance.onerror = () => {
        if (disposed) return;
        speak.hidden = false;
        stop.hidden = true;
        setStatus('Speech playback failed in this browser.', 'error');
      };
      speech.speak(utterance);
    };
    const stopSpeaking = () => {
      speech.cancel();
      speak.hidden = false;
      stop.hidden = true;
      setStatus('Speech stopped.');
    };
    const onVoicesChanged = () => {
      if (data.langCode.toLowerCase().startsWith('te') && !voices().some(v => v.lang.toLowerCase().startsWith('te-'))) {
        setStatus('Telugu voice unavailable. Install a Telugu system voice or choose another language.');
      } else if (data.langCode.toLowerCase().startsWith('te')) {
        setStatus('Telugu voice is available.');
      }
    };
    listen(speak, 'click', speakText);
    listen(stop, 'click', stopSpeaking);
    if (speech.addEventListener) listen(speech, 'voiceschanged', onVoicesChanged);
    onVoicesChanged();
    return cleanup;
  }

  setStatus('Unknown voice control mode.', 'error');
  return cleanup;
}
"""

_input_component = st.components.v2.component(
    "aurevia_browser_speech_input",
    html=_INPUT_HTML,
    css=_CSS,
    js=_JS,
)
_output_component = st.components.v2.component(
    "aurevia_browser_speech_output",
    html=_OUTPUT_HTML,
    css=_CSS,
    js=_JS,
)


def _lang_code(language: str) -> str:
    return "te-IN" if language == "Telugu" else "en-IN"


def render_voice_input(language: str):
    return _input_component(
        key="aurevia_voice_input",
        data={"mode": "input", "langCode": _lang_code(language)},
        default={},
        on_transcript_event_change=lambda: None,
        height=144,
    )


def render_speech_output(text: str, language: str, key: str):
    return _output_component(
        key=key,
        data={"mode": "output", "langCode": _lang_code(language), "text": text},
        default={},
        height=58,
    )
