import customtkinter as ctk
from customtkinter import filedialog
from openai import OpenAI
from dotenv import load_dotenv, find_dotenv
import os
import pypdf

#Chave do OPENAI
load_dotenv(find_dotenv())
api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=api_key) if api_key else None

#Caminhos dos arquivos selecionados (vazio = nenhum arquivo)
caminhoIefa, caminhoEdital = "", ""

#Criação das funções de funcionalidades
#Função - Trocar de página
def mudarPagina(mostrarPagina):
    framePrincipal.pack_forget()
    frameResultado.pack_forget()
    mostrarPagina.pack(fill="both", expand=True)

#Função - Selecionar documento iefa
def funcaoSelecIefa():
    global caminhoIefa
    caminho = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
    if caminho:
        caminhoIefa = caminho
        labelArquivoIefa.configure(text=caminhoIefa)

#Função - Selecionar documento edital
def funcaoSelecEdital():
    global caminhoEdital
    caminho = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
    if caminho:
        caminhoEdital = caminho
        labelArquivoEdital.configure(text=caminhoEdital)

#Função - Extrair texto de um PDF
def extrairTextoPdf(caminho):
    leitor = pypdf.PdfReader(caminho)
    return "\n".join((pagina.extract_text() or "") for pagina in leitor.pages)

#Função - Chamar a OpenAI para redigir o campo solicitado
def gerarTexto(textoProjeto, textoEdital, campo):
    prompt = (
        "Você é um assistente que preenche formulários de editais da FAB/IEFA. "
        "Com base no EDITAL e no PROJETO DE PESQUISA abaixo, redija de forma "
        "formal e objetiva o conteúdo do campo solicitado.\n\n"
        f"CAMPO SOLICITADO: {campo}\n\n"
        f"EDITAL:\n{textoEdital}\n\n"
        f"PROJETO DE PESQUISA:\n{textoProjeto}\n\n"
        f"Escreva apenas o texto do campo '{campo}'."
    )
    resposta = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
    )
    return resposta.choices[0].message.content

#Função - Ir proxima etapa (valida, extrai PDFs, gera texto e mostra resultado)
def funcaoProx():
    if client is None:
        labelStatus.configure(text="OPENAI_API_KEY não configurada (.env).")
        return
    if not caminhoIefa or not caminhoEdital:
        labelStatus.configure(text="Selecione o projeto e o edital antes de continuar.")
        return

    labelStatus.configure(text="Gerando texto, aguarde...")
    app.update_idletasks()
    try:
        textoProjeto = extrairTextoPdf(caminhoIefa)
        textoEdital = extrairTextoPdf(caminhoEdital)
        campo = entrySelecPartEdital.get()
        resultado = gerarTexto(textoProjeto, textoEdital, campo)
        labelTextoResultado.configure(text=resultado)
        labelStatus.configure(text="")
        mudarPagina(frameResultado)
    except Exception as erro:
        labelStatus.configure(text=f"Erro ao gerar texto: {erro}")

#Função - Voltar etapa anterior
def funcaoBack():
    mudarPagina(framePrincipal)

#Customização de aparencia
ctk.set_appearance_mode('dark')

#Criação da janela principal
app = ctk.CTk()
app.title('F.A.C.I.L. V1.0 - GAP AZUL - DESAFIO INOVAÇÃO IEFA 2026')
app.geometry('650x650')

# ==========================================
# 1. CRIAÇÃO DA PÁGINA PRINCIPAL
# ==========================================
#Frame - Página principal do programa
framePrincipal = ctk.CTkFrame(app)

#Label - Título do programa
labelTituloGeral = ctk.CTkLabel(framePrincipal, text = 'Formulários Acelerados por Chatbot e Inteligência Linguística - V1.0')
labelTituloGeral.pack(pady=10)

#Label - Titulo - Projeto de Pesquisa
labelTituloIefa = ctk.CTkLabel(framePrincipal, text = 'Projeto a ser Pesquisado:')
labelTituloIefa.pack(pady=10)

#Button - Botão diretório projeto de pesquisa
buttonSelecIefa = ctk.CTkButton(framePrincipal, text = 'Selecione o arquivo', command=funcaoSelecIefa)
buttonSelecIefa.pack(pady=10)

#Label - Nome diretorio do arquivo do projeto de pesquisa
labelArquivoIefa = ctk.CTkLabel(framePrincipal, text = 'Sem arquivo anexado...',border_width=1, width=150)
labelArquivoIefa.pack(pady=10)

#Label - Titulo - Edital
labelTituloEdital = ctk.CTkLabel(framePrincipal, text = 'Edital do Processo Seletivo:')
labelTituloEdital.pack(pady=10)

#Button - Botão - pdf do edital
buttonSelecEdital = ctk.CTkButton(framePrincipal, text = 'Selecione o arquivo',command=funcaoSelecEdital)
buttonSelecEdital.pack(pady=10)

#Label - Nome do diretorio do arquivo do edital
labelArquivoEdital = ctk.CTkLabel(framePrincipal, text = 'Sem arquivo anexado...',border_width=1, width=150)
labelArquivoEdital.pack(pady=10)

#Label - Titulo - Campo do edital a ser preenchido
labelTituloCampo = ctk.CTkLabel(framePrincipal, text = 'Campo do Edital:')
labelTituloCampo.pack(pady=10)

#Combobox - Escolha de qual parte do edital preencher
entrySelecPartEdital = ctk.CTkComboBox(framePrincipal, values=['CLÁUSULA PRIMEIRA - OBJETO','CLÁUSULA QUINTA - PRAZOS'], width=250)
entrySelecPartEdital.pack(pady=10)

#Button - Prosseguir para a geração do texto
buttonProx = ctk.CTkButton(framePrincipal, text = 'Próximo',command=funcaoProx)
buttonProx.pack(pady=20)

#Label - Mensagens de status/erro
labelStatus = ctk.CTkLabel(framePrincipal, text='', wraplength=450)
labelStatus.pack(pady=5)

# ==========================================
# 2. CRIAÇÃO DA PÁGINA RESULTADO
# ==========================================
#Frame - Página Resultado
frameResultado = ctk.CTkFrame(app)

#Label - Titulo - Resultado
labelTituloResultado = ctk.CTkLabel(frameResultado, text = 'Texto Solicitado:')
labelTituloResultado.pack(pady=10)

#Label - Texto - Resultado
labelTextoResultado = ctk.CTkLabel(frameResultado, text='', wraplength=450)
labelTextoResultado.pack(pady=10)

#Button - Voltar para a página principal
buttonAnt = ctk.CTkButton(frameResultado, text = 'Voltar',command=funcaoBack)
buttonAnt.pack(pady=20)

#Iniciar a aplicação
mudarPagina(framePrincipal)
app.mainloop()
