# F.A.C.I.L. — GAP AZUL

**Formulários Acelerados por Chatbot e Inteligência Linguística** — Desafio Inovação IEFA 2026.

Aplicação desktop que lê o PDF de um projeto de pesquisa e o PDF de um edital, e usa a
OpenAI para redigir automaticamente o campo do edital selecionado.

## Requisitos

- Python 3.10+
- Chave da OpenAI

## Instalação

```bash
pip install -r requirements.txt
cp .env.example .env   # e preencha OPENAI_API_KEY
```

## Uso

```bash
python desafio.py
```

1. Selecione o PDF do projeto de pesquisa.
2. Selecione o PDF do edital.
3. Escolha o campo do edital a ser preenchido.
4. Clique em **Próximo** para gerar o texto (roda em segundo plano, sem travar a janela).
5. Na tela de resultado é possível **copiar** ou **exportar (.txt)** o texto gerado.

## Estrutura

- `desafio.py` — interface (customtkinter) e orquestração.
- `facil_core.py` — lógica de extração de PDF e geração de texto (testável isoladamente).
- `tests/` — testes unitários (`unittest`).
- `.env` — chave da API (não versionado).

## Testes

```bash
pip install pypdf reportlab
python -m unittest discover -s tests
```

## Limitações conhecidas

- Campos do edital são fixos no combobox (beta); o ideal é extrair as cláusulas do próprio edital.
- PDFs escaneados/imagem (sem texto nativo) não são lidos — exigiriam OCR.
- Cada documento é truncado (`MAX_CHARS` em `facil_core.py`) para não estourar o contexto do modelo.
