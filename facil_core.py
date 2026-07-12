"""Lógica do F.A.C.I.L. (extração de PDF e geração de texto via OpenAI).

Fica separada da interface para permitir testes sem abrir a janela.
"""
import pypdf

#Limite de caracteres por documento enviado ao modelo (evita estourar o contexto/custo)
MAX_CHARS = 12000

SYSTEM_PROMPT = (
    "Você é um assistente que preenche formulários de editais da FAB/IEFA. "
    "Redija sempre em português, de forma formal, objetiva e coesa, usando apenas "
    "informações presentes no edital e no projeto fornecidos."
)


def extrairTextoPdf(caminho):
    """Extrai o texto de um PDF. Lança ValueError se protegido ou sem texto."""
    leitor = pypdf.PdfReader(caminho)
    if leitor.is_encrypted:
        raise ValueError("PDF protegido por senha não é suportado.")
    texto = "\n".join((pagina.extract_text() or "") for pagina in leitor.pages)
    if not texto.strip():
        raise ValueError(
            "Não foi possível extrair texto do PDF "
            "(pode ser um documento escaneado/imagem sem OCR)."
        )
    return texto


def montarPrompt(textoProjeto, textoEdital, campo):
    """Monta o prompt do usuário, truncando cada documento a MAX_CHARS."""
    return (
        f"CAMPO SOLICITADO: {campo}\n\n"
        f"EDITAL:\n{textoEdital[:MAX_CHARS]}\n\n"
        f"PROJETO DE PESQUISA:\n{textoProjeto[:MAX_CHARS]}\n\n"
        f"Escreva apenas o texto do campo '{campo}'."
    )


def gerarTexto(client, textoProjeto, textoEdital, campo, model="gpt-4o-mini"):
    """Chama a OpenAI e devolve o texto redigido para o campo do edital."""
    resposta = client.chat.completions.create(
        model=model,
        temperature=0.3,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": montarPrompt(textoProjeto, textoEdital, campo)},
        ],
    )
    return resposta.choices[0].message.content
