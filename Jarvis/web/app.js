const input = document.querySelector('#command-input');
const form = document.querySelector('#command-form');
const chatLog = document.querySelector('#chat-log');
const liveTranscript = document.querySelector('#live-transcript');
const clock = document.querySelector('#clock');
const voiceButton = document.querySelector('#voice-button');
const fileButton = document.querySelector('#file-button');
const fileInput = document.querySelector('#file-input');
const fileDescriptionBox = document.querySelector('#file-description-box');
const fileDescription = document.querySelector('#file-description');
const fileDescriptionSend = document.querySelector('#file-description-send');

const responses = {
  'what time is it': 'The current time has been requested.',
  'what do you remember': 'Memory access is ready. Your local memory is available.',
  'take a screenshot': 'Screenshot capture has been queued.',
  'weather in sirsi': 'Weather lookup has been queued for Sirsi.'
};

function updateClock() {
  clock.textContent = new Date().toLocaleTimeString([], { hour12: false });
}

function escapeHtml(text) {
  return text.replace(/[&<>'"]/g, (character) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', "'": '&#39;', '"': '&quot;' })[character]);
}

function formatResponse(text) {
  let formatted = escapeHtml(String(text)).replace(/```([\s\S]*?)```/g, '<pre><code>$1</code></pre>');
  formatted = formatted.replace(/^###?\s(.+)$/gm, '<strong>$1</strong>');
  formatted = formatted.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
  formatted = formatted.replace(/^[-*]\s(.+)$/gm, '<li>$1</li>');
  formatted = formatted.replace(/(<li>.*<\/li>\n?)+/g, '<ul>$&</ul>');
  return formatted.split(/\n\n+/).map((paragraph) => paragraph.startsWith('<pre>') || paragraph.startsWith('<ul>') ? paragraph : `<p>${paragraph.replace(/\n/g, '<br>')}</p>`).join('');
}

function addMessage(role, text) {
  const message = document.createElement('article');
  message.className = `chat-message ${role}-message`;
  const label = document.createElement('span');
  label.className = 'message-label';
  label.textContent = role === 'user' ? 'YOU' : 'JARVIS';
  const body = document.createElement('div');
  body.className = 'message-body';
  body.innerHTML = role === 'assistant' ? formatResponse(text) : escapeHtml(text);
  const time = document.createElement('time');
  time.textContent = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  message.append(label, body, time);
  chatLog.append(message);
  message.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function addThinking() {
  const message = document.createElement('article');
  message.className = 'chat-message assistant-message thinking-message';
  message.innerHTML = '<span class="message-label">JARVIS</span><div class="thinking-dots"><i></i><i></i><i></i><span>Thinking</span></div>';
  chatLog.append(message);
  message.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  return message;
}

async function generateImage(prompt) {
  addMessage('user', prompt);
  try {
    const response = await fetch('/api/image', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ prompt: prompt.replace(/^generate image:\s*/i, '') })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Image generation failed');
    addMessage('assistant', data.message);
    if (data.url) {
      const image = document.createElement('img');
      image.className = 'generated-image'; image.src = data.url; image.alt = prompt;
      chatLog.lastElementChild.append(image);
    }
  } catch (error) { addMessage('assistant', error.message || 'Image generation failed.'); }
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const command = input.value.trim();
  if (!command) return;
  const button = form.querySelector('.send-button');
  addMessage('user', command);
  if (/^generate image:/i.test(command)) {
    chatLog.lastElementChild.remove();
    button.disabled = true;
    await generateImage(command);
    button.disabled = false;
    input.value = '';
    return;
  }
  button.disabled = true;
  const thinking = addThinking();
  try {
    const response = await fetch('/api/command', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ command })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Request failed');
    thinking.remove();
    addMessage('assistant', data.response);
  } catch (error) {
    thinking.remove();
    addMessage('assistant', 'I cannot reach the Jarvis server. Start web_server.py and try again.');
  } finally {
    button.disabled = false;
  }
  input.value = '';
});

document.querySelectorAll('[data-command]').forEach((button) => {
  button.addEventListener('click', () => { input.value = button.dataset.command; input.focus(); });
});

fileButton.addEventListener('click', () => fileInput.click());
fileInput.addEventListener('change', async () => {
  const file = fileInput.files[0];
  if (!file) return;
  addMessage('user', `Uploaded: ${file.name}`);
  fileButton.disabled = true;
  liveTranscript.textContent = `READING FILE: ${file.name}`;
  try {
    const body = new FormData();
    body.append('file', file);
    const response = await fetch('/api/file', { method: 'POST', body });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'File could not be read');
    addMessage('assistant', data.image ? `${data.name} attached successfully.` : `${data.name} read successfully (${data.characters} characters). ${data.preview}`);
    if (data.image && data.url) {
      const image = document.createElement('img');
      image.className = 'generated-image'; image.src = data.url; image.alt = data.name;
      chatLog.lastElementChild.append(image);
    }
    fileDescriptionBox.hidden = false;
    fileDescription.focus();
    liveTranscript.textContent = 'FILE READ AND READY';
  } catch (error) {
    addMessage('assistant', error.message || 'I could not read that file.');
    liveTranscript.textContent = 'FILE READ FAILED';
  } finally {
    fileButton.disabled = false;
    fileInput.value = '';
  }
});

fileDescriptionSend.addEventListener('click', () => {
  const description = fileDescription.value.trim();
  if (!description) return;
  input.value = `${description} about this file`;
  fileDescription.value = '';
  fileDescriptionBox.hidden = true;
  form.requestSubmit();
});

const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
if (SpeechRecognition) {
  const recognition = new SpeechRecognition();
  recognition.lang = 'en-US';
  recognition.interimResults = true;
  recognition.continuous = false;
  recognition.onstart = () => voiceButton.classList.add('listening');
  recognition.onend = () => {
    voiceButton.classList.remove('listening');
    liveTranscript.textContent = input.value ? `TRANSCRIPT READY: ${input.value}` : 'VOICE TRANSCRIPT WILL APPEAR HERE';
    if (input.value.trim()) form.requestSubmit();
  };
  recognition.onerror = () => { liveTranscript.textContent = 'VOICE INPUT UNAVAILABLE - CHECK MICROPHONE PERMISSION'; };
  recognition.onresult = (event) => {
    let transcript = '';
    for (let index = event.resultIndex; index < event.results.length; index += 1) transcript += event.results[index][0].transcript;
    input.value = transcript.trim();
    liveTranscript.textContent = `TRANSCRIPT: ${transcript.trim() || 'LISTENING...'}`;
    input.focus();
  };
  voiceButton.addEventListener('click', () => recognition.start());
} else {
  voiceButton.disabled = true;
  voiceButton.title = 'Voice input is not supported in this browser';
}

updateClock();
setInterval(updateClock, 1000);