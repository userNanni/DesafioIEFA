import threading
import customtkinter as ctk
from customtkinter import filedialog
from openai import OpenAI
from dotenv import load_dotenv, find_dotenv
import os

from facil_core import extrairTextoPdf, gerarTexto


def main():
    #Chave do OPENAI
    load_dotenv(find_dotenv())
    api_key = os.getenv("OPENAI_API_KEY")
    client = OpenAI(api_key=api_key, timeout=60) if api_key else None

    #Caminhos dos arquivos selecionados (vazio = nenhum arquivo)
    caminhos = {"iefa": "", "edital": ""}

    #Customização de aparencia
    ctk.set_appearance_mode('dark')

    #Criação da janela principal
    app = ctk.CTk()
    app.title('F.A.C.I.L. V1.0 - GAP AZUL - DESAFIO INOVAÇÃO IEFA 2026')
    app.geometry('650x650')

    #Função - Trocar de página
    def mudarPagina(mostrarPagina):
        framePrincipal.pack_forget()
        frameResultado.pack_forget()
        mostrarPagina.pack(fill="both", expand=True)

    #Função - Selecionar documento iefa
    def funcaoSelecIefa():
        caminho = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if caminho:
            caminhos["iefa"] = caminho
            labelArquivoIefa.configure(text=os.path.basename(caminho))

    #Função - Selecionar documento edital
    def funcaoSelecEdital():
        caminho = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if caminho:
            caminhos["edital"] = caminho
            labelArquivoEdital.configure(text=os.path.basename(caminho))

    #Worker em thread separada para não congelar a UI durante a chamada da API
    def _worker(campo):
        try:
            textoProjeto = extrairTextoPdf(caminhos["iefa"])
            textoEdital = extrairTextoPdf(caminhos["edital"])
            resultado = gerarTexto(client, textoProjeto, textoEdital, campo)
            app.after(0, lambda: _mostrarResultado(resultado))
        except Exception as erro:
            app.after(0, lambda e=erro: _falhar(str(e)))

    def _mostrarResultado(texto):
        textoResultado.configure(state="normal")
        textoResultado.delete("1.0", "end")
        textoResultado.insert("1.0", texto)
        textoResultado.configure(state="disabled")
        labelStatus.configure(text="")
        buttonProx.configure(state="normal", text="Próximo")
        mudarPagina(frameResultado)

    def _falhar(msg):
        labelStatus.configure(text=f"Erro: {msg}")
        buttonProx.configure(state="normal", text="Próximo")

    #Função - Ir proxima etapa (valida e dispara a geração em background)
    def funcaoProx():
        if client is None:
            labelStatus.configure(text="OPENAI_API_KEY não configurada (.env).")
            return
        if not caminhos["iefa"] or not caminhos["edital"]:
            labelStatus.configure(text="Selecione o projeto e o edital antes de continuar.")
            return
        buttonProx.configure(state="disabled", text="Gerando...")
        labelStatus.configure(text="Gerando texto, aguarde...")
        campo = entrySelecPartEdital.get()
        threading.Thread(target=_worker, args=(campo,), daemon=True).start()

    #Função - Voltar etapa anterior
    def funcaoBack():
        mudarPagina(framePrincipal)

    #Função - Copiar resultado para a área de transferência
    def copiarResultado():
        texto = textoResultado.get("1.0", "end").strip()
        if texto:
            app.clipboard_clear()
            app.clipboard_append(texto)
            labelStatusResultado.configure(text="Copiado para a área de transferência.")

    #Função - Exportar resultado para um arquivo .txt
    def exportarResultado():
        texto = textoResultado.get("1.0", "end").strip()
        if not texto:
            return
        caminho = filedialog.asksaveasfilename(
            defaultextension=".txt", filetypes=[("Texto", "*.txt")]
        )
        if caminho:
            with open(caminho, "w", encoding="utf-8") as arquivo:
                arquivo.write(texto)
            labelStatusResultado.configure(text=f"Salvo em: {caminho}")

    # ==========================================
    # 1. CRIAÇÃO DA PÁGINA PRINCIPAL
    # ==========================================
    framePrincipal = ctk.CTkFrame(app)

    labelTituloGeral = ctk.CTkLabel(framePrincipal, text='Formulários Acelerados por Chatbot e Inteligência Linguística - V1.0')
    labelTituloGeral.pack(pady=10)

    labelTituloIefa = ctk.CTkLabel(framePrincipal, text='Projeto a ser Pesquisado:')
    labelTituloIefa.pack(pady=10)

    buttonSelecIefa = ctk.CTkButton(framePrincipal, text='Selecione o arquivo', command=funcaoSelecIefa)
    buttonSelecIefa.pack(pady=10)

    labelArquivoIefa = ctk.CTkLabel(framePrincipal, text='Sem arquivo anexado...', border_width=1, width=250)
    labelArquivoIefa.pack(pady=10)

    labelTituloEdital = ctk.CTkLabel(framePrincipal, text='Edital do Processo Seletivo:')
    labelTituloEdital.pack(pady=10)

    buttonSelecEdital = ctk.CTkButton(framePrincipal, text='Selecione o arquivo', command=funcaoSelecEdital)
    buttonSelecEdital.pack(pady=10)

    labelArquivoEdital = ctk.CTkLabel(framePrincipal, text='Sem arquivo anexado...', border_width=1, width=250)
    labelArquivoEdital.pack(pady=10)

    labelTituloCampo = ctk.CTkLabel(framePrincipal, text='Campo do Edital:')
    labelTituloCampo.pack(pady=10)

    entrySelecPartEdital = ctk.CTkComboBox(framePrincipal, values=['CLÁUSULA PRIMEIRA - OBJETO', 'CLÁUSULA QUINTA - PRAZOS'], width=250)
    entrySelecPartEdital.pack(pady=10)

    buttonProx = ctk.CTkButton(framePrincipal, text='Próximo', command=funcaoProx)
    buttonProx.pack(pady=20)

    labelStatus = ctk.CTkLabel(framePrincipal, text='', wraplength=450)
    labelStatus.pack(pady=5)

    # ==========================================
    # 2. CRIAÇÃO DA PÁGINA RESULTADO
    # ==========================================
    frameResultado = ctk.CTkFrame(app)

    labelTituloResultado = ctk.CTkLabel(frameResultado, text='Texto Solicitado:')
    labelTituloResultado.pack(pady=10)

    #Textbox rolável (permite selecionar/copiar textos longos)
    textoResultado = ctk.CTkTextbox(frameResultado, width=520, height=380, wrap="word")
    textoResultado.configure(state="disabled")
    textoResultado.pack(pady=10, padx=10, fill="both", expand=True)

    frameBotoesResultado = ctk.CTkFrame(frameResultado, fg_color="transparent")
    frameBotoesResultado.pack(pady=5)
    buttonCopiar = ctk.CTkButton(frameBotoesResultado, text='Copiar', command=copiarResultado)
    buttonCopiar.grid(row=0, column=0, padx=5)
    buttonExportar = ctk.CTkButton(frameBotoesResultado, text='Exportar .txt', command=exportarResultado)
    buttonExportar.grid(row=0, column=1, padx=5)
    buttonAnt = ctk.CTkButton(frameBotoesResultado, text='Voltar', command=funcaoBack)
    buttonAnt.grid(row=0, column=2, padx=5)

    labelStatusResultado = ctk.CTkLabel(frameResultado, text='', wraplength=450)
    labelStatusResultado.pack(pady=5)

    #Iniciar a aplicação
    mudarPagina(framePrincipal)
    app.mainloop()


if __name__ == "__main__":
    main()
