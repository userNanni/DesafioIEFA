import os
import unittest
from unittest.mock import MagicMock, patch

import facil_core

FIXTURE = os.path.join(os.path.dirname(__file__), "fixtures", "sample.pdf")


class TestExtrairTextoPdf(unittest.TestCase):
    def test_extrai_texto_de_pdf_real(self):
        texto = facil_core.extrairTextoPdf(FIXTURE)
        self.assertIn("Desafio de Inovacao", texto)

    def test_pdf_protegido_levanta_erro(self):
        leitor = MagicMock()
        leitor.is_encrypted = True
        with patch("facil_core.pypdf.PdfReader", return_value=leitor):
            with self.assertRaises(ValueError):
                facil_core.extrairTextoPdf("qualquer.pdf")

    def test_pdf_sem_texto_levanta_erro(self):
        pagina = MagicMock()
        pagina.extract_text.return_value = ""
        leitor = MagicMock()
        leitor.is_encrypted = False
        leitor.pages = [pagina]
        with patch("facil_core.pypdf.PdfReader", return_value=leitor):
            with self.assertRaises(ValueError):
                facil_core.extrairTextoPdf("escaneado.pdf")


class TestMontarPrompt(unittest.TestCase):
    def test_trunca_documentos_grandes(self):
        grande = "Z" * (facil_core.MAX_CHARS + 500)
        prompt = facil_core.montarPrompt(grande, grande, "OBJETO")
        # cada documento entra no máximo com MAX_CHARS de 'Z' (Z não aparece no template)
        self.assertEqual(prompt.count("Z"), facil_core.MAX_CHARS * 2)
        self.assertIn("OBJETO", prompt)


class TestGerarTexto(unittest.TestCase):
    def test_chama_client_e_retorna_conteudo(self):
        client = MagicMock()
        resposta = MagicMock()
        resposta.choices = [MagicMock(message=MagicMock(content="texto gerado"))]
        client.chat.completions.create.return_value = resposta

        saida = facil_core.gerarTexto(client, "projeto", "edital", "OBJETO")

        self.assertEqual(saida, "texto gerado")
        client.chat.completions.create.assert_called_once()
        kwargs = client.chat.completions.create.call_args.kwargs
        papeis = [m["role"] for m in kwargs["messages"]]
        self.assertEqual(papeis, ["system", "user"])


if __name__ == "__main__":
    unittest.main()
