import customtkinter as ctk
from customtkinter import filedialog
from openai import OpenAI
from dotenv import load_dotenv, find_dotenv
import os
import pypdf
import threading

load_dotenv(find_dotenv())
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

caminhoIefa, caminhoEdital = "", ""


def mudarPagina(mostrarPagina):
    framePrincipal.pack_forget()
    frameResultado.pack_forget()
    mostrarPagina.pack(fill="both", expand=True)


def funcaoSelecIefa():
    global caminhoIefa
    caminhoIefa = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
    if caminhoIefa:
        labelArquivoIefa.configure(text=os.path.basename(caminhoIefa))


def funcaoSelecEdital():
    global caminhoEdital
    caminhoEdital = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
    if caminhoEdital:
        labelArquivoEdital.configure(text=os.path.basename(caminhoEdital))


def extrairTextoPdf(caminho):
    reader = pypdf.PdfReader(caminho)
    return "\n".join(pagina.extract_text() or "" for pagina in reader.pages)


def chamarOpenAI(textoIefa, textoEdital, parteSelecionada):
    prompt = (
        f"Você é um assistente especializado em projetos de pesquisa.\n"
        f"Com base no projeto de pesquisa abaixo e no edital fornecido, "
        f"preencha a seção '{parteSelecionada}' do formulário conforme solicitado pelo edital.\n\n"
        f"=== PROJETO DE PESQUISA ===\n{textoIefa}\n\n"
        f"=== EDITAL ===\n{textoEdital}\n\n"
        f"Preencha apenas a seção '{parteSelecionada}':"
    )
    resposta = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1500,
    )
    return resposta.choices[0].message.content


def processarEmBackground():
    partEdital = entrySelecPartEdital.get()
    try:
        labelTextoResultado.configure(text="Processando...")
        textoIefa = extrairTextoPdf(caminhoIefa)
        textoEdital = extrairTextoPdf(caminhoEdital)
        resultado = chamarOpenAI(textoIefa, textoEdital, partEdital)
        labelTextoResultado.configure(text=resultado)
    except Exception as e:
        labelTextoResultado.configure(text=f"Erro: {e}")
    finally:
        buttonAnt.configure(state="normal")


def funcaoProx():
    if not caminhoIefa:
        labelArquivoIefa.configure(text="Selecione um arquivo PDF primeiro!")
        return
    if not caminhoEdital:
        labelArquivoEdital.configure(text="Selecione um arquivo PDF primeiro!")
        return
    mudarPagina(frameResultado)
    buttonAnt.configure(state="disabled")
    threading.Thread(target=processarEmBackground, daemon=True).start()


def funcaoBack():
    mudarPagina(framePrincipal)


ctk.set_appearance_mode("dark")

app = ctk.CTk()
app.title("F.A.C.I.L. V1.0 - GAP AZUL - DESAFIO INOVAÇÃO IEFA 2026")
app.geometry("650x650")

# ==========================================
# 1. PÁGINA PRINCIPAL
# ==========================================
framePrincipal = ctk.CTkFrame(app)

labelTituloGeral = ctk.CTkLabel(
    framePrincipal,
    text="Formulários Acelerados por Chatbot e Inteligência Linguística - V1.0",
    font=ctk.CTkFont(size=14, weight="bold"),
    wraplength=550,
)
labelTituloGeral.pack(pady=10)

labelTituloIefa = ctk.CTkLabel(framePrincipal, text="Projeto a ser Pesquisado:")
labelTituloIefa.pack(pady=10)

buttonSelecIefa = ctk.CTkButton(framePrincipal, text="Selecione o arquivo", command=funcaoSelecIefa)
buttonSelecIefa.pack(pady=5)

labelArquivoIefa = ctk.CTkLabel(framePrincipal, text="Sem arquivo anexado...", border_width=1, width=350)
labelArquivoIefa.pack(pady=5)

labelTituloEdital = ctk.CTkLabel(framePrincipal, text="Edital do Processo Seletivo:")
labelTituloEdital.pack(pady=10)

buttonSelecEdital = ctk.CTkButton(framePrincipal, text="Selecione o arquivo", command=funcaoSelecEdital)
buttonSelecEdital.pack(pady=5)

labelArquivoEdital = ctk.CTkLabel(framePrincipal, text="Sem arquivo anexado...", border_width=1, width=350)
labelArquivoEdital.pack(pady=5)

labelTituloCampo = ctk.CTkLabel(framePrincipal, text="Campo do Edital:")
labelTituloCampo.pack(pady=10)

entrySelecPartEdital = ctk.CTkComboBox(
    framePrincipal,
    values=["CLÁUSULA PRIMEIRA - OBJETO", "CLÁUSULA QUINTA - PRAZOS"],
    width=300,
)
entrySelecPartEdital.pack(pady=5)

buttonProx = ctk.CTkButton(framePrincipal, text="Próximo", command=funcaoProx)
buttonProx.pack(pady=20)

# ==========================================
# 2. PÁGINA RESULTADO
# ==========================================
frameResultado = ctk.CTkFrame(app)

labelTituloResultado = ctk.CTkLabel(frameResultado, text="Texto Gerado:", font=ctk.CTkFont(size=14, weight="bold"))
labelTituloResultado.pack(pady=10)

scrollResultado = ctk.CTkScrollableFrame(frameResultado, width=580, height=480)
scrollResultado.pack(pady=10, padx=10)

labelTextoResultado = ctk.CTkLabel(scrollResultado, text="", wraplength=540, justify="left")
labelTextoResultado.pack(pady=10, anchor="w")

buttonAnt = ctk.CTkButton(frameResultado, text="Voltar", command=funcaoBack)
buttonAnt.pack(pady=20)

mudarPagina(framePrincipal)
app.mainloop()
