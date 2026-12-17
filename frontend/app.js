const input = document.getElementById('fileInput');
const dropzone = document.getElementById('dropzone');
const statusBox = document.getElementById('uploadStatus');
const searchInput = document.getElementById('searchInput');
const rows = document.getElementById('documentRows');
const total = document.getElementById('total');
const exportLink = document.getElementById('exportLink');
const dialog = document.getElementById('detailDialog');

async function loadDocuments() {
  const q = searchInput.value.trim();
  exportLink.href = `/api/export.csv?q=${encodeURIComponent(q)}`;
  const response = await fetch(`/api/documents?q=${encodeURIComponent(q)}`);
  const docs = await response.json();
  total.textContent = docs.length;
  if (!docs.length) {
    rows.innerHTML = '<tr><td colspan="5" class="empty">Nenhum documento encontrado. Importe seus primeiros arquivos acima.</td></tr>';
    document.getElementById('listFooter').textContent = '0 documentos encontrados';
    return;
  }
  rows.innerHTML = docs.map(doc => `
    <tr>
      <td><span class="file-icon">${escapeHtml(doc.file_type.toUpperCase().slice(0,4))}</span>${escapeHtml(doc.filename)}</td>
      <td>${escapeHtml(doc.file_type.toUpperCase())}</td>
      <td>${new Date(doc.created_at.replace(' ', 'T') + 'Z').toLocaleString('pt-BR')}</td>
      <td><span class="pulse"></span> Processado</td>
      <td><button class="view-btn" data-id="${doc.id}">Visualizar</button></td>
    </tr>`).join('');
  document.getElementById('listFooter').textContent = `${docs.length} documento(s) encontrado(s)`;
}
function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}
async function sendFiles(fileList) {
  const files = [...fileList];
  if (!files.length) return;
  const form = new FormData();
  files.forEach(file => form.append('files', file));
  statusBox.textContent = `Enviando ${files.length} arquivo(s)...`;
  try {
    const response = await fetch('/api/upload', {method:'POST', body:form});
    const data = await response.json();
    statusBox.textContent = data.results.map(item =>
      `${item.status === 'processed' ? '✓' : '!' } ${item.filename}: ${item.status === 'processed' ? `${item.characters} caracteres extraídos` : item.message}`
    ).join('\n');
    await loadDocuments();
  } catch (error) {
    statusBox.textContent = `Falha no envio: ${error.message}`;
  }
  input.value = '';
}
input.addEventListener('change', e => sendFiles(e.target.files));
['dragenter','dragover'].forEach(name => dropzone.addEventListener(name, e => {e.preventDefault();dropzone.classList.add('drag');}));
['dragleave','drop'].forEach(name => dropzone.addEventListener(name, e => {e.preventDefault();dropzone.classList.remove('drag');}));
dropzone.addEventListener('drop', e => sendFiles(e.dataTransfer.files));
let searchTimer;
searchInput.addEventListener('input', () => {clearTimeout(searchTimer);searchTimer=setTimeout(loadDocuments,250);});
rows.addEventListener('click', async e => {
  const button = e.target.closest('[data-id]');
  if (!button) return;
  const response = await fetch(`/api/documents/${button.dataset.id}`);
  const doc = await response.json();
  document.getElementById('detailTitle').textContent = doc.filename;
  document.getElementById('detailText').textContent = doc.extracted_text || 'Nenhum texto extraído.';
  dialog.showModal();
});
document.getElementById('closeDialog').addEventListener('click', () => dialog.close());
loadDocuments().catch(() => { rows.innerHTML='<tr><td colspan="5" class="empty">Não foi possível conectar ao servidor.</td></tr>'; });
