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
4. Clique em **Próximo** para gerar o texto.

## Estrutura

- `desafio.py` — interface (customtkinter) e integração com OpenAI.
- `.env` — chave da API (não versionado).
