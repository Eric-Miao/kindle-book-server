const dropZone = document.querySelector('#drop-zone');
const fileInput = document.querySelector('#file-input');
const transfers = document.querySelector('#transfers');
const bookList = document.querySelector('#book-list');
const toast = document.querySelector('#toast');

function notify(message) {
  toast.textContent = message;
  toast.classList.add('show');
  clearTimeout(notify.timer);
  notify.timer = setTimeout(() => toast.classList.remove('show'), 2800);
}

function formatSize(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  const units = ['KB', 'MB', 'GB'];
  let value = bytes / 1024;
  let unit = units[0];
  for (let i = 1; value >= 1024 && i < units.length; i += 1) { value /= 1024; unit = units[i]; }
  return `${value.toFixed(value < 10 ? 1 : 0)} ${unit}`;
}

function transferRow(name, action) {
  const row = document.createElement('div');
  row.className = 'transfer';
  row.innerHTML = `<div class="transfer-row"><span></span><small>0%</small></div><progress max="100" value="0"></progress>`;
  row.querySelector('span').textContent = `${action}：${name}`;
  transfers.prepend(row);
  return { row, progress: row.querySelector('progress'), label: row.querySelector('small') };
}

async function loadBooks() {
  try {
    const response = await fetch('/api/books');
    if (!response.ok) throw new Error('读取失败');
    const books = await response.json();
    bookList.replaceChildren();
    if (!books.length) { bookList.innerHTML = '<p class="empty">还没有图书</p>'; return; }
    for (const book of books) {
      const item = document.createElement('article');
      item.className = 'book';
      const info = document.createElement('div');
      info.className = 'book-info';
      info.innerHTML = '<span class="book-name"></span><small class="book-size"></small>';
      info.querySelector('.book-name').textContent = book.name;
      info.querySelector('.book-size').textContent = formatSize(book.size);
      const link = document.createElement('a');
      link.className = 'download'; link.href = `/api/books/${encodeURIComponent(book.name)}`; link.textContent = '下载';
      link.addEventListener('click', (event) => downloadBook(event, book.name));
      item.append(info, link); bookList.append(item);
    }
  } catch (error) { bookList.innerHTML = '<p class="empty">无法连接服务器</p>'; notify(error.message); }
}

function upload(file) {
  const view = transferRow(file.name, '上传');
  const data = new FormData(); data.append('file', file);
  const xhr = new XMLHttpRequest(); xhr.open('POST', '/api/books');
  xhr.upload.onprogress = (event) => { if (event.lengthComputable) { const value = Math.round(event.loaded / event.total * 100); view.progress.value = value; view.label.textContent = `${value}%`; } };
  xhr.onload = () => { if (xhr.status >= 200 && xhr.status < 300) { view.progress.value = 100; view.label.textContent = '完成'; notify(`${file.name} 上传完成`); loadBooks(); } else { view.label.textContent = '失败'; let message = `${file.name} 上传失败`; try { message = JSON.parse(xhr.responseText).detail || message; } catch (_) {} notify(message); } };
  xhr.onerror = () => { view.label.textContent = '失败'; notify(`${file.name} 上传失败`); };
  xhr.send(data);
}

async function downloadBook(event, name) {
  event.preventDefault();
  const view = transferRow(name, '下载');
  try {
    const response = await fetch(event.currentTarget.href);
    if (!response.ok || !response.body) throw new Error('下载失败');
    const total = Number(response.headers.get('content-length')) || 0;
    const reader = response.body.getReader(); const chunks = []; let loaded = 0;
    while (true) { const { done, value } = await reader.read(); if (done) break; chunks.push(value); loaded += value.length; if (total) { const percent = Math.round(loaded / total * 100); view.progress.value = percent; view.label.textContent = `${percent}%`; } }
    const url = URL.createObjectURL(new Blob(chunks)); const anchor = document.createElement('a'); anchor.href = url; anchor.download = name; anchor.click(); URL.revokeObjectURL(url);
    view.progress.value = 100; view.label.textContent = '完成'; notify(`${name} 下载完成`);
  } catch (error) { view.label.textContent = '失败'; notify(`${name} 下载失败`); }
}

dropZone.addEventListener('click', () => fileInput.click());
dropZone.addEventListener('keydown', (event) => { if (event.key === 'Enter' || event.key === ' ') fileInput.click(); });
fileInput.addEventListener('change', () => [...fileInput.files].forEach(upload));
['dragenter', 'dragover'].forEach((type) => dropZone.addEventListener(type, (event) => { event.preventDefault(); dropZone.classList.add('dragging'); }));
['dragleave', 'drop'].forEach((type) => dropZone.addEventListener(type, (event) => { event.preventDefault(); dropZone.classList.remove('dragging'); }));
dropZone.addEventListener('drop', (event) => [...event.dataTransfer.files].forEach(upload));
document.querySelector('#refresh').addEventListener('click', (event) => { event.preventDefault(); loadBooks(); });
loadBooks();
