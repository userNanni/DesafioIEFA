import customtkinter as ctk
from customtkinter import filedialog
import openai
from dotenv import load_dotenv, find_dotenv
import os
import pypdf

#Chave do OPENAI
load_dotenv(find_dotenv())
api_key = os.getenv("OPENAI_API_KEY")
openai.api_key = api_key

caminhoIefa, caminhoEdital = 0,0

#Criação das funções de funcionalidades
#Função - Selecionar documento iefa
def mudarPagina(mostrarPagina):
    framePrincipal.pack_forget()
    frameResultado.pack_forget()
    mostrarPagina.pack(fill="both", expand=True)
def funcaoSelecIefa():
    caminhoIefa = filedialog.askopenfilename()
    labelArquivoIefa.configure (text = caminhoIefa)
#Função - Selecionar documento edital
def funcaoSelecEdital():
    caminhoEdital = filedialog.askopenfilename()
    labelArquivoEdital.configure (text = caminhoEdital)
#Função - Ir proxima etapa
def funcaoProx():
    mudarPagina(frameResultado)   
#Função - Voltar etapa anterior
def funcaoBack():
    mudarPagina(framePrincipal) 

#Customização de aparencia
ctk.set_appearance_mode('dark')

#Criação da janela principal
app = ctk.CTk()
app.title('F.A.C.I.L. V1.0 - GAP AZUL - DESAFIO INOVAÇÃO IEFA 2026')
app.geometry('650x650') #Tamanho do negócio que aparece

# ==========================================
# 1. CRIAÇÃO DA PÁGINA PRINCIPAL
# ==========================================
#Frame - Página principal do programa
framePrincipal = ctk.CTkFrame(app,)

#Label - Título do programa
labelTituloGeral = ctk.CTkLabel(framePrincipal, text = 'Formulários Acelerados por Chatbot e Inteligência Linguística - V1.0')
labelTituloGeral.pack(pady=10)

#Label - Titulo - Projeto de Pesquisa
labelTituloIefa = ctk.CTkLabel(framePrincipal, text = 'Projeto a ser Pesquisado:')
labelTituloIefa.pack(pady=10)

#Button - Botão diretório projeto de pesquisa (mensagem do Nanni)
buttonSelecIefa = ctk.CTkButton(framePrincipal, text = 'Selecione o arquivo', command=funcaoSelecIefa)
buttonSelecIefa.pack(pady=10)

#Label - Nome diretorio do arquivo do projeto de pesquisa 
labelArquivoIefa = ctk.CTkLabel(framePrincipal, text = 'Sem arquivo anexado...',border_width=1, width=150)
labelArquivoIefa.pack(pady=10)

#Label - Titulo - Edital
labelTituloEdital = ctk.CTkLabel(framePrincipal, text = 'Edital do Processo Seletivo:')
labelTituloEdital.pack(pady=10)

#Button - Botão - pdf do tutorial do edital
buttonSelecEdital = ctk.CTkButton(framePrincipal, text = 'Selecione o arquivo',command=funcaoSelecEdital)
buttonSelecEdital.pack(pady=10)

#Label - Nome do diretorio do arquivo do edital 
labelArquivoEdital = ctk.CTkLabel(framePrincipal, text = 'Sem arquivo anexado...',border_width=1, width=150)
labelArquivoEdital.pack(pady=10)

#Label - Titulo - Selecionar qual campo do edital vou querer que seja preenchido - isso é pra versão beta do programa, o ideal é ser o edital inteiro no final
labelTituloCampo = ctk.CTkLabel(framePrincipal, text = 'Campo do Edital:')
labelTituloCampo.pack(pady=10)

#Entry - Caixa de escolha de qual parte do edital vou querer
entrySelecPartEdital = ctk.CTkComboBox(framePrincipal, values=['CLÁUSULA PRIMEIRA - OBJETO','CLÁUSULA QUINTA - PRAZOS'], width=250)
entrySelecPartEdital.pack(pady=10)
partEdital = entrySelecPartEdital.get()

#Button - botãozinho para dar o ok e prosseguir para próxima parte
buttonProx = ctk.CTkButton(framePrincipal, text = 'Próximo',command=funcaoProx)
buttonProx.pack(pady=20)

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

#Button - botãozinho para voltar pra primeira caixinha
buttonAnt = ctk.CTkButton(frameResultado, text = 'Voltar',command=funcaoBack)
buttonAnt.pack(pady=20)

#Iniciar a aplicação
mudarPagina(framePrincipal)
app.mainloop()