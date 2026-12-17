# DOC INTELLIGENCE
**Universal Document Analyzer** — MVP web app para importar, extrair, pesquisar e exportar informações de documentos.

## O que já funciona
- Upload de vários arquivos de uma vez.
- Leitura de PDF, XLSX/XLS, CSV, DOCX, TXT, XML e imagens JPG/JPEG/PNG/WEBP.
- Extração de texto de PDF, planilhas, documentos Word, TXT e XML.
- OCR opcional para imagens e PDFs digitalizados (requer Tesseract instalado no computador).
- Registro dos arquivos e do conteúdo extraído em banco SQLite.
- Pesquisa por nome do arquivo ou conteúdo extraído.
- Exportação dos resultados da pesquisa em CSV.
- Interface web responsiva em português, tema claro minimalista roxo/azul, navegação inferior no celular e capa visual do aplicativo.

> Este é um MVP inicial funcional. A extração de campos fiscais/produtos ainda é genérica: não considera nenhum dado ausente como verdadeiro e não substitui a conferência humana. A leitura de arquivos Excel antigos (.xls) pode exigir dependências adicionais.

## Requisitos
- Python 3.11 ou superior
- Navegador atualizado
- Para OCR: Tesseract OCR instalado e disponível no PATH

## Como executar no Windows
1. Extraia o ZIP.
2. Abra a pasta `doc-intelligence`.
3. Na barra de endereço do Explorador de Arquivos, digite `cmd` e pressione Enter.
4. Execute:

```bat
python -m venv .venv
.venv\Scripts\activate
pip install -r backend\requirements.txt
uvicorn backend.app.main:app --reload
```

5. Abra `http://127.0.0.1:8000`.

## Como executar no Linux/macOS
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
uvicorn backend.app.main:app --reload
```
Depois abra `http://127.0.0.1:8000`.

## Estrutura
```text
doc-intelligence/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── database.py
│   │   └── extractors.py
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── styles.css
│   ├── cover.png
│   └── app-preview.png
│   └── app.js
├── data/
├── .env.example
├── .gitignore
└── README.md
```

## Segurança e privacidade
- Os arquivos enviados ficam na pasta `data/uploads/` local do servidor.
- Não envie documentos fiscais reais ou dados pessoais para repositórios públicos.
- Antes de publicar na internet, configure autenticação, HTTPS, limites de upload, antivírus/validação de arquivos, backups e armazenamento privado.
- Não coloque senhas, tokens ou chaves de API no código.

## Próximas evoluções recomendadas
1. Extração estruturada de NF-e/XML e identificação de produtos, marcas, fornecedores e CNPJ.
2. Revisão manual dos campos com nível de confiança e indicação da página/aba de origem.
3. Login e permissões por usuário.
4. PostgreSQL, processamento em fila e armazenamento de arquivos privado.
5. Deploy do frontend e backend com variáveis de ambiente seguras.
